#ifndef FVWM_EWMH_FULLSCREEN_POLICY_H
#define FVWM_EWMH_FULLSCREEN_POLICY_H

#include "libs/monitor_topology.h"

/* The protocol indexes active server order, not snapshot sorting order.
 * Facts are borrowed from one committed topology generation. */
static inline bool fvwm_ewmh_fullscreen_rect(
	const monitor_topology_snapshot *snapshot, const long request[5],
	int root_width, int root_height, int out[4])
{
	const monitor_topology_monitor *selected[4] = {NULL};
	int64_t left, right, top, bottom;

	if (!out)
		return false;
	for (unsigned i = 0; i < 4; i++)
		out[i] = 0;
	if (!snapshot || !snapshot->monitors || !snapshot->epoch ||
	    snapshot->monitor_count <= 0 || !request ||
	    root_width <= 0 || root_height <= 0 ||
	    request[4] < 0 || request[4] > 2)
		return false;
	for (unsigned i = 0; i < 4; i++)
		if (request[i] < 0 || request[i] >= snapshot->monitor_count)
			return false;
	/* Resolve all four roles in one scan. Duplicate facts cannot select
	 * an arbitrary geometry for the same server index. */
	for (int i = 0; i < snapshot->monitor_count; i++)
	{
		const monitor_topology_monitor *monitor = &snapshot->monitors[i];

		if (monitor->server_index < 0 ||
		    monitor->server_index >= snapshot->monitor_count)
			return false;
		for (unsigned j = 0; j < 4; j++)
		{
			if (monitor->server_index != request[j])
				continue;
			if (selected[j])
				return false;
			selected[j] = monitor;
		}
	}
	for (unsigned i = 0; i < 4; i++)
	{
		const monitor_topology_monitor *monitor = selected[i];

		if (!monitor || monitor->x < 0 || monitor->y < 0 ||
		    monitor->width <= 0 || monitor->height <= 0 ||
		    (int64_t)monitor->x + monitor->width > root_width ||
		    (int64_t)monitor->y + monitor->height > root_height)
			return false;
	}
	top = selected[0]->y;
	bottom = (int64_t)selected[1]->y + selected[1]->height;
	left = selected[2]->x;
	right = (int64_t)selected[3]->x + selected[3]->width;
	if (right <= left || bottom <= top ||
	    right - left > 32767 || bottom - top > 32767)
		return false;
	/* Each chosen edge needs positive-length contact. A monitor may
	 * extend beyond other edges, including in corner and L layouts. */
	for (unsigned i = 0; i < 4; i++)
	{
		const monitor_topology_monitor *monitor = selected[i];
		int64_t start = i < 2 ? monitor->x : monitor->y;
		int64_t end = start + (i < 2 ? monitor->width : monitor->height);
		int64_t low = i < 2 ? left : top;
		int64_t high = i < 2 ? right : bottom;

		if (start >= high || end <= low)
			return false;
	}
	out[0] = (int)left;
	out[1] = (int)top;
	out[2] = (int)(right - left);
	out[3] = (int)(bottom - top);
	return true;
}

#endif
