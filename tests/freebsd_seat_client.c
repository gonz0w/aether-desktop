/* This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2 of the License, or
 * (at your option) any later version.
 */
#include "config.h"
#include <sys/wait.h>
#include <X11/Xlib.h>
#include <X11/extensions/XTest.h>
#include <X11/keysym.h>
#include <err.h>
#include <signal.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <termios.h>
#include <unistd.h>

/* The session leader owns the canary and reaps the real WM. Never
 * wait on X while the server is switched away from its terminal. */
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

int main(int argc, char **argv)
{
	Display *dpy = NULL;
	Window window;
	pid_t wm;
	int status;
	bool alternate = false;
	unsigned int challenge;

	if (argc != 2 || strcmp(argv[1], "--disposable") || !geteuid() ||
		!getenv("DISPLAY") || strcmp(getenv("DISPLAY"), ":98"))
		return 2;
	alarm(150);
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
	XSelectInput(dpy, window, KeyPressMask);
	XMapWindow(dpy, window);
	for (int i = 0; i < 150 && !framed(dpy, window); i++)
		usleep(50000);
	if (!framed(dpy, window))
		errx(1, "missing FVWM frame");
	XSetInputFocus(dpy, window, RevertToParent, CurrentTime);
	XSync(dpy, False);
	fprintf(stderr, "managed client ready\n");
	while (read(3, &challenge, sizeof(challenge)) == sizeof(challenge))
	{
		const char *name = getlogin();

		if (!name || strcmp(name, "seat225") || getsid(0) != getpid() ||
			tcgetsid(4) != getpid() || getsid(wm) != getpid() ||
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
		}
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
