/* This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License, version 2 or later.
 */
#include "config.h"
#include "form_shaping.h"

#if HAVE_FORM_SHAPING
#include <limits.h>
#include <pango/pangofc-fontmap.h>

#include "libs/FlocaleCharset.h"
#include "libs/PictureBase.h"
#include "libs/flocale_font_types.h"
/* Pango sets the same Xft compatibility guard with an empty value. */
#undef _XFT_NO_COMPAT_
#include "libs/shaped_run.h"
#include "libs/title_icon_run.h"
#include "libs/text_grapheme.h"
#include "FvwmForm.h"
#include "form_input.h"

static struct shaped_run *form_shaping_new(Display *display,
	FlocaleFont *font, FlocaleWinString *text)
{
	PangoFontMap *map;
	PangoContext *context;
	PangoFontDescription *description;
	struct shaped_run *run;
	FcMatrix *matrix;
	double pixel_size;

	if (!display || !font || !text || !text->str || text->len < 0 ||
	    text->len > SHAPED_RUN_LIMIT || !font->fftf.fftfont[0] ||
	    font->shadow_size || text->flags.text_rotation ||
	    !FLC_ENCODING_TYPE_IS_UTF_8(FlocaleCharsetGetLocaleCharset()) ||
	    (font->str_fc && !FLC_ENCODING_TYPE_IS_UTF_8(font->str_fc)) ||
	    (text->flags.has_colorset && (!text->colorset ||
		text->colorset->fg_alpha_percent != 100)) ||
	    !shaped_run_valid((const unsigned char *)text->str, text->len))
		return NULL;
	if (FcPatternGetMatrix(font->fftf.fftfont[0]->pattern, FC_MATRIX, 0,
		&matrix) == FcResultMatch &&
	    (matrix->xx != 1 || matrix->xy != 0 ||
		matrix->yx != 0 || matrix->yy != 1))
		return NULL;
	if (FcPatternGetDouble(font->fftf.fftfont[0]->pattern, FC_PIXEL_SIZE, 0,
		&pixel_size) != FcResultMatch ||
	    !(pixel_size >= 8 && pixel_size <= 48))
		return NULL;
	description = pango_fc_font_description_from_pattern(
		font->fftf.fftfont[0]->pattern, TRUE);
	map = pango_xft_get_font_map(display, DefaultScreen(display));
	if (!description || !map)
	{
		if (description)
			pango_font_description_free(description);
		return NULL;
	}
	/* The resolved pixel size already contains Form's monitor scale. */
	pango_font_description_set_absolute_size(description,
		pixel_size * PANGO_SCALE);
	context = pango_font_map_create_context(map);
	run = context ? shaped_run_new_description(context, description,
		(const unsigned char *)text->str, text->len) : NULL;
	if (context)
		g_object_unref(context);
	pango_font_description_free(description);
	return run;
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

static Bool form_shaping_input_boundary(Item *item, struct shaped_run *run,
	size_t byte, int *scalar)
{
	text_grapheme_positions positions;

	*scalar = 0;
	if (!shaped_run_boundary(run, byte))
		return False;
	*scalar = (int)g_utf8_pointer_to_offset(item->input.value,
		item->input.value + byte);
	return text_grapheme_locate(item->input.value, item->input.size,
		*scalar, &positions) == TEXT_GRAPHEME_OK &&
		positions.floor.byte == byte && positions.ceiling.byte == byte;
}

static Bool form_shaping_input_position(Item *item, struct shaped_run *run,
	int scalar, struct shaped_position *position)
{
	text_grapheme_positions positions;
	size_t byte;

	if (scalar < 0 || scalar > item->input.n ||
	    text_grapheme_locate(item->input.value, item->input.size,
		scalar, &positions) != TEXT_GRAPHEME_OK)
		return False;
	/* Assistive clients may place an interior scalar caret. Paint its strong
	 * leading edge without changing the public scalar until a native action. */
	byte = positions.floor.byte;
	if (!shaped_run_position(run, byte, position))
		return False;
	if (positions.floor.scalar == (size_t)scalar &&
	    item->input.shaping_affinity && item->input.shaping_scalar == scalar &&
	    item->input.shaping_hash == form_shaping_input_hash(item))
	{
		struct shaped_position retained = *position;
		PangoRectangle strong, weak;
		int line, line_x;

		retained.byte_index = item->input.shaping_index;
		retained.trailing_chars = item->input.shaping_trailing;
		if (shaped_run_cursor(run, retained, &strong, &weak, &line,
			&line_x))
			*position = retained;
	}
	return True;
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
	    !form_shaping_input_position(item, run, scalar, &position) ||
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
	    !form_shaping_input_boundary(item, run, position.byte_offset, &scalar))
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
	struct shaped_position position, next;
	text_grapheme_positions boundaries;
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
	if (CF.rel_cursor < 0 ||
	    text_grapheme_locate(item->input.value, item->input.size,
		CF.rel_cursor, &boundaries) != TEXT_GRAPHEME_OK)
		goto done;
	/* Keep the existing first move out of an assistive interior caret. */
	if (boundaries.floor.scalar != boundaries.ceiling.scalar)
	{
		scalar = direction < 0 ? boundaries.floor.scalar :
			boundaries.ceiling.scalar;
		if (!form_shaping_input_position(item, run, scalar, &next))
			goto done;
	}
	else
	{
		if (!form_shaping_input_position(item, run, CF.rel_cursor, &position))
			goto done;
		/* Pango and libgrapheme have independent Unicode versions. Skip
		 * Pango stops that would split an admitted grapheme. */
		for (int i = 0; i <= item->input.n; i++)
		{
			if (!shaped_run_move(run, position, direction, &next))
				goto done;
			if (next.edge)
			{
				result = True;
				goto done;
			}
			if (form_shaping_input_boundary(item, run, next.byte_offset,
				&scalar))
				break;
			position = next;
			if (i == item->input.n)
				goto done;
		}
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
