/* This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License, version 2 or later.
 */
#include "config.h"
#include "FlocaleCharset.h"
#include "flocale_font_types.h"
#include "shaped_xft.h"
#include "text_grapheme.h"
#include <pango/pangofc-fontmap.h>

struct shaped_run *shaped_run_new_xft(Display *display, FlocaleFont *font,
	const char *text, size_t length)
{
	PangoFontMap *map;
	PangoContext *context;
	PangoFontDescription *description;
	struct shaped_run *run;
	FcMatrix *matrix;
	double pixel_size;

	if (!display || !font || !text || length > SHAPED_RUN_LIMIT ||
	    !font->fftf.fftfont[0] || font->shadow_size ||
	    !FLC_ENCODING_TYPE_IS_UTF_8(FlocaleCharsetGetLocaleCharset()) ||
	    (font->str_fc && !FLC_ENCODING_TYPE_IS_UTF_8(font->str_fc)) ||
	    !shaped_run_valid((const unsigned char *)text, length))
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
	/* The resolved pixel size already contains the monitor scale. */
	pango_font_description_set_absolute_size(description,
		pixel_size * PANGO_SCALE);
	context = pango_font_map_create_context(map);
	run = context ? shaped_run_new_description(context, description,
		(const unsigned char *)text, length) : NULL;
	if (context)
		g_object_unref(context);
	pango_font_description_free(description);
	return run;
}

bool shaped_xft_boundary(struct shaped_run *run, size_t byte, int *scalar)
{
	const char *text = (const char *)shaped_run_text(run);
	text_grapheme_positions positions;

	*scalar = 0;
	if (!shaped_run_boundary(run, byte))
		return false;
	*scalar = (int)g_utf8_pointer_to_offset(text, text + byte);
	return text_grapheme_locate(text, shaped_run_bytes(run), *scalar,
		&positions) == TEXT_GRAPHEME_OK &&
		positions.floor.byte == byte && positions.ceiling.byte == byte;
}

bool shaped_xft_position(struct shaped_run *run, int scalar,
	int index, int trailing, struct shaped_position *position)
{
	text_grapheme_positions positions;
	const char *text = (const char *)shaped_run_text(run);

	/* Paint an interior scalar at its leading edge. Keep the script or
	 * accessibility offset intact until the user actually moves. */
	*position = (struct shaped_position){0};
	if (scalar < 0 || text_grapheme_locate(text, shaped_run_bytes(run),
	    scalar, &positions) != TEXT_GRAPHEME_OK ||
	    !shaped_run_position(run, positions.floor.byte, position))
		return false;
	if (positions.floor.scalar == (size_t)scalar && index >= 0)
	{
		struct shaped_position retained = *position;
		PangoRectangle strong, weak;
		int line, line_x;

		retained.byte_index = index;
		retained.trailing_chars = trailing;
		if (shaped_run_cursor(run, retained, &strong, &weak, &line,
		    &line_x))
			*position = retained;
	}
	return true;
}

bool shaped_xft_move(struct shaped_run *run, int direction, int index,
	int trailing, int *scalar, struct shaped_position *next)
{
	text_grapheme_positions boundaries;
	struct shaped_position position;
	const char *text = (const char *)shaped_run_text(run);

	*next = (struct shaped_position){0};
	if ((direction != -1 && direction != 1) || *scalar < 0 ||
	    text_grapheme_locate(text, shaped_run_bytes(run), *scalar,
		&boundaries) != TEXT_GRAPHEME_OK)
		return false;
	if (boundaries.floor.scalar != boundaries.ceiling.scalar)
	{
		text_grapheme_point point = direction < 0 ?
			boundaries.floor : boundaries.ceiling;

		if (!shaped_run_position(run, point.byte, next))
			return false;
		*scalar = (int)point.scalar;
		return true;
	}
	if (!shaped_xft_position(run, *scalar, index, trailing, &position))
		return false;
	/* Pango and libgrapheme may use different Unicode versions. Skip
	 * visual stops which split a grapheme, bounded by the scalar count. */
	for (size_t i = 0; i <= shaped_run_scalars(run); i++)
	{
		int candidate;

		if (!shaped_run_move(run, position, direction, next))
			return false;
		if (next->edge)
			return true;
		if (shaped_xft_boundary(run, next->byte_offset, &candidate))
		{
			*scalar = candidate;
			return true;
		}
		position = *next;
	}
	return false;
}
