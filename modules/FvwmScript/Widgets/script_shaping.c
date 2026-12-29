/* This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License, version 2 or later.
 */
#include "config.h"
#include "script_shaping.h"

#if HAVE_SCRIPT_SHAPING
#include <limits.h>
#include <langinfo.h>
#include <strings.h>

#include "libs/flocale_font_types.h"
#include "libs/PictureBase.h"
#include "libs/shaped_xft.h"
#include "libs/text_grapheme.h"
#include "Tools.h"

static unsigned long script_shaping_hash(struct XObj *xobj)
{
	unsigned long hash = 2166136261UL;
	const unsigned char *text = (const unsigned char *)xobj->title;

	for (size_t i = 0; i < SHAPED_RUN_LIMIT && *text; i++)
		hash = (hash ^ *text++) * 16777619UL;
	return hash;
}

static struct shaped_run *script_shaping_new(struct XObj *xobj, int *width)
{
	struct shaped_run *run;
	const char *codeset = nl_langinfo(CODESET);

	*width = 0;
	if (!codeset || (strcasecmp(codeset, "UTF-8") != 0 &&
	    strcasecmp(codeset, "UTF8") != 0) ||
	    !xobj || !xobj->title || !xobj->Ffont ||
	    !text_grapheme_available() || xobj->width < 11 ||
	    xobj->width > 4096 || xobj->height < 8 || xobj->height > 4096 ||
	    (xobj->colorset >= 0 &&
		GetColorset(xobj->colorset)->fg_alpha_percent != 100))
		return NULL;
	run = shaped_run_new_xft(dpy, xobj->Ffont, xobj->title,
		strnlen(xobj->title, SHAPED_RUN_LIMIT + 1));
	if (!run)
		return NULL;
	shaped_run_single_line(run);
	pango_layout_get_pixel_size(shaped_run_layout(run), width, NULL);
	if (*width > 32767 || shaped_run_scalars(run) !=
	    (size_t)getCharOffsetBoundsCheck(xobj->Ffont, xobj->title, INT_MAX))
	{
		shaped_run_free(run);
		return NULL;
	}
	return run;
}

static Bool script_shaping_current(struct XObj *xobj)
{
	return xobj->text_shaping.painted && xobj->Ffont && xobj->title &&
		strnlen(xobj->title, SHAPED_RUN_LIMIT + 1) <= SHAPED_RUN_LIMIT &&
		xobj->text_shaping.hash == script_shaping_hash(xobj) &&
		xobj->text_shaping.generation == xobj->Ffont->generation &&
		xobj->text_shaping.scale == xobj->Ffont->scale_quarters &&
		xobj->text_shaping.width == xobj->width &&
		xobj->text_shaping.revision == xobj->resource_revision;
}

static int script_shaping_index(struct XObj *xobj, int scalar)
{
	return xobj->text_shaping.affinity &&
		xobj->text_shaping.scalar == scalar &&
		script_shaping_current(xobj) ? xobj->text_shaping.index : -1;
}

static Bool script_shaping_position(struct XObj *xobj,
	struct shaped_run *run, int scalar, struct shaped_position *position)
{
	return shaped_xft_position(run, scalar,
		script_shaping_index(xobj, scalar), xobj->text_shaping.trailing,
		position);
}

static void script_shaping_remember(struct XObj *xobj,
	struct shaped_position position, int scalar)
{
	xobj->text_shaping.index = position.byte_index;
	xobj->text_shaping.trailing = position.trailing_chars;
	xobj->text_shaping.scalar = scalar;
	xobj->text_shaping.affinity = true;
}

Bool script_shaping_draw(struct XObj *xobj)
{
	struct shaped_run *run;
	struct shaped_position position;
	PangoRectangle strong, weak;
	PangoLayoutLine *layout_line;
	XftDraw *draw = NULL;
	XftColor foreground;
	XColor color;
	XRectangle clip;
	XSegment segments[2];
	int width, available, line, line_x, cursor, scroll, top;
	int first, last, *ranges = NULL, count = 0;
	Bool result = False;

	run = script_shaping_new(xobj, &width);
	if (!run)
		goto done;
	if (!script_shaping_position(xobj, run, xobj->value, &position) ||
	    !shaped_run_cursor(run, position, &strong, &weak, &line, &line_x))
		goto done;
	available = xobj->width - 11;
	cursor = PANGO_PIXELS(strong.x);
	scroll = xobj->text_shaping.scroll;
	/* A script can still request a logical viewport origin through MaxValue.
	 * Native visual scrolling has its own pixel offset for mixed bidi text. */
	if (!script_shaping_current(xobj) ||
	    xobj->text_shaping.maximum != xobj->value3)
	{
		struct shaped_position origin;
		PangoRectangle origin_strong, origin_weak;

		if (!script_shaping_position(xobj, run, xobj->value3, &origin) ||
		    !shaped_run_cursor(run, origin, &origin_strong, &origin_weak,
			&line, &line_x))
			goto done;
		scroll = PANGO_PIXELS(origin_strong.x);
	}
	if (scroll > cursor)
		scroll = cursor;
	else if (scroll < cursor - available)
		scroll = cursor - available;
	if (scroll > width - available)
		scroll = width - available;
	if (scroll < 0)
		scroll = 0;
	top = xobj->Ffont->ascent + 5 - PANGO_PIXELS(
		pango_layout_get_baseline(shaped_run_layout(run)));
	if (top < INT_MIN / PANGO_SCALE || top > INT_MAX / PANGO_SCALE)
		goto done;
	first = getByteOffsetBoundsCheck(xobj->Ffont, xobj->title, xobj->value);
	last = getByteOffsetBoundsCheck(xobj->Ffont, xobj->title, xobj->value2);
	if (first > last)
	{
		int swap = first;
		first = last;
		last = swap;
	}
	layout_line = pango_layout_get_line_readonly(shaped_run_layout(run), 0);
	if (!layout_line)
		goto done;
	if (first != last)
		pango_layout_line_get_x_ranges(layout_line, first, last, &ranges,
			&count);
	color.pixel = xobj->TabColor[fore];
	if (!XQueryColor(dpy, Pcmap, &color))
		goto done;
	foreground = (XftColor){.pixel = color.pixel,
		.color = {color.red, color.green, color.blue, 0xffff}};
	clip = (XRectangle){2, 2, xobj->width - 4, xobj->height - 4};
	draw = XftDrawCreate(dpy, xobj->win, Pvisual, Pcmap);
	if (!draw || !XftDrawSetClipRectangles(draw, 0, 0, &clip, 1))
		goto done;
	/* Prepare all fallible state before clearing the full interior. */
	DrawReliefRect(0, 0, xobj->width, xobj->height, xobj, shad, hili);
	XClearArea(dpy, xobj->win, 2, 2, xobj->width - 4, xobj->height - 4,
		False);
	shaped_run_draw(run, draw, &foreground, 5 - scroll, top);
	XSetFunction(dpy, xobj->gc, GXinvert);
	for (int i = 0; i < count; i++)
	{
		int left = 5 - scroll + PANGO_PIXELS(ranges[2 * i]);
		int right = 5 - scroll + PANGO_PIXELS(ranges[2 * i + 1]);
		int height = xobj->Ffont->height - 2;

		if (left < 2)
			left = 2;
		if (right > xobj->width - 2)
			right = xobj->width - 2;
		if (height > xobj->height - 9)
			height = xobj->height - 9;
		if (right > left && height > 0)
			XFillRectangle(dpy, xobj->win, xobj->gc, left, 7,
				right - left, height);
	}
	XSetFunction(dpy, xobj->gc, GXcopy);
	cursor += 5 - scroll;
	segments[0] = (XSegment){cursor, xobj->Ffont->ascent + 5,
		cursor - 2, xobj->Ffont->ascent + 7};
	segments[1] = (XSegment){cursor, xobj->Ffont->ascent + 5,
		cursor + 2, xobj->Ffont->ascent + 7};
	XSetForeground(dpy, xobj->gc, xobj->TabColor[fore]);
	XDrawSegments(dpy, xobj->win, xobj->gc, segments, 2);
	xobj->text_shaping.scroll = scroll;
	xobj->text_shaping.hash = script_shaping_hash(xobj);
	xobj->text_shaping.generation = xobj->Ffont->generation;
	xobj->text_shaping.scale = xobj->Ffont->scale_quarters;
	xobj->text_shaping.width = xobj->width;
	xobj->text_shaping.maximum = xobj->value3;
	xobj->text_shaping.revision = xobj->resource_revision;
	xobj->text_shaping.painted = true;
	script_shaping_remember(xobj, position, xobj->value);
	result = True;
done:
	if (!result && xobj)
		xobj->text_shaping.painted = xobj->text_shaping.affinity = false;
	if (draw)
		XftDrawDestroy(draw);
	g_free(ranges);
	shaped_run_free(run);
	return result;
}

Bool script_shaping_pointer(struct XObj *xobj, int x, int *scalar)
{
	struct shaped_run *run;
	struct shaped_position position;
	int width, height;
	Bool result = False;

	*scalar = 0;
	if (!script_shaping_current(xobj))
		return False;
	run = script_shaping_new(xobj, &width);
	if (!run)
		return False;
	x = x - 5 + xobj->text_shaping.scroll;
	if (x < 0)
		x = 0;
	else if (x > width)
		x = width;
	pango_layout_get_pixel_size(shaped_run_layout(run), NULL, &height);
	if (shaped_run_hit(run, x, height / 2, &position))
	{
		text_grapheme_positions boundaries;

		*scalar = (int)g_utf8_pointer_to_offset(xobj->title,
			xobj->title + position.byte_offset);
		if (text_grapheme_locate(xobj->title, strlen(xobj->title),
		    *scalar, &boundaries) != TEXT_GRAPHEME_OK)
			goto done;
		if (boundaries.floor.scalar != boundaries.ceiling.scalar)
		{
			/* The two libraries may disagree on a Unicode boundary.
			 * Keep the native caret on a whole admitted grapheme. */
			*scalar = position.trailing_chars ? boundaries.ceiling.scalar :
				boundaries.floor.scalar;
			if (!script_shaping_position(xobj, run, *scalar, &position))
				goto done;
		}
		script_shaping_remember(xobj, position, *scalar);
		result = True;
	}
done:
	shaped_run_free(run);
	return result;
}

Bool script_shaping_move(struct XObj *xobj, int direction, int *scalar)
{
	struct shaped_run *run;
	struct shaped_position next;
	int width;
	Bool result;

	*scalar = xobj->value;
	if (!script_shaping_current(xobj))
		return False;
	run = script_shaping_new(xobj, &width);
	if (!run)
		return False;
	result = shaped_xft_move(run, direction,
		script_shaping_index(xobj, *scalar), xobj->text_shaping.trailing,
		scalar, &next);
	if (result && !next.edge)
		script_shaping_remember(xobj, next, *scalar);
	shaped_run_free(run);
	return result;
}

/* Removing text can join adjacent scalars into one grapheme. Keep its
 * bytes intact and move the native caret to the next valid boundary. */
int script_shaping_after_edit(struct XObj *xobj, int byte)
{
	text_grapheme_positions positions;
	size_t length = strnlen(xobj->title, SHAPED_RUN_LIMIT + 1);

	if (byte < 0 || (size_t)byte > length || length > SHAPED_RUN_LIMIT ||
	    !shaped_run_valid((const unsigned char *)xobj->title, length))
		return byte;
	if (text_grapheme_locate(xobj->title, length,
	    getCharOffsetBoundsCheck(xobj->Ffont, xobj->title, byte),
	    &positions) != TEXT_GRAPHEME_OK)
		return byte;
	return (int)positions.ceiling.byte;
}

Bool script_shaping_edit_range(struct XObj *xobj, int *first, int *last)
{
	struct shaped_run *run;
	text_grapheme_positions start, end;
	int width;
	Bool result = False;

	run = script_shaping_new(xobj, &width);
	if (!run)
		return False;
	if (text_grapheme_locate(xobj->title, strlen(xobj->title),
	    getCharOffsetBoundsCheck(xobj->Ffont, xobj->title, *first),
	    &start) == TEXT_GRAPHEME_OK &&
	    text_grapheme_locate(xobj->title, strlen(xobj->title),
	    getCharOffsetBoundsCheck(xobj->Ffont, xobj->title, *last),
	    &end) == TEXT_GRAPHEME_OK)
	{
		if (*first == *last)
			*first = *last = start.floor.byte;
		else
		{
			*first = start.floor.byte;
			*last = end.ceiling.byte;
		}
		result = True;
	}
	shaped_run_free(run);
	return result;
}

Bool script_shaping_delete(struct XObj *xobj, Bool backward,
	int *first, int *last)
{
	struct shaped_run *run;
	text_grapheme_positions positions;
	int width;
	Bool result = False;

	*first = *last = 0;
	run = script_shaping_new(xobj, &width);
	if (!run)
		return False;
	if (text_grapheme_locate(xobj->title, strlen(xobj->title), xobj->value,
	    &positions) == TEXT_GRAPHEME_OK)
	{
		if (positions.floor.scalar != positions.ceiling.scalar)
		{
			*first = positions.floor.byte;
			*last = positions.ceiling.byte;
		}
		else if (backward)
		{
			*first = positions.previous.byte;
			*last = positions.floor.byte;
		}
		else
		{
			*first = positions.ceiling.byte;
			*last = positions.next.byte;
		}
		result = True;
	}
	shaped_run_free(run);
	return result;
}

#endif
