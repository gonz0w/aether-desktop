#ifndef FVWMLIB_TITLE_ICON_RUN_H
#define FVWMLIB_TITLE_ICON_RUN_H

#include "Flocale.h"

struct title_icon;

struct title_icon *title_icon_create(const char *token);
/* Resolve into an independent owner. An unavailable font retains the
 * request with zero width, so a later scale or font change can retry. */
struct title_icon *title_icon_resolve(Display *dpy, const char *module,
	const struct title_icon *source, FlocaleFont *label);
void title_icon_destroy(Display *dpy, struct title_icon *icon);
Bool title_icon_ready(const struct title_icon *icon);
int title_icon_width(const struct title_icon *icon, FlocaleFont *label,
	int width, int available);
void title_icon_paint(Display *dpy, const struct title_icon *icon,
	FlocaleWinString *text, XRectangle clip);

#endif
