/* This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2, or any later version.
 */
#include "config.h"

#if defined(CHECK_XT)
#include <X11/Intrinsic.h>
#include <X11/SM/SMlib.h>
#elif defined(CHECK_XFT)
#include <X11/Xft/Xft.h>
#else
#include <X11/XKBlib.h>
#include <X11/Xcursor/Xcursor.h>
#include <X11/extensions/Xfixes.h>
#include <X11/extensions/Xrandr.h>
#include <X11/extensions/shape.h>
#ifdef CHECK_COMBINED
#include <X11/Xft/Xft.h>
#endif
#endif

/* Separate consumers keep the loader budget visible for each API family.
 * These link checks never run on the build machine. */
int main(void)
{
#if defined(CHECK_XT)
	int (*volatile ice_number)(IceConn) = IceConnectionNumber;
	int (*volatile sm_version)(SmcConn) = SmcProtocolVersion;

	XtToolkitInitialize();
	return !ice_number || !sm_version;
#elif defined(CHECK_XFT)
	return XftInit(NULL) ? 0 : 1;
#else
	Display *dpy = XOpenDisplay(NULL);
	XRRMonitorInfo *monitors;
	int event, error;
#ifdef CHECK_COMBINED
	XftFont *font;
#endif

	if (!dpy)
		return 1;
#ifdef CHECK_COMBINED
	font = XftFontOpenName(dpy, DefaultScreen(dpy), "sans");

	if (font)
		XftFontClose(dpy, font);
#endif
	XkbKeycodeToKeysym(dpy, 10, 0, 0);
	monitors = XRRGetMonitors(dpy, DefaultRootWindow(dpy), True, &event);
	if (monitors)
		XRRFreeMonitors(monitors);
	XShapeQueryExtension(dpy, &event, &error);
	XFixesQueryExtension(dpy, &event, &error);
	XRenderQueryExtension(dpy, &event, &error);
	XcursorGetDefaultSize(dpy);
	return XCloseDisplay(dpy);
#endif
}
