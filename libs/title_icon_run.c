/* This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License, version 2 or later.
 */
#include "config.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "FlocaleCharset.h"
#include "flocale_font_types.h"
#include "log.h"
#include "title_icon_policy.h"
#include "title_icon_run.h"

struct title_icon
{
	title_icon_request request;
	FlocaleFont *font;
	int width;
	int inset;
};

struct title_icon *title_icon_create(const char *token)
{
	title_icon_request request;
	struct title_icon *icon;

	if (!title_icon_parse(token, &request))
		return NULL;
	icon = fxmalloc(sizeof(*icon));
	*icon = (struct title_icon){.request = request};
	return icon;
}

void title_icon_destroy(Display *dpy, struct title_icon *icon)
{
	if (!icon)
		return;
	if (icon->font)
		FlocaleUnloadFont(dpy, icon->font);
	free(icon);
}

#ifdef HAVE_XFT
static Bool prepare_glyph(Display *dpy, const char *module,
	struct title_icon *icon, FlocaleFont *label)
{
	char pattern[144];
	FcChar8 *family;
	XftFont *face;
	XGlyphInfo ink;
	int size, width;
	FcChar32 code = icon->request.codepoint;

	if (!dpy || !label || !label->fftf.fftfont[0] ||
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
	icon->font = FlocaleLoadFontAtScale(dpy, pattern,
		(char *)(module ? module : "title_icon"),
		(monitor_scale_factor){label->scale_quarters}, label->generation);
	if (!icon->font)
		return False;

	/* Fontconfig normally substitutes another family on a miss. An
	 * explicit icon request must never become an unrelated fallback. */
	face = icon->font->fftf.fftfont[0];
	if (!face || FcPatternGetString(face->pattern, FC_FAMILY, 0, &family)
			!= FcResultMatch ||
	    FcStrCmpIgnoreCase(family, (FcChar8 *)icon->request.family) ||
	    !XftCharExists(dpy, face, code))
		return False;
	XftTextExtents32(dpy, face, &code, 1, &ink);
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

struct title_icon *title_icon_resolve(Display *dpy, const char *module,
	const struct title_icon *source, FlocaleFont *label)
{
	struct title_icon *icon;

	if (!source)
		return NULL;
	icon = fxmalloc(sizeof(*icon));
	*icon = (struct title_icon){.request = source->request};
#ifdef HAVE_XFT
	if (prepare_glyph(dpy, module, icon, label))
		return icon;
#else
	(void)module;
	(void)label;
#endif
	if (icon->font)
		FlocaleUnloadFont(dpy, icon->font);
	icon->font = NULL;
	icon->width = 0;
	icon->inset = 0;
	return icon;
}

Bool title_icon_ready(const struct title_icon *icon)
{
	return icon && icon->font;
}

int title_icon_width(const struct title_icon *icon, FlocaleFont *label,
	int width, int available)
{
	if (!title_icon_ready(icon) || !label ||
	    label->generation != icon->font->generation ||
	    label->scale_quarters != icon->font->scale_quarters)
		return 0;
	return title_icon_advance(icon->width, label->height, width, available);
}

void title_icon_paint(Display *dpy, const struct title_icon *icon,
	FlocaleWinString *text, XRectangle clip)
{
	FlocaleWinString glyph;
	char str[5];

	if (!title_icon_ready(icon) || !text)
		return;
	glyph = *text;
	memcpy(str, icon->request.glyph, sizeof(str));
	glyph.str = str;
	glyph.x += icon->inset;
	if (!flocale_draw_string_clipped(dpy, icon->font, &glyph, 0, clip))
		fvwm_debug("title_icon", "Could not prepare GlyphIcon clip");
}
