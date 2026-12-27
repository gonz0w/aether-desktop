/* This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License, version 2 or later.
 */
#include "config.h"

#include <assert.h>
#include <locale.h>
#include <stdio.h>

#include "libs/flocale_font_types.h"
#include "modules/FvwmButtons/title_icon.h"

Display *Dpy;
char *MyName = "title-icon-test";

/* Supply a single button without a parent. Fonts and the companion
 * glyph use the real module implementation and display cache. */
FlocaleFont *buttonFont(button_info *b)
{
	return b->Ffont;
}

unsigned short iconFlagSet(button_info *b)
{
	return b->flags.b_Icon;
}

int main(void)
{
	char name[] = "xft:DejaVu Sans:pixelsize=16";
	button_info b = {.title = "Back", .flags.b_Title = 1};
	int first = 0;

	FlocaleInit(LC_CTYPE, "", "", MyName);
	Dpy = XOpenDisplay(NULL);
	assert(Dpy);
	flib_init_graphics(Dpy);
	for (unsigned q = 4; q <= 16; q++)
	{
		monitor_scale_factor scale = {q};
		FlocaleFont *label = FlocaleLoadFontAtScale(
			Dpy, name, MyName, scale, 1);
		FlocaleFont *newer = FlocaleLoadFontAtScale(
			Dpy, name, MyName, scale, 2);
		int width, gap;

		assert(label && newer && label != newer);
		b.Ffont = label;
		title_icon_configure(&b, "arrow-left:DejaVu Sans");
		title_icon_prepare(&b);
		width = FlocaleTextWidth(label, b.title, 4);
		gap = title_icon_space(&b, width, 32767);
		assert(gap > 0);
		assert(title_icon_space(&b, width, width + gap) == gap);
		assert(!title_icon_space(&b, width, width + gap - 1));
		b.flags.b_Icon = 1;
		assert(!title_icon_space(&b, width, 32767));
		b.flags.b_Icon = 0;
		b.Ffont = newer;
		assert(!title_icon_space(&b, width, 32767));
		title_icon_configure(&b, "arrow-left:DejaVu Sans");
		title_icon_prepare(&b);
		assert(title_icon_space(&b, width, 32767) == gap);
		printf("%u quarters, title %d, advance %d\n", q, width, gap);
		if (q == 4)
			first = gap;
		if (q == 16)
			assert(gap > 3 * first);
		title_icon_release(&b);
		assert(!b.title_icon);
		FlocaleUnloadFont(Dpy, newer);
		FlocaleUnloadFont(Dpy, label);
	}
	XCloseDisplay(Dpy);
	FftFini();
	return 0;
}
