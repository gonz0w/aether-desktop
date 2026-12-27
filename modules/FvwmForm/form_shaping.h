#ifndef FVWM_FORM_SHAPING_H
#define FVWM_FORM_SHAPING_H

#include "libs/Flocale.h"

struct title_icon;
union _item;

/* A successful draw consumes no text and changes no geometry. Failure leaves
 * the drawable untouched so the caller can use the complete legacy path. */
Bool form_shaping_draw(Display *display, FlocaleFont *font,
	FlocaleWinString *text, XRectangle clip, const struct title_icon *icon,
	int available);

/* Input operations keep public carets in scalar offsets. The layout is owned
 * only for this call; the Item stores pixel scroll and validated affinity. */
Bool form_shaping_input_draw(union _item *item, XRectangle clip, Bool caret);
Bool form_shaping_input_click(union _item *item, int x);
Bool form_shaping_input_move(union _item *item, int direction);

#endif
