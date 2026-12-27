/* This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2, or any later version.
 */
#include "config.h"

#include <stddef.h>
#include <fontconfig/fontconfig.h>

static _Thread_local volatile unsigned tls_marker = 17;

/* Link XML configuration, font scanning and pattern matching without X. */
int main(void)
{
	FcConfig *config;
	FcPattern *request;
	FcPattern *match = NULL;
	FcResult result;
	int status = 1;

	if (tls_marker != 17)
		return 1;
	config = FcInitLoadConfigAndFonts();
	if (!config)
		return 1;
	request = FcNameParse((const FcChar8 *)"sans");
	if (request)
	{
		match = FcFontMatch(config, request, &result);
		if (match)
		{
			status = 0;
			FcPatternDestroy(match);
		}
		FcPatternDestroy(request);
	}
	FcConfigDestroy(config);
	return status;
}
