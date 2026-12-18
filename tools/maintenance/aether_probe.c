/* This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2, or any later version.
 */
#include "config.h"
#include "image_png.h"

#include <signal.h>
#include <stdlib.h>
#include <ft2build.h>
#include FT_FREETYPE_H

/* Aether's application loader requires one nonempty PT_TLS segment. */
static _Thread_local volatile unsigned tls_marker = 17;

/* Link witness only. Keep the same signal calls as the Meson probe and
 * pull the real decoder, font modules and compression code into the ELF. */
int main(void)
{
	struct sigaction action = {0};
	FT_Library library;
	uint32_t *pixels = NULL;
	int width, height;

	if (tls_marker != 17)
		return 1;
	action.sa_handler = SIG_DFL;
	if (sigemptyset(&action.sa_mask) || sigaction(SIGTERM, &action, NULL))
		return 1;
	if (FT_Init_FreeType(&library))
		return 1;
	image_png_decode(NULL, &pixels, &width, &height);
	free(pixels);
	return FT_Done_FreeType(library) != 0;
}
