/* This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2 of the License, or
 * (at your option) any later version.
 */
#include "config.h"
#include <X11/Xatom.h>
#include <X11/Xlib.h>
#include <X11/extensions/scrnsaver.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

/* One private display, one connection. No lock, input or power API. */
enum { MAX_ROOTS = 16, BUSY = 3, MAX_EVENTS = 1024 };

struct surface {
	Window root;
	unsigned int width, height;
	Pixmap fill;
};

static int x_error;
static XID failed_resource;

static int record_error(Display *dpy, XErrorEvent *error)
{
	(void)dpy;
	if (!x_error)
	{
		x_error = error->error_code;
		failed_resource = error->resourceid;
	}
	else
		x_error = -1;
	return 0;
}

/* An accidental-use guard, not authentication. The live-X harness
 * marks only the server it created and never passes an ambient DISPLAY. */
static bool trial_display(Display *dpy, const char *token)
{
	Atom marker = XInternAtom(dpy, "_FVWM_SAVER_TRIAL", True);
	Atom type;
	unsigned long count, rest;
	unsigned char *data = NULL;
	int format;
	bool matches;

	if (marker == None || strlen(token) != 32)
		return false;
	matches = XGetWindowProperty(dpy, DefaultRootWindow(dpy), marker,
		0, 8, False, XA_STRING, &type, &format, &count, &rest,
		&data) == Success && type == XA_STRING && format == 8 &&
		count == 32 && !rest && data && !memcmp(data, token, 32);
	if (data)
		XFree(data);
	return matches && !x_error;
}

static bool geometry(Display *dpy, Window root, unsigned int *width,
	unsigned int *height)
{
	Window parent;
	unsigned int border, depth;
	int x, y;

	return XGetGeometry(dpy, root, &parent, &x, &y, width, height,
		&border, &depth) && !x_error && *width && *height;
}

static bool prepare(Display *dpy, struct surface *s)
{
	XSetWindowAttributes attrs = {
		.background_pixmap = s->fill, .override_redirect = True
	};

	if (!geometry(dpy, s->root, &s->width, &s->height))
		return false;
	XScreenSaverSetAttributes(dpy, s->root, 0, 0, s->width, s->height,
		0, CopyFromParent, InputOutput, CopyFromParent,
		CWBackPixmap | CWOverrideRedirect, &attrs);
	/* A competitor can own a later screen. Closing the connection
	 * releases all our earlier claims without unsetting theirs. */
	XSync(dpy, False);
	return !x_error;
}

static bool reconcile(Display *dpy, struct surface *s)
{
	XScreenSaverInfo info;
	unsigned int width, height;

	if (!XScreenSaverQueryInfo(dpy, s->root, &info) || x_error ||
		!geometry(dpy, s->root, &width, &height))
		return false;
	if (info.state != ScreenSaverOn)
		return (width == s->width && height == s->height) ||
			prepare(dpy, s);
	if (info.kind != ScreenSaverExternal || info.window == None)
		return false;
	/* The saved attributes apply to the next mapping. Resize the
	 * current window directly and refresh those attributes on Off. */
	XMoveResizeWindow(dpy, info.window, 0, 0, width, height);
	XSync(dpy, False);
	if (x_error == BadWindow && failed_resource == info.window)
	{
		/* Wake may destroy the server-owned window after the query. */
		x_error = 0;
		return XScreenSaverQueryInfo(dpy, s->root, &info) &&
			!x_error && info.state != ScreenSaverOn &&
			prepare(dpy, s);
	}
	return !x_error;
}

static int run(Display *dpy)
{
	struct surface screens[MAX_ROOTS] = {0};
	int count = ScreenCount(dpy);
	int event_base, error_base, i;
	unsigned int events;

	if (count < 1 || count > MAX_ROOTS ||
		!XScreenSaverQueryExtension(dpy, &event_base, &error_base))
		return 1;
	for (i = 0; i < count; i++)
	{
		struct surface *s = &screens[i];
		XScreenSaverInfo info;
		XColor color = {.red = 0x1414, .green = 0x2121, .blue = 0x3030};
		GC gc;

		s->root = RootWindow(dpy, i);
		XSelectInput(dpy, s->root, StructureNotifyMask);
		XScreenSaverSelectInput(dpy, s->root,
			ScreenSaverNotifyMask | ScreenSaverCycleMask);
		if (!XScreenSaverQueryInfo(dpy, s->root, &info) || x_error ||
			!XAllocColor(dpy, DefaultColormap(dpy, i), &color))
			return 1;
		if (info.state == ScreenSaverOn)
			return BUSY;
		/* Supply the fill as a tile and request override explicitly.
		 * The server owns the window. Keep one pixel per screen until
		 * disconnect so the same tile is valid across remaps. */
		s->fill = XCreatePixmap(dpy, s->root, 1, 1, DefaultDepth(dpy, i));
		gc = XCreateGC(dpy, s->fill, 0, NULL);
		if (!gc)
			return 1;
		XSetForeground(dpy, gc, color.pixel);
		XFillRectangle(dpy, s->fill, gc, 0, 0, 1, 1);
		XFreeGC(dpy, gc);
		if (!prepare(dpy, s))
			return x_error == BadAccess ? BUSY : 1;
	}
	printf("ready roots=%d\n", count);
	for (events = 0; events < MAX_EVENTS; events++)
	{
		XEvent event;
		Window root;

		XNextEvent(dpy, &event);
		if (event.xany.send_event)
			continue;
		if (event.type == event_base + ScreenSaverNotify)
		{
			XScreenSaverNotifyEvent *notify =
				(XScreenSaverNotifyEvent *)&event;

			root = notify->root;
			printf("state=%d kind=%d forced=%d\n", notify->state,
				notify->kind, notify->forced);
		}
		else if (event.type == ConfigureNotify)
			root = event.xconfigure.window;
		else
			continue;
		for (i = 0; i < count && screens[i].root != root; i++)
			;
		if (i == count || !reconcile(dpy, &screens[i]))
			return 1;
	}
	return 1;
}

int main(int argc, char **argv)
{
	Display *dpy;
	int status;

	if (argc != 3 || getenv("DISPLAY") || argv[1][0] != ':' ||
		!argv[1][1] || strlen(argv[1]) > 6 ||
		strspn(argv[1] + 1, "0123456789") != strlen(argv[1] + 1))
		return 2;
	alarm(90);
	setvbuf(stdout, NULL, _IONBF, 0);
	dpy = XOpenDisplay(argv[1]);
	if (!dpy)
		return 1;
	XSetErrorHandler(record_error);
	status = trial_display(dpy, argv[2]) ? run(dpy) : 2;
	if (status)
		fprintf(stderr, "trial stopped status=%d error=%d\n",
			status, x_error);
	XCloseDisplay(dpy);
	return status;
}
