/* This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License, version 2 or later.
 */
#include "config.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "libs/FlocaleCharset.h"
#include "libs/flocale_font_types.h"
#include "libs/log.h"
#include "title_icon.h"
#include "title_icon_policy.h"

struct title_icon
{
	title_icon_request request;
	FlocaleFont *font;
	int width;
	int inset;
};

void title_icon_release(button_info *b)
{
	if (!b->title_icon)
		return;
	if (b->title_icon->font)
		FlocaleUnloadFont(Dpy, b->title_icon->font);
	free(b->title_icon);
	b->title_icon = NULL;
}

void title_icon_configure(button_info *b, const char *token)
{
	title_icon_request request;

	title_icon_release(b);
	if (!title_icon_parse(token, &request))
	{
		fvwm_debug(MyName, "Invalid GlyphIcon, expected name:family");
		return;
	}
	b->title_icon = fxmalloc(sizeof(*b->title_icon));
	*b->title_icon = (struct title_icon){.request = request};
}

#ifdef HAVE_XFT
static Bool prepare_glyph(struct title_icon *icon, FlocaleFont *label)
{
	char pattern[144];
	FcChar8 *family;
	XftFont *face;
	XGlyphInfo ink;
	int size, width;
	FcChar32 code = icon->request.codepoint;

	if (!label || !label->fftf.fftfont[0] ||
	    !FLC_ENCODING_TYPE_IS_UTF_8(FlocaleCharsetGetLocaleCharset()) ||
	    label->height < 8 || label->height > 1024 ||
	    label->ascent <= 0 || label->ascent > label->height ||
	    label->scale_quarters < 4 || label->scale_quarters > 16)
		return False;

	/* Title metrics are physical pixels. Undo the scale before loading
	 * the companion with the same scale and resource generation. */
	size = (label->ascent * 4 + label->scale_quarters / 2) /
		label->scale_quarters;
	if (size < 1 || size > 1024)
		return False;
	snprintf(pattern, sizeof(pattern), "xft:%s:pixelsize=%d",
		icon->request.family, size);
	icon->font = FlocaleLoadFontAtScale(Dpy, pattern, MyName,
		(monitor_scale_factor){label->scale_quarters}, label->generation);
	if (!icon->font)
		return False;

	/* Fontconfig normally substitutes another family on a miss. An
	 * explicit icon request must never become an unrelated fallback. */
	face = icon->font->fftf.fftfont[0];
	if (!face || FcPatternGetString(face->pattern, FC_FAMILY, 0, &family)
			!= FcResultMatch ||
	    FcStrCmpIgnoreCase(family, (FcChar8 *)icon->request.family) ||
	    !XftCharExists(Dpy, face, code))
		return False;
	XftTextExtents32(Dpy, face, &code, 1, &ink);
	if (!ink.width || !ink.height || ink.y > label->ascent ||
	    ink.height - ink.y > label->descent)
		return False;
	width = FlocaleTextWidth(icon->font, icon->request.glyph,
		strlen(icon->request.glyph));
	if (width <= 0 || width > 32767)
		return False;
	icon->inset = max(0, ink.x);
	icon->width = icon->inset + max(width, (int)ink.width - ink.x);
	return True;
}
#endif

void title_icon_prepare(button_info *b)
{
	if (!b->title_icon)
		return;
#ifdef HAVE_XFT
	if (b->flags.b_Title && b->title && *b->title &&
	    !b->flags.b_Container && !b->flags.b_Panel &&
	    !b->flags.b_Swallow && !b->flags.b_Tray &&
	    !b->flags.b_Icon && !b->flags.b_ActiveIcon &&
	    !b->flags.b_PressIcon && prepare_glyph(b->title_icon, buttonFont(b)))
		return;
#endif
	title_icon_release(b);
}

int title_icon_space(button_info *b, int width, int available)
{
	struct title_icon *icon = b->title_icon;
	FlocaleFont *label;

	if (!icon || !icon->font || iconFlagSet(b))
		return 0;
	label = buttonFont(b);
	if (!label || label->generation != icon->font->generation ||
	    label->scale_quarters != icon->font->scale_quarters)
		return 0;
	return title_icon_advance(icon->width, label->height, width, available);
}

void title_icon_draw(button_info *b, FlocaleWinString *text, XRectangle clip)
{
	FlocaleWinString glyph = *text;

	glyph.str = b->title_icon->request.glyph;
	glyph.x += b->title_icon->inset;
	if (!flocale_draw_string_clipped(
		Dpy, b->title_icon->font, &glyph, 0, clip))
		fvwm_debug(MyName, "Could not prepare GlyphIcon clip");
}
