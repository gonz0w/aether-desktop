#ifndef FVWMBUTTONS_TITLE_ICON_POLICY_H
#define FVWMBUTTONS_TITLE_ICON_POLICY_H

#include <stdbool.h>
#include <stdint.h>

typedef struct
{
	char family[96];
	char glyph[5];
	uint32_t codepoint;
} title_icon_request;

bool title_icon_parse(const char *token, title_icon_request *out);
int title_icon_advance(int glyph_width, int font_height, int label_width,
	int available);

#endif
