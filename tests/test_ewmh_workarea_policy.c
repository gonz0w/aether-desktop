/* This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2, or any later version.
 */
#include "config.h"

#include <assert.h>
#include <limits.h>
#include <stdint.h>
#include "fvwm/ewmh_workarea_policy.h"

static const uint32_t partial[12] = {
	100, 120, 80, 90, 200, 399, 50, 449, 100, 699, 300, 599
};

static void partial_expected(const uint32_t values[12], int width, int height,
	int x, int y, int w, int h, uint32_t left, uint32_t right,
	uint32_t top, uint32_t bottom)
{
	uint32_t out[4] = {UINT32_MAX, UINT32_MAX, UINT32_MAX, UINT32_MAX};

	fvwm_ewmh_partial_edges(values, width, height, x, y, w, h, out);
	assert(out[0] == left && out[1] == right &&
		out[2] == top && out[3] == bottom);
}

static void partial_clipping(void)
{
	assert(fvwm_ewmh_partial_valid(partial, 800, 600));
	partial_expected(partial, 800, 600, 0, 0, 800, 600,
		100, 120, 80, 90);
	partial_expected(partial, 800, 600, 0, 0, 400, 300,
		100, 0, 80, 0);
	partial_expected(partial, 800, 600, 400, 300, 400, 300,
		0, 120, 0, 90);
	partial_expected(partial, 800, 600, 60, 30, 700, 540,
		40, 80, 50, 60);
	partial_expected(partial, 800, 600, 0, 200, 10, 10, 10, 0, 0, 0);
	partial_expected(partial, 800, 600, 790, 50, 10, 10, 0, 10, 0, 0);
	partial_expected(partial, 800, 600, 100, 0, 10, 10, 0, 0, 10, 0);
	partial_expected(partial, 800, 600, 300, 590, 10, 10, 0, 0, 0, 10);
	/* Inclusive span ends count, while the next pixel does not. */
	partial_expected(partial, 800, 600, 0, 399, 100, 1, 100, 0, 0, 0);
	partial_expected(partial, 800, 600, 0, 400, 100, 1, 0, 0, 0, 0);
	partial_expected(partial, 800, 600, 700, 449, 100, 1, 0, 100, 0, 0);
	partial_expected(partial, 800, 600, 700, 450, 100, 1, 0, 0, 0, 0);
	partial_expected(partial, 800, 600, 699, 0, 1, 1, 0, 0, 1, 0);
	partial_expected(partial, 800, 600, 700, 0, 1, 1, 0, 0, 0, 0);
	partial_expected(partial, 800, 600, 599, 510, 1, 90, 0, 0, 0, 90);
	partial_expected(partial, 800, 600, 600, 510, 1, 90, 0, 0, 0, 0);
	/* A monitor ending just before the first span pixel cannot overlap. */
	partial_expected(partial, 800, 600, 0, 100, 100, 100, 0, 0, 0, 0);
	partial_expected(partial, 800, 600, 100, 200, 580, 300, 0, 0, 0, 0);
}

static void partial_malformed_and_shrink(void)
{
	uint32_t values[12];

	assert(!fvwm_ewmh_partial_valid(NULL, 800, 600));
	assert(!fvwm_ewmh_partial_valid(partial, 0, 600));
	assert(!fvwm_ewmh_partial_valid(partial, 800, -1));
	partial_expected(NULL, 800, 600, 0, 0, 800, 600, 0, 0, 0, 0);
	for (unsigned i = 0; i < 12; i++)
		values[i] = partial[i];
	for (unsigned i = 0; i < 12; i++)
	{
		uint32_t saved = values[i];

		values[i] = UINT32_MAX;
		assert(!fvwm_ewmh_partial_valid(values, 800, 600));
		partial_expected(values, 800, 600, 0, 0, 800, 600,
			0, 0, 0, 0);
		values[i] = saved;
	}
	for (unsigned i = 0; i < 4; i++)
	{
		unsigned span = 4 + i * 2;
		uint32_t saved = values[span];

		values[span] = values[span + 1] + 1;
		assert(!fvwm_ewmh_partial_valid(values, 800, 600));
		values[span] = saved;
		saved = values[span + 1];
		values[span + 1] = i < 2 ? 600 : 800;
		assert(!fvwm_ewmh_partial_valid(values, 800, 600));
		values[span + 1] = saved;
	}
	/* Every pair remains checked even when its edge reserves zero. */
	values[0] = 0;
	values[4] = 400;
	assert(!fvwm_ewmh_partial_valid(values, 800, 600));
	assert(fvwm_ewmh_partial_valid(partial, 700, 600));
	assert(!fvwm_ewmh_partial_valid(partial, 699, 600));
	assert(fvwm_ewmh_partial_valid(partial, 800, 450));
	assert(!fvwm_ewmh_partial_valid(partial, 800, 449));
	partial_expected(partial, 699, 600, 0, 0, 699, 600, 0, 0, 0, 0);
	partial_expected(partial, 800, 449, 0, 0, 800, 449, 0, 0, 0, 0);
}

static void partial_geometry_and_arithmetic(void)
{
	uint32_t tiny[12] = {1, 0, 1, 0};
	uint32_t large[12] = {INT_MAX, 0, INT_MAX, 0};

	assert(fvwm_ewmh_partial_valid(tiny, 1, 1));
	partial_expected(tiny, 1, 1, 0, 0, 1, 1, 1, 0, 1, 0);
	for (unsigned i = 0; i < 4; i++)
		large[5 + i * 2] = INT_MAX - 1;
	assert(fvwm_ewmh_partial_valid(large, INT_MAX, INT_MAX));
	partial_expected(large, INT_MAX, INT_MAX,
		INT_MAX - 2, INT_MAX - 2, 2, 2, 2, 0, 2, 0);
	large[1] = 1;
	assert(!fvwm_ewmh_partial_valid(large, INT_MAX, INT_MAX));
	large[1] = 0;
	large[3] = 1;
	assert(!fvwm_ewmh_partial_valid(large, INT_MAX, INT_MAX));
	partial_expected(partial, 800, 600, -1, 0, 800, 600, 0, 0, 0, 0);
	partial_expected(partial, 800, 600, 0, -1, 800, 600, 0, 0, 0, 0);
	partial_expected(partial, 800, 600, 1, 0, 800, 600, 0, 0, 0, 0);
	partial_expected(partial, 800, 600, 0, 1, 800, 600, 0, 0, 0, 0);
	partial_expected(partial, 800, 600, 0, 0, 0, 600, 0, 0, 0, 0);
	partial_expected(partial, 800, 600, 0, 0, 800, -1, 0, 0, 0, 0);
	partial_expected(partial, 800, 600, INT_MAX, INT_MAX,
		INT_MAX, INT_MAX, 0, 0, 0, 0);
	partial_expected(partial, 800, 600, INT_MIN, INT_MIN,
		INT_MAX, INT_MAX, 0, 0, 0, 0);
	/* Zero distances are valid and an output may reuse the input prefix. */
	for (unsigned i = 0; i < 4; i++)
		tiny[i] = 0;
	assert(fvwm_ewmh_partial_valid(tiny, 1, 1));
	partial_expected(tiny, 1, 1, 0, 0, 1, 1, 0, 0, 0, 0);
	for (unsigned i = 0; i < 12; i++)
		tiny[i] = partial[i];
	fvwm_ewmh_partial_edges(tiny, 800, 600, 60, 30, 700, 540, tiny);
	assert(tiny[0] == 40 && tiny[1] == 80 &&
		tiny[2] == 50 && tiny[3] == 60);
	fvwm_ewmh_partial_edges(NULL, 0, 0, 0, 0, 0, 0, NULL);
}

int main(void)
{
	uint32_t edges[4] = { 10, 20, 30, 40 };
	long out[4];

	assert(fvwm_ewmh_strut_valid(edges, 800, 600));
	fvwm_ewmh_workarea(800, 600, edges, out);
	assert(out[0] == 10 && out[1] == 30 &&
		out[2] == 770 && out[3] == 530);
	assert(!fvwm_ewmh_strut_valid(NULL, 800, 600));
	assert(!fvwm_ewmh_strut_valid(edges, 0, 600));
	assert(!fvwm_ewmh_strut_valid(edges, 800, -1));
	for (unsigned i = 0; i < 4; i++)
	{
		uint32_t saved = edges[i];

		edges[i] = UINT32_MAX;
		assert(!fvwm_ewmh_strut_valid(edges, INT_MAX, INT_MAX));
		edges[i] = saved;
	}
	edges[0] = edges[1] = INT_MAX;
	assert(!fvwm_ewmh_strut_valid(edges, INT_MAX, INT_MAX));
	fvwm_ewmh_workarea(800, 600, edges, out);
	assert(out[0] == 800 && out[2] == 0);
	/* Independently check containment and exact ordinary subtraction over
	 * every pair of opposing reservations on a small viewport. */
	for (unsigned left = 0; left <= 65; left++)
		for (unsigned right = 0; right <= 65; right++)
		{
			edges[0] = left;
			edges[1] = right;
			edges[2] = right;
			edges[3] = left;
			assert(fvwm_ewmh_strut_valid(edges, 64, 64) ==
				(left + right <= 64));
			fvwm_ewmh_workarea(64, 64, edges, out);
			assert(out[0] >= 0 && out[1] >= 0 &&
				out[2] >= 0 && out[3] >= 0);
			assert(out[0] + out[2] <= 64 &&
				out[1] + out[3] <= 64);
			if (left + right <= 64)
				assert(out[2] == 64 - left - right &&
					out[3] == 64 - left - right);
		}
	partial_clipping();
	partial_malformed_and_shrink();
	partial_geometry_and_arithmetic();
	return 0;
}
