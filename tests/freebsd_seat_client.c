/* This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2 of the License, or
 * (at your option) any later version.
 */
#include "config.h"
#include <sys/wait.h>
#include <X11/Xlib.h>
#ifdef SEAT_INPUT
#include <X11/extensions/XInput2.h>
#include <poll.h>
#else
#include <X11/extensions/XTest.h>
#include <X11/keysym.h>
#endif
#include <err.h>
#include <signal.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <termios.h>
#include <unistd.h>

/* The session leader owns the canary and reaps the real WM. The input
 * trial bounds requests while Xorg is switched away from its terminal. */
static bool framed(Display *dpy, Window window)
{
	Window root, parent, *children;
	unsigned int count;
	XWindowAttributes attrs;

	if (!XQueryTree(dpy, window, &root, &parent, &children, &count))
		return false;
	if (children)
		XFree(children);
	return parent != root && XGetWindowAttributes(dpy, window, &attrs) &&
		attrs.map_state == IsViewable;
}

#ifdef SEAT_INPUT
struct input_counts {
	unsigned int key_press, key_release, button_press, button_release;
	unsigned int motion, core, core_keys;
};

static int input_setup(Display *dpy)
{
	unsigned char bits[XIMaskLen(XI_RawMotion)] = {0};
	XIEventMask mask = {XIAllMasterDevices, sizeof(bits), bits};
	int opcode, event, error, major = 2, minor = 1;
	unsigned int remaining = alarm(5);

	if (!XQueryExtension(dpy, "XInputExtension", &opcode, &event, &error) ||
		XIQueryVersion(dpy, &major, &minor) != Success ||
		major < 2 || (major == 2 && minor < 1))
		errx(1, "XInput 2.1 unavailable");
	XISetMask(bits, XI_RawKeyPress);
	XISetMask(bits, XI_RawKeyRelease);
	XISetMask(bits, XI_RawButtonPress);
	XISetMask(bits, XI_RawButtonRelease);
	XISetMask(bits, XI_RawMotion);
	if (XISelectEvents(dpy, DefaultRootWindow(dpy), &mask, 1) != Success)
		errx(1, "raw input selection");
	/* Discard setup events before the host is invited to send input. */
	XSync(dpy, True);
	alarm(remaining > 1 ? remaining - 1 : 1);
	return opcode;
}

static void input_drain(Display *dpy, Window window, int opcode,
	struct input_counts *counts, unsigned int *total)
{
	while (XPending(dpy))
	{
		XEvent event;

		if ((*total)++ >= 512)
			errx(1, "input event limit");
		XNextEvent(dpy, &event);
		if ((event.type == KeyPress || event.type == KeyRelease ||
			event.type == ButtonPress || event.type == ButtonRelease ||
			event.type == MotionNotify) && event.xany.window == window)
		{
			if (event.xany.send_event)
				errx(1, "unexpected synthetic core input");
			counts->core++;
			if (event.type == KeyPress)
				counts->core_keys++;
		}
		if (event.type != GenericEvent ||
			event.xcookie.extension != opcode)
			continue;
		if (!XGetEventData(dpy, &event.xcookie))
			errx(1, "missing raw input data");
		if (event.xcookie.send_event)
			errx(1, "unexpected synthetic raw input");
		switch (event.xcookie.evtype)
		{
		case XI_RawKeyPress:
			counts->key_press++;
			break;
		case XI_RawKeyRelease:
			counts->key_release++;
			break;
		case XI_RawButtonPress:
		case XI_RawButtonRelease:
		{
			const XIRawEvent *raw = event.xcookie.data;

			if (raw->detail == 1)
			{
				if (event.xcookie.evtype == XI_RawButtonPress)
					counts->button_press++;
				else
					counts->button_release++;
			}
			else
				errx(1, "unexpected pointer button");
			break;
		}
		case XI_RawMotion:
			counts->motion++;
			break;
		default:
			errx(1, "unexpected raw input event");
		}
		XFreeEventData(dpy, &event.xcookie);
	}
}

static bool has_input(const struct input_counts *counts)
{
	return counts->key_press || counts->key_release ||
		counts->button_press || counts->button_release ||
		counts->motion || counts->core;
}

static void input_observe(Display *dpy, Window window, int opcode,
	bool positive)
{
	struct input_counts counts = {0};
	unsigned int total = 0, remaining = alarm(5);

	/* Synchronize twice to include delayed device events. A server that
	 * stops servicing requests while inactive cannot establish a pass. */
	if (positive && !framed(dpy, window))
		errx(1, "lost original frame");
	XSync(dpy, False);
	input_drain(dpy, window, opcode, &counts, &total);
	usleep(250000);
	XSync(dpy, False);
	input_drain(dpy, window, opcode, &counts, &total);
	fprintf(stderr, "device input sample %s key=%u/%u button=%u/%u "
		"motion=%u core=%u core_keys=%u\n",
		positive ? "positive" : "guarded", counts.key_press,
		counts.key_release, counts.button_press, counts.button_release,
		counts.motion, counts.core, counts.core_keys);
	if (positive ? !(counts.key_press && counts.key_release &&
		counts.button_press && counts.button_release && counts.motion &&
		counts.core_keys) : has_input(&counts))
		errx(1, "device input expectation failed");
	fprintf(stderr, "device input %s\n",
		positive ? "delivered" : "excluded");
	alarm(remaining > 1 ? remaining - 1 : 1);
}

/* Keep the original subscription and consume every queued event between
 * supervisor requests. This path issues no round trip, so a stopped Xorg
 * cannot prevent the independent session channel from answering. */
static bool input_next(Display *dpy, Window window, int opcode,
	unsigned int *total, unsigned int *challenge)
{
	struct pollfd fds[] = {
		{ConnectionNumber(dpy), POLLIN, 0}, {3, POLLIN, 0}
	};

	for (;;)
	{
		struct input_counts counts = {0};

		input_drain(dpy, window, opcode, &counts, total);
		if (has_input(&counts))
			errx(1, "input reached continuously guarded client");
		if (poll(fds, 2, 1000) < 0)
			err(1, "input watch poll");
		if ((fds[0].revents | fds[1].revents) &
			(POLLERR | POLLHUP | POLLNVAL))
			errx(1, "input watch connection lost");
		if (fds[1].revents & POLLIN)
		{
			/* Check both channels if input and a request race. */
			input_drain(dpy, window, opcode, &counts, total);
			if (has_input(&counts))
				errx(1, "input reached continuously guarded client");
			return read(3, challenge, sizeof(*challenge)) ==
				sizeof(*challenge);
		}
	}
}
#endif

int main(int argc, char **argv)
{
	Display *dpy = NULL;
	Window window;
	pid_t wm;
	int status;
	bool alternate = false;
	unsigned int challenge;
	pid_t leader = getpid();
#ifdef SEAT_INPUT
	int input_opcode;
	bool anchored = argc == 2 && !strcmp(argv[1], "--anchored");
	bool return_trial = argc == 2 &&
		(anchored || !strcmp(argv[1], "--disposable-return"));
	bool watching = false;
	unsigned int watched_events = 0;
#endif

	if (argc != 2 || (strcmp(argv[1], "--disposable")
#ifdef SEAT_INPUT
		&& !return_trial
#endif
		) || !geteuid() ||
		!getenv("DISPLAY") || strcmp(getenv("DISPLAY"), ":98"))
		return 2;
	alarm(150);
#ifdef SEAT_INPUT
	if (anchored)
		leader = getppid();
#endif
	for (int i = 0; i < 150 && !dpy; i++)
	{
		dpy = XOpenDisplay(NULL);
		if (!dpy)
			usleep(100000);
	}
	if (!dpy)
		errx(1, "private Xorg unavailable");
	wm = fork();
	if (wm < 0)
		err(1, "fork fvwm");
	if (!wm)
	{
		closefrom(3);
		execl("./fvwm3", "fvwm3", "-d", ":98",
			"-c", "DefaultFont xft:DejaVu Sans:size=10",
			"-c", "Style * TileCascadePlacement, ClickToFocus",
			"-c", "AddToFunc StartFunction I Echo seat-ready",
			(char *)NULL);
		_exit(1);
	}
	window = XCreateSimpleWindow(dpy, DefaultRootWindow(dpy), 40, 40,
		500, 320, 0, 0, 0xe138b0);
	XStoreName(dpy, window, "Seat continuity fixture");
	XSelectInput(dpy, window, KeyPressMask
#ifdef SEAT_INPUT
		| KeyReleaseMask | ButtonPressMask | ButtonReleaseMask |
		PointerMotionMask
#endif
		);
	XMapWindow(dpy, window);
	for (int i = 0; i < 150 && !framed(dpy, window); i++)
		usleep(50000);
	if (!framed(dpy, window))
		errx(1, "missing FVWM frame");
	XSetInputFocus(dpy, window, RevertToParent, CurrentTime);
	XSync(dpy, False);
#ifdef SEAT_INPUT
	input_opcode = input_setup(dpy);
#endif
	fprintf(stderr, "managed client ready\n");
	for (;;)
	{
		const char *name;
		bool received;

#ifdef SEAT_INPUT
		if (watching)
			received = input_next(dpy, window, input_opcode,
				&watched_events, &challenge);
		else
#endif
			received = read(3, &challenge, sizeof(challenge)) ==
				sizeof(challenge);
		if (!received)
			break;
		name = getlogin();

		if (!name || strcmp(name, "seat225") || getsid(0) != leader ||
			tcgetsid(4) != leader || getsid(wm) != leader ||
			(leader != getpid() && getppid() != leader) ||
			waitpid(wm, &status, WNOHANG) != 0)
			errx(1, "lost graphical session");
		if (!challenge)
		{
			if (kill(wm, SIGKILL) || waitpid(wm, &status, 0) != wm ||
				!WIFSIGNALED(status) || WTERMSIG(status) != SIGKILL)
				errx(1, "WM termination");
			fprintf(stderr, "FVWM killed and reaped\n");
		}
		else if (challenge == 1)
		{
#ifdef SEAT_INPUT
			if (return_trial && watching)
				errx(1, "positive input before watch ended");
			input_observe(dpy, window, input_opcode, true);
			if (return_trial)
			{
				watching = true;
				watched_events = 0;
				fprintf(stderr, "continuous input watch armed\n");
			}
#else
			XEvent event;
			int presses = 0;
			KeyCode key = XKeysymToKeycode(dpy, XK_Shift_L);

			if (!framed(dpy, window))
				errx(1, "lost original frame");
			XSync(dpy, False);
			while (presses < 64 && XCheckWindowEvent(dpy, window,
				KeyPressMask, &event))
				presses++;
			fprintf(stderr, "managed frame live, presses=%d\n",
				presses);
			/* Separate server-side control from emulated USB input. */
			XSetInputFocus(dpy, window, RevertToParent, CurrentTime);
			if (!key || !XTestFakeKeyEvent(dpy, key, True, 0) ||
				!XTestFakeKeyEvent(dpy, key, False, 0))
				errx(1, "synthetic key");
			XSync(dpy, False);
			if (!XCheckWindowEvent(dpy, window, KeyPressMask, &event)
				|| event.xkey.keycode != key)
				errx(1, "synthetic input missing");
			fprintf(stderr, "XTest control delivered\n");
#endif
		}
#ifdef SEAT_INPUT
		else if (challenge == 3)
			input_observe(dpy, window, input_opcode, false);
		else if (challenge == 4 && return_trial)
		{
			if (!watching)
				errx(1, "input watch not armed");
			/* Resume the server first. Include any events retained
			 * during the stop before inviting fresh desktop input. */
			input_observe(dpy, window, input_opcode, false);
			watching = false;
			fprintf(stderr, "continuous input watch ended\n");
		}
#endif
		else if (challenge == 2)
		{
			/* Force an observable new color only after sampling
			 * the server's unassisted return. */
			alternate = !alternate;
			XSetWindowBackground(dpy, window,
				alternate ? 0x35c1cf : 0xe138b0);
			XClearWindow(dpy, window);
			XSync(dpy, False);
		}
		if (write(3, &challenge, sizeof(challenge)) != sizeof(challenge))
			break;
	}
	return 1;
}
