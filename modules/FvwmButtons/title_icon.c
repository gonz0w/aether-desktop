/* This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License, version 2 or later.
 */
#include "config.h"

#include "libs/log.h"
#include "libs/title_icon_run.h"
#include "title_icon.h"

void title_icon_release(button_info *b)
{
	title_icon_destroy(Dpy, b->title_icon);
	b->title_icon = NULL;
}

void title_icon_configure(button_info *b, const char *token)
{
	title_icon_release(b);
	b->title_icon = title_icon_create(token);
	if (!b->title_icon)
		fvwm_debug(MyName, "Invalid GlyphIcon, expected name:family");
}

void title_icon_prepare(button_info *b)
{
	struct title_icon *resolved;

	if (!b->title_icon)
		return;
	if (!b->flags.b_Title || !b->title || !*b->title ||
	    b->flags.b_Container || b->flags.b_Panel ||
	    b->flags.b_Swallow || b->flags.b_Tray ||
	    b->flags.b_Icon || b->flags.b_ActiveIcon || b->flags.b_PressIcon)
	{
		title_icon_release(b);
		return;
	}
	resolved = title_icon_resolve(Dpy, MyName, b->title_icon, buttonFont(b));
	title_icon_release(b);
	/* Static Buttons sizing distinguishes a missing icon from an
	 * available icon with insufficient room for this title. */
	if (title_icon_ready(resolved))
		b->title_icon = resolved;
	else
		title_icon_destroy(Dpy, resolved);
}

int title_icon_space(button_info *b, int width, int available)
{
	if (!b->title_icon || iconFlagSet(b))
		return 0;
	return title_icon_width(b->title_icon, buttonFont(b), width, available);
}

void title_icon_draw(button_info *b, FlocaleWinString *text, XRectangle clip)
{
	title_icon_paint(Dpy, b->title_icon, text, clip);
}
