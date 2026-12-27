#ifndef FVWM_EWMH_WORKAREA_POLICY_H
#define FVWM_EWMH_WORKAREA_POLICY_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

/* Root-edge distances are CARDINALs, not signed monitor-local offsets. */
static inline bool fvwm_ewmh_strut_valid(const uint32_t values[4],
	int width, int height)
{
	return values != NULL && width > 0 && height > 0 &&
		(uint64_t)values[0] + values[1] <= (unsigned)width &&
		(uint64_t)values[2] + values[3] <= (unsigned)height;
}

/* Partial spans are inclusive root coordinates, including for zero edges. */
static inline bool fvwm_ewmh_partial_valid(const uint32_t values[12],
	int width, int height)
{
	if (!fvwm_ewmh_strut_valid(values, width, height))
		return false;
	for (unsigned i = 0; i < 4; i++)
	{
		unsigned bound = i < 2 ? (unsigned)height : (unsigned)width;
		unsigned span = 4 + i * 2;

		if (values[span] > values[span + 1] ||
		    values[span + 1] >= bound)
			return false;
	}
	return true;
}

/* Monitor geometry and results remain actual pixels. Out-of-root monitors
 * are refused rather than manufacturing reservations outside the viewport. */
static inline void fvwm_ewmh_partial_edges(const uint32_t values[12],
	int width, int height, int x, int y, int w, int h, uint32_t out[4])
{
	uint32_t edges[4] = {0};
	int64_t right = (int64_t)x + w;
	int64_t bottom = (int64_t)y + h;

	if (!out)
		return;
	if (fvwm_ewmh_partial_valid(values, width, height) &&
	    x >= 0 && y >= 0 && w > 0 && h > 0 &&
	    right <= width && bottom <= height)
	{
		for (unsigned i = 0; i < 4; i++)
		{
			int64_t start = i < 2 ? y : x;
			int64_t end = i < 2 ? bottom : right;
			int64_t size = i < 2 ? w : h;
			int64_t origin = i < 2 ? x : y;
			int64_t root = i < 2 ? width : height;
			int64_t depth;
			unsigned span = 4 + i * 2;

			if (values[span] >= end || values[span + 1] < start)
				continue;
			depth = i % 2 == 0 ? (int64_t)values[i] - origin :
				origin + size - (root - values[i]);
			if (depth > 0)
				edges[i] = (uint32_t)(depth < size ? depth : size);
		}
	}
	for (unsigned i = 0; i < 4; i++)
		out[i] = edges[i];
}

/* Independent valid reservations can overlap. Publish a contained empty
 * rectangle in that case, without unsigned subtraction or negative sizes. */
static inline void fvwm_ewmh_workarea(unsigned width, unsigned height,
	const uint32_t edges[4], long out[4])
{
	unsigned left = edges[0] < width ? edges[0] : width;
	unsigned right = edges[1] < width - left ? edges[1] : width - left;
	unsigned top = edges[2] < height ? edges[2] : height;
	unsigned bottom = edges[3] < height - top ? edges[3] : height - top;

	out[0] = left;
	out[1] = top;
	out[2] = width - left - right;
	out[3] = height - top - bottom;
}

#endif
