#ifndef FVWM_SHAPED_XFT_H
#define FVWM_SHAPED_XFT_H

#include "Flocale.h"
/* Pango sets the same Xft compatibility guard with an empty value. */
#undef _XFT_NO_COMPAT_
#include "shaped_run.h"

/* Borrow the font and literal bytes. NULL selects the caller's legacy path. */
struct shaped_run *shaped_run_new_xft(Display *display, FlocaleFont *font,
	const char *text, size_t length);

/* Public offsets count scalars. A negative index discards old affinity. */
bool shaped_xft_position(struct shaped_run *run, int scalar,
	int index, int trailing, struct shaped_position *position);
bool shaped_xft_boundary(struct shaped_run *run, size_t byte, int *scalar);
/* At a visual edge, return success with the original scalar unchanged. */
bool shaped_xft_move(struct shaped_run *run, int direction, int index,
	int trailing, int *scalar, struct shaped_position *next);

#endif
