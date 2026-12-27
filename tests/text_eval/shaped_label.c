/* This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License, version 2 or later.
 * Evaluation only; the icon is separate from the retained editable text. */
#include "config.h"
#include "shaped_label.h"
#include "libs/title_icon_policy.h"
#include <pango/pangofc-font.h>
#include <stdint.h>

struct shaped_label
{
	struct shaped_run *run;
	PangoLayout *icon;
	title_icon_request request;
	struct shaped_label_metrics metrics;
	guint label_serial, icon_serial, context_serial;
	int icon_x, icon_y;
	bool ready;
};

struct shaped_label *shaped_label_new(PangoContext *context,
	struct shaped_run *run, const char *icon_token, int pixel_size)
{
	struct shaped_label *label;
	PangoFontDescription *font;
	PangoAttrList *attributes;

	if (!context || !run || pixel_size < 8 || pixel_size > 48 ||
		pango_layout_get_context(shaped_run_layout(run)) != context)
		return NULL;
	label = g_try_new0(struct shaped_label, 1);
	if (!label)
		return NULL;
	label->run = run;
	if (!title_icon_parse(icon_token, &label->request))
		return label;
	label->icon = pango_layout_new(context);
	font = pango_font_description_new();
	pango_font_description_set_family(font, label->request.family);
	pango_font_description_set_absolute_size(font, pixel_size * PANGO_SCALE);
	pango_layout_set_font_description(label->icon, font);
	pango_font_description_free(font);
	attributes = pango_attr_list_new();
	pango_attr_list_insert(attributes, pango_attr_fallback_new(FALSE));
	pango_layout_set_attributes(label->icon, attributes);
	pango_attr_list_unref(attributes);
	pango_layout_set_text(label->icon, label->request.glyph, -1);
	return label;
}

void shaped_label_free(struct shaped_label *label)
{
	if (!label)
		return;
	if (label->icon)
		g_object_unref(label->icon);
	g_free(label);
}

static bool exact_icon_family(struct shaped_label *label)
{
	PangoLayoutIter *iter;
	bool matched = false, exact = true;

	if (!label->icon || pango_layout_get_unknown_glyphs_count(label->icon))
		return false;
	iter = pango_layout_get_iter(label->icon);
	do
	{
		PangoLayoutRun *run = pango_layout_iter_get_run_readonly(iter);
		FcChar8 *family = NULL;
		FcPattern *pattern;

		if (!run)
			continue;
		if (!run->item || !PANGO_IS_FC_FONT(run->item->analysis.font))
		{
			exact = false;
			break;
		}
		pattern = pango_fc_font_get_pattern(
			PANGO_FC_FONT(run->item->analysis.font));
		if (!pattern || FcPatternGetString(pattern, FC_FAMILY, 0,
			&family) != FcResultMatch ||
		    FcStrCmpIgnoreCase(family, (FcChar8 *)label->request.family))
		{
			exact = false;
			break;
		}
		matched = true;
	} while (pango_layout_iter_next_run(iter));
	pango_layout_iter_free(iter);
	return matched && exact;
}

static bool prepare_icon(struct shaped_label *label, int available)
{
	PangoLayout *text = shaped_run_layout(label->run);
	PangoRectangle ink, logical, text_ink;
	int baseline, icon_baseline, right, inset, advance;
	int64_t bottom;

	if (!exact_icon_family(label) || pango_layout_get_line_count(text) != 1)
		return false;
	pango_layout_get_pixel_extents(label->icon, &ink, &logical);
	pango_layout_get_pixel_extents(text, &text_ink, NULL);
	/* An icon must fit wholly inside the label line. Preserve exact text
	 * origin on refusal, including a label with an overhanging first glyph. */
	if (ink.width <= 0 || ink.height <= 0 || ink.x < -32767 ||
	    ink.x > 32767 || ink.y < -32767 || ink.y > 32767 ||
	    ink.width > 32767 || ink.height > 32767 || logical.width < 0 ||
	    logical.width > 32767 || text_ink.x < 0)
		return false;
	baseline = (int)(((int64_t)pango_layout_get_baseline(text) +
		PANGO_SCALE / 2) / PANGO_SCALE);
	icon_baseline = (int)(((int64_t)pango_layout_get_baseline(label->icon) +
		PANGO_SCALE / 2) / PANGO_SCALE);
	label->icon_y = baseline - icon_baseline;
	bottom = (int64_t)label->icon_y + ink.y + ink.height;
	if ((int64_t)label->icon_y + ink.y < 0 ||
	    bottom > label->metrics.label_height)
		return false;
	inset = ink.x < 0 ? -ink.x : 0;
	right = ink.x + ink.width;
	if (right < logical.width)
		right = logical.width;
	if (right <= 0 || right > 32767 - inset)
		return false;
	label->metrics.icon_width = right + inset;
	advance = title_icon_advance(label->metrics.icon_width,
		label->metrics.label_height, label->metrics.label_width, available);
	if (!advance ||
	    (int64_t)advance + text_ink.x + text_ink.width > available)
		return false;
	label->icon_x = inset;
	label->metrics.advance = advance;
	label->metrics.total_width = label->metrics.label_width + advance;
	return true;
}

bool shaped_label_measure(struct shaped_label *label, int available,
	struct shaped_label_metrics *metrics)
{
	PangoRectangle ink, logical;
	int64_t right;
	PangoLayout *text;

	if (metrics)
		*metrics = (struct shaped_label_metrics){0};
	if (!label)
		return false;
	label->ready = false;
	label->metrics = (struct shaped_label_metrics){0};
	if (!metrics || available < 1 || available > 32767)
		return false;
	text = shaped_run_layout(label->run);
	pango_layout_get_pixel_extents(text, &ink, &logical);
	/* A trailing mark may extend beyond the logical advance. Include
	 * that ink in both the plain and decorated exact-fit widths. */
	right = (int64_t)ink.x + ink.width;
	if (right > 32767)
		return false;
	if (right > logical.width)
		logical.width = (int)right;
	if (logical.width < 0 || logical.width > 32767 ||
	    logical.height < 1 || logical.height > 32767)
		return false;
	label->metrics.label_width = logical.width;
	label->metrics.label_height = logical.height;
	label->metrics.total_width = logical.width;
	label->metrics.icon_visible = prepare_icon(label, available);
	if (!label->metrics.icon_visible)
		label->metrics.icon_width = 0;
	label->context_serial = pango_context_get_serial(
		pango_layout_get_context(text));
	label->label_serial = pango_layout_get_serial(text);
	label->icon_serial = label->icon ?
		pango_layout_get_serial(label->icon) : 0;
	label->ready = true;
	*metrics = label->metrics;
	return true;
}

static bool current_measurement(const struct shaped_label *label)
{
	if (!label || !label->ready)
		return false;
	return label->context_serial == pango_context_get_serial(
		pango_layout_get_context(shaped_run_layout(label->run))) &&
		label->label_serial ==
		pango_layout_get_serial(shaped_run_layout(label->run)) &&
		(!label->icon || label->icon_serial ==
		pango_layout_get_serial(label->icon));
}

bool shaped_label_draw(struct shaped_label *label, XftDraw *draw,
	XftColor *color, int x, int y)
{
	int64_t right, bottom;

	if (!draw || !color || !current_measurement(label))
		return false;
	right = (int64_t)x + label->metrics.total_width;
	bottom = (int64_t)y + label->metrics.label_height;
	if (x < -32768 || y < -32768 || right > 32767 || bottom > 32767)
		return false;
	if (label->metrics.icon_visible)
		pango_xft_render_layout(draw, color, label->icon,
			(x + label->icon_x) * PANGO_SCALE,
			(y + label->icon_y) * PANGO_SCALE);
	shaped_run_draw(label->run, draw, color,
		x + label->metrics.advance, y);
	return true;
}

bool shaped_label_hit(struct shaped_label *label, int x, int y,
	struct shaped_position *position)
{
	int64_t translated;

	if (position)
		*position = (struct shaped_position){0};
	if (!position || !current_measurement(label) ||
	    x < -32768 || x > 32767 || y < -32768 || y > 32767)
		return false;
	if (label->metrics.icon_visible && x >= 0 &&
	    x < label->metrics.advance)
		return shaped_run_position(label->run, 0, position);
	translated = (int64_t)x - label->metrics.advance;
	if (translated < -32768 || translated > 32768)
		return false;
	return shaped_run_hit(label->run, (int)translated, y, position);
}
