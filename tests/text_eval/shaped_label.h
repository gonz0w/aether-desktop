#ifndef FVWM_EVAL_SHAPED_LABEL_H
#define FVWM_EVAL_SHAPED_LABEL_H

#include "libs/shaped_run.h"

struct shaped_label;

struct shaped_label_metrics
{
	int label_width, label_height;
	int icon_width, advance, total_width;
	bool icon_visible;
};

/* The label borrows run until free. The icon never enters its text or edits.
 * pixel_size is an actual pixel size, in the run's supported range. */
struct shaped_label *shaped_label_new(PangoContext *context,
	struct shaped_run *run, const char *icon_token, int pixel_size);
void shaped_label_free(struct shaped_label *label);
/* Call after edits, layout mode changes, font changes or scale changes.
 * Suppressed icons leave the label layout and bytes untouched. */
bool shaped_label_measure(struct shaped_label *label, int available,
	struct shaped_label_metrics *metrics);
/* x/y are the composition origin. Text paints at x+advance, y.
 * The caller owns the drawable clip. Stale measurements refuse both calls. */
bool shaped_label_draw(struct shaped_label *label, XftDraw *draw,
	XftColor *color, int x, int y);
/* Icon/gap hits select byte zero with inside=false.
 * Text hits use the retained layout after removing the icon advance. */
bool shaped_label_hit(struct shaped_label *label, int x, int y,
	struct shaped_position *position);

#endif
