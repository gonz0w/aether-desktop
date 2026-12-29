#ifndef FVWMSCRIPT_WIDGETS_SCRIPT_SHAPING_H
#define FVWMSCRIPT_WIDGETS_SCRIPT_SHAPING_H

#include "../types.h"

#if HAVE_SCRIPT_SHAPING
/* Failure leaves the complete legacy path available. */
Bool script_shaping_draw(struct XObj *xobj);
Bool script_shaping_pointer(struct XObj *xobj, int x, int *scalar);
Bool script_shaping_move(struct XObj *xobj, int direction, int *scalar);
/* Native edits expand an interior scalar/selection to complete graphemes. */
int script_shaping_after_edit(struct XObj *xobj, int byte);
Bool script_shaping_edit_range(struct XObj *xobj, int *first, int *last);
Bool script_shaping_delete(struct XObj *xobj, Bool backward,
	int *first, int *last);

#else
#define script_shaping_draw(xobj) False
#define script_shaping_pointer(xobj, x, scalar) False
#define script_shaping_move(xobj, direction, scalar) False
#define script_shaping_after_edit(xobj, byte) (byte)
#define script_shaping_edit_range(xobj, first, last) False
#define script_shaping_delete(xobj, backward, first, last) False
#endif

#endif
