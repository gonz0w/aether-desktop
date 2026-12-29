/* This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License, version 2 or later.
 */
#include "config.h"
#include "form_shaping.h"

#if HAVE_FORM_SHAPING
#include <limits.h>

#include "libs/PictureBase.h"
#include "libs/flocale_font_types.h"
#include "libs/shaped_xft.h"
#include "libs/title_icon_run.h"
#include "FvwmForm.h"
#include "form_input.h"

static struct shaped_run *form_shaping_new(Display *display,
	FlocaleFont *font, FlocaleWinString *text)
{
	if (!text || text->len < 0 || text->flags.text_rotation ||
	    (text->flags.has_colorset && (!text->colorset ||
		text->colorset->fg_alpha_percent != 100)))
		return NULL;
	return shaped_run_new_xft(display, font, text->str, text->len);
}

static Bool form_shaping_color(Display *display, FlocaleWinString *text,
	XftColor *foreground)
{
	XGCValues values;
	XColor color;

	if (text->flags.has_colorset)
		color.pixel = text->colorset->fg;
	else
	{
		if (!text->gc || !XGetGCValues(display, text->gc,
			GCForeground, &values))
			return False;
		color.pixel = values.foreground;
	}
	if (!XQueryColor(display, Pcmap, &color))
		return False;
	*foreground = (XftColor){.pixel = color.pixel,
		.color = {color.red, color.green, color.blue, 0xffff}};
	return True;
}

Bool form_shaping_draw(Display *display, FlocaleFont *font,
	FlocaleWinString *text, XRectangle clip, const struct title_icon *icon,
	int available)
{
	struct shaped_run *run = NULL;
	XftDraw *draw = NULL;
	XftColor foreground;
	PangoLayout *layout;
	int width, advance, baseline, top;
	Bool result = False;

	if (!clip.width || !clip.height || available < 1 || available > 4096)
		return False;
	run = form_shaping_new(display, font, text);
	if (!run || !form_shaping_color(display, text, &foreground))
		goto done;
	layout = shaped_run_layout(run);
	pango_layout_get_pixel_size(layout, &width, NULL);
	advance = title_icon_width(icon, font, width, available);
	if (!shaped_run_mode(run, SHAPED_ELLIPSIS, available - advance))
		goto done;
	baseline = PANGO_PIXELS(pango_layout_get_baseline(layout));
	if (baseline < 0 || (baseline > 0 && text->y < INT_MIN + baseline) ||
	    (advance > 0 && text->x > INT_MAX - advance))
		goto done;
	top = text->y - baseline;
	/* Pango's Xft API multiplies these origins by PANGO_SCALE. */
	if (top < INT_MIN / PANGO_SCALE || top > INT_MAX / PANGO_SCALE ||
	    text->x < INT_MIN / PANGO_SCALE ||
	    text->x > INT_MAX / PANGO_SCALE - advance)
		goto done;
	/* Both callers clear the entire control interior even on a partial
	 * Expose. Repaint the same rectangle, as flocale_draw_string_clipped
	 * does, or an unrelated expose can erase the rest of the label. */
	draw = XftDrawCreate(display, text->win, Pvisual, Pcmap);
	if (!draw || !XftDrawSetClipRectangles(draw, 0, 0, &clip, 1))
		goto done;
	/* All fallible preparation precedes the first paint. The temporary run
	 * borrows no font/scale generation beyond this dispatch. */
	if (advance)
		title_icon_paint(display, icon, text, clip);
	shaped_run_draw(run, draw, &foreground, text->x + advance, top);
	result = True;
done:
	if (draw)
		XftDrawDestroy(draw);
	shaped_run_free(run);
	return result;
}

/* Editable controls retain their literal value and scalar public caret. The
 * temporary full layout provides paint, hit and visual motion geometry. */
static struct shaped_run *form_shaping_input_new(Item *item,
	FlocaleWinString *text, int *width)
{
	struct shaped_run *run;

	*width = 0;
	if (!item || item->type != I_INPUT || !form_input_graphemes() ||
	    !item->header.dt_ptr || !item->header.dt_ptr->dt_Fstr ||
	    !item->header.dt_ptr->dt_Ffont || item->input.size < 0)
		return NULL;
	*text = *item->header.dt_ptr->dt_Fstr;
	text->str = item->input.value;
	text->len = item->input.size;
	text->win = item->header.win;
	text->gc = item->header.dt_ptr->dt_item_GC;
	text->x = BOX_SPC + TEXT_SPC;
	text->y = BOX_SPC + TEXT_SPC +
		item->header.dt_ptr->dt_Ffont->ascent;
	text->flags.has_colorset = itemcolorset >= 0;
	if (itemcolorset >= 0)
		text->colorset = GetColorset(itemcolorset);
	run = form_shaping_new(dpy, item->header.dt_ptr->dt_Ffont, text);
	if (!run)
		return NULL;
	shaped_run_single_line(run);
	pango_layout_get_pixel_size(shaped_run_layout(run), width, NULL);
	/* The shared hit API deliberately bounds actual-pixel coordinates. */
	if (*width > 32767 ||
	    shaped_run_scalars(run) != (size_t)item->input.n)
	{
		shaped_run_free(run);
		return NULL;
	}
	return run;
}

static unsigned long form_shaping_input_hash(Item *item)
{
	unsigned long hash = 2166136261UL;

	for (int i = 0; i < item->input.size; i++)
		hash = (hash ^ (unsigned char)item->input.value[i]) * 16777619UL;
	return hash;
}

static int form_shaping_index(Item *item, int scalar)
{
	return item->input.shaping_affinity &&
		item->input.shaping_scalar == scalar &&
		item->input.shaping_hash == form_shaping_input_hash(item) ?
		item->input.shaping_index : -1;
}

static void form_shaping_input_remember(Item *item,
	struct shaped_position position, int scalar)
{
	item->input.shaping_index = position.byte_index;
	item->input.shaping_trailing = position.trailing_chars;
	item->input.shaping_scalar = scalar;
	item->input.shaping_hash = form_shaping_input_hash(item);
	item->input.shaping_affinity = true;
}

Bool form_shaping_input_draw(Item *item, XRectangle clip, Bool caret)
{
	FlocaleWinString text;
	FlocaleFont *font = item->header.dt_ptr->dt_Ffont;
	struct shaped_run *run;
	struct shaped_position position;
	PangoRectangle strong, weak;
	form_caret_rectangle rectangle;
	XftColor foreground;
	XftDraw *draw = NULL;
	int width, available, scalar, line, line_x, cursor, scroll, top;
	Bool result = False;

	run = form_shaping_input_new(item, &text, &width);
	if (!run)
		goto done;
	scalar = item == CF.cur_input ? CF.rel_cursor :
		item->input.shaping_painted ? item->input.shaping_scalar : 0;
	if (!clip.width || !clip.height ||
	    !form_caret_geometry(0, item->header.size_x, item->header.size_y,
		BOX_SPC, CF.ui_metrics.stroke, &rectangle) ||
	    !shaped_xft_position(run, scalar, form_shaping_index(item, scalar),
		item->input.shaping_trailing, &position) ||
	    !shaped_run_cursor(run, position, &strong, &weak, &line, &line_x) ||
	    !form_shaping_color(dpy, &text, &foreground))
		goto done;
	available = item->header.size_x - 2 * BOX_SPC - TEXT_SPC + 1 -
		rectangle.width;
	if (available < 1 || available > 4096)
		goto done;
	cursor = PANGO_PIXELS(strong.x);
	scroll = item->input.shaping_scroll;
	if (item == CF.cur_input)
	{
		if (scroll > cursor)
			scroll = cursor;
		else if (scroll < cursor - available)
			scroll = cursor - available;
	}
	if (scroll > width - available)
		scroll = width - available;
	if (scroll < 0)
		scroll = 0;
	top = text.y - PANGO_PIXELS(pango_layout_get_baseline(
		shaped_run_layout(run)));
	draw = XftDrawCreate(dpy, text.win, Pvisual, Pcmap);
	if (!draw || !XftDrawSetClipRectangles(draw, 0, 0, &clip, 1))
		goto done;
	shaped_run_draw(run, draw, &foreground, text.x - scroll, top);
	if (caret)
		form_draw_caret(item, text.x + cursor - scroll - 1);
	item->input.shaping_scroll = scroll;
	item->input.shaping_generation = font->generation;
	item->input.shaping_scale = font->scale_quarters;
	item->input.shaping_width = item->header.size_x;
	item->input.shaping_painted = true;
	form_shaping_input_remember(item, position, scalar);
	item->input.left = 0;
	if (item == CF.cur_input)
		CF.abs_cursor = CF.rel_cursor;
	result = True;
done:
	if (!result)
		item->input.shaping_painted = item->input.shaping_affinity = false;
	if (draw)
		XftDrawDestroy(draw);
	shaped_run_free(run);
	return result;
}

Bool form_shaping_input_click(Item *item, int x)
{
	FlocaleWinString text;
	FlocaleFont *font;
	struct shaped_run *run;
	struct shaped_position position;
	int width, height, scalar;
	Bool result = False;

	if (!item || !item->input.shaping_painted)
		return False;
	run = form_shaping_input_new(item, &text, &width);
	if (!run)
		return False;
	font = item->header.dt_ptr->dt_Ffont;
	if (item->input.shaping_hash != form_shaping_input_hash(item) ||
	    item->input.shaping_generation != font->generation ||
	    item->input.shaping_scale != (int)font->scale_quarters ||
	    item->input.shaping_width != item->header.size_x)
		goto done;
	x = x - text.x + item->input.shaping_scroll;
	if (x < 0)
		x = 0;
	else if (x > width)
		x = width;
	pango_layout_get_pixel_size(shaped_run_layout(run), NULL, &height);
	if (!shaped_run_hit(run, x, height / 2, &position) ||
	    !shaped_xft_boundary(run, position.byte_offset, &scalar))
		goto done;
	form_shaping_input_remember(item, position, scalar);
	CF.rel_cursor = CF.abs_cursor = scalar;
	item->input.left = 0;
	result = True;
done:
	shaped_run_free(run);
	return result;
}

Bool form_shaping_input_move(Item *item, int direction)
{
	FlocaleWinString text;
	struct shaped_run *run;
	struct shaped_position next;
	int width, scalar;
	Bool result = False;

	/* Large or otherwise unsupported viewports use logical editing
	 * consistently with their fallback paint and pointer handling. */
	if (!item || item != CF.cur_input || !item->input.shaping_painted ||
	    (direction != -1 && direction != 1))
		return False;
	run = form_shaping_input_new(item, &text, &width);
	if (!run)
		return False;
	scalar = CF.rel_cursor;
	if (!shaped_xft_move(run, direction, form_shaping_index(item, scalar),
	    item->input.shaping_trailing, &scalar, &next))
		goto done;
	if (next.edge)
	{
		result = True;
		goto done;
	}
	CF.rel_cursor = CF.abs_cursor = scalar;
	item->input.left = 0;
	form_shaping_input_remember(item, next, scalar);
	result = True;
done:
	shaped_run_free(run);
	return result;
}

#else
Bool form_shaping_draw(Display *display, FlocaleFont *font,
	FlocaleWinString *text, XRectangle clip, const struct title_icon *icon,
	int available)
{
	(void)display;
	(void)font;
	(void)text;
	(void)clip;
	(void)icon;
	(void)available;
	return False;
}

Bool form_shaping_input_draw(union _item *item, XRectangle clip, Bool caret)
{
	(void)item;
	(void)clip;
	(void)caret;
	return False;
}

Bool form_shaping_input_click(union _item *item, int x)
{
	(void)item;
	(void)x;
	return False;
}

Bool form_shaping_input_move(union _item *item, int direction)
{
	(void)item;
	(void)direction;
	return False;
}
#endif
