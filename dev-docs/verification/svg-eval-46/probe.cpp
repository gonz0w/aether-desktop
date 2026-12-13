/* This program is free software. You can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 2 of the License, or
 * (at your option) any later version.
 */
#include "config.h"

/* The C configuration macros collide with C++ overloads. */
#undef min
#undef max
#undef abs

#include <charconv>
#include <cmath>
#include <cstdio>
#include <cstring>
#include <lunasvg.h>

extern "C" {
#include "libs/ImageSafety.h"
#include "libs/image_svg_protocol.h"
#include "libs/monitor_scale.h"
}

/* Offline #46 fixture only. No X connection, file chooser or worker install. */
static bool number(const char *s, unsigned &n)
{
	const char *end = s + std::strlen(s);
	auto result = std::from_chars(s, end, n);

	return result.ec == std::errc{} && result.ptr == end;
}

static bool dimension(double n, monitor_scale_factor factor, int &out)
{
	return std::isfinite(n) && n >= 1 && n <= IMAGE_SVG_MAX_DIMENSION &&
	    std::floor(n) == n &&
	    monitor_scale_apply(static_cast<int>(n), factor, &out) ==
	        MONITOR_SCALE_CONVERSION_OK;
}

static int render(const char *path, monitor_scale_factor factor,
    unsigned target_w, unsigned target_h)
{
	char input[65537];
	unsigned char header[IMAGE_SVG_HEADER_SIZE];
	int w, h;
	size_t pixels;

	/* FVWM path transforms need a separate adapter. Report that gap. */
	if (path[0] == ':')
		return 2;
	size_t size = std::fread(input, 1, sizeof(input), stdin);
	if (!size || size == sizeof(input) || std::ferror(stdin))
		return 1;
	auto doc = lunasvg::Document::loadFromData(input, size);
	if (!doc || !dimension(doc->width(), factor, w) ||
	    !dimension(doc->height(), factor, h))
		return 1;
	if (target_w && target_h)
	{
		w = static_cast<int>(target_w);
		h = static_cast<int>(target_h);
	}
	if (!FImageSizeIsSafe(w, h, IMAGE_SVG_MAX_DIMENSION,
	    IMAGE_SVG_MAX_PIXELS, &pixels))
		return 1;

	auto bitmap = doc->renderToBitmap(w, h);
	if (bitmap.isNull() || bitmap.width() != w || bitmap.height() != h ||
	    bitmap.stride() != 4 * w)
		return 1;

	/* Match the baseline's integer unpremultiplication and native ARGB. */
	auto data = bitmap.data();
	for (size_t i = 0; i < pixels; ++i)
	{
		uint32_t p;
		std::memcpy(&p, data + 4 * i, sizeof(p));
		unsigned a = p >> 24;
		if (!a)
			continue;
		uint32_t out = a << 24;
		for (int shift = 0; shift < 24; shift += 8)
			out |= (((p >> shift) & 255U) * 255U / a) << shift;
		std::memcpy(data + 4 * i, &out, sizeof(out));
	}
	image_svg_header(header, w, h);
	return std::fwrite(header, 1, sizeof(header), stdout) == sizeof(header)
	    && std::fwrite(data, 4, pixels, stdout) == pixels &&
	    std::fflush(stdout) == 0 ? 0 : 1;
}

int main(int argc, char **argv)
{
	monitor_scale_factor factor{};
	unsigned w, h;

	if (argc != 6 || std::strcmp(argv[1], "--stdio") ||
	    !number(argv[3], factor.quarters) ||
	    factor.quarters < MONITOR_SCALE_QUARTERS_MIN ||
	    factor.quarters > MONITOR_SCALE_QUARTERS_MAX ||
	    !number(argv[4], w) || !number(argv[5], h) ||
	    w > IMAGE_SVG_MAX_DIMENSION || h > IMAGE_SVG_MAX_DIMENSION ||
	    (!w != !h))
		return 1;
	try
	{
		return render(argv[2], factor, w, h);
	}
	catch (...)
	{
		std::fputs("LunaSVG fixture raised an exception\n", stderr);
		return 3;
	}
}
