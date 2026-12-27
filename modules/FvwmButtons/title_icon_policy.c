/* This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2 of the License, or
 * (at your option) any later version.
 */
#include "config.h"
#include <stddef.h>
#include <string.h>
#include "title_icon_policy.h"

static bool generic_family(const char *family)
{
	static const char *const aliases[] = {
		"sans", "sans-serif", "serif", "monospace", "system-ui"
	};

	for (size_t i = 0; i < sizeof(aliases) / sizeof(aliases[0]); i++)
	{
		size_t j = 0;

		while (family[j] && aliases[i][j])
		{
			unsigned char c = (unsigned char)family[j];

			if (c >= 'A' && c <= 'Z')
				c += 'a' - 'A';
			if (c != (unsigned char)aliases[i][j])
				break;
			j++;
		}
		if (!family[j] && !aliases[i][j])
			return true;
	}
	return false;
}

bool title_icon_parse(const char *token, title_icon_request *out)
{
	static const struct
	{
		const char *name;
		uint32_t codepoint;
	} icons[] = {
		{"arrow-left", 0x2190}, {"arrow-right", 0x2192},
		{"arrow-up", 0x2191}, {"refresh-cw", 0x21bb},
		{"scissors", 0x2702}, {"settings", 0x2699},
		{"search", 0x1f50d}, {"folder", 0x1f4c1},
		{"file", 0x1f4c4}, {"trash", 0x1f5d1}
	};
	title_icon_request candidate = {0};
	const char *separator;
	size_t length = 0, name_length, family_length;

	if (!out)
		return false;
	if (!token)
		goto invalid;
	/* Longest fixed name, separator and 95-byte explicit family. */
	while (length <= 107 && token[length])
		length++;
	if (length > 107)
		goto invalid;
	separator = memchr(token, ':', length);
	if (!separator)
		goto invalid;
	name_length = (size_t)(separator - token);
	family_length = length - name_length - 1;
	if (!name_length || !family_length ||
		family_length >= sizeof(candidate.family) ||
		separator[1] == ' ' || token[length - 1] == ' ')
		goto invalid;
	for (size_t i = 0; i < family_length; i++)
	{
		unsigned char c = (unsigned char)separator[i + 1];

		if (!((c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z') ||
			(c >= '0' && c <= '9') || c == ' '))
			goto invalid;
	}
	memcpy(candidate.family, separator + 1, family_length);
	if (generic_family(candidate.family))
		goto invalid;
	for (size_t i = 0; i < sizeof(icons) / sizeof(icons[0]); i++)
	{
		if (strlen(icons[i].name) == name_length &&
			memcmp(token, icons[i].name, name_length) == 0)
		{
			candidate.codepoint = icons[i].codepoint;
			break;
		}
	}
	if (!candidate.codepoint)
		goto invalid;
	if (candidate.codepoint <= 0xffff)
	{
		candidate.glyph[0] = (char)(0xe0 | candidate.codepoint >> 12);
		candidate.glyph[1] = (char)(0x80 | (candidate.codepoint >> 6 & 0x3f));
		candidate.glyph[2] = (char)(0x80 | (candidate.codepoint & 0x3f));
	}
	else
	{
		candidate.glyph[0] = (char)(0xf0 | candidate.codepoint >> 18);
		candidate.glyph[1] = (char)(0x80 | (candidate.codepoint >> 12 & 0x3f));
		candidate.glyph[2] = (char)(0x80 | (candidate.codepoint >> 6 & 0x3f));
		candidate.glyph[3] = (char)(0x80 | (candidate.codepoint & 0x3f));
	}
	*out = candidate;
	return true;
invalid:
	memset(out, 0, sizeof(*out));
	return false;
}

int title_icon_advance(int glyph_width, int font_height, int label_width,
	int available)
{
	int gap, advance;

	if (glyph_width <= 0 || font_height <= 0 || label_width <= 0 ||
		available <= 0)
		return 0;
	gap = font_height / 4;
	if (gap < 1)
		gap = 1;
	if (glyph_width > 32767 || label_width > 32767 ||
		gap > 32767 - glyph_width)
		return 0;
	advance = glyph_width + gap;
	if (label_width > 32767 - advance || advance > available ||
		label_width > available - advance)
		return 0;
	return advance;
}
