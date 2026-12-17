/* This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2 of the License, or
 * (at your option) any later version.
 */
#include "config.h"
#include <dbus/dbus.h>
#include <errno.h>
#include <poll.h>
#include <signal.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <unistd.h>

/* Disposable guest fixture only. Every readable byte must be the one public
 * dummy below. This is neither a provider adapter nor protected transport.
 * The driver provisions the isolated bus/provider and observes actual prompts;
 * Local revocation is modelled by the driver, with no provider command here. */
#define SERVICE "org.freedesktop.secrets"
#define ROOT "/org/freedesktop/secrets"
#define PREFIX "org.freedesktop.Secret."
#define PUBLIC_VALUE "FVWM-PUBLIC-74"
#define PATH_BOUND 512

struct trial {
	DBusConnection *connection;
	dbus_uint32_t pid;
	char owner[128], collection[PATH_BOUND], item[PATH_BOUND];
	char session[PATH_BOUND];
};

static void timeout(int signal_number)
{
	(void)signal_number;
	if (write(STDOUT_FILENO, "FAIL timeout\n", 13) != 13)
		_exit(124);
	_exit(124);
}

static bool copy_text(char *output, size_t capacity, const char *text)
{
	if (!text || strlen(text) >= capacity)
		return false;
	memcpy(output, text, strlen(text) + 1);
	return true;
}

static DBusMessage *call(struct trial *trial, DBusMessage *message)
{
	DBusError error = DBUS_ERROR_INIT;
	DBusMessage *reply;
	const char *destination;

	if (!message)
		return NULL;
	dbus_message_set_auto_start(message, FALSE);
	destination = dbus_message_get_destination(message);
	reply = dbus_connection_send_with_reply_and_block(trial->connection,
		message, 45000, &error);
	if (dbus_error_is_set(&error))
	{
		fprintf(stderr, "keepassxc: D-Bus error %s\n",
			error.name ? error.name : "unknown");
		dbus_error_free(&error);
	}
	if (reply && (dbus_message_get_type(reply) !=
		DBUS_MESSAGE_TYPE_METHOD_RETURN ||
		(!strcmp(destination, trial->owner) &&
		 (!dbus_message_get_sender(reply) ||
		  strcmp(dbus_message_get_sender(reply), trial->owner)))))
	{
		dbus_message_unref(reply);
		reply = NULL;
	}
	dbus_message_unref(message);
	return reply;
}

static DBusMessage *method(const char *destination, const char *path,
	const char *interface, const char *member)
{
	return dbus_message_new_method_call(destination, path, interface, member);
}

static bool owner_matches(struct trial *trial, bool initial)
{
	const char *name = SERVICE, *owner;
	dbus_uint32_t pid;
	DBusMessage *message, *reply;
	bool valid;

	message = method(DBUS_SERVICE_DBUS, DBUS_PATH_DBUS,
		DBUS_INTERFACE_DBUS, "GetNameOwner");
	if (!message)
		return false;
	if (!dbus_message_append_args(message, DBUS_TYPE_STRING, &name,
		DBUS_TYPE_INVALID))
	{
		dbus_message_unref(message);
		return false;
	}
	reply = call(trial, message);
	if (!reply)
		return false;
	valid = dbus_message_has_signature(reply, "s") &&
		dbus_message_get_args(reply, NULL, DBUS_TYPE_STRING, &owner,
			DBUS_TYPE_INVALID) && owner[0] == ':' &&
		(initial ? copy_text(trial->owner, sizeof(trial->owner), owner) :
		 !strcmp(owner, trial->owner));
	dbus_message_unref(reply);
	if (!valid)
		return false;
	name = trial->owner;
	message = method(DBUS_SERVICE_DBUS, DBUS_PATH_DBUS,
		DBUS_INTERFACE_DBUS, "GetConnectionUnixProcessID");
	if (!message)
		return false;
	if (!dbus_message_append_args(message, DBUS_TYPE_STRING, &name,
		DBUS_TYPE_INVALID))
	{
		dbus_message_unref(message);
		return false;
	}
	reply = call(trial, message);
	if (!reply)
		return false;
	valid = dbus_message_has_signature(reply, "u") &&
		dbus_message_get_args(reply, NULL, DBUS_TYPE_UINT32, &pid,
			DBUS_TYPE_INVALID) && pid == trial->pid;
	dbus_message_unref(reply);
	return valid;
}

static DBusMessage *property(struct trial *trial, const char *path,
	const char *interface, const char *name)
{
	DBusMessage *message = method(trial->owner, path,
		DBUS_INTERFACE_PROPERTIES, "Get");

	if (!message)
		return NULL;
	if (!dbus_message_append_args(message, DBUS_TYPE_STRING, &interface,
		DBUS_TYPE_STRING, &name, DBUS_TYPE_INVALID))
	{
		dbus_message_unref(message);
		return NULL;
	}
	return call(trial, message);
}

static bool single_object(struct trial *trial, const char *path,
	const char *interface, const char *name, char output[PATH_BOUND])
{
	DBusMessage *reply = property(trial, path, interface, name);
	DBusMessageIter top, variant, array;
	const char *value;
	bool valid = false;

	if (!reply)
		return false;
	if (!dbus_message_has_signature(reply, "v"))
		goto done;
	dbus_message_iter_init(reply, &top);
	dbus_message_iter_recurse(&top, &variant);
	if (dbus_message_iter_get_arg_type(&variant) != DBUS_TYPE_ARRAY ||
		dbus_message_iter_get_element_type(&variant) !=
		DBUS_TYPE_OBJECT_PATH)
		goto done;
	dbus_message_iter_recurse(&variant, &array);
	if (dbus_message_iter_get_arg_type(&array) != DBUS_TYPE_OBJECT_PATH)
		goto done;
	dbus_message_iter_get_basic(&array, &value);
	valid = strcmp(value, "/") && copy_text(output, PATH_BOUND, value) &&
		!dbus_message_iter_next(&array);
done:
	dbus_message_unref(reply);
	return valid;
}

static bool unlocked(struct trial *trial, const char *path,
	const char *interface)
{
	DBusMessage *reply = property(trial, path, interface, "Locked");
	DBusMessageIter top, variant;
	dbus_bool_t locked = TRUE;

	if (!reply)
		return false;
	if (dbus_message_has_signature(reply, "v"))
	{
		dbus_message_iter_init(reply, &top);
		dbus_message_iter_recurse(&top, &variant);
		if (dbus_message_iter_get_arg_type(&variant) == DBUS_TYPE_BOOLEAN)
			dbus_message_iter_get_basic(&variant, &locked);
	}
	dbus_message_unref(reply);
	return locked == FALSE;
}

static bool fixture_matches(struct trial *trial, bool initial)
{
	char collection[PATH_BOUND], item[PATH_BOUND];

	if (!owner_matches(trial, initial) ||
		!single_object(trial, ROOT, PREFIX "Service", "Collections",
			collection) ||
		!single_object(trial, collection, PREFIX "Collection", "Items",
			item) ||
		!unlocked(trial, collection, PREFIX "Collection"))
		return false;
	if (initial)
		return copy_text(trial->collection, PATH_BOUND, collection) &&
			copy_text(trial->item, PATH_BOUND, item);
	return !strcmp(collection, trial->collection) &&
		!strcmp(item, trial->item);
}

static bool open_session(struct trial *trial)
{
	const char *algorithm = "plain", *empty = "", *path, *output;
	DBusMessage *message = method(trial->owner, ROOT, PREFIX "Service",
		"OpenSession");
	DBusMessage *reply;
	DBusMessageIter top, variant, value;
	bool valid = false;

	if (!message)
		return false;
	dbus_message_iter_init_append(message, &top);
	if (!dbus_message_iter_append_basic(&top, DBUS_TYPE_STRING, &algorithm) ||
		!dbus_message_iter_open_container(&top, DBUS_TYPE_VARIANT, "s",
			&variant) ||
		!dbus_message_iter_append_basic(&variant, DBUS_TYPE_STRING, &empty) ||
		!dbus_message_iter_close_container(&top, &variant))
	{
		dbus_message_unref(message);
		return false;
	}
	reply = call(trial, message);
	if (!reply)
		return false;
	if (!dbus_message_has_signature(reply, "vo"))
		goto done;
	dbus_message_iter_init(reply, &top);
	dbus_message_iter_recurse(&top, &value);
	if (dbus_message_iter_get_arg_type(&value) != DBUS_TYPE_STRING)
		goto done;
	dbus_message_iter_get_basic(&value, &output);
	dbus_message_iter_next(&top);
	dbus_message_iter_get_basic(&top, &path);
	valid = !output[0] && strcmp(path, "/") &&
		copy_text(trial->session, PATH_BOUND, path);
done:
	dbus_message_unref(reply);
	return valid;
}

static bool public_reply(DBusMessage *reply, const char *session)
{
	DBusMessageIter top, structure, array;
	const char *path;
	const unsigned char *bytes = NULL;
	int length;

	if (!dbus_message_has_signature(reply, "(oayays)"))
		return false;
	dbus_message_iter_init(reply, &top);
	dbus_message_iter_recurse(&top, &structure);
	dbus_message_iter_get_basic(&structure, &path);
	if (strcmp(path, session))
		return false;
	dbus_message_iter_next(&structure);
	dbus_message_iter_recurse(&structure, &array);
	if (dbus_message_iter_get_arg_type(&array) != DBUS_TYPE_INVALID)
		return false; /* Plain sessions have no encryption parameters. */
	dbus_message_iter_next(&structure);
	dbus_message_iter_recurse(&structure, &array);
	if (dbus_message_iter_get_arg_type(&array) != DBUS_TYPE_BYTE)
		return false;
	dbus_message_iter_get_fixed_array(&array, &bytes, &length);
	return length == (int)sizeof(PUBLIC_VALUE) - 1 && bytes &&
		!memcmp(bytes, PUBLIC_VALUE, sizeof(PUBLIC_VALUE) - 1);
}

/* An open collection can still require approval for this caller's item.
 * Accept only an empty result or exactly the public fixture object. */
static int item_result(DBusMessageIter *items, const char *expected)
{
	DBusMessageIter entry;
	const char *path;

	if (dbus_message_iter_get_arg_type(items) != DBUS_TYPE_ARRAY ||
		dbus_message_iter_get_element_type(items) != DBUS_TYPE_OBJECT_PATH)
		return -1;
	dbus_message_iter_recurse(items, &entry);
	if (dbus_message_iter_get_arg_type(&entry) == DBUS_TYPE_INVALID)
		return 0;
	dbus_message_iter_get_basic(&entry, &path);
	return !strcmp(expected, path) && !dbus_message_iter_next(&entry) ?
		1 : -1;
}

static int completed(struct trial *trial, const char *prompt)
{
	DBusMessageIter top, result;
	DBusMessage *signal;
	dbus_bool_t dismissed;
	int items;

	for (int i = 0; i < 180; i++)
	{
		signal = dbus_connection_pop_message(trial->connection);
		if (!signal)
		{
			if (!dbus_connection_read_write(trial->connection, 250))
				return -1;
			continue;
		}
		if (!dbus_message_is_signal(signal, PREFIX "Prompt", "Completed"))
		{
			dbus_message_unref(signal);
			continue;
		}
		if (!dbus_message_has_sender(signal, trial->owner) ||
			!dbus_message_has_path(signal, prompt) ||
			!dbus_message_has_signature(signal, "bv"))
		{
			dbus_message_unref(signal);
			return -1;
		}
		dbus_message_iter_init(signal, &top);
		dbus_message_iter_get_basic(&top, &dismissed);
		dbus_message_iter_next(&top);
		dbus_message_iter_recurse(&top, &result);
		items = item_result(&result, trial->item);
		dbus_message_unref(signal);
		return dismissed && items == 0 ? 0 :
			!dismissed && items == 1 ? 1 : -1;
	}
	return -1;
}

static int authorize(struct trial *trial)
{
	const char *item = trial->item, *window = "", *path;
	char prompt[PATH_BOUND];
	DBusMessage *message, *reply;
	DBusMessageIter top, list;
	int items;
	bool valid;

	message = method(trial->owner, ROOT, PREFIX "Service", "Unlock");
	if (!message)
		return -1;
	dbus_message_iter_init_append(message, &top);
	if (!dbus_message_iter_open_container(&top, DBUS_TYPE_ARRAY, "o", &list) ||
		!dbus_message_iter_append_basic(&list, DBUS_TYPE_OBJECT_PATH,
			&item) || !dbus_message_iter_close_container(&top, &list))
	{
		dbus_message_unref(message);
		return -1;
	}
	reply = call(trial, message);
	if (!reply)
		return -1;
	if (!dbus_message_has_signature(reply, "aoo"))
	{
		dbus_message_unref(reply);
		return -1;
	}
	dbus_message_iter_init(reply, &top);
	items = item_result(&top, item);
	dbus_message_iter_next(&top);
	dbus_message_iter_get_basic(&top, &path);
	valid = copy_text(prompt, sizeof(prompt), path);
	dbus_message_unref(reply);
	if (!valid || items < 0)
		return -1;
	if (!strcmp(prompt, "/"))
	{
		fprintf(stderr, "unlock immediate\n");
		return items;
	}
	if (items != 0)
		return -1;
	message = method(trial->owner, prompt, PREFIX "Prompt", "Prompt");
	if (!message)
		return -1;
	if (!dbus_message_append_args(message, DBUS_TYPE_STRING,
		&window, DBUS_TYPE_INVALID))
	{
		dbus_message_unref(message);
		return -1;
	}
	reply = call(trial, message);
	if (!reply)
		return -1;
	valid = dbus_message_has_signature(reply, "");
	dbus_message_unref(reply);
	return valid ? completed(trial, prompt) : -1;
}

static int request(struct trial *trial, unsigned serial)
{
	const char *session = trial->session;
	DBusMessage *message, *reply;
	int approval;
	bool valid;

	if (printf("REQUEST %u\n", serial) < 0 || fflush(stdout))
		return 1;
	if (!fixture_matches(trial, false))
		return 1;
	approval = authorize(trial);
	if (approval < 0 || !owner_matches(trial, false))
		return 1;
	if (!approval)
		return printf("RESULT %u denied\n", serial) < 0 ||
			fflush(stdout) ? 1 : 0;
	if (!unlocked(trial, trial->item, PREFIX "Item"))
		return 1;
	message = method(trial->owner, trial->item, PREFIX "Item", "GetSecret");
	if (!message)
		return 1;
	if (!dbus_message_append_args(message, DBUS_TYPE_OBJECT_PATH, &session,
		DBUS_TYPE_INVALID))
	{
		dbus_message_unref(message);
		return 1;
	}
	reply = call(trial, message);
	valid = reply && public_reply(reply, session);
	if (reply)
		dbus_message_unref(reply); /* Never retain or print the public value. */
	if (!valid || !owner_matches(trial, false))
		return 1;
	return printf("RESULT %u approved\n", serial) < 0 || fflush(stdout) ? 1 : 0;
}

static bool private_directory(const char *path)
{
	struct stat status;

	return lstat(path, &status) == 0 && S_ISDIR(status.st_mode) &&
		status.st_uid == getuid() && (status.st_mode & 07777) == 0700;
}

int main(int argc, char **argv)
{
	struct trial trial = {0};
	DBusError error = DBUS_ERROR_INIT;
	char cwd[2048], socket_path[2304], address[2336], line[16];
	const char *pid_text = getenv("FVWM_TEST_PROVIDER_PID");
	const char *stage = "preflight";
	struct stat socket_status;
	struct sigaction action = {0};
	sigset_t signals;
	char *end;
	unsigned long pid;
	unsigned serial = 0;
	int result = 1;

	action.sa_handler = timeout;
	if (sigemptyset(&action.sa_mask) < 0 ||
		sigaction(SIGALRM, &action, NULL) < 0 ||
		sigemptyset(&signals) < 0 || sigaddset(&signals, SIGALRM) < 0 ||
		sigprocmask(SIG_UNBLOCK, &signals, NULL) < 0)
		goto done;
	alarm(60); /* Also bound authentication/registration, before D-Bus calls. */
	if (argc != 2 || strcmp(argv[1], "--private-keepassxc-test") ||
		!getuid() || getuid() != geteuid() ||
		getenv("DBUS_SESSION_BUS_ADDRESS") ||
		getenv("DBUS_SYSTEM_BUS_ADDRESS") || getenv("DISPLAY") ||
		!pid_text || !pid_text[0] || !getcwd(cwd, sizeof(cwd)) ||
		!private_directory(".") || !private_directory("home"))
		goto done;
	for (const char *p = cwd; *p; p++)
		if (!strchr("/abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
			"0123456789_.-", *p))
			goto done;
	for (const char *p = pid_text; *p; p++)
		if (*p < '0' || *p > '9')
			goto done;
	errno = 0;
	pid = strtoul(pid_text, &end, 10);
	if (errno || *end || !pid || pid > UINT32_MAX)
		goto done;
	trial.pid = (dbus_uint32_t)pid;
	if (snprintf(socket_path, sizeof(socket_path), "%s/home/trial.sock",
		cwd) >= (int)sizeof(socket_path) ||
		lstat(socket_path, &socket_status) < 0 ||
		!S_ISSOCK(socket_status.st_mode) ||
		socket_status.st_uid != getuid() ||
		snprintf(address, sizeof(address), "unix:path=%s", socket_path) >=
		(int)sizeof(address))
		goto done;
	stage = "connect";
	trial.connection = dbus_connection_open_private(address, &error);
	if (!trial.connection)
		goto done;
	dbus_connection_set_exit_on_disconnect(trial.connection, FALSE);
	dbus_connection_set_max_received_size(trial.connection, 65536);
	dbus_connection_set_max_message_size(trial.connection, 16384);
	dbus_connection_set_max_message_unix_fds(trial.connection, 0);
	dbus_connection_set_max_received_unix_fds(trial.connection, 1);
	if (!dbus_bus_register(trial.connection, &error))
		goto done;
	stage = "fixture";
	if (!fixture_matches(&trial, true))
		goto done;
	dbus_bus_add_match(trial.connection,
		"type='signal',interface='org.freedesktop.Secret.Prompt',"
		"member='Completed'", &error);
	if (dbus_error_is_set(&error))
		goto done;
	stage = "session";
	if (!open_session(&trial))
		goto done;
	stage = "ready";
	if (printf("READY %s %s\n",
		dbus_bus_get_unique_name(trial.connection), trial.owner) < 0 ||
		fflush(stdout))
		goto done;
	setvbuf(stdin, NULL, _IONBF, 0);
	for (;;)
	{
		struct pollfd input = {.fd = STDIN_FILENO, .events = POLLIN};

		stage = "input";
		alarm(300); /* Partial stdin lines cannot evade the input deadline. */
		if (poll(&input, 1, 300000) <= 0)
			goto done;
		if (!fgets(line, sizeof(line), stdin))
		{
			if (!ferror(stdin))
				result = 0;
			break;
		}
		if (strcmp(line, "request\n") || serial == 6)
			goto done;
		stage = "request";
		alarm(420); /* Metadata checks plus one independently bounded call. */
		if (request(&trial, ++serial))
			goto done;
	}
done:
	alarm(0);
	if (dbus_error_is_set(&error))
	{
		fprintf(stderr, "keepassxc: D-Bus error %s\n", error.name);
		dbus_error_free(&error);
	}
	if (trial.connection)
	{
		dbus_connection_close(trial.connection);
		dbus_connection_unref(trial.connection);
	}
	if (result)
	{
		printf("FAIL %s\n", stage);
		fflush(stdout);
	}
	return result;
}
