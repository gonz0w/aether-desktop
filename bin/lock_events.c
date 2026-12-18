/* This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2, or any later version.
 *
 * Private Linux idle/login1 observer. No power operation or authentication.
 * Bus work lives in a child: synchronous connection/authentication must not
 * stall X idle observation. All output records fit one atomic pipe write.
 */
#include "config.h"
#include <X11/Xlib.h>
#include <X11/extensions/sync.h>
#include <errno.h>
#include <fcntl.h>
#include <inttypes.h>
#include <poll.h>
#include <signal.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/prctl.h>
#include <sys/wait.h>
#include <unistd.h>
#ifdef LOCK_EVENTS_DBUS
#include <dbus/dbus.h>
#endif

#define RECORD_MAX 32
#define TURN_MAX 32

struct input_reader {
	char record[RECORD_MAX];
	size_t used;
};

static int lock_x_error;

static int idle_x_error(Display *display, XErrorEvent *event)
{
	(void)display;
	lock_x_error = event->error_code;
	return 0;
}

static bool nonblocking(int fd)
{
	int flags = fcntl(fd, F_GETFL);

	return flags >= 0 && fcntl(fd, F_SETFL, flags | O_NONBLOCK) == 0;
}

static bool emit(const char *record)
{
	size_t length = strlen(record);
	ssize_t written;

	do {
		written = write(STDOUT_FILENO, record, length);
	} while (written < 0 && errno == EINTR);
	return written == (ssize_t)length;
}

/* Strict canonical decimal acknowledgments; no truncated/oversized frames. */
static bool sequence_record(const char *record, uint64_t *sequence)
{
	uint64_t value = 0;

	if (*record++ != 'S' || *record < '1' || *record > '9')
		return false;
	for (; *record; record++)
	{
		unsigned digit = (unsigned char)*record - '0';

		if (digit > 9 || value > (UINT64_MAX - digit) / 10)
			return false;
		value = value * 10 + digit;
	}
	*sequence = value;
	return true;
}

/* One read is bounded; incomplete frames are retained for the next turn. */
static bool read_ack(int fd, struct input_reader *input, int forward,
	uint64_t *pending, int *inhibitor)
{
	char bytes[256];
	ssize_t count = read(fd, bytes, sizeof(bytes));

	if (count < 0)
		return errno == EAGAIN || errno == EINTR;
	if (count == 0)
		return false;
	for (ssize_t i = 0; i < count; i++)
	{
		if (bytes[i] == '\n')
		{
			uint64_t sequence;

			input->record[input->used] = '\0';
			if (!sequence_record(input->record, &sequence))
			{
				fputs("fvwm-lock-events: invalid acknowledgment\n",
					stderr);
				return false;
			}
			if (forward >= 0)
			{
				ssize_t written;

				input->record[input->used++] = '\n';
				do {
					written = write(forward, input->record,
						input->used);
				} while (written < 0 && errno == EINTR);
				/* A departed bus child must not stop idle observation. */
				if (written != (ssize_t)input->used &&
				    !(written < 0 && errno == EPIPE))
					return false;
			}
			else if (pending && sequence == *pending)
			{
				if (*inhibitor >= 0)
					close(*inhibitor);
				*inhibitor = -1;
				*pending = 0;
			}
			input->used = 0;
		}
		else
		{
			if (input->used >= sizeof(input->record) - 2 ||
			    bytes[i] == '\0')
			{
				fputs("fvwm-lock-events: oversized acknowledgment\n",
					stderr);
				return false;
			}
			input->record[input->used++] = bytes[i];
		}
	}
	return true;
}

#ifdef LOCK_EVENTS_DBUS
#define BUS_NAME "org.freedesktop.DBus"
#define BUS_PATH "/org/freedesktop/DBus"
#define LOGIN_NAME "org.freedesktop.login1"
#define LOGIN_PATH "/org/freedesktop/login1"
#define LOGIN_INTERFACE "org.freedesktop.login1.Manager"

static bool text_valid(const char *text, size_t maximum)
{
	size_t length = text ? strnlen(text, maximum + 1) : maximum + 1;

	if (length > maximum || !dbus_validate_utf8(text, NULL))
		return false;
	for (size_t i = 0; i < length; i++)
		if ((unsigned char)text[i] < 0x20 || text[i] == 0x7f)
			return false;
	return true;
}

/* Same explicit single-local-address restriction as session_bus.c. */
static bool local_address(const char *address)
{
	DBusAddressEntry **entries = NULL;
	DBusError error;
	const char *field, *comma, *path, *abstract;
	int count = 0;
	bool valid = false;

	if (!address || strnlen(address, 2049) > 2048 ||
	    strncmp(address, "unix:", 5) != 0 || strchr(address, ';'))
		return false;
	field = address + 5;
	if (strncmp(field, "path=", 5) != 0 &&
	    strncmp(field, "abstract=", 9) != 0)
		return false;
	comma = strchr(field, ',');
	if (comma && (strncmp(comma, ",guid=", 6) != 0 ||
	    strchr(comma + 1, ',')))
		return false;
	dbus_error_init(&error);
	if (dbus_parse_address(address, &entries, &count, &error) && count == 1 &&
	    strcmp(dbus_address_entry_get_method(entries[0]), "unix") == 0)
	{
		path = dbus_address_entry_get_value(entries[0], "path");
		abstract = dbus_address_entry_get_value(entries[0], "abstract");
		valid = (path && !abstract && path[0] == '/' &&
			text_valid(path, 1024)) ||
			(abstract && !path && abstract[0] &&
			text_valid(abstract, 1024));
	}
	if (entries)
		dbus_address_entries_free(entries);
	dbus_error_free(&error);
	return valid;
}

static DBusMessage *bus_call(DBusConnection *connection,
	const char *destination, const char *path, const char *interface,
	const char *method, const char *argument)
{
	DBusMessage *message, *reply = NULL;

	message = dbus_message_new_method_call(destination, path, interface,
		method);
	if (!message)
		return NULL;
	dbus_message_set_auto_start(message, FALSE);
	if (!argument || dbus_message_append_args(message, DBUS_TYPE_STRING,
	    &argument, DBUS_TYPE_INVALID))
		reply = dbus_connection_send_with_reply_and_block(connection,
			message, 1000, NULL);
	dbus_message_unref(message);
	return reply;
}

static bool add_match(DBusConnection *connection, const char *rule)
{
	DBusMessage *reply = bus_call(connection, BUS_NAME, BUS_PATH, BUS_NAME,
		"AddMatch", rule);
	bool valid = reply && dbus_message_has_signature(reply, "");

	if (reply)
		dbus_message_unref(reply);
	return valid;
}

static bool get_owner(DBusConnection *connection, char owner[256])
{
	DBusMessage *reply = bus_call(connection, BUS_NAME, BUS_PATH, BUS_NAME,
		"GetNameOwner", LOGIN_NAME);
	const char *text = NULL;
	bool valid = reply && dbus_message_has_signature(reply, "s") &&
		dbus_message_get_args(reply, NULL, DBUS_TYPE_STRING, &text,
			DBUS_TYPE_INVALID) && text_valid(text, 255) &&
		text[0] == ':' && dbus_validate_bus_name(text, NULL);

	if (valid)
		strcpy(owner, text);
	if (reply)
		dbus_message_unref(reply);
	return valid;
}

static int take_inhibitor(DBusConnection *connection, const char *owner)
{
	DBusMessage *message, *reply = NULL;
	const char *what = "sleep", *who = "FVWM-X";
	const char *why = "Start session locker before sleep", *mode = "delay";
	const char *sender;
	int received = -1, fd = -1;

	message = dbus_message_new_method_call(owner, LOGIN_PATH,
		LOGIN_INTERFACE, "Inhibit");
	if (!message)
		return -1;
	dbus_message_set_auto_start(message, FALSE);
	if (dbus_message_append_args(message, DBUS_TYPE_STRING, &what,
	    DBUS_TYPE_STRING, &who, DBUS_TYPE_STRING, &why,
	    DBUS_TYPE_STRING, &mode, DBUS_TYPE_INVALID))
		reply = dbus_connection_send_with_reply_and_block(connection,
			message, 1000, NULL);
	if (reply && dbus_message_has_signature(reply, "h") &&
	    (sender = dbus_message_get_sender(reply)) &&
	    strcmp(sender, owner) == 0 &&
	    dbus_message_get_args(reply, NULL, DBUS_TYPE_UNIX_FD, &received,
		DBUS_TYPE_INVALID))
	{
		/* libdbus gives the caller an owned duplicate. */
		if (fcntl(received, F_SETFD, FD_CLOEXEC) == 0)
			fd = received;
		else
			close(received);
	}
	if (reply)
		dbus_message_unref(reply);
	dbus_message_unref(message);
	return fd;
}

static void setup_timeout(int signal_number)
{
	(void)signal_number;
	(void)write(STDOUT_FILENO, "U\n", 2);
	_exit(1);
}

static int login_monitor(int input_fd)
{
	DBusConnection *connection = NULL;
	DBusMessage *message;
	struct input_reader input = {0};
	const char *address = getenv("DBUS_SYSTEM_BUS_ADDRESS");
	char owner[256], current[256], rule[512];
	uint64_t sequence = 0, pending = 0;
	int inhibitor = -1, bus_fd = -1;
	bool sleeping = false, running = true;

	/* Includes the connect/auth handshake, whose API has no timeout. */
	signal(SIGALRM, setup_timeout);
	alarm(8);
	if (!address)
		address = "unix:path=/var/run/dbus/system_bus_socket";
	if (!local_address(address))
		goto out;
	connection = dbus_connection_open_private(address, NULL);
	if (!connection)
		goto out;
	dbus_connection_set_exit_on_disconnect(connection, FALSE);
	dbus_connection_set_max_message_size(connection, 16384);
	dbus_connection_set_max_received_size(connection, 32768);
	dbus_connection_set_max_message_unix_fds(connection, 1);
	dbus_connection_set_max_received_unix_fds(connection, 4);
	if (!dbus_bus_register(connection, NULL) ||
	    !dbus_connection_can_send_type(connection, DBUS_TYPE_UNIX_FD) ||
	    !add_match(connection, "type='signal',sender='org.freedesktop.DBus',"
		"path='/org/freedesktop/DBus',interface='org.freedesktop.DBus',"
		"member='NameOwnerChanged',arg0='org.freedesktop.login1'") ||
	    !get_owner(connection, owner))
		goto out;
	snprintf(rule, sizeof(rule), "type='signal',sender='%s',"
		"path='%s',interface='%s',member='PrepareForSleep'",
		owner, LOGIN_PATH, LOGIN_INTERFACE);
	if (!add_match(connection, rule) ||
	    !dbus_connection_get_unix_fd(connection, &bus_fd) ||
	    (inhibitor = take_inhibitor(connection, owner)) < 0 ||
	    !get_owner(connection, current) || strcmp(owner, current) != 0)
		goto out;
	alarm(0);
	if (!emit("B\n"))
		goto out;
	while (running)
	{
		struct pollfd fds[2] = {
			{input_fd, POLLIN, 0}, {bus_fd, POLLIN, 0}
		};
		unsigned handled = 0;

		/* pop_message does not dispatch arbitrary callbacks. Preserve any
		 * continuation in libdbus and service at most TURN_MAX per turn. */
		if (!dbus_connection_read_write(connection, 0))
			break;
		while (handled++ < TURN_MAX &&
		    (message = dbus_connection_pop_message(connection)))
		{
			const char *sender = dbus_message_get_sender(message);

			if (sender && strcmp(sender, BUS_NAME) == 0 &&
			    dbus_message_has_path(message, BUS_PATH) &&
			    dbus_message_is_signal(message, BUS_NAME,
				"NameOwnerChanged") &&
			    dbus_message_has_signature(message, "sss"))
			{
				const char *name, *old_owner, *new_owner;

				if (dbus_message_get_args(message, NULL,
				    DBUS_TYPE_STRING, &name, DBUS_TYPE_STRING,
				    &old_owner, DBUS_TYPE_STRING, &new_owner,
				    DBUS_TYPE_INVALID) &&
				    strcmp(name, LOGIN_NAME) == 0 &&
				    strcmp(old_owner, owner) == 0 &&
				    strcmp(new_owner, owner) != 0)
					running = false;
			}
			else if (sender && strcmp(sender, owner) == 0 &&
			    dbus_message_has_path(message, LOGIN_PATH) &&
			    dbus_message_is_signal(message, LOGIN_INTERFACE,
				"PrepareForSleep") &&
			    dbus_message_has_signature(message, "b"))
			{
				dbus_bool_t preparing;

				if (dbus_message_get_args(message, NULL,
				    DBUS_TYPE_BOOLEAN, &preparing,
				    DBUS_TYPE_INVALID))
				{
					if (preparing && !sleeping)
					{
						char record[RECORD_MAX];

						if (sequence == UINT64_MAX)
							running = false;
						else
						{
							pending = ++sequence;
							sleeping = true;
							snprintf(record, sizeof(record),
								"S%" PRIu64 "\n", pending);
							running = emit(record);
						}
					}
					else if (!preparing && sleeping)
					{
						sleeping = false;
						pending = 0;
						if (inhibitor >= 0)
							close(inhibitor);
						inhibitor = -1;
						running = emit("R\n");
						alarm(3);
						inhibitor = take_inhibitor(
							connection, owner);
						alarm(0);
						if (inhibitor < 0 || !emit("B\n"))
							running = false;
					}
				}
			}
			dbus_message_unref(message);
			if (!running)
				break;
		}
		if (!running)
			break;
		/* An exhausted turn may leave already-read messages queued. */
		if (poll(fds, 2, handled > TURN_MAX ? 0 : 250) < 0 &&
		    errno != EINTR)
			break;
		if (fds[0].revents & (POLLIN | POLLHUP | POLLERR | POLLNVAL))
			running = read_ack(input_fd, &input, -1, &pending,
				&inhibitor);
		if (fds[1].revents & (POLLERR | POLLHUP | POLLNVAL))
			break;
	}
out:
	alarm(0);
	if (inhibitor >= 0)
		close(inhibitor);
	if (connection)
	{
		dbus_connection_close(connection);
		dbus_connection_unref(connection);
	}
	(void)emit("U\n");
	return 0;
}
#endif

static bool alarm_arm(Display *display, XSyncAlarm alarm,
	XSyncCounter counter, unsigned milliseconds, bool idle)
{
	XSyncAlarmAttributes attributes = {0};

	attributes.trigger.counter = counter;
	attributes.trigger.value_type = XSyncAbsolute;
	XSyncIntToValue(&attributes.trigger.wait_value,
		idle ? milliseconds : milliseconds - 1);
	attributes.trigger.test_type = idle ?
		XSyncPositiveComparison : XSyncNegativeComparison;
	XSyncIntToValue(&attributes.delta, 0);
	attributes.events = True;
	XSyncChangeAlarm(display, alarm, XSyncCACounter | XSyncCAValueType |
		XSyncCAValue | XSyncCATestType | XSyncCADelta | XSyncCAEvents,
		&attributes);
	XFlush(display);
	return !lock_x_error;
}

static Display *idle_open(unsigned seconds, XSyncCounter *counter,
	XSyncAlarm *alarm, int *event_base)
{
	Display *display;
	XSyncSystemCounter *counters;
	int error_base, major, minor, count = 0;
	XSyncAlarmAttributes attributes = {0};

	*counter = None;
	*alarm = None;
	if (!seconds || !(display = XOpenDisplay(NULL)))
		return NULL;
	XSetErrorHandler(idle_x_error);
	if (!XSyncQueryExtension(display, event_base, &error_base) ||
	    !XSyncInitialize(display, &major, &minor))
		goto fail;
	counters = XSyncListSystemCounters(display, &count);
	for (int i = 0; counters && i < count; i++)
		if (strcmp(counters[i].name, "IDLETIME") == 0)
			*counter = counters[i].counter;
	if (counters)
		XSyncFreeSystemCounterList(counters);
	if (*counter == None)
		goto fail;
	attributes.trigger.counter = *counter;
	attributes.trigger.value_type = XSyncAbsolute;
	XSyncIntToValue(&attributes.trigger.wait_value, seconds * 1000);
	attributes.trigger.test_type = XSyncPositiveComparison;
	XSyncIntToValue(&attributes.delta, 0);
	attributes.events = True;
	*alarm = XSyncCreateAlarm(display, XSyncCACounter | XSyncCAValueType |
		XSyncCAValue | XSyncCATestType | XSyncCADelta | XSyncCAEvents,
		&attributes);
	if (*alarm == None)
		goto fail;
	XSync(display, False);
	if (!lock_x_error)
		return display;
fail:
	XCloseDisplay(display);
	return NULL;
}

int main(int argc, char **argv)
{
	struct input_reader input = {0};
	Display *display = NULL;
	XSyncCounter counter;
	XSyncAlarm alarm;
	int event_base = 0, child_input = -1, descriptors[2];
	pid_t child = -1;
	unsigned seconds = 0;
	bool idle = true, running = true;

	if (argc != 3 || !argv[1][0] || strlen(argv[1]) > 5 ||
	    strspn(argv[1], "0123456789") != strlen(argv[1]) ||
	    (seconds = (unsigned)strtoul(argv[1], NULL, 10)) > 86400 ||
	    (strcmp(argv[2], "login1") != 0 && strcmp(argv[2], "off") != 0))
	{
		fputs("fvwm-lock-events: invalid arguments\n", stderr);
		return 2;
	}
	signal(SIGPIPE, SIG_IGN);
	if (!nonblocking(STDOUT_FILENO) || !nonblocking(STDIN_FILENO))
		return 1;
#ifdef LOCK_EVENTS_DBUS
	if (strcmp(argv[2], "login1") == 0 && pipe(descriptors) == 0)
	{
		child = fork();
		if (child == 0)
		{
			pid_t parent = getppid();

			close(descriptors[1]);
			close(STDIN_FILENO);
			if (prctl(PR_SET_PDEATHSIG, SIGTERM) != 0 ||
			    getppid() != parent || parent == 1 ||
			    !nonblocking(descriptors[0]))
			{
				(void)emit("U\n");
				_exit(1);
			}
			_exit(login_monitor(descriptors[0]));
		}
		close(descriptors[0]);
		if (child > 0 && nonblocking(descriptors[1]))
			child_input = descriptors[1];
		else
			close(descriptors[1]);
	}
#else
	(void)descriptors;
#endif
	if (child_input < 0 && !emit("U\n"))
		running = false;
	display = idle_open(seconds, &counter, &alarm, &event_base);
	if (!emit(display ? "A\n" : "D\n"))
		running = false;
	while (running)
	{
		struct pollfd fds[2] = {
			{STDIN_FILENO, POLLIN, 0},
			{display ? ConnectionNumber(display) : -1, POLLIN, 0}
		};
		unsigned handled = 0;

		if (child > 0 && waitpid(child, NULL, WNOHANG) == child)
		{
			child = -1;
			if (child_input >= 0)
				close(child_input);
			child_input = -1;
			if (!emit("U\n"))
				running = false;
		}
		while (display && handled++ < TURN_MAX && XPending(display))
		{
			XEvent event;
			XSyncAlarmNotifyEvent *notification =
				(XSyncAlarmNotifyEvent *)&event;

			XNextEvent(display, &event);
			if (event.type != event_base + XSyncAlarmNotify ||
			    event.xany.send_event || notification->alarm != alarm)
				continue;
			if (notification->state == XSyncAlarmDestroyed)
			{
				lock_x_error = 1;
				break;
			}
			if (idle && !emit("I\n"))
				running = false;
			idle = !idle;
			if (!alarm_arm(display, alarm, counter, seconds * 1000,
			    idle))
				lock_x_error = 1;
		}
		if (display && lock_x_error)
		{
			XCloseDisplay(display);
			display = NULL;
			running = emit("D\n");
			fds[1].fd = -1;
		}
		if (poll(fds, 2, handled > TURN_MAX ? 0 : 250) < 0 &&
		    errno != EINTR)
			break;
		if (fds[0].revents & (POLLIN | POLLHUP | POLLERR | POLLNVAL))
			running = read_ack(STDIN_FILENO, &input, child_input,
				NULL, NULL);
		if (fds[1].revents & (POLLERR | POLLHUP | POLLNVAL))
			break;
	}
	if (child_input >= 0)
		close(child_input);
	if (child > 0)
	{
		kill(child, SIGTERM);
		while (waitpid(child, NULL, 0) < 0 && errno == EINTR)
			;
	}
	/* Closing the fd avoids a blocking XCloseDisplay round trip at EOF. */
	if (display)
		close(ConnectionNumber(display));
	return 0;
}
