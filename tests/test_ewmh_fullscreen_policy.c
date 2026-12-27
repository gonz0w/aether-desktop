/* This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2 of the License, or
 * (at your option) any later version.
 */
#include "config.h"

#include <assert.h>
#include <limits.h>

#include "fvwm/ewmh_fullscreen_policy.h"

static void expect_rect(const monitor_topology_snapshot *snapshot,
	const long request[5], int root_width, int root_height,
	bool valid, int x, int y, int width, int height)
{
	int out[4] = {-1, -1, -1, -1};

	assert(fvwm_ewmh_fullscreen_rect(snapshot, request,
		root_width, root_height, out) == valid);
	assert(out[0] == x && out[1] == y &&
		out[2] == width && out[3] == height);
}

static void unordered_and_layouts(void)
{
	monitor_topology_monitor monitors[] = {
		{.server_index = 3, .x = 400, .y = 300,
			.width = 400, .height = 300},
		{.server_index = 0, .x = 0, .y = 0,
			.width = 400, .height = 300},
		{.server_index = 2, .x = 0, .y = 300,
			.width = 400, .height = 300},
		{.server_index = 1, .x = 400, .y = 0,
			.width = 400, .height = 300}
	};
	monitor_topology_snapshot snapshot = {
		.monitors = monitors, .monitor_count = 4, .epoch = 9
	};
	long request[5] = {0, 3, 2, 1, 0};

	for (long source = 0; source <= 2; source++)
	{
		request[4] = source;
		expect_rect(&snapshot, request, 800, 600, true, 0, 0, 800, 600);
	}
	for (unsigned i = 0; i < 4; i++)
		request[i] = 1;
	expect_rect(&snapshot, request, 800, 600, true, 400, 0, 400, 300);
	/* A diagonal corner arrangement need not fill the chosen rectangle. */
	request[0] = request[2] = 0;
	request[1] = request[3] = 3;
	expect_rect(&snapshot, request, 800, 600, true, 0, 0, 800, 600);
	/* Nor does an L layout need a monitor in its upper-right quadrant. */
	monitors[0].server_index = 1;
	snapshot.monitor_count = 3;
	request[1] = request[3] = 1;
	expect_rect(&snapshot, request, 800, 600, true, 0, 0, 800, 600);
}

static void offsets_and_edge_contacts(void)
{
	monitor_topology_monitor monitors[] = {
		{.server_index = 0, .x = 0, .y = 50,
			.width = 600, .height = 500},
		{.server_index = 1, .x = 300, .y = 250,
			.width = 600, .height = 200},
		{.server_index = 2, .x = 100, .y = 0,
			.width = 700, .height = 300},
		{.server_index = 3, .x = 700, .y = 100,
			.width = 100, .height = 500}
	};
	monitor_topology_snapshot snapshot = {
		.monitors = monitors, .monitor_count = 4, .epoch = 1
	};
	long request[5] = {0, 1, 2, 3, 1};

	/* Every chosen monitor extends outside some other rectangle edge. */
	expect_rect(&snapshot, request, 1000, 700, true, 100, 50, 700, 400);
	for (unsigned i = 0; i < 4; i++)
	{
		monitor_topology_monitor saved = monitors[i];

		if (i < 2)
		{
			monitors[i].x = 0;
			monitors[i].width = 100;
		}
		else
		{
			monitors[i].y = 450;
			monitors[i].height = 100;
		}
		/* Corner-only contact does not constitute an edge overlap. */
		expect_rect(&snapshot, request, 1000, 700, false, 0, 0, 0, 0);
		monitors[i] = saved;
	}
	request[2] = 3;
	request[3] = 0;
	expect_rect(&snapshot, request, 1000, 700, false, 0, 0, 0, 0);
	request[2] = 2;
	request[3] = 3;
	request[0] = 3;
	request[1] = 2;
	/* These roles still form a positive, correctly touching rectangle. */
	expect_rect(&snapshot, request, 1000, 700, true, 100, 100, 700, 200);
	monitors[3].y = 300;
	expect_rect(&snapshot, request, 1000, 900, false, 0, 0, 0, 0);
	monitors[3].y = 301;
	expect_rect(&snapshot, request, 1000, 900, false, 0, 0, 0, 0);
}

static void malformed_requests_and_facts(void)
{
	monitor_topology_monitor monitor = {
		.server_index = 0, .x = 10, .y = 20, .width = 300, .height = 200
	};
	monitor_topology_snapshot snapshot = {
		.monitors = &monitor, .monitor_count = 1, .epoch = 1
	};
	long request[5] = {0, 0, 0, 0, 2};
	static const long invalid[] = {-1, 1, LONG_MIN, LONG_MAX};

	expect_rect(&snapshot, request, 500, 400, true, 10, 20, 300, 200);
	for (unsigned i = 0; i < 4; i++)
		for (unsigned j = 0; j < sizeof(invalid) / sizeof(invalid[0]); j++)
		{
			request[i] = invalid[j];
			expect_rect(&snapshot, request, 500, 400, false, 0, 0, 0, 0);
			request[i] = 0;
		}
	for (long source = -1; source <= 3; source += 4)
	{
		request[4] = source;
		expect_rect(&snapshot, request, 500, 400, false, 0, 0, 0, 0);
	}
	request[4] = LONG_MAX;
	expect_rect(&snapshot, request, 500, 400, false, 0, 0, 0, 0);
	request[4] = 0;
	expect_rect(NULL, request, 500, 400, false, 0, 0, 0, 0);
	expect_rect(&snapshot, NULL, 500, 400, false, 0, 0, 0, 0);
	expect_rect(&snapshot, request, 0, 400, false, 0, 0, 0, 0);
	expect_rect(&snapshot, request, 500, -1, false, 0, 0, 0, 0);
	snapshot.epoch = 0;
	expect_rect(&snapshot, request, 500, 400, false, 0, 0, 0, 0);
	snapshot.epoch = 1;
	snapshot.monitors = NULL;
	expect_rect(&snapshot, request, 500, 400, false, 0, 0, 0, 0);
	snapshot.monitors = &monitor;
	snapshot.monitor_count = 0;
	expect_rect(&snapshot, request, 500, 400, false, 0, 0, 0, 0);
	snapshot.monitor_count = -1;
	expect_rect(&snapshot, request, 500, 400, false, 0, 0, 0, 0);
	snapshot.monitor_count = 1;
	monitor.server_index = -1;
	expect_rect(&snapshot, request, 500, 400, false, 0, 0, 0, 0);
	monitor.server_index = 1;
	expect_rect(&snapshot, request, 500, 400, false, 0, 0, 0, 0);
	monitor.server_index = 0;
	assert(!fvwm_ewmh_fullscreen_rect(&snapshot, request, 500, 400, NULL));
}

static void geometry_limits_and_shrink(void)
{
	monitor_topology_monitor monitors[2] = {
		{.server_index = 0, .x = 10, .y = 20,
			.width = 300, .height = 200},
		{.server_index = 1, .x = 10, .y = 20,
			.width = 300, .height = 200}
	};
	monitor_topology_snapshot snapshot = {
		.monitors = monitors, .monitor_count = 2, .epoch = 1
	};
	long request[5] = {0};
	static const int invalid[] = {-1, 0, INT_MIN};

	monitors[1].server_index = 0;
	expect_rect(&snapshot, request, 500, 400, false, 0, 0, 0, 0);
	monitors[1].server_index = 1;
	request[0] = 1;
	monitors[1].server_index = 0;
	expect_rect(&snapshot, request, 500, 400, false, 0, 0, 0, 0);
	monitors[1].server_index = 1;
	request[0] = 0;
	for (unsigned i = 0; i < sizeof(invalid) / sizeof(invalid[0]); i++)
	{
		monitors[0].width = invalid[i];
		expect_rect(&snapshot, request, 500, 400, false, 0, 0, 0, 0);
		monitors[0].width = 300;
		monitors[0].height = invalid[i];
		expect_rect(&snapshot, request, 500, 400, false, 0, 0, 0, 0);
		monitors[0].height = 200;
	}
	expect_rect(&snapshot, request, 309, 400, false, 0, 0, 0, 0);
	expect_rect(&snapshot, request, 500, 219, false, 0, 0, 0, 0);
	expect_rect(&snapshot, request, 310, 220, true, 10, 20, 300, 200);
	monitors[0].x = -1;
	expect_rect(&snapshot, request, 500, 400, false, 0, 0, 0, 0);
	monitors[0].x = 10;
	monitors[0].y = -1;
	expect_rect(&snapshot, request, 500, 400, false, 0, 0, 0, 0);
	monitors[0].x = monitors[0].y = 0;
	monitors[0].width = monitors[0].height = 1;
	expect_rect(&snapshot, request, 1, 1, true, 0, 0, 1, 1);
	monitors[0].x = 10;
	monitors[0].y = 20;
	monitors[0].width = monitors[0].height = 32767;
	expect_rect(&snapshot, request, INT_MAX, INT_MAX,
		true, 10, 20, 32767, 32767);
	monitors[0].width = 32768;
	expect_rect(&snapshot, request, INT_MAX, INT_MAX, false, 0, 0, 0, 0);
	monitors[0].width = 32767;
	monitors[0].height = 32768;
	expect_rect(&snapshot, request, INT_MAX, INT_MAX, false, 0, 0, 0, 0);
	monitors[0].x = monitors[0].y = INT_MAX - 100;
	monitors[0].width = monitors[0].height = 100;
	expect_rect(&snapshot, request, INT_MAX, INT_MAX,
		true, INT_MAX - 100, INT_MAX - 100, 100, 100);
	monitors[0].width = INT_MAX;
	expect_rect(&snapshot, request, INT_MAX, INT_MAX, false, 0, 0, 0, 0);
	monitors[0].width = 100;
	monitors[0].height = INT_MAX;
	expect_rect(&snapshot, request, INT_MAX, INT_MAX, false, 0, 0, 0, 0);
}

int main(void)
{
	unordered_and_layouts();
	offsets_and_edge_contacts();
	malformed_requests_and_facts();
	geometry_limits_and_shrink();
	return 0;
}
