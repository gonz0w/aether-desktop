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

Bool form_shaping_draw(Display *display, FlocaleFont *font,
	FlocaleWinString *text, XRectangle clip, const struct title_icon *icon,
	int available)
{
	PangoFontMap *map;
	PangoContext *context = NULL;
	PangoFontDescription *description = NULL;
	struct shaped_run *run = NULL;
	XftDraw *draw = NULL;
	XGCValues values;
	XColor color;
	XftColor foreground;
	PangoLayout *layout;
	FcMatrix *matrix;
	double pixel_size;
	int width, advance, baseline, top;
	Bool result = False;

	/* The pilot accepts the same UTF-8 and Xft contract as native icons.
	 * Unsupported effects and encodings retain their existing renderer. */
	if (!display || !font || !text || !text->str || text->len < 0 ||
	    text->len > SHAPED_RUN_LIMIT || !font->fftf.fftfont[0] ||
	    font->shadow_size || text->flags.text_rotation || !clip.width ||
	    !clip.height || available < 1 || available > 4096 ||
	    !FLC_ENCODING_TYPE_IS_UTF_8(FlocaleCharsetGetLocaleCharset()) ||
	    (font->str_fc && !FLC_ENCODING_TYPE_IS_UTF_8(font->str_fc)) ||
	    (text->flags.has_colorset && (!text->colorset ||
		text->colorset->fg_alpha_percent != 100)) ||
	    !shaped_run_valid((const unsigned char *)text->str, text->len))
		return False;
	if (FcPatternGetMatrix(font->fftf.fftfont[0]->pattern, FC_MATRIX, 0,
		&matrix) == FcResultMatch &&
	    (matrix->xx != 1 || matrix->xy != 0 ||
		matrix->yx != 0 || matrix->yy != 1))
		return False;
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
	foreground = (XftColor){.pixel = color.pixel,
		.color = {color.red, color.green, color.blue, 0xffff}};
	description = pango_fc_font_description_from_pattern(
		font->fftf.fftfont[0]->pattern, TRUE);
	map = pango_xft_get_font_map(display, DefaultScreen(display));
	if (!description || !map)
		goto done;
	/* Fontconfig's resolved pixel size already includes Form's monitor
	 * scale. Preserve its style and do not apply the scale again. */
	if (FcPatternGetDouble(font->fftf.fftfont[0]->pattern, FC_PIXEL_SIZE, 0,
		&pixel_size) != FcResultMatch ||
	    !(pixel_size >= 8 && pixel_size <= 48))
		goto done;
	pango_font_description_set_absolute_size(description,
		pixel_size * PANGO_SCALE);
	context = pango_font_map_create_context(map);
	if (!context)
		goto done;
	run = shaped_run_new_description(context, description,
		(const unsigned char *)text->str, text->len);
	if (!run)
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
	if (context)
		g_object_unref(context);
	if (description)
		pango_font_description_free(description);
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
#endif
