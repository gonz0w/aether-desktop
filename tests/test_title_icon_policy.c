/* This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2 of the License, or
 * (at your option) any later version.
 */
#include "config.h"
#include <assert.h>
#include <limits.h>
#include <stddef.h>
#include <stdint.h>
#include <string.h>
#include "modules/FvwmButtons/title_icon_policy.h"

static void expect_invalid(const char *token)
{
	title_icon_request result;
	const unsigned char *bytes = (const unsigned char *)&result;

	memset(&result, 0xa5, sizeof(result));
	assert(!title_icon_parse(token, &result));
	for (size_t i = 0; i < sizeof(result); i++)
		assert(bytes[i] == 0);
}

static void mappings(void)
{
	static const struct
	{
		const char *token;
		uint32_t codepoint;
		const char *glyph;
	} cases[] = {
		{"arrow-left:DejaVu Sans", 0x2190, "\xe2\x86\x90"},
		{"arrow-right:DejaVu Sans", 0x2192, "\xe2\x86\x92"},
		{"arrow-up:DejaVu Sans", 0x2191, "\xe2\x86\x91"},
		{"refresh-cw:DejaVu Sans", 0x21bb, "\xe2\x86\xbb"},
		{"scissors:DejaVu Sans", 0x2702, "\xe2\x9c\x82"},
		{"settings:DejaVu Sans", 0x2699, "\xe2\x9a\x99"},
		{"search:DejaVu Sans", 0x1f50d, "\xf0\x9f\x94\x8d"},
		{"folder:DejaVu Sans", 0x1f4c1, "\xf0\x9f\x93\x81"},
		{"file:DejaVu Sans", 0x1f4c4, "\xf0\x9f\x93\x84"},
		{"trash:DejaVu Sans", 0x1f5d1, "\xf0\x9f\x97\x91"}
	};
	title_icon_request result;

	for (size_t i = 0; i < sizeof(cases) / sizeof(cases[0]); i++)
	{
		assert(title_icon_parse(cases[i].token, &result));
		assert(strcmp(result.family, "DejaVu Sans") == 0);
		assert(result.codepoint == cases[i].codepoint);
		assert(strcmp(result.glyph, cases[i].glyph) == 0);
	}
	assert(title_icon_parse("file:Family 123 Name", &result));
	assert(strcmp(result.family, "Family 123 Name") == 0);
	assert(title_icon_parse("file:Family  Name", &result));
	assert(!title_icon_parse("file:DejaVu Sans", NULL));
}

static void refusals(void)
{
	static const char *const invalid[] = {
		"", "arrow-left", ":DejaVu Sans", "arrow-left:",
		"Arrow-left:DejaVu Sans", "arrow-leftx:DejaVu Sans",
		"unknown:DejaVu Sans", "file: Family", "file:Family ",
		"file:Family\tName", "file:Family\nName", "file:Family\r",
		"file:Family.Name", "file:Family-Name", "file:Family_Name",
		"file:Family:style=Bold", "file:Family*", "file:Family?",
		"file:[Family]", "file:/tmp/font", "file:..", "file:\\font",
		"file:D\xc3\xa9jaVu Sans", "file:sans", "file:SaNs",
		"file:sans-serif", "file:SANS-SERIF", "file:serif",
		"file:SeRiF", "file:monospace", "file:MONOSPACE",
		"file:system-ui", "file:SYSTEM-UI"
	};
	char token[160];
	static const char prefix[] = "arrow-left:";
	title_icon_request result;

	expect_invalid(NULL);
	for (size_t i = 0; i < sizeof(invalid) / sizeof(invalid[0]); i++)
		expect_invalid(invalid[i]);
	memcpy(token, prefix, sizeof(prefix) - 1);
	memset(token + sizeof(prefix) - 1, 'A', 95);
	token[sizeof(prefix) - 1 + 95] = '\0';
	assert(title_icon_parse(token, &result));
	assert(strlen(result.family) == 95);
	token[sizeof(prefix) - 1 + 95] = 'A';
	token[sizeof(prefix) - 1 + 96] = '\0';
	expect_invalid(token);
	memset(token, 'a', sizeof(token) - 1);
	token[sizeof(token) - 1] = '\0';
	expect_invalid(token);
}

static void advance(void)
{
	static const struct
	{
		int glyph, height, label, available, expected;
	} cases[] = {
		{10, 16, 20, 34, 14}, {10, 16, 20, 33, 0},
		{1, 1, 1, 3, 2}, {1, 3, 1, 3, 2},
		{1, 4, 1, 3, 2}, {1, 7, 1, 3, 2}, {1, 8, 1, 4, 3},
		{0, 16, 20, 100, 0}, {-1, 16, 20, 100, 0},
		{10, 0, 20, 100, 0}, {10, -1, 20, 100, 0},
		{10, 16, 0, 100, 0}, {10, 16, -1, 100, 0},
		{10, 16, 20, 0, 0}, {10, 16, 20, -1, 0},
		{32765, 1, 1, 32767, 32766},
		{32766, 1, 1, 32768, 0}, {1, 1, 32765, INT_MAX, 2},
		{1, 1, 32766, INT_MAX, 0},
		{INT_MAX, 16, 1, INT_MAX, 0},
		{1, INT_MAX, 1, INT_MAX, 0},
		{1, 1, INT_MAX, INT_MAX, 0},
		{INT_MIN, 1, 1, INT_MAX, 0},
		{1, INT_MIN, 1, INT_MAX, 0},
		{1, 1, INT_MIN, INT_MAX, 0}, {1, 1, 1, INT_MIN, 0}
	};

	for (size_t i = 0; i < sizeof(cases) / sizeof(cases[0]); i++)
		assert(title_icon_advance(cases[i].glyph, cases[i].height,
			cases[i].label, cases[i].available) == cases[i].expected);
}

int main(void)
{
	mappings();
	refusals();
	advance();
	return 0;
}
