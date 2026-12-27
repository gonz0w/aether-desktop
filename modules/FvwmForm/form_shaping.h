#ifndef FVWM_FORM_SHAPING_H
#define FVWM_FORM_SHAPING_H

#include "libs/Flocale.h"

struct title_icon;

/* A successful draw consumes no text and changes no geometry. Failure leaves
 * the drawable untouched so the caller can use the complete legacy path. */
Bool form_shaping_draw(Display *display, FlocaleFont *font,
	FlocaleWinString *text, XRectangle clip, const struct title_icon *icon,
	int available);

#endif
