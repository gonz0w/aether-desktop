#ifndef BUTTONS_TITLE_ICON_H
#define BUTTONS_TITLE_ICON_H

#include "FvwmButtons.h"

void title_icon_configure(button_info *b, const char *token);
void title_icon_prepare(button_info *b);
void title_icon_release(button_info *b);
int title_icon_space(button_info *b, int width, int available);
void title_icon_draw(button_info *b, FlocaleWinString *text, XRectangle clip);

#endif
