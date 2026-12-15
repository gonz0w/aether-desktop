/* This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2 of the License, or
 * (at your option) any later version.
 */
#include "config.h"
#include "libs/content_selection.h"
#include <X11/Xatom.h>
#include <assert.h>
#include <errno.h>
#include <poll.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/resource.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

/* Independent owner and public pattern, never private clipboard capture.
 * Synthetic source generations/clocks exercise the callback seam; they are
 * not a qualified XFixes observer or evidence of protected Xlib allocation. */
enum stream_mode {
	STREAM_DIRECT, STREAM_INCR, STREAM_EMPTY, STREAM_MAX, STREAM_OVER,
	STREAM_BAD_LATER, STREAM_STALL, STREAM_FLOOD, STREAM_LOST, STREAM_DEATH
};
struct stream_owner { pid_t pid; int release; };
struct stream_context {
	Display *display, *reply_owner;
	Atom selection;
	Window replacement;
	uint64_t epoch, generation, now;
	size_t seen, calls, refuse, clocks, observations_after_write;
	size_t observations;
	bool stale, cancel, replace, fail_clock, expire_observer;
	struct content_payload_owner *clear;
};
static struct content_process_guard process_guard;
static Window test_stream_requestor;

static int owner_error(Display *display, XErrorEvent *error)
{
	(void)display;
	/* Only this child-owned conversion may race requestor retirement. */
	if (error->error_code == BadWindow &&
		error->resourceid == test_stream_requestor)
		return 0;
	fprintf(stderr, "Unexpected owner X error %u for %lu\n",
		error->error_code, error->resourceid);
	_exit(1);
}

static int64_t milliseconds(void)
{
	struct timespec now;

	assert(clock_gettime(CLOCK_MONOTONIC, &now) == 0);
	return (int64_t)now.tv_sec * 1000 + now.tv_nsec / 1000000;
}

static bool owner_event(Display *display, XEvent *event, int release)
{
	int64_t end = milliseconds() + 2000;
	struct pollfd fds[] = {
		{ConnectionNumber(display), POLLIN, 0}, {release, POLLIN, 0}
	};

	while (milliseconds() < end)
	{
		if (XPending(display))
		{
			XNextEvent(display, event);
			return true;
		}
		int64_t remaining = end - milliseconds();

		if (remaining <= 0)
			return false;
		int result = poll(fds, release < 0 ? 1 : 2, (int)remaining);

		assert(result >= 0 || errno == EINTR);
		if (result > 0 && release >= 0 && fds[1].revents)
			return false;
	}
	return false;
}

static bool owner_ack(Display *display, const XSelectionRequestEvent *request,
	int release)
{
	XEvent event;

	while (owner_event(display, &event, release))
	{
		if (event.type == DestroyNotify &&
			event.xdestroywindow.window == request->requestor)
			return false;
		if (event.type == PropertyNotify &&
			event.xproperty.window == request->requestor &&
			event.xproperty.atom == request->property &&
			event.xproperty.state == PropertyDelete)
			return true;
	}
	return false;
}

static void owner_reply(Display *display, XSelectionRequestEvent request,
	enum stream_mode mode, int release)
{
	unsigned char pattern[FSELECTION_TEXT_MAX_BYTES + 1];
	XEvent event = {.xselection = {.type = SelectionNotify,
		.requestor = request.requestor, .selection = request.selection,
		.target = request.target, .property = request.property,
		.time = request.time}};
	bool incr = mode == STREAM_INCR || mode == STREAM_BAD_LATER ||
		mode == STREAM_FLOOD;

	for (size_t i = 0; i < sizeof(pattern); i++)
		pattern[i] = (unsigned char)i;
	if (mode == STREAM_STALL)
		return;
	if (!incr)
	{
		int length = mode == STREAM_EMPTY ? 0 :
			mode == STREAM_MAX ? FSELECTION_TEXT_MAX_BYTES :
			mode == STREAM_OVER ? FSELECTION_TEXT_MAX_BYTES + 1 : 5;

		XChangeProperty(display, request.requestor, request.property,
			request.target, 8, PropModeReplace, pattern, length);
	}
	else
	{
		Atom type = XInternAtom(display, "INCR", False);
		unsigned long hint = 0; /* Never an allocation authority. */

		XSelectInput(display, request.requestor,
			PropertyChangeMask | StructureNotifyMask);
		XChangeProperty(display, request.requestor, request.property,
			type, 32, PropModeReplace, (unsigned char *)&hint, 1);
	}
	/* Header NewValue precedes SelectionNotify. */
	if (mode == STREAM_LOST)
		XSetSelectionOwner(display, request.selection, None,
			CurrentTime);
	XSync(display, False);
	assert(XSendEvent(display, request.requestor, False, 0, &event));
	XFlush(display);
	if (!incr || !owner_ack(display, &request, release))
		return;
	size_t offset = 0;
	unsigned count = mode == STREAM_FLOOD ? 4097 : 3;
	const int lengths[] = {3, 4097, 4093};

	for (unsigned i = 0; i < count; i++)
	{
		int length = mode == STREAM_FLOOD ? 1 : lengths[i];
		Atom type = mode == STREAM_BAD_LATER && i == 1 ?
			XA_INTEGER : request.target;

		XChangeProperty(display, request.requestor, request.property,
			type, 8, PropModeReplace, pattern + offset, length);
		XFlush(display);
		if (!owner_ack(display, &request, release))
			return;
		offset += (size_t)length;
	}
	XChangeProperty(display, request.requestor, request.property,
		request.target, 8, PropModeReplace, pattern, 0);
	XFlush(display);
}

static Display *owner_disconnect(Display *display,
	XSelectionRequestEvent request)
{
	const unsigned char original[] = {0, 1, 2, 3, 4};
	XEvent event = {.xselection = {.type = SelectionNotify,
		.requestor = request.requestor, .selection = request.selection,
		.target = request.target, .property = request.property,
		.time = request.time}};

	XChangeProperty(display, request.requestor, request.property,
		request.target, 8, PropModeReplace, original, sizeof(original));
	XSync(display, False);
	/* A distinct non-owner connection delivers the notification only after
	 * the original owner connection/window has disappeared. */
	Display *notifier = XOpenDisplay(NULL);

	assert(notifier);
	XCloseDisplay(display);
	int64_t end = milliseconds() + 1000;

	while (XGetSelectionOwner(notifier, request.selection) != None)
	{
		assert(milliseconds() < end);
		assert(poll(NULL, 0, 1) == 0);
	}
	XSendEvent(notifier, request.requestor, False, 0, &event);
	XFlush(notifier);
	return notifier;
}

static struct stream_owner start_stream_owner(Display *parent, Atom selection,
	enum stream_mode mode)
{
	int ready[2], release[2];

	assert(pipe(ready) == 0 && pipe(release) == 0);
	pid_t pid = fork();

	assert(pid >= 0);
	if (!pid)
	{
		close(ready[0]);
		close(release[1]);
		close(ConnectionNumber(parent));
		/* Also bounds parent assertion/cancellation. */
		alarm(3);
		Display *display = XOpenDisplay(NULL);

		assert(display);
		XSetErrorHandler(owner_error);
		Window window = XCreateSimpleWindow(display,
			DefaultRootWindow(display), 0, 0, 1, 1, 0, 0, 0);

		XSetSelectionOwner(display, selection, window, CurrentTime);
		XSync(display, False);
		assert(XGetSelectionOwner(display, selection) == window);
		assert(write(ready[1], "r", 1) == 1);
		close(ready[1]);
		XEvent event;

		while (owner_event(display, &event, release[0]))
			if (event.type == SelectionRequest)
			{
				test_stream_requestor =
					event.xselectionrequest.requestor;
				if (mode == STREAM_DEATH)
					display = owner_disconnect(display,
						event.xselectionrequest);
				else
					owner_reply(display,
						event.xselectionrequest, mode, release[0]);
				break;
			}
		/* Keep the source alive through final fences. */
		char byte;

		assert(read(release[0], &byte, 1) == 0);
		close(release[0]);
		XCloseDisplay(display);
		_exit(0);
	}
	close(ready[1]);
	close(release[0]);
	char byte;

	assert(read(ready[0], &byte, 1) == 1);
	close(ready[0]);
	return (struct stream_owner){pid, release[1]};
}

static void finish_stream_owner(struct stream_owner owner)
{
	int status;

	close(owner.release);
	assert(waitpid(owner.pid, &status, 0) == owner.pid);
	assert(WIFEXITED(status) && WEXITSTATUS(status) == 0);
}

static bool stream_current(Display *display, Atom selection,
	FSelectionSource source, void *context)
{
	struct stream_context *state = context;

	assert(source.owner != None);
	assert(display == state->display && selection == state->selection);
	if (state->reply_owner && ++state->observations == 4)
	{
		XEvent event;

		/* No service callback: withhold the reply until the first empty
		 * transfer scan, then queue it in the pre-poll source fence. */
		assert(!state->calls);
		XSync(state->reply_owner, False);
		assert(XCheckTypedEvent(state->reply_owner, SelectionRequest,
			&event));
		owner_reply(state->reply_owner, event.xselectionrequest,
			STREAM_DIRECT, -1);
		XSync(state->reply_owner, False);
		XSync(display, False);
	}

	/* One direct native write samples clock twice (preflight and write).
	 * Three observer calls remain: post-consume, requestor-retired
	 * completion, and adapter publication. Advance only the last observer,
	 * so a clock sampled BEFORE that callback would incorrectly publish. */
	if (state->expire_observer && state->clocks >= 2 &&
		++state->observations_after_write == 3)
		state->now = 1000;
	return source.epoch == state->epoch &&
		source.generation == state->generation;
}

static bool stream_consume(const unsigned char *bytes, size_t offset,
	size_t length, void *context)
{
	struct stream_context *state = context;

	assert(offset == state->seen && length <= 4096);
	assert(length ? bytes != NULL : bytes == NULL);
	for (size_t i = 0; i < length; i++)
		assert(bytes[i] == (unsigned char)(offset + i));
	state->calls++;
	if (state->calls == state->refuse)
		return false;
	state->seen += length;
	if (state->stale)
		state->generation++;
	return true;
}

static bool stream_service(void *context)
{
	struct stream_context *state = context;

	if (state->clear)
	{
		struct content_payload_error error;

		assert(content_payload_clear(state->clear, &error) ==
			CONTENT_PAYLOAD_OK);
		state->clear = NULL;
		state->cancel = true;
	}
	if (state->replace)
	{
		XSetSelectionOwner(state->display, state->selection,
			state->replacement, CurrentTime);
		XSync(state->display, False);
		state->replace = false;
	}
	return !state->cancel;
}

static bool stream_clock(void *context, uint64_t *now_ms)
{
	struct stream_context *state = context;

	state->clocks++;
	*now_ms = state->now;
	return !(state->fail_clock && state->clocks == 3);
}

static void sink_tests(Display *display, Atom selection, Atom property,
	Window replacement)
{
	for (unsigned scenario = 0; scenario < 16; scenario++)
	{
		enum stream_mode mode = scenario == 1 ? STREAM_INCR :
			scenario == 2 ? STREAM_EMPTY :
			scenario == 3 ? STREAM_MAX :
			scenario == 4 ? STREAM_OVER :
			scenario == 5 ? STREAM_BAD_LATER :
			scenario >= 9 && scenario <= 10 ? STREAM_STALL :
			scenario == 11 ? STREAM_FLOOD :
			scenario == 12 ? STREAM_LOST :
			scenario == 13 ? STREAM_STALL :
			scenario == 14 ? STREAM_DEATH : STREAM_DIRECT;
		struct stream_owner owner = start_stream_owner(display,
			selection,
			mode);
		struct stream_context state = {.display = display,
			.selection = selection, .replacement = replacement,
			.epoch = 100 + scenario, .generation = 17,
			.refuse = scenario == 6 ? 1 : 0,
			.stale = scenario == 7, .cancel = scenario == 9,
			.replace = scenario == 10};
		FSelectionSink sink = {
			.source = {.owner = XGetSelectionOwner(display,
				selection),
				.epoch = state.epoch, .generation = 17},
			.maximum = mode == STREAM_EMPTY ? 0 : 32768,
			.current = stream_current, .consume = stream_consume,
			.context = &state};
		FSelectionReceipt receipt = {.length = 99, .type = XA_ATOM};
		if (scenario == 8)
			state.generation++;
		if (scenario == 15)
			state.epoch++;
		FSelectionStatus status = FSelectionRequestExactTo(display,
			selection, XA_STRING, property, CurrentTime,
			scenario == 13 ? 200 : 1000,
			stream_service, &state, &sink, &receipt);

		if (scenario < 4)
		{
			size_t expected = scenario == 1 ? 8193 :
				scenario == 2 ? 0 : scenario == 3 ? 32768 : 5;

			assert(status == FSELECTION_OK &&
				receipt.length == expected);
			assert(receipt.type == XA_STRING &&
				state.seen == expected);
			assert(state.calls);
		}
		else
		{
			assert(status != FSELECTION_OK && !receipt.length &&
				receipt.type == None);
			if (scenario == 4 || scenario == 8 || scenario == 15)
				assert(!state.calls);
			if (scenario == 5)
				assert(state.seen == 3 &&
					status == FSELECTION_INVALID);
			if (scenario == 6)
				assert(status == FSELECTION_CONSUMER_FAILED);
			if (scenario == 7 || scenario == 8 || scenario == 10 ||
				scenario == 15)
				assert(status == FSELECTION_STALE_SOURCE);
			if (scenario == 9)
				assert(status == FSELECTION_CANCELLED);
			if (scenario == 11)
				assert(state.seen <= 4096 &&
					(status == FSELECTION_TOO_LARGE ||
					 status == FSELECTION_TIMED_OUT));
			if (scenario == 12 || scenario == 14)
				assert(status == FSELECTION_STALE_SOURCE &&
					!state.calls);
			if (scenario == 13)
				assert(status == FSELECTION_TIMED_OUT &&
					!state.calls);
		}
		finish_stream_owner(owner);
	}
}

static bool verify_original(const unsigned char *bytes, size_t length,
	void *context)
{
	size_t *offset = context;

	for (size_t i = 0; i < length; i++)
		assert(bytes[i] == (unsigned char)(*offset + i));
	*offset += length;
	return true;
}

static void queued_reply_test(Display *display, Atom selection, Atom property)
{
	Display *owner = XOpenDisplay(NULL);

	assert(owner);
	Window window = XCreateSimpleWindow(owner, DefaultRootWindow(owner),
		0, 0, 1, 1, 0, 0, 0);

	XSetSelectionOwner(owner, selection, window, CurrentTime);
	XSync(owner, False);
	struct stream_context state = {.display = display, .reply_owner = owner,
		.selection = selection, .epoch = 91, .generation = 19};
	FSelectionSink sink = {.source = {.owner = window, .epoch = 91,
		.generation = 19}, .maximum = 5, .current = stream_current,
		.consume = stream_consume, .context = &state};
	FSelectionReceipt receipt;

	assert(FSelectionRequestExactTo(display, selection, XA_STRING, property,
		CurrentTime, 1000, NULL, NULL, &sink, &receipt) == FSELECTION_OK);
	assert(state.observations >= 4 && state.calls == 1 && state.seen == 5);
	assert(receipt.length == 5 && receipt.type == XA_STRING);
	XDestroyWindow(owner, window);
	XCloseDisplay(owner);
}

static void adapter_tests(Display *display, Atom selection, Atom property)
{
	for (unsigned scenario = 0; scenario < 9; scenario++)
	{
		struct content_payload_owner payload;
		struct content_item items[2];
		struct content_lease leases[4];
		struct content_payload_slot slots[2];
		struct content_payload_error error;
		struct content_ref ref;
		struct content_limits limits = {
			.items = 2, .representations = 2, .per_item = 1,
			.leases = 4, .work = 2, .total = {65536, 0, 0},
			.per_representation = {32768, 0, 0},
			.storage = {1048576, 524288},
			.per_item_storage = {524288, 262144},
			.lifetime_ms = 1000
		};
		struct content_candidate candidate = {
			.deadline_ms = 1000, .count = 1,
			.reps = {{.id = 11, .kind = CONTENT_TEXT,
				.bytes = {.encoded = scenario == 3 ||
					scenario == 8 ? 3 : 8193}}}
		};
		assert(content_payload_init(&payload, &process_guard,
			1000 + scenario, &limits, items, leases, slots, 100,
			&error) == CONTENT_PAYLOAD_OK);
		assert(content_payload_set_admission(&payload, true, false,
			&error) == CONTENT_PAYLOAD_OK);
		assert(content_payload_reserve(&payload, &candidate, true, NULL,
			100, &ref, &error) == CONTENT_PAYLOAD_OK);
		enum stream_mode mode = scenario == 1 || scenario == 8 ?
			STREAM_INCR :
			scenario == 2 ? STREAM_EMPTY :
			scenario == 7 ? STREAM_STALL : STREAM_DIRECT;
		struct stream_owner owner = start_stream_owner(display,
			selection,
			mode);
		struct stream_context state = {.display = display,
			.selection = selection, .now = 995,
			.epoch = 2000 + scenario,
			.generation = 29,
			.fail_clock = scenario == 4,
			.expire_observer = scenario == 5,
			.clear = scenario == 7 ? &payload : NULL};
		struct content_selection_options options = {.display = display,
			.selection = selection, .target = XA_STRING,
			.property = property, .timeout_ms = 1000,
			.source = {.owner = XGetSelectionOwner(display,
				selection),
				.epoch = state.epoch, .generation = 29},
			.current = stream_current, .clock = stream_clock,
			.context = &state};
		if (scenario == 7)
			options.service = stream_service;
		if (scenario == 6)
			options.hint = CONTENT_HINT_SENSITIVE;
		struct content_selection_result result;
		enum content_selection_status status =
			content_selection_receive(
			&payload, ref, 11, &options, &result);

		assert(result.producer_taken);
		if (scenario < 3)
		{
			size_t expected = scenario == 1 ? 8193 :
				scenario == 2 ? 0 : 5;
			size_t offset = 0;

			if (status != CONTENT_SELECTION_OK ||
				result.length != expected ||
				result.type != XA_STRING)
				fprintf(stderr, "adapter scenario=%u status=%u "
					"transfer=%u payload=%u "
					"policy=%u op=%u "
					"errno=%d length=%zu "
					"type=%lu clocks=%zu\n",
					scenario, status, result.transfer,
					result.payload,
					result.error.policy,
					result.error.operation,
					result.error.number, result.length,
					result.type,
					state.clocks);
			assert(status == CONTENT_SELECTION_OK &&
				result.length == expected &&
				result.type == XA_STRING);
			while (offset < expected)
			{
				size_t amount = expected - offset;

				if (amount > CONTENT_PAYLOAD_CHUNK_MAX)
					amount = CONTENT_PAYLOAD_CHUNK_MAX;
				assert(content_payload_with_read(&payload,
					ref, 11,
					CONTENT_PAYLOAD_ENCODED, offset, amount,
					verify_original, &offset, 995,
					&error) ==
						CONTENT_PAYLOAD_OK);
			}
			/* LIVE preflight cannot transfer completion or retire. */
			struct content_selection_result again;

			assert(content_selection_receive(&payload, ref, 11,
				&options, &again) == CONTENT_SELECTION_PAYLOAD);
			assert(!again.producer_taken &&
				items[0].phase == CONTENT_LIVE);
		}
		else
		{
			assert(status != CONTENT_SELECTION_OK &&
				!result.length &&
				result.type == None &&
				items[0].phase == CONTENT_RETIRED);
			assert(result.retirement == CONTENT_PAYLOAD_OK);
			assert(result.retirement_error.cleanup_pending);
			assert(result.error.cleanup_pending &&
				payload.policy.usage.storage.mapped &&
				payload.policy.usage.storage.locked);
			if (scenario == 4)
				assert(status == CONTENT_SELECTION_CLOCK);
			if (scenario == 5)
				assert(state.now == 1000 &&
					result.error.policy == CONTENT_EXPIRED);
			if (scenario == 6)
				assert(state.clocks == 1 &&
					result.error.policy ==
						CONTENT_EXCLUDED);
			if (scenario == 8)
				assert(slots[0].regions[0].written.encoded ==
					3);
		}
		finish_stream_owner(owner);
		assert(content_payload_clear(&payload, &error) ==
			CONTENT_PAYLOAD_OK);
		for (unsigned i = 0; payload.policy.usage.items && i < 256; i++)
		{
			bool progress;

			assert(content_payload_cleanup_step(&payload, &progress,
				&error) == CONTENT_PAYLOAD_OK && progress);
		}
		assert(!payload.policy.usage.items &&
			!payload.policy.usage.work &&
			!payload.policy.usage.leases &&
			!payload.policy.usage.storage.mapped &&
			!payload.policy.usage.storage.locked);
	}
}

enum set_case {
	SET_DIRECT, SET_MIXED, SET_BAD_LATER, SET_OVER, SET_SOURCE_LOST,
	SET_GENERATION, SET_DEADLINE, SET_CLOCK_FAILURE, SET_EXPIRY,
	SET_HINT, SET_SMALL_LIMIT, SET_AGGREGATE
};
struct set_owner { struct stream_owner peer; int progress; };
struct set_context {
	Display *display;
	Atom selection;
	struct content_payload_owner *payload;
	int progress;
	unsigned requests;
	uint64_t now, epoch, generation;
	enum set_case scenario;
	bool fail_preflight_clock;
};
struct set_payload {
	struct content_payload_owner owner;
	struct content_item items[1];
	struct content_lease leases[4];
	struct content_payload_slot slots[1];
};
struct set_read { size_t offset, calls; unsigned part; };

/* The direct case round-trips a complete grayscale 1x1 PNG, a UTF-8
 * string and a literal URI. Other cases include opaque binary patterns. */
static const unsigned char set_png[] = {
	0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a, 0x00, 0x00,
	0x00, 0x0d, 0x49, 0x48, 0x44, 0x52, 0x00, 0x00, 0x00, 0x01,
	0x00, 0x00, 0x00, 0x01, 0x08, 0x00, 0x00, 0x00, 0x00, 0x3a,
	0x7e, 0x9b, 0x55, 0x00, 0x00, 0x00, 0x0a, 0x49, 0x44, 0x41,
	0x54, 0x78, 0x9c, 0x63, 0xa8, 0x07, 0x00, 0x00, 0x81, 0x00,
	0x80, 0xd3, 0x94, 0x53, 0x4a, 0x00, 0x00, 0x00, 0x00, 0x49,
	0x45, 0x4e, 0x44, 0xae, 0x42, 0x60, 0x82,
};
static const unsigned char set_uri[] = "file:///fixture%20x\r\n";
static const unsigned char set_text[] = "test \xc3\xa9";

static unsigned char set_pattern(unsigned part, size_t offset)
{
	if (part == 0 && offset < sizeof(set_text) - 1)
		return set_text[offset];
	if (part == 1 && offset < sizeof(set_png))
		return set_png[offset];
	if (part == 2 && offset < sizeof(set_uri) - 1)
		return set_uri[offset];
	return (unsigned char)(offset * 3 + part * 79);
}

static size_t set_length(enum set_case scenario, unsigned part)
{
	if (scenario == SET_DIRECT)
		return part == 0 ? sizeof(set_text) - 1 :
			part == 1 ? sizeof(set_png) : sizeof(set_uri) - 1;
	if (scenario == SET_AGGREGATE)
		return part == 0 ? 32768 : part == 1 ? 1 : 0;
	if (part == 1 && (scenario == SET_MIXED || scenario == SET_BAD_LATER))
		return 4099;
	if (part == 1 && scenario == SET_OVER)
		return 65;
	return 7 + part * 3;
}

static void set_reply(Display *display, XSelectionRequestEvent request,
	enum set_case scenario, unsigned part, int release)
{
	unsigned char bytes[FSELECTION_TEXT_MAX_BYTES];
	size_t length = set_length(scenario, part);
	bool incr = part == 1 &&
		(scenario == SET_MIXED || scenario == SET_BAD_LATER);
	XEvent reply = {.xselection = {.type = SelectionNotify,
		.requestor = request.requestor, .selection = request.selection,
		.target = request.target, .property = request.property,
		.time = request.time}};

	assert(length <= sizeof(bytes));
	for (size_t i = 0; i < length; i++)
		bytes[i] = set_pattern(part, i);
	if (incr)
	{
		unsigned long hint = length;

		XSelectInput(display, request.requestor,
			PropertyChangeMask | StructureNotifyMask);
		XChangeProperty(display, request.requestor, request.property,
			XInternAtom(display, "INCR", False), 32, PropModeReplace,
			(unsigned char *)&hint, 1);
	}
	else
		XChangeProperty(display, request.requestor, request.property,
			request.target, 8, PropModeReplace, bytes, (int)length);
	if (scenario == SET_SOURCE_LOST && part == 1)
		XSetSelectionOwner(display, request.selection, None, CurrentTime);
	XSync(display, False);
	assert(XSendEvent(display, request.requestor, False, 0, &reply));
	XFlush(display);
	if (!incr || !owner_ack(display, &request, release))
		return;
	const size_t chunks[] = {3, 4096};
	size_t offset = 0;

	for (size_t i = 0; i < 2; i++)
	{
		Atom type = scenario == SET_BAD_LATER && i == 1 ?
			XA_INTEGER : request.target;

		XChangeProperty(display, request.requestor, request.property,
			type, 8, PropModeReplace, bytes + offset, (int)chunks[i]);
		XFlush(display);
		if (!owner_ack(display, &request, release))
			return;
		offset += chunks[i];
	}
	XChangeProperty(display, request.requestor, request.property,
		request.target, 8, PropModeReplace, bytes, 0);
	XFlush(display);
}

static struct set_owner start_set_owner(Display *parent, Atom selection,
	const Atom *targets, enum set_case scenario)
{
	int ready[2], release[2], progress[2];

	assert(pipe(ready) == 0 && pipe(release) == 0 && pipe(progress) == 0);
	pid_t pid = fork();

	assert(pid >= 0);
	if (!pid)
	{
		close(ready[0]);
		close(release[1]);
		close(progress[0]);
		close(ConnectionNumber(parent));
		alarm(3);
		Display *display = XOpenDisplay(NULL);

		assert(display);
		XSetErrorHandler(owner_error);
		Window window = XCreateSimpleWindow(display,
			DefaultRootWindow(display), 0, 0, 1, 1, 0, 0, 0);

		XSetSelectionOwner(display, selection, window, CurrentTime);
		XSync(display, False);
		assert(XGetSelectionOwner(display, selection) == window);
		assert(write(ready[1], "r", 1) == 1);
		close(ready[1]);
		XEvent event;

		while (owner_event(display, &event, release[0]))
			if (event.type == SelectionRequest)
			{
				unsigned part = 0;

				while (part < 3 && targets[part] !=
					event.xselectionrequest.target)
					part++;
				assert(part < 3);
				unsigned char observed = (unsigned char)(part + 1);

				assert(write(progress[1], &observed, 1) == 1);
				test_stream_requestor =
					event.xselectionrequest.requestor;
				set_reply(display, event.xselectionrequest, scenario,
					part, release[0]);
			}
		/* Parent teardown follows a server round trip. Count any request
		 * still queued here so an invalid preflight cannot hide a launch. */
		XSync(display, False);
		while (XCheckTypedEvent(display, SelectionRequest, &event))
		{
			unsigned part = 0;

			while (part < 3 && targets[part] !=
				event.xselectionrequest.target)
				part++;
			assert(part < 3);
			unsigned char observed = (unsigned char)(part + 1);

			assert(write(progress[1], &observed, 1) == 1);
		}
		close(progress[1]);
		close(release[0]);
		XCloseDisplay(display);
		_exit(0);
	}
	close(ready[1]);
	close(release[0]);
	close(progress[1]);
	char byte;

	assert(read(ready[0], &byte, 1) == 1);
	close(ready[0]);
	return (struct set_owner){{pid, release[1]}, progress[0]};
}

static void set_collect(struct set_context *state)
{
	struct pollfd descriptor = {state->progress, POLLIN, 0};

	for (unsigned i = 0; i < 8 && poll(&descriptor, 1, 0) > 0; i++)
	{
		unsigned char observed;
		ssize_t count = read(state->progress, &observed, 1);

		assert(count == 0 || count == 1);
		if (!count)
			break;
		assert(observed == state->requests + 1);
		state->requests++;
	}
}

static bool set_current(Display *display, Atom selection,
	FSelectionSource source, void *context)
{
	struct set_context *state = context;

	assert(display == state->display && selection == state->selection);
	set_collect(state);
	if (state->scenario == SET_GENERATION && state->requests >= 2)
		state->generation = 42;
	return source.epoch == state->epoch &&
		source.generation == state->generation;
}

static bool set_clock(void *context, uint64_t *now_ms)
{
	struct set_context *state = context;

	set_collect(state);
	if (state->scenario == SET_DEADLINE &&
		state->payload->slots[0].regions[0].written.encoded == 7)
		state->now = state->requests >= 2 ? 1200 : 700;
	if (state->scenario == SET_EXPIRY && state->requests >= 2)
		state->now = 5000;
	*now_ms = state->now;
	return !state->fail_preflight_clock &&
		!(state->scenario == SET_CLOCK_FAILURE && state->requests >= 2);
}

static bool set_verify(const unsigned char *bytes, size_t length, void *context)
{
	struct set_read *read = context;

	assert(length <= CONTENT_PAYLOAD_CHUNK_MAX);
	for (size_t i = 0; i < length; i++)
		assert(bytes[i] == set_pattern(read->part, read->offset + i));
	read->offset += length;
	read->calls++;
	return true;
}

static struct content_ref set_reserve(struct set_payload *payload,
	enum set_case scenario)
{
	struct content_limits limits = {
		.items = 1, .representations = 3, .per_item = 3,
		.leases = 4, .work = 1, .total = {65536, 0, 0},
		.per_representation = {32768, 0, 0},
		.storage = {1048576, 524288},
		.per_item_storage = {1048576, 524288}, .lifetime_ms = 5000
	};
	struct content_candidate candidate = {.deadline_ms = 5000, .count = 3};
	struct content_payload_error error;
	struct content_ref ref;

	for (unsigned i = 0; i < 3; i++)
		candidate.reps[i] = (struct content_representation){
			.id = 11 + i, .kind = CONTENT_TEXT + i,
			.bytes = {.encoded = (scenario == SET_AGGREGATE ||
				scenario == SET_DIRECT) ?
				set_length(scenario, i) : i == 1 &&
				(scenario == SET_MIXED || scenario == SET_BAD_LATER) ?
				4099 : 64}};
	assert(content_payload_init(&payload->owner, &process_guard,
		9000 + scenario, &limits, payload->items, payload->leases,
		payload->slots, 100, &error) == CONTENT_PAYLOAD_OK);
	assert(content_payload_set_admission(&payload->owner, true, false,
		&error) == CONTENT_PAYLOAD_OK);
	assert(content_payload_reserve(&payload->owner, &candidate, true, NULL,
		100, &ref, &error) == CONTENT_PAYLOAD_OK);
	return ref;
}

static void set_cleanup(struct set_payload *payload)
{
	struct content_payload_error error;

	assert(content_payload_clear(&payload->owner, &error) == CONTENT_PAYLOAD_OK);
	for (unsigned i = 0; payload->owner.policy.usage.items && i < 256; i++)
	{
		bool progress;

		assert(content_payload_cleanup_step(&payload->owner, &progress,
			&error) == CONTENT_PAYLOAD_OK && progress);
	}
	assert(!payload->owner.policy.usage.items &&
		!payload->owner.policy.usage.representations &&
		!payload->owner.policy.usage.work &&
		!payload->owner.policy.usage.leases &&
		!payload->owner.policy.usage.storage.mapped &&
		!payload->owner.policy.usage.storage.locked);
}

static void set_tests(Display *display, Atom selection, Atom property,
	const struct rlimit *memlock, size_t page)
{
	Atom targets[] = {XInternAtom(display, "UTF8_STRING", False),
		XInternAtom(display, "image/png", False),
		XInternAtom(display, "text/uri-list", False)};
	const struct content_selection_part parts[] = {
		{11, targets[0]}, {12, targets[1]}, {13, targets[2]}
	};

	for (enum set_case scenario = SET_DIRECT; scenario <= SET_AGGREGATE;
		scenario++)
	{
		if (scenario == SET_AGGREGATE)
		{
			struct content_storage first, later;

			assert(content_storage_charge(32768, page, 2, 0, &first));
			assert(content_storage_charge(1, page, 2, 0, &later));
			if (memlock->rlim_cur < first.locked + 2 * later.locked)
			{
				puts("representation aggregate cap skipped: memlock limit");
				continue;
			}
		}
		struct set_payload payload;
		struct content_ref ref = set_reserve(&payload, scenario);
		struct content_storage charges = payload.owner.policy.usage.storage;
		struct set_owner owner = start_set_owner(display, selection, targets,
			scenario);
		struct set_context state = {.display = display, .selection = selection,
			.payload = &payload.owner, .progress = owner.progress,
			.now = 100, .epoch = 51, .generation = 41,
			.scenario = scenario};
		struct content_selection_options options = {.display = display,
			.selection = selection, .property = property, .timeout_ms = 1000,
			.source = {.owner = XGetSelectionOwner(display, selection),
				.epoch = 51, .generation = 41},
			.current = set_current, .clock = set_clock, .context = &state};
		struct content_selection_result result = {.length = 99,
			.type = XA_INTEGER};

		if (scenario == SET_SMALL_LIMIT)
			options.maximum = 16;
		if (scenario == SET_DIRECT)
			options.maximum = sizeof(set_text) - 1 + sizeof(set_png) +
				sizeof(set_uri) - 1;
		if (scenario == SET_HINT)
			options.hint = CONTENT_HINT_SENSITIVE;
		enum content_selection_status status = content_selection_receive_set(
			&payload.owner, ref, parts, 3, &options, &result);

		set_collect(&state);
		assert(result.producer_taken);
		if (scenario <= SET_MIXED)
		{
			struct content_candidate descriptor;
			struct content_payload_error error;
			bool pinned;
			size_t total = 0;

			assert(status == CONTENT_SELECTION_OK && result.type == None);
			assert(content_payload_describe(&payload.owner, ref, state.now,
				&descriptor, &pinned, &error) == CONTENT_PAYLOAD_OK);
			assert(descriptor.count == 3 && !pinned &&
				descriptor.hint == CONTENT_HINT_ABSENT &&
				descriptor.deadline_ms == 5000);
			for (unsigned i = 0; i < 3; i++)
			{
				size_t expected = set_length(scenario, i);
				struct set_read read = {.part = i};

				assert(descriptor.reps[i].id == 11 + i &&
					descriptor.reps[i].kind == CONTENT_TEXT + i &&
					descriptor.reps[i].bytes.encoded == expected);
				while (read.offset < expected)
				{
					size_t amount = expected - read.offset;

					if (amount > CONTENT_PAYLOAD_CHUNK_MAX)
						amount = CONTENT_PAYLOAD_CHUNK_MAX;
					assert(content_payload_with_read(&payload.owner,
						ref, 11 + i, CONTENT_PAYLOAD_ENCODED,
						read.offset, amount, set_verify, &read,
						state.now, &error) == CONTENT_PAYLOAD_OK);
				}
				assert(read.calls && read.offset == expected);
				total += expected;
			}
			assert(result.length == total && state.requests == 3);
			struct content_lease held;

			assert(content_acquire(&payload.owner.policy, ref, 11,
				state.now, &held) == CONTENT_OK);
			assert(content_payload_retire(&payload.owner, ref, &error) ==
				CONTENT_PAYLOAD_OK);
			assert(content_lease_check(&payload.owner.policy, held,
				state.now) == CONTENT_STALE);
			bool progress;

			assert(content_payload_cleanup_step(&payload.owner, &progress,
				&error) == CONTENT_PAYLOAD_OK && !progress);
			assert(error.cleanup_pending);
			assert(content_release(&payload.owner.policy, held) == CONTENT_OK);
		}
		else
		{
			assert(status != CONTENT_SELECTION_OK && !result.length &&
				result.type == None && payload.items[0].phase ==
				CONTENT_RETIRED && result.retirement == CONTENT_PAYLOAD_OK);
			assert(result.error.cleanup_pending &&
				result.retirement_error.cleanup_pending);
			if (scenario == SET_HINT)
				assert(!state.requests && result.error.policy ==
					CONTENT_EXCLUDED);
			else
				assert(state.requests == 2 &&
					payload.slots[0].regions[0].written.encoded ==
					set_length(scenario, 0));
			if (scenario == SET_BAD_LATER)
				assert(result.transfer == FSELECTION_INVALID &&
					payload.slots[0].regions[1].written.encoded == 3);
			if (scenario == SET_OVER || scenario == SET_AGGREGATE)
				assert(result.transfer == FSELECTION_TOO_LARGE);
			/* X reads whole words. Ten bytes fit the rounded request
			 * for nine, so the exact length check rejects the reply
			 * with no trailing data and no delivered prefix. */
			if (scenario == SET_SMALL_LIMIT)
				assert(result.transfer == FSELECTION_INVALID &&
					!payload.slots[0].regions[1].written.encoded);
			if (scenario == SET_SOURCE_LOST || scenario == SET_GENERATION)
				assert(result.transfer == FSELECTION_STALE_SOURCE);
			if (scenario == SET_DEADLINE)
				assert(status == CONTENT_SELECTION_TRANSFER &&
					result.transfer == FSELECTION_TIMED_OUT);
			if (scenario == SET_CLOCK_FAILURE)
				assert(status == CONTENT_SELECTION_CLOCK);
			if (scenario == SET_EXPIRY)
				assert(status == CONTENT_SELECTION_PAYLOAD &&
					result.error.policy == CONTENT_EXPIRED);
		}
		struct content_payload_error error;
		struct set_read unread = {0};

		assert(payload.owner.policy.usage.storage.mapped == charges.mapped &&
			payload.owner.policy.usage.storage.locked == charges.locked);
		assert(content_payload_with_read(&payload.owner, ref, 11,
			CONTENT_PAYLOAD_ENCODED, 0, 0, set_verify, &unread,
			state.now, &error) == CONTENT_PAYLOAD_REFUSED &&
			error.policy == CONTENT_STALE && !unread.calls);
		XSync(display, False);
		finish_stream_owner(owner.peer);
		set_collect(&state);
		assert(state.requests == (scenario == SET_HINT ? 0 :
			scenario <= SET_MIXED ? 3 : 2));
		close(owner.progress);
		set_cleanup(&payload);
		assert(content_payload_with_read(&payload.owner, ref, 11,
			CONTENT_PAYLOAD_ENCODED, 0, 0, set_verify, &unread,
			state.now, &error) == CONTENT_PAYLOAD_REFUSED &&
			error.policy == CONTENT_STALE && !unread.calls);
		printf("representation set scenario %u passed\n", scenario);
	}
	for (unsigned invalid = 0; invalid < 13; invalid++)
	{
		struct set_payload payload;
		struct content_ref ref = set_reserve(&payload, SET_DIRECT);
		struct set_owner owner = start_set_owner(display, selection, targets,
			SET_DIRECT);
		struct set_context state = {.display = display, .selection = selection,
			.payload = &payload.owner, .progress = owner.progress,
			.now = 100, .epoch = 51, .generation = 41};
		struct content_selection_options options = {.display = display,
			.selection = selection, .property = property, .timeout_ms = 1000,
			.source = {.owner = XGetSelectionOwner(display, selection),
				.epoch = 51, .generation = 41},
			.current = set_current, .clock = set_clock, .context = &state};
		struct content_selection_part plan[3];
		const struct content_selection_part *input = plan;
		size_t count = 3;
		struct content_payload_error error;
		struct content_selection_result result = {.length = 99,
			.type = XA_INTEGER};

		memcpy(plan, parts, sizeof(plan));
		switch (invalid)
		{
		case 0: count = 0; break;
		case 1: count = CONTENT_REPRESENTATIONS_MAX + 1; break;
		case 2: input = NULL; break;
		case 3: plan[1].target = plan[0].target; break;
		case 4: plan[1].representation = plan[0].representation; break;
		case 5:
			plan[0].representation = 12;
			plan[1].representation = 11;
			break;
		case 6: plan[2].target = None; break;
		case 7: plan[2].representation = 0; break;
		case 8: options.target = XA_STRING; break;
		case 9:
			assert(content_payload_write(&payload.owner, ref, 12,
				CONTENT_PAYLOAD_ENCODED, 0, "x", 1, 100,
				&error) == CONTENT_PAYLOAD_OK);
			break;
		case 10: state.fail_preflight_clock = true; break;
		case 11: count = 2; break;
		case 12: options.maximum = 32769; break;
		}
		enum content_selection_status status = content_selection_receive_set(
			&payload.owner, ref, input, count, &options, &result);

		set_collect(&state);
		assert(status != CONTENT_SELECTION_OK && !result.producer_taken &&
			!result.length && result.type == None && !state.requests &&
			payload.items[0].phase == CONTENT_RESERVED);
		if (invalid == 10)
			assert(status == CONTENT_SELECTION_CLOCK);
		XSync(display, False);
		finish_stream_owner(owner.peer);
		set_collect(&state);
		assert(!state.requests);
		close(owner.progress);
		set_cleanup(&payload);
	}
	puts("representation set invalid preflight remains caller-owned");
}

int main(void)
{
	struct content_payload_error error;
	struct rlimit memlock;
	long page = sysconf(_SC_PAGESIZE);

	if (page <= 0 || page > 65536 ||
		content_payload_process_prepare(&process_guard, &error) !=
			CONTENT_PAYLOAD_OK ||
		getrlimit(RLIMIT_MEMLOCK, &memlock) < 0 ||
		memlock.rlim_cur < (rlim_t)(4 * page))
		return 77;
	Display *display = XOpenDisplay(NULL);

	assert(display);
	Atom selection = XInternAtom(display,
		"FVWM_CONTENT_SELECTION_TEST", False);
	Atom property = XInternAtom(display,
		"FVWM_CONTENT_SELECTION_DATA", False);
	Window replacement = XCreateSimpleWindow(display,
		DefaultRootWindow(display), 0, 0, 1, 1, 0, 0, 0);
	XEvent marker = {.xexpose = {.type = Expose,
		.window = replacement, .count = 42}};

	XPutBackEvent(display, &marker);
	marker.xexpose.count = 41;
	XPutBackEvent(display, &marker);
	FSelectionReceipt invalid = {.length = 99, .type = XA_ATOM};

	assert(FSelectionRequestExactTo(NULL, selection, XA_STRING, property,
		CurrentTime, 1000, NULL, NULL, NULL, &invalid) ==
			FSELECTION_INVALID);
	assert(!invalid.length && invalid.type == None);

	queued_reply_test(display, selection, property);
	sink_tests(display, selection, property, replacement);
	adapter_tests(display, selection, property);
	set_tests(display, selection, property, &memlock, (size_t)page);
	assert(XCheckTypedEvent(display, Expose, &marker) &&
		marker.xexpose.count == 41);
	assert(XCheckTypedEvent(display, Expose, &marker) &&
		marker.xexpose.count == 42);
	XDestroyWindow(display, replacement);
	XCloseDisplay(display);
	puts("borrowed selection bytes, fences and native producer lifecycle "
		"passed");
	return 0;
}
