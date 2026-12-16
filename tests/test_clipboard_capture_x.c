/* This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2 of the License, or
 * (at your option) any later version.
 */
#include "config.h"
#include "bin/clipboard_policy.h"
#include <X11/Xlib.h>
#include <X11/Xatom.h>
#include <assert.h>
#include <errno.h>
#include <fcntl.h>
#include <poll.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/resource.h>
#include <sys/wait.h>
#if defined(__FreeBSD__) || defined(__OpenBSD__)
#include <sys/sysctl.h>
#endif
#ifdef __FreeBSD__
#include <sys/user.h>
#endif
#include <time.h>
#include <unistd.h>

/* Independent public-pattern producer and actual executable peer. This test
 * requires a runner-owned private X server; never unlock the child on a user's
 * desktop. Only numbers/results are read from the capture process. */
struct peer { pid_t pid; int input, output, error; uint64_t sequence; };
struct producer { pid_t pid; int input, output; };
struct observed { unsigned targets, payloads, text, png, uri, completed; };
static Window retired_requestor;

static uint64_t clock_us(clockid_t clock_id)
{
	struct timespec now;

	assert(clock_gettime(clock_id, &now) == 0);
	return (uint64_t)now.tv_sec * 1000000 + now.tv_nsec / 1000;
}

static uint64_t milliseconds(void)
{
	return clock_us(CLOCK_MONOTONIC) / 1000;
}

static void pause_ms(unsigned delay)
{
	struct timespec duration = {.tv_sec = delay / 1000,
		.tv_nsec = (long)(delay % 1000) * 1000000};

	while (nanosleep(&duration, &duration) < 0)
		assert(errno == EINTR);
}

static void exact_read(int descriptor, void *output, size_t length)
{
	unsigned char *bytes = output;
	uint64_t end = milliseconds() + 4000;

	while (length)
	{
		struct pollfd fd = {descriptor, POLLIN, 0};
		uint64_t now = milliseconds();

		assert(now < end);
		int ready = poll(&fd, 1, (int)(end - now));

		assert(ready > 0 || (ready < 0 && errno == EINTR));
		if (ready < 0)
			continue;
		ssize_t count = read(descriptor, bytes, length);

		assert(count > 0);
		bytes += count;
		length -= (size_t)count;
	}
}

static int producer_error(Display *display, XErrorEvent *event)
{
	(void)display;
	if (event->error_code == BadWindow && event->resourceid == retired_requestor)
		return 0;
	_exit(70);
}

static bool representation_mode(char mode)
{
	return mode == 'C' || mode == 'E' || mode == 'I' || mode == 'P' ||
		mode == 'U' || mode == 'V' || mode == 'F' || mode == 'O' ||
		mode == 'H' || mode == 'L' || mode == 'M';
}

static void producer_loop(int input, int output)
{
	Display *display = XOpenDisplay(NULL);
	assert(display);
	Atom selection = XInternAtom(display, "CLIPBOARD", False);
	Atom targets = XInternAtom(display, "TARGETS", False);
	Atom text = XInternAtom(display, "UTF8_STRING", False);
	Atom png = XInternAtom(display, "image/png", False);
	Atom uri = XInternAtom(display, "text/uri-list", False);
	Atom hint = XInternAtom(display, "x-kde-passwordManagerHint", False);
	Atom incr = XInternAtom(display, "INCR", False);
	Window window = XCreateSimpleWindow(display, DefaultRootWindow(display),
		0, 0, 1, 1, 0, 0, 0);
	Window other = XCreateSimpleWindow(display, DefaultRootWindow(display),
		0, 0, 1, 1, 0, 0, 0);
	struct observed counts = {0};
	XSelectionRequestEvent transfer = {0};
	Window tracked[8] = {0};
	unsigned chunk = 0;
	unsigned sample = 0;
	char mode = 'a';

	XSetErrorHandler(producer_error);
	XSetSelectionOwner(display, selection, window, CurrentTime);
	XSync(display, False);
	assert(write(output, &counts, sizeof(counts)) == sizeof(counts));
	for (;;)
	{
		struct pollfd fds[] = {{input, POLLIN, 0},
			{ConnectionNumber(display), POLLIN, 0}};

		if (!XPending(display))
		{
			int ready = poll(fds, 2, 30000);

			assert(ready > 0 || (ready < 0 && errno == EINTR));
			if (ready < 0)
				continue;
		}
		if (fds[0].revents & (POLLIN | POLLHUP))
		{
			char command;

			if (read(input, &command, 1) != 1 || command == 'q')
				break;
			if (command != '?')
			{
				memset(tracked, 0, sizeof(tracked));
				if (command == 'R')
					mode = 'a'; /* Release without an owner event. */
				else
				{
					mode = command;
					if (mode == 'L' || mode == 'M')
						sample++;
					else if (mode == 'o')
						sample = 0;
					if (mode == 'A')
						XSetSelectionOwner(display, selection,
							other, CurrentTime);
					XSetSelectionOwner(display, selection,
						mode == 'o' ? None : window, CurrentTime);
				}
				XSync(display, False);
			}
			assert(write(output, &counts, sizeof(counts)) == sizeof(counts));
		}
		if (!XPending(display))
			continue;
		XEvent event;

		XNextEvent(display, &event);
		if (event.type == DestroyNotify)
			for (size_t i = 0; i < 8; i++)
				if (tracked[i] == event.xdestroywindow.window)
				{
					tracked[i] = None;
					counts.completed++;
					/* Fence each timed conversion without a polling delay. */
					if (mode == 'L' || mode == 'M')
						assert(write(output, &counts, sizeof(counts)) ==
							sizeof(counts));
				}
		if (event.type == PropertyNotify && transfer.requestor &&
			event.xproperty.window == transfer.requestor &&
			event.xproperty.atom == transfer.property &&
			event.xproperty.state == PropertyDelete)
		{
			unsigned char pattern[4096];

			memset(pattern, 'X', sizeof(pattern));
			retired_requestor = transfer.requestor;
			XChangeProperty(display, transfer.requestor, transfer.property,
				transfer.target, 8, PropModeReplace, pattern,
				chunk++ < 3 ? (int)sizeof(pattern) : 0);
			XSync(display, False);
			if (chunk == 4)
				transfer.requestor = None;
		}
		if (event.type != SelectionRequest)
			continue;
		XSelectionRequestEvent request = event.xselectionrequest;
		XEvent reply = {.xselection = {.type = SelectionNotify,
			.requestor = request.requestor, .selection = request.selection,
			.target = request.target, .property = request.property,
			.time = request.time}};

		retired_requestor = request.requestor;
		if (representation_mode(mode))
		{
			size_t i = 0;

			while (i < 8 && tracked[i] != None)
				i++;
			assert(i < 8);
			tracked[i] = request.requestor;
			XSelectInput(display, request.requestor, StructureNotifyMask);
		}
		if (request.target == targets)
		{
			counts.targets++;
			if (mode == 't')
				continue;
			if (mode == 'D')
				pause_ms(650);
			Atom advertised[8] = {targets, text, hint};
			int count = mode == 's' ? 3 : 2;

			if (representation_mode(mode))
			{
				const Atom all[] = {uri, text, png, text, png, targets};

				memcpy(advertised, all, sizeof(all));
				count = 6;
				if (mode == 'E')
				{
					const Atom reordered[] = {png, uri, text, targets, uri};

					memcpy(advertised, reordered, sizeof(reordered));
					count = 5;
				}
				else if (mode == 'P' || mode == 'U')
				{
					advertised[0] = mode == 'P' ? png : uri;
					advertised[1] = targets;
					advertised[2] = advertised[0];
					count = 3;
				}
				else if (mode == 'V')
				{
					advertised[0] = uri;
					advertised[1] = png;
					advertised[2] = uri;
					advertised[3] = targets;
					count = 4;
				}
				else if (mode == 'O')
				{
					advertised[0] = png;
					advertised[1] = text;
					advertised[2] = targets;
					count = 3;
				}
				else if (mode == 'H')
					advertised[count++] = hint;
				else if (mode == 'L')
				{
					advertised[0] = targets;
					advertised[1] = text;
					count = 2;
				}
			}

			if (mode == 'u')
				reply.xselection.property = None;
			else if (mode == 'm')
				XChangeProperty(display, request.requestor,
					request.property, XA_STRING, 8, PropModeReplace,
					(const unsigned char *)"invalid", 7);
			else
				XChangeProperty(display, request.requestor,
					request.property, XA_ATOM, 32, PropModeReplace,
					(const unsigned char *)advertised, count);
		}
		else if (representation_mode(mode) &&
			(request.target == text || request.target == png ||
			 request.target == uri))
		{
			const unsigned char text_bytes[] = {'a', 0, 'b'};
			const unsigned char png_bytes[] = {0, 255, 137, 'P', 'G'};
			const unsigned char uri_bytes[] = "file:/p";
			unsigned char large[32768];
			const unsigned char *bytes;
			int length;

			counts.payloads++;
			if (request.target == text)
			{
				counts.text++;
				bytes = text_bytes;
				length = sizeof(text_bytes);
			}
			else if (request.target == png)
			{
				counts.png++;
				bytes = png_bytes;
				length = sizeof(png_bytes);
			}
			else
			{
				counts.uri++;
				bytes = uri_bytes;
				length = sizeof(uri_bytes) - 1;
			}
			if (mode == 'I' && request.target == png)
			{
				unsigned long total = 12288;

				transfer = request;
				chunk = 0;
				XSelectInput(display, request.requestor,
					PropertyChangeMask | StructureNotifyMask);
				XChangeProperty(display, request.requestor, request.property,
					incr, 32, PropModeReplace,
					(const unsigned char *)&total, 1);
			}
			else
			{
				if (mode == 'L' || mode == 'M')
				{
					memset(large, 'X', sizeof(large));
					large[0] = (unsigned char)sample;
					bytes = large;
					length = mode == 'L' ? 32768 :
						request.target == uri ? 10922 : 10923;
				}
				if (mode == 'O')
				{
					memset(large, 'X', sizeof(large));
					bytes = large;
					length = request.target == text ? sizeof(large) : 1;
				}
				XChangeProperty(display, request.requestor, request.property,
					mode == 'F' && request.target == png ?
					XA_INTEGER : request.target, 8, PropModeReplace,
					bytes, length);
			}
		}
		else if (request.target == text)
		{
			counts.payloads++;
			counts.text++;
			if (mode == 'p')
				continue;
			tracked[0] = request.requestor;
			XSelectInput(display, request.requestor, StructureNotifyMask |
				(mode == 'i' ? PropertyChangeMask : 0));
			if (mode == 'i')
			{
				unsigned long length = 12288;

				transfer = request;
				chunk = 0;
				XChangeProperty(display, request.requestor,
					request.property, incr, 32, PropModeReplace,
					(const unsigned char *)&length, 1);
			}
			else {
				const char *bytes = mode >= '1' && mode <= '8' ?
					"abcdefgh" : mode == 'd' ? "abcdefghi" :
					mode == 'b' ? "longer!" : "hello";
				int length = mode >= '1' && mode <= '8' ?
					mode - '0' : mode == 'd' ? 9 : mode == 'b' ? 7 : 5;

				XChangeProperty(display, request.requestor,
					request.property, text, 8, PropModeReplace,
					(const unsigned char *)bytes, length);
			}
		}
		else
			reply.xselection.property = None;
		XSendEvent(display, request.requestor, False, 0, &reply);
		XSync(display, False);
	}
	XCloseDisplay(display);
	_exit(0);
}

static struct producer start_producer(void)
{
	int input[2], output[2];

	assert(pipe(input) == 0 && pipe(output) == 0);
	for (unsigned i = 0; i < 2; i++)
	{
		assert(fcntl(input[i], F_SETFD, FD_CLOEXEC) == 0);
		assert(fcntl(output[i], F_SETFD, FD_CLOEXEC) == 0);
	}
	pid_t pid = fork();

	assert(pid >= 0);
	if (!pid)
	{
		close(input[1]);
		close(output[0]);
		producer_loop(input[0], output[1]);
	}
	close(input[0]);
	close(output[1]);
	struct observed ready;

	exact_read(output[0], &ready, sizeof(ready));
	return (struct producer){pid, input[1], output[0]};
}

static struct observed producer_mode(struct producer producer, char mode)
{
	struct observed counts;

	assert(write(producer.input, &mode, 1) == 1);
	exact_read(producer.output, &counts, sizeof(counts));
	return counts;
}

static size_t capacity_region_charge(bool guards)
{
	long page = sysconf(_SC_PAGESIZE);

	assert(page > 0 && page <= 65536);
	return ((32768 + (size_t)page - 1) / (size_t)page +
		(guards ? 2 : 0)) * (size_t)page;
}

static struct peer start_configured(const char *path, const char *ttl,
	const char *total, const struct rlimit *limit, bool capacity)
{
	int input[2], output[2], errors[2];

	assert(pipe(input) == 0 && pipe(output) == 0 && pipe(errors) == 0);
	for (unsigned i = 0; i < 2; i++)
	{
		assert(fcntl(input[i], F_SETFD, FD_CLOEXEC) == 0);
		assert(fcntl(output[i], F_SETFD, FD_CLOEXEC) == 0);
		assert(fcntl(errors[i], F_SETFD, FD_CLOEXEC) == 0);
	}
	pid_t pid = fork();

	assert(pid >= 0);
	if (!pid)
	{
		assert(dup2(input[0], STDIN_FILENO) == STDIN_FILENO);
		assert(dup2(output[1], STDOUT_FILENO) == STDOUT_FILENO);
		assert(dup2(errors[1], STDERR_FILENO) == STDERR_FILENO);
		close(input[0]); close(input[1]);
		close(output[0]); close(output[1]);
		close(errors[0]); close(errors[1]);
		if (limit)
		{
			struct rlimit applied;

			if (setrlimit(RLIMIT_MEMLOCK, limit) ||
				getrlimit(RLIMIT_MEMLOCK, &applied) ||
				applied.rlim_cur != limit->rlim_cur ||
				applied.rlim_max != limit->rlim_max)
				_exit(72);
		}
		char mapped[32], locked[32];

		if (capacity)
		{
			assert(snprintf(mapped, sizeof(mapped), "%zu",
				96 * capacity_region_charge(true)) > 0);
			assert(snprintf(locked, sizeof(locked), "%zu",
				96 * capacity_region_charge(false)) > 0);
		}
		/* Existing modes retain their eight-region test budgets. */
		execl(path, path, "--serve", "19", capacity ? "32" : "8",
			"32768", total, capacity ? mapped : "1572864",
			capacity ? locked : "524288", ttl, (char *)NULL);
		_exit(71);
	}
	close(input[0]); close(output[1]); close(errors[1]);
	return (struct peer){pid, input[1], output[0], errors[0], 0};
}

static struct peer start_with_limits(const char *path, const char *ttl,
	const char *total, const struct rlimit *limit)
{
	return start_configured(path, ttl, total, limit, false);
}

static struct peer start_capture(const char *path, const char *ttl)
{
	return start_with_limits(path, ttl, "262144", NULL);
}

static void send_control(struct peer *peer, unsigned verb, uint64_t item,
	uint64_t generation, uint64_t value)
{
	char frame[CLIPBOARD_REPLY_MAX];
	int length = snprintf(frame, sizeof(frame), "1 %llu %u 19 %llu %llu %llu\n",
		(unsigned long long)++peer->sequence, verb,
		(unsigned long long)item, (unsigned long long)generation,
		(unsigned long long)value);

	assert(length > 0 && (size_t)length < sizeof(frame));
	assert(write(peer->input, frame, (size_t)length) == length);
}

static void read_reply(struct peer *peer, uint64_t *reply)
{
	char frame[CLIPBOARD_REPLY_MAX];
	size_t used = 0;

	do
	{
		assert(used < sizeof(frame));
		exact_read(peer->output, frame + used, 1);
	} while (frame[used++] != '\n');
	assert(clipboard_numbers(frame, used - 1, reply, CLIPBOARD_REPLY_FIELDS));
	assert(reply[0] == 1 && reply[1] == peer->sequence && reply[3] == 19);
}

static void control(struct peer *peer, unsigned verb, uint64_t item,
	uint64_t generation, uint64_t value, uint64_t *reply)
{
	send_control(peer, verb, item, generation, value);
	read_reply(peer, reply);
}

static void empty_history(struct peer *peer)
{
	uint64_t reply[CLIPBOARD_REPLY_FIELDS];
	uint64_t end = milliseconds() + 3000;

	control(peer, CLIPBOARD_CLEAR, 0, 0, 0, reply);
	assert(reply[2] == CLIPBOARD_OK);
	do
	{
		pause_ms(20);
		control(peer, CLIPBOARD_STATUS, 0, 0, 0, reply);
		assert(milliseconds() < end);
	} while (reply[11]);
}

static void wait_item(struct peer *peer, struct producer producer,
	const char *stage, size_t length, uint64_t *result)
{
	uint64_t end = milliseconds() + 3000;

	for (;;)
	{
		pause_ms(30);
		for (unsigned i = 0; i < 8; i++)
		{
			control(peer, CLIPBOARD_LIST, 0, 0, i, result);
			if (result[2] == CLIPBOARD_OK && result[7] == length)
				return;
		}
		if (milliseconds() >= end)
		{
			/* Sample the producer only after the deadline. A new
			 * control could interrupt the operation being diagnosed. */
			struct observed counts = producer_mode(producer, '?');

			fprintf(stderr, "wait_item %s expected=%zu targets=%u "
				"payloads=%u text=%u png=%u uri=%u completed=%u reply",
				stage, length, counts.targets, counts.payloads,
				counts.text, counts.png, counts.uri, counts.completed);
			for (unsigned i = 0; i < CLIPBOARD_REPLY_FIELDS; i++)
				fprintf(stderr, " %llu", (unsigned long long)result[i]);
			fputc('\n', stderr);
			abort();
		}
	}
}

static void stop_capture(struct peer peer, bool clean)
{
	close(peer.input);
	int status;

	assert(waitpid(peer.pid, &status, 0) == peer.pid);
	assert(WIFEXITED(status) && WEXITSTATUS(status) == (clean ? 0 : 1));
	char diagnostic[1024];
	size_t used = 0;

	for (;;)
	{
		assert(used + 1 < sizeof(diagnostic));
		ssize_t count = read(peer.error, diagnostic + used,
			sizeof(diagnostic) - used - 1);

		if (count < 0 && errno == EINTR)
			continue;
		assert(count >= 0);
		if (!count)
			break;
		used += (size_t)count;
	}
	diagnostic[used] = '\0';
	if (clean)
		assert(used == 0);
	else
		assert(!strcmp(diagnostic,
			"fvwm-clipboard-capture: native cleanup unconfirmed\n"));
	close(peer.error);
	close(peer.output);
}

static struct observed wait_representations(struct producer producer,
	struct observed before, unsigned conversions)
{
	uint64_t end = milliseconds() + 3000;
	struct observed after;

	/* Requestor destruction fences each conversion without sending controls
	 * that could cancel an entered native transfer. */
	for (;;)
	{
		after = producer_mode(producer, '?');
		if (after.completed >= before.completed + conversions)
			return after;
		assert(milliseconds() < end);
		pause_ms(10);
	}
}

static void wait_format_item(struct peer *peer, unsigned mask, size_t length,
	uint64_t *reply)
{
	uint64_t end = milliseconds() + 3000;

	for (;;)
	{
		for (unsigned i = 0; i < 8; i++)
		{
			control(peer, CLIPBOARD_LIST, 0, 0, i, reply);
			if (reply[2] == CLIPBOARD_OK && reply[6] == mask &&
				reply[7] == length)
				return;
		}
		assert(milliseconds() < end);
		pause_ms(10);
	}
}

static void wait_charged_items(struct peer *peer, unsigned items)
{
	uint64_t reply[CLIPBOARD_REPLY_FIELDS];
	uint64_t end = milliseconds() + 3000;

	for (;;)
	{
		control(peer, CLIPBOARD_STATUS, 0, 0, 0, reply);
		if (reply[11] == items)
			return;
		assert(milliseconds() < end);
		pause_ms(10);
	}
}

static void representation_tests(const char *path, struct producer producer)
{
	producer_mode(producer, 'o');
	struct peer peer = start_capture(path, "60000");
	uint64_t reply[CLIPBOARD_REPLY_FIELDS], first[CLIPBOARD_REPLY_FIELDS];
	const struct {
		char mode;
		unsigned mask, conversions;
		size_t length;
	} cases[] = {
		{'C', CLIPBOARD_UTF8 | CLIPBOARD_PNG | CLIPBOARD_URI, 4, 15},
		{'I', CLIPBOARD_UTF8 | CLIPBOARD_PNG | CLIPBOARD_URI, 4, 12298},
		{'P', CLIPBOARD_PNG, 2, 5},
		{'U', CLIPBOARD_URI, 2, 7},
		{'V', CLIPBOARD_PNG | CLIPBOARD_URI, 3, 12}
	};

	control(&peer, CLIPBOARD_STATE, 0, 0, CLIPBOARD_UNLOCKED, reply);
	for (size_t i = 0; i < sizeof(cases) / sizeof(cases[0]); i++)
	{
		empty_history(&peer);
		struct observed before = producer_mode(producer, cases[i].mode);
		struct observed after = wait_representations(producer, before,
			cases[i].conversions);

		wait_format_item(&peer, cases[i].mask, cases[i].length, reply);
		assert(after.targets > before.targets);
		if (!(cases[i].mask & CLIPBOARD_UTF8))
			assert(after.text == before.text);
		if (!(cases[i].mask & CLIPBOARD_PNG))
			assert(after.png == before.png);
		if (!(cases[i].mask & CLIPBOARD_URI))
			assert(after.uri == before.uri);
		if (i == 0)
		{
			memcpy(first, reply, sizeof(first));
			control(&peer, CLIPBOARD_PIN, first[4], first[5], 1, reply);
			assert(reply[2] == CLIPBOARD_OK);
			before = producer_mode(producer, 'E');
			wait_representations(producer, before, 4);
			wait_charged_items(&peer, 1);
			wait_format_item(&peer, cases[i].mask, cases[i].length, reply);
			assert(reply[4] == first[4] && reply[5] == first[5] && reply[9]);
		}
	}
	for (const char *mode = "FOH"; *mode; mode++)
	{
		empty_history(&peer);
		struct observed before = producer_mode(producer, *mode);
		struct observed after = wait_representations(producer, before,
			*mode == 'H' ? 1 : 3);

		/* No clear or state control may hide a partially published item. */
		wait_charged_items(&peer, 0);
		for (unsigned i = 0; i < 8; i++)
		{
			control(&peer, CLIPBOARD_LIST, 0, 0, i, reply);
			assert(reply[2] == CLIPBOARD_EMPTY && !reply[4] &&
				!reply[5] && !reply[6] && !reply[7]);
		}
		assert(after.targets > before.targets && after.uri == before.uri);
		if (*mode == 'H')
			assert(after.payloads == before.payloads);
		else
			assert(after.text > before.text && after.png > before.png);
	}
	stop_capture(peer, true);
	/* Two logical slots fit, even though there are eight metadata slots
	 * and room for six region capacities. The three-target first item
	 * must leave one full logical slot available. */
	producer_mode(producer, 'o');
	peer = start_with_limits(path, "60000", "65536", NULL);
	control(&peer, CLIPBOARD_STATE, 0, 0, CLIPBOARD_UNLOCKED, reply);
	empty_history(&peer);
	struct observed before = producer_mode(producer, 'C');

	wait_representations(producer, before, 4);
	wait_format_item(&peer, 7, 15, reply);
	long native_page = sysconf(_SC_PAGESIZE);

	assert(native_page > 0);
	uint64_t page = (uint64_t)native_page;
	uint64_t rounded = ((32768 + page - 1) / page) * page;

	assert(reply[11] == 1 && reply[12] == 3 * (rounded + 2 * page) &&
		reply[13] == 3 * rounded);
	before = producer_mode(producer, 'P');
	wait_representations(producer, before, 2);
	wait_format_item(&peer, CLIPBOARD_PNG, 5, reply);
	assert(reply[11] == 2 && reply[13] == 4 * rounded);
	before = producer_mode(producer, 'U');
	wait_representations(producer, before, 1);
	pause_ms(100);
	struct observed after = producer_mode(producer, '?');

	assert(after.targets > before.targets &&
		after.payloads == before.payloads);
	control(&peer, CLIPBOARD_STATUS, 0, 0, 0, reply);
	assert(reply[11] == 2 && reply[13] == 4 * rounded);
	stop_capture(peer, true);
	puts("shared history and per-format physical charges passed");
	puts("clipboard representation masks, original lengths, INCR, dedup "
		"and whole-item refusal passed");
}

#if defined(__linux__) || defined(__FreeBSD__) || defined(__OpenBSD__)
struct process_cost {
	unsigned long long rss, locked, voluntary, involuntary, cpu_us;
	bool locked_available;
};

static struct process_cost process_cost(pid_t pid)
{
	struct process_cost result = {0};
#ifdef __linux__
	char path[64], line[256];
	unsigned found = 0;

	assert(snprintf(path, sizeof(path), "/proc/%ld/status", (long)pid) > 0);
	FILE *input = fopen(path, "r");

	assert(input);
	while (fgets(line, sizeof(line), input))
	{
		if (sscanf(line, "VmRSS: %llu kB", &result.rss) == 1)
			found |= 1;
		if (sscanf(line, "VmLck: %llu kB", &result.locked) == 1)
			found |= 2;
		if (sscanf(line, "voluntary_ctxt_switches: %llu",
			&result.voluntary) == 1)
			found |= 4;
		if (sscanf(line, "nonvoluntary_ctxt_switches: %llu",
			&result.involuntary) == 1)
			found |= 8;
	}
	assert(!ferror(input) && fclose(input) == 0 && found == 15);
	result.locked_available = true;
#else
	struct kinfo_proc info = {0};
	size_t length = sizeof(info);
#ifdef __FreeBSD__
	int mib[] = {CTL_KERN, KERN_PROC, KERN_PROC_PID, pid};
#else
	int mib[] = {CTL_KERN, KERN_PROC, KERN_PROC_PID, pid,
		sizeof(info), 1};
#endif

	assert(sysctl(mib, sizeof(mib) / sizeof(mib[0]), &info,
		&length, NULL, 0) == 0 && length == sizeof(info));
	long page = sysconf(_SC_PAGESIZE);

	assert(page > 0);
#ifdef __FreeBSD__
	assert(info.ki_pid == pid && info.ki_rssize >= 0);
	result.rss = (unsigned long long)info.ki_rssize * page / 1024;
	result.voluntary = info.ki_rusage.ru_nvcsw;
	result.involuntary = info.ki_rusage.ru_nivcsw;
	result.cpu_us = (unsigned long long)info.ki_rusage.ru_utime.tv_sec *
		1000000 + info.ki_rusage.ru_utime.tv_usec +
		(unsigned long long)info.ki_rusage.ru_stime.tv_sec * 1000000 +
		info.ki_rusage.ru_stime.tv_usec;
#else
	assert(info.p_pid == pid && info.p_uvalid && info.p_vm_rssize >= 0);
	result.rss = (unsigned long long)info.p_vm_rssize * page / 1024;
	result.voluntary = info.p_uru_nvcsw;
	result.involuntary = info.p_uru_nivcsw;
	result.cpu_us = (unsigned long long)info.p_uutime_sec * 1000000 +
		info.p_uutime_usec +
		(unsigned long long)info.p_ustime_sec * 1000000 + info.p_ustime_usec;
#endif
	/* The BSD process snapshots do not expose Linux VmLck's byte count. */
#endif
	return result;
}

static uint64_t child_cpu(const struct rusage *usage)
{
	return (uint64_t)usage->ru_utime.tv_sec * 1000000 +
		usage->ru_utime.tv_usec +
		(uint64_t)usage->ru_stime.tv_sec * 1000000 +
		usage->ru_stime.tv_usec;
}

static void capacity_transfer(struct producer producer, char mode)
{
	struct observed before = producer_mode(producer, mode), after;
	unsigned parts = mode == 'L' ? 1 : 3;

	for (unsigned i = 0; i <= parts; i++)
		exact_read(producer.output, &after, sizeof(after));
	assert(after.completed == before.completed + parts + 1 &&
		after.targets == before.targets + 1 &&
		after.payloads == before.payloads + parts);
}

static void capacity_slot(struct peer *peer, unsigned slot, unsigned parts,
	uint64_t item, uint64_t *reply)
{
	uint64_t end = milliseconds() + 3000;

	for (;;)
	{
		control(peer, CLIPBOARD_LIST, 0, 0, slot, reply);
		if (reply[2] == CLIPBOARD_OK && reply[4] == item)
			break;
		assert(milliseconds() < end);
		pause_ms(1);
	}
	assert(reply[5] && reply[6] == (parts == 1 ? 1 : 7) &&
		reply[7] == 32768 && reply[11] == slot + 1 &&
		reply[12] == (slot + 1) * parts * capacity_region_charge(true) &&
		reply[13] == (slot + 1) * parts * capacity_region_charge(false));
}

static int capacity_costs(const char *path)
{
	struct rlimit limit;
	long page = sysconf(_SC_PAGESIZE);

	if (getuid() == 0 || geteuid() == 0 || page <= 0 || page > 65536 ||
		getrlimit(RLIMIT_MEMLOCK, &limit) ||
		limit.rlim_cur < (rlim_t)(96 * capacity_region_charge(false)))
		return 77;
	alarm(80);
	struct producer producer = start_producer();

	for (unsigned run = 0; run < 10; run++)
	{
		unsigned parts = run % 2 ? 3 : 1;
		char mode = parts == 1 ? 'L' : 'M';
		uint64_t reply[CLIPBOARD_REPLY_FIELDS], refs[32][2];
		struct rusage before_cpu, after_cpu;

		producer_mode(producer, 'o');
		assert(getrusage(RUSAGE_CHILDREN, &before_cpu) == 0);
		uint64_t start = clock_us(CLOCK_MONOTONIC);
		struct peer peer = start_configured(path, "600000", "1048576",
			NULL, true);

		control(&peer, CLIPBOARD_STATUS, 0, 0, 0, reply);
		assert(reply[2] == CLIPBOARD_OK &&
			reply[10] == CLIPBOARD_UNKNOWN);
		uint64_t startup = clock_us(CLOCK_MONOTONIC) - start;
		struct process_cost initial = process_cost(peer.pid);

		control(&peer, CLIPBOARD_STATE, 0, 0, CLIPBOARD_UNLOCKED, reply);
		assert(reply[2] == CLIPBOARD_OK);
		start = clock_us(CLOCK_MONOTONIC);
		for (unsigned slot = 0; slot < 32; slot++)
		{
			capacity_transfer(producer, mode);
			capacity_slot(&peer, slot, parts, slot + 1, reply);
			refs[slot][0] = reply[4];
			refs[slot][1] = reply[5];
		}
		uint64_t fill = clock_us(CLOCK_MONOTONIC) - start;
		struct process_cost full = process_cost(peer.pid);

		assert(!full.locked_available || full.locked ==
			32 * parts * capacity_region_charge(false) / 1024);
		struct observed before = producer_mode(producer, mode), discovery;

		exact_read(producer.output, &discovery, sizeof(discovery));
		assert(discovery.completed == before.completed + 1);
		/* Pass the complete conversion deadline before asking the child
		 * for metadata, so the refusal cannot be caused by our control. */
		pause_ms(1100);
		struct observed after = producer_mode(producer, '?');

		assert(after.targets == before.targets + 1 &&
			after.payloads == before.payloads);
		for (unsigned slot = 0; slot < 32; slot++)
		{
			control(&peer, CLIPBOARD_LIST, 0, 0, slot, reply);
			assert(reply[2] == CLIPBOARD_OK &&
				reply[4] == refs[slot][0] && reply[5] == refs[slot][1] &&
				reply[6] == (parts == 1 ? 1 : 7) && reply[7] == 32768 &&
				reply[11] == 32 &&
				reply[12] == 32 * parts * capacity_region_charge(true) &&
				reply[13] == 32 * parts * capacity_region_charge(false));
		}
		struct process_cost idle_before = process_cost(peer.pid);
#ifdef __linux__
		clockid_t child_clock;

		assert(clock_getcpuclockid(peer.pid, &child_clock) == 0);
		uint64_t idle_cpu = clock_us(child_clock);
#endif
		uint64_t idle_start = clock_us(CLOCK_MONOTONIC);

		pause_ms(1000);
		uint64_t idle = clock_us(CLOCK_MONOTONIC) - idle_start;
#ifdef __linux__
		idle_cpu = clock_us(child_clock) - idle_cpu;
#endif
		struct process_cost idle_after = process_cost(peer.pid);
#ifndef __linux__
		assert(idle_after.cpu_us >= idle_before.cpu_us);
		uint64_t idle_cpu = idle_after.cpu_us - idle_before.cpu_us;
#endif

		start = clock_us(CLOCK_MONOTONIC);
		control(&peer, CLIPBOARD_CLEAR, 0, 0, 0, reply);
		assert(reply[2] == CLIPBOARD_OK);
		uint64_t clear_end = milliseconds() + 3000;

		do
		{
			control(&peer, CLIPBOARD_STATUS, 0, 0, 0, reply);
			assert(milliseconds() < clear_end);
			if (reply[11])
				pause_ms(1);
		} while (reply[11]);
		assert(reply[2] == CLIPBOARD_OK && !reply[11] &&
			!reply[12] && !reply[13]);
		uint64_t clear = clock_us(CLOCK_MONOTONIC) - start;
		struct process_cost cleared = process_cost(peer.pid);

		assert(initial.locked_available == full.locked_available &&
			cleared.locked_available == full.locked_available);
		assert(!full.locked_available || (!initial.locked && !cleared.locked));
		capacity_transfer(producer, mode);
		capacity_slot(&peer, 0, parts, 33, reply);
		stop_capture(peer, true);
		assert(getrusage(RUSAGE_CHILDREN, &after_cpu) == 0);
		printf("run=%u parts=%u startup_us=%llu fill_us=%llu "
			"clear_us=%llu cpu_us=%llu initial_rss_kib=%llu "
			"full_rss_kib=%llu clear_rss_kib=%llu full_locked_kib=%llu "
			"idle_us=%llu idle_cpu_us=%llu idle_voluntary=%llu "
			"idle_involuntary=%llu os_locked_available=%u page_bytes=%ld "
			"full_mapped_bytes=%llu full_locked_bytes=%llu\n", run / 2 + 1,
			parts, (unsigned long long)startup, (unsigned long long)fill,
			(unsigned long long)clear,
			(unsigned long long)(child_cpu(&after_cpu) -
				child_cpu(&before_cpu)),
			initial.rss, full.rss, cleared.rss, full.locked,
			(unsigned long long)idle, (unsigned long long)idle_cpu,
			idle_after.voluntary - idle_before.voluntary,
			idle_after.involuntary - idle_before.involuntary,
			full.locked_available ? 1U : 0U, page,
			(unsigned long long)(32 * parts * capacity_region_charge(true)),
			(unsigned long long)(32 * parts * capacity_region_charge(false)));
		fflush(stdout);
	}
	close(producer.input);
	int status;

	assert(waitpid(producer.pid, &status, 0) == producer.pid);
	assert(WIFEXITED(status) && WEXITSTATUS(status) == 0);
	close(producer.output);
	alarm(0);
	return 0;
}
#else
static int capacity_costs(const char *path)
{
	(void)path;
	return 77;
}
#endif

/* Manual nonroot production control. Only a fresh child lowers its
 * limits. Never use an instrumented allocator for this observation. */
static int memory_limits(const char *path)
{
	const unsigned regions[] = {3, 0, 1, 2};
	long page = sysconf(_SC_PAGESIZE);
	struct rlimit original;

	if (getuid() == 0 || geteuid() == 0 || page <= 0 || page > 65536 ||
		getrlimit(RLIMIT_MEMLOCK, &original))
		return 77;
	rlim_t unit = (rlim_t)(((32768 + page - 1) / page) * page);

	if (original.rlim_cur < 3 * unit)
		return 77;
	struct producer producer = start_producer();

	for (size_t i = 0; i < sizeof(regions) / sizeof(regions[0]); i++)
	{
		unsigned count = regions[i];
		struct rlimit limit = {count * unit, count * unit};
		uint64_t reply[CLIPBOARD_REPLY_FIELDS];

		producer_mode(producer, 'o');
		struct peer peer = start_with_limits(path, "60000", "262144",
			&limit);

		control(&peer, CLIPBOARD_STATE, 0, 0, CLIPBOARD_UNLOCKED, reply);
		assert(reply[2] == CLIPBOARD_OK);
		empty_history(&peer);
		struct observed before = producer_mode(producer, 'C');

		wait_representations(producer, before, count == 3 ? 4 : 1);
		if (count == 3)
		{
			wait_format_item(&peer, 7, 15, reply);
			assert(reply[4] == 1 && reply[11] == 1 &&
				reply[13] == (uint64_t)limit.rlim_cur);
		}
		else
		{
			/* Do not interrupt an entered transfer with STATUS. Wait
			 * past the shared one-second conversion deadline. */
			pause_ms(1100);
			struct observed after = producer_mode(producer, '?');

			assert(after.targets == before.targets + 1 &&
				after.payloads == before.payloads);
			control(&peer, CLIPBOARD_STATUS, 0, 0, 0, reply);
			assert(reply[2] == CLIPBOARD_OK && !reply[11] &&
				!reply[12] && !reply[13]);
			control(&peer, CLIPBOARD_LIST, 0, 0, 0, reply);
			assert(reply[2] == CLIPBOARD_EMPTY && !reply[4] && !reply[6]);
			if (count)
			{
				before = producer_mode(producer, count == 1 ? 'P' : 'V');
				wait_representations(producer, before, count + 1);
				wait_format_item(&peer, count == 1 ? 2 : 6,
					count == 1 ? 5 : 12, reply);
				/* Aggregate refusal precedes the first reservation. */
				assert(reply[4] == 1 && reply[11] == 1 &&
					reply[13] == (uint64_t)limit.rlim_cur);
			}
		}
		if (count)
		{
			/* The stored original(s) consume the whole allowance.
			 * A single new region fits only if existing usage is lost. */
			uint64_t generation = reply[5];

			before = producer_mode(producer, 'U');
			wait_representations(producer, before, 1);
			pause_ms(1100);
			struct observed after = producer_mode(producer, '?');

			assert(after.targets == before.targets + 1 &&
				after.payloads == before.payloads);
			control(&peer, CLIPBOARD_LIST, 0, 0, 0, reply);
			assert(reply[2] == CLIPBOARD_OK && reply[4] == 1 &&
				reply[5] == generation && reply[11] == 1 &&
				reply[13] == (uint64_t)limit.rlim_cur);
		}
		stop_capture(peer, true);
		printf("memlock=%llu three-format=%s subsequent-regions=%u\n",
			(unsigned long long)limit.rlim_cur,
			count == 3 ? "admitted" : "refused",
			count == 3 ? 0 : count);
	}
	close(producer.input);
	int status;

	assert(waitpid(producer.pid, &status, 0) == producer.pid);
	assert(WIFEXITED(status) && WEXITSTATUS(status) == 0);
	close(producer.output);
	return 0;
}

int main(int argc, char **argv)
{
	assert((argc == 2 || (argc == 3 &&
		(!strcmp(argv[2], "--cleanup-failure") ||
		 !strcmp(argv[2], "--memory-limits") ||
		 !strcmp(argv[2], "--capacity-costs") ||
		 !strcmp(argv[2], "--deadline")))) &&
		getenv("FVWM_TEST_PRIVATE_X") &&
		!strcmp(getenv("FVWM_TEST_PRIVATE_X"), "1"));
	signal(SIGPIPE, SIG_IGN);
	if (argc == 3 && !strcmp(argv[2], "--memory-limits"))
		return memory_limits(argv[1]);
	if (argc == 3 && !strcmp(argv[2], "--capacity-costs"))
		return capacity_costs(argv[1]);
	struct producer producer = start_producer();
	bool deadline = argc == 3 && !strcmp(argv[2], "--deadline");
	if (deadline)
		producer_mode(producer, 'D');
	struct peer peer = start_capture(argv[1], "10000");
	uint64_t reply[CLIPBOARD_REPLY_FIELDS], first[CLIPBOARD_REPLY_FIELDS];

	control(&peer, CLIPBOARD_LIST, 0, 0, 0, reply);
	assert(reply[2] == CLIPBOARD_BLOCKED && reply[10] == CLIPBOARD_UNKNOWN);
	control(&peer, CLIPBOARD_STATE, 0, 0, CLIPBOARD_UNLOCKED, reply);
	if (deadline)
	{
		pause_ms(1600);
		control(&peer, CLIPBOARD_STATUS, 0, 0, 0, reply);
		struct observed counts = producer_mode(producer, '?');

		assert(reply[11] == 0 && counts.targets > 0 && !counts.payloads);
		stop_capture(peer, true);
		close(producer.input);
		int status;

		assert(waitpid(producer.pid, &status, 0) == producer.pid);
		assert(WIFEXITED(status) && WEXITSTATUS(status) == 0);
		close(producer.output);
		puts("clipboard capture: slow preparation cannot restart deadline");
		return 0;
	}
	/* LIST can cancel an entered transfer. Observe destruction of the
	 * text requestor at the producer before polling the child. */
	wait_representations(producer, (struct observed){0}, 1);
	wait_item(&peer, producer, "initial", 5, first);
	if (argc == 3)
	{
		stop_capture(peer, false);
		close(producer.input);
		int status;
		assert(waitpid(producer.pid, &status, 0) == producer.pid);
		assert(WIFEXITED(status) && WEXITSTATUS(status) == 0);
		close(producer.output);
		puts("clipboard capture: persistent cleanup failure; no clean claim");
		return 0;
	}
	control(&peer, CLIPBOARD_PIN, first[4], first[5], 1, reply);
	assert(reply[2] == CLIPBOARD_OK);
	struct observed repeated = producer_mode(producer, 'a');
	pause_ms(250);
	struct observed converted = producer_mode(producer, '?');
	assert(converted.targets > repeated.targets &&
		converted.payloads > repeated.payloads);
	control(&peer, CLIPBOARD_STATUS, 0, 0, 0, reply);
	assert(reply[11] == 1); /* Exact nonempty dedup, pinned survivor. */
	repeated = producer_mode(producer, 'b');
	wait_representations(producer, repeated, 1);
	wait_item(&peer, producer, "longer", 7, reply);
	repeated = producer_mode(producer, 'b');
	pause_ms(250);
	converted = producer_mode(producer, '?');
	assert(converted.targets > repeated.targets &&
		converted.payloads > repeated.payloads);
	control(&peer, CLIPBOARD_STATUS, 0, 0, 0, reply);
	assert(reply[11] == 2); /* Unequal-length cursor cannot obstruct equality. */
	control(&peer, CLIPBOARD_STATE, 0, 0, CLIPBOARD_LOCKED, reply);
	control(&peer, CLIPBOARD_LIST, 0, 0, 0, reply);
	assert(reply[2] == CLIPBOARD_BLOCKED && reply[11] == 0);
	control(&peer, CLIPBOARD_STATE, 0, 0, CLIPBOARD_UNLOCKED, reply);
	control(&peer, CLIPBOARD_PIN, first[4], first[5] + 1, 0, reply);
	assert(reply[2] == CLIPBOARD_STALE);
	empty_history(&peer);
	control(&peer, CLIPBOARD_PIN, first[4], first[5], 0, reply);
	assert(reply[2] == CLIPBOARD_STALE);
	for (const char *mode = "smu"; *mode; mode++)
	{
		struct observed before = producer_mode(producer, *mode);

		pause_ms(200);
		struct observed after = producer_mode(producer, '?');

		assert(after.targets > before.targets &&
			after.payloads == before.payloads);
		control(&peer, CLIPBOARD_STATUS, 0, 0, 0, reply);
		assert(reply[11] == 0);
	}
	/* Freeze only the directly owned, unreaped native child. Queue both
	 * its X owner notification and CLEAR before allowing the next dispatch. */
	assert(kill(peer.pid, SIGSTOP) == 0);
	int stopped;

	assert(waitpid(peer.pid, &stopped, WUNTRACED) == peer.pid);
	assert(WIFSTOPPED(stopped));
	repeated = producer_mode(producer, 'a');
	send_control(&peer, CLIPBOARD_CLEAR, 0, 0, 0);
	assert(kill(peer.pid, SIGCONT) == 0);
	read_reply(&peer, reply);
	assert(reply[2] == CLIPBOARD_OK);
	pause_ms(200);
	converted = producer_mode(producer, '?');
	assert(converted.payloads == repeated.payloads);
	control(&peer, CLIPBOARD_STATUS, 0, 0, 0, reply);
	assert(reply[11] == 0);
	repeated = producer_mode(producer, 'i');
	wait_representations(producer, repeated, 1);
	wait_item(&peer, producer, "incremental", 12288, reply);
	empty_history(&peer);
	/* Same-window ABA, fresh ordered token. */
	repeated = producer_mode(producer, 'A');
	wait_representations(producer, repeated, 1);
	wait_item(&peer, producer, "reacquire", 5, reply);
	empty_history(&peer);
	for (const char *mode = "tp"; *mode; mode++)
	{
		struct observed before = producer_mode(producer, *mode);
		uint64_t end = milliseconds() + 3000;
		struct observed after;

		do
	{
			pause_ms(20);
			after = producer_mode(producer, '?');
			assert(milliseconds() < end);
		} while (*mode == 't' ? after.targets == before.targets :
			after.payloads == before.payloads);
		control(&peer, CLIPBOARD_STATUS, 0, 0, 0, reply);
		producer_mode(producer, 'R'); /* No new owner notification. */
		wait_item(&peer, producer, *mode == 't' ? "targets" : "payload",
			5, reply);
		empty_history(&peer);
	}
	/* Fill all eight slots with distinct public byte lengths; full/pinned
	 * history must refuse new capture before asking for payload bytes. */
	for (char mode = '1'; mode <= '8'; mode++)
	{
		repeated = producer_mode(producer, mode);
		wait_representations(producer, repeated, 1);
		wait_item(&peer, producer, "fill", (size_t)(mode - '0'), reply);
	}
	struct observed full_before = producer_mode(producer, 'd');
	pause_ms(200);
	struct observed full_after = producer_mode(producer, '?');
	assert(full_after.targets > full_before.targets &&
		full_after.payloads == full_before.payloads);
	control(&peer, CLIPBOARD_STATUS, 0, 0, 0, reply);
	assert(reply[11] == 8);
	empty_history(&peer);
	producer_mode(producer, 'p');
	pause_ms(100);
	producer_mode(producer, 'o'); /* Loss during entered transfer. */
	pause_ms(100);
	control(&peer, CLIPBOARD_STATUS, 0, 0, 0, reply);
	assert(reply[11] == 0);
	repeated = producer_mode(producer, 'a');
	wait_representations(producer, repeated, 1);
	wait_item(&peer, producer, "after-loss", 5, reply);
	empty_history(&peer);
	producer_mode(producer, 'p');
	pause_ms(100);
	control(&peer, CLIPBOARD_STATE, 0, 0, CLIPBOARD_LOCKED, reply);
	assert(reply[2] == CLIPBOARD_OK && reply[10] == CLIPBOARD_LOCKED);
	control(&peer, CLIPBOARD_LIST, 0, 0, 0, reply);
	assert(reply[2] == CLIPBOARD_BLOCKED);
	stop_capture(peer, true); /* Lock already canceled this producer. */
	repeated = producer_mode(producer, 'p');
	peer = start_capture(argv[1], "10000");
	control(&peer, CLIPBOARD_STATE, 0, 0, CLIPBOARD_UNLOCKED, reply);
	uint64_t eof_end = milliseconds() + 3000;

	do
	{
		pause_ms(20);
		converted = producer_mode(producer, '?');
		assert(milliseconds() < eof_end);
	} while (converted.payloads == repeated.payloads);
	stop_capture(peer, true); /* EOF while its producer is actually entered. */
	representation_tests(argv[1], producer);
	repeated = producer_mode(producer, 'a');
	peer = start_capture(argv[1], "300");
	control(&peer, CLIPBOARD_STATE, 0, 0, CLIPBOARD_UNLOCKED, reply);
	wait_representations(producer, repeated, 1);
	wait_item(&peer, producer, "expiry", 5, first);
	control(&peer, CLIPBOARD_PIN, first[4], first[5], 1, reply);
	pause_ms(400);
	control(&peer, CLIPBOARD_PIN, first[4], first[5], 0, reply);
	assert(reply[2] == CLIPBOARD_STALE);
	stop_capture(peer, true);
	close(producer.input);
	int status;

	assert(waitpid(producer.pid, &status, 0) == producer.pid);
	assert(WIFEXITED(status) && WEXITSTATUS(status) == 0);
	close(producer.output);
	puts("clipboard capture: transfer, hints, refs, retention, "
		"lock and EOF passed");
	return 0;
}
