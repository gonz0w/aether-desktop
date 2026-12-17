/* This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2 of the License, or
 * (at your option) any later version.
 */
#include "config.h"
#include <sys/types.h>
#include <sys/mman.h>
#include <sys/resource.h>
#include <sys/sysctl.h>
#include <errno.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>
#include "keystore_openbsd_memory.h"

/* One bounded snapshot of this worker alone. Reject truncation, holes
 * in expected spans and unknown stack identity. Never log addresses. */
struct snapshot {
	struct kinfo_vmentry *entries;
	size_t count, mapped, inaccessible, writable, unwired;
	const struct kinfo_vmentry *stack;
};

/* The kernel may wire the output buffer during the query. Keep it
 * separate from the measured stack and lock it before the first call. */
size_t openbsd_snapshot_bytes(void)
{
	return 512 * sizeof(struct kinfo_vmentry);
}

static size_t extent(const struct kinfo_vmentry *entry)
{
	return entry->kve_end - entry->kve_start;
}

static bool writable(const struct kinfo_vmentry *entry)
{
	return (entry->kve_protection & KVE_PROT_WRITE) != 0;
}

static bool snapshot(struct snapshot *map)
{
	int name[] = {CTL_KERN, KERN_PROC_VMMAP, getpid()};
	uintptr_t here = (uintptr_t)&name;
	struct kinfo_vmentry *entries = map->entries;
	size_t bytes = openbsd_snapshot_bytes(), i;
	uintptr_t previous = 0;

	memset(map, 0, sizeof(*map));
	map->entries = entries;
	memset(entries, 0, bytes);
	if (sysctl(name, 3, map->entries, &bytes, NULL, 0) != 0 ||
		bytes >= openbsd_snapshot_bytes() || bytes % sizeof(*entries))
		return false;
	map->count = bytes / sizeof(map->entries[0]);
	for (i = 0; i < map->count; i++)
	{
		const struct kinfo_vmentry *e = &map->entries[i];
		size_t len;

		if (e->kve_start < previous || e->kve_end < e->kve_start ||
			e->kve_wired_count < 0)
			return false;
		previous = e->kve_end;
		len = extent(e);
		if (len == 0 || (e->kve_etype & KVE_ET_HOLE))
			continue;
		/* Disjoint, sorted extents bound the sums by the address
		 * space. Inaccessible reservations count separately. */
		map->mapped += len;
		if (e->kve_protection == KVE_PROT_NONE)
			map->inaccessible += len;
		if (!writable(e))
			continue;
		map->writable += len;
		if (!e->kve_wired_count)
			map->unwired += len;
		if (here >= e->kve_start && here < e->kve_end &&
			(e->kve_etype & KVE_ET_STACK))
			map->stack = e;
	}
	if (!map->stack)
		fprintf(stderr, "FAIL stack identity entries=%zu writable=%zu\n",
			map->count, map->writable);
	return map->stack != NULL;
}

static bool covered(const struct snapshot *map, const void *ptr, size_t bytes)
{
	uintptr_t base = (uintptr_t)ptr;
	size_t i;

	if (!ptr || !bytes || bytes > UINTPTR_MAX - base)
		return false;
	for (i = 0; i < map->count; i++)
	{
		const struct kinfo_vmentry *e = &map->entries[i];

		if (e->kve_start <= base && base + bytes <= e->kve_end)
			return writable(e) && e->kve_wired_count > 0 &&
				(e->kve_etype & KVE_ET_CONCEAL) &&
				!(e->kve_etype & KVE_ET_HOLE);
	}
	return false;
}

static bool lock_entry(const struct kinfo_vmentry *entry)
{
	return mlock((void *)entry->kve_start, extent(entry)) == 0;
}

static bool protected_map(struct snapshot *map)
{
	struct rlimit core;

	return getrlimit(RLIMIT_CORE, &core) == 0 && !core.rlim_cur &&
		!core.rlim_max && snapshot(map) && !map->unwired &&
		map->stack->kve_wired_count > 0;
}

bool openbsd_memory_check(void *scratch)
{
	struct snapshot map = {.entries = scratch};

	return protected_map(&map);
}

bool openbsd_wired_stack(void *scratch, const void *object, size_t bytes)
{
	struct snapshot map = {.entries = scratch};
	uintptr_t start = (uintptr_t)object;

	return object && bytes && bytes <= UINTPTR_MAX - start &&
		protected_map(&map) && start >= map.stack->kve_start &&
		start + bytes <= map.stack->kve_end;
}

/* A fresh writable mapping must arrive wired without a second mlock.
 * For the loss control, unwire only this empty test page and require
 * a complete snapshot reporting the precise uncovered extent. */
static bool check_future(struct snapshot *map, size_t page, bool lose)
{
	void *p;
	bool ok;

	p = mmap(NULL, page, PROT_READ | PROT_WRITE,
		MAP_ANON | MAP_PRIVATE | MAP_CONCEAL, -1, 0);
	if (p == MAP_FAILED)
		return false;
	ok = protected_map(map) && covered(map, p, page);
	if (ok && lose)
		ok = munlock(p, page) == 0 &&
			!openbsd_memory_check(map->entries) && snapshot(map) &&
			map->unwired == page &&
			!covered(map, p, page);
	if (!ok)
		fprintf(stderr, "FAIL future loss=%d unwired=%zu errno=%d\n",
			lose, map->unwired, errno);
	if (munmap(p, page) != 0)
		return false;
	return ok && protected_map(map);
}

static bool refuse_stack(const struct snapshot *map, struct rlimit limit,
	size_t region_bytes)
{
	struct rlimit after;
	int error;

	if (limit.rlim_cur <= region_bytes || map->stack->kve_wired_count)
		return false;
	limit.rlim_cur = region_bytes;
	if (setrlimit(RLIMIT_MEMLOCK, &limit) ||
		getrlimit(RLIMIT_MEMLOCK, &after) ||
		after.rlim_cur != limit.rlim_cur ||
		after.rlim_max != limit.rlim_max || lock_entry(map->stack))
		return false;
	error = errno;
	printf("stack-denial limit=%zu errno=%d admitted=0\n",
		region_bytes, error);
	return error == EAGAIN && !openbsd_memory_check(map->entries);
}

bool openbsd_memory_start(void *scratch, void **slots, size_t count,
	size_t page, void *state, void *matrix, size_t bytes,
	const char *control)
{
	struct snapshot map = {.entries = scratch};
	struct rlimit limit, after, core = {0, 0};
	size_t i, regions;

	if (!page || openbsd_snapshot_bytes() % page ||
		bytes > SIZE_MAX - openbsd_snapshot_bytes() ||
		count >= (SIZE_MAX - bytes - openbsd_snapshot_bytes()) / page ||
		setrlimit(RLIMIT_CORE, &core) ||
		getrlimit(RLIMIT_MEMLOCK, &limit) || !snapshot(&map))
	{
		fprintf(stderr, "FAIL initial map errno=%d\n", errno);
		return false;
	}
	regions = bytes + (count + 1) * page + openbsd_snapshot_bytes();
	printf("initial limit=%llu hard=%llu mapped=%zu none=%zu "
		"writable=%zu unwired=%zu stack=%zu regions=%zu\n",
		(unsigned long long)limit.rlim_cur,
		(unsigned long long)limit.rlim_max, map.mapped,
		map.inaccessible, map.writable, map.unwired,
		extent(map.stack), regions);
	if (!covered(&map, scratch, openbsd_snapshot_bytes()) ||
		!covered(&map, state, page) || !covered(&map, matrix, bytes))
	{
		fprintf(stderr, "FAIL state or matrix coverage\n");
		return false;
	}
	for (i = 0; i < count; i++)
		if (!covered(&map, slots[i], page))
		{
			fprintf(stderr, "FAIL slot coverage index=%zu\n", i);
			return false;
		}
	if (control && strcmp(control, "--observe-all") == 0)
	{
		int result = mlockall(MCL_CURRENT | MCL_FUTURE);
		int error = result ? errno : 0;

		printf("whole result=%d errno=%d admitted=0\n", result, error);
		/* This control exits immediately. Never reuse its lock state. */
		return result == -1 && error == ENOMEM;
	}
	if (control && strcmp(control, "--deny-stack") == 0)
		return refuse_stack(&map, limit, regions);
	if (control && strcmp(control, "--lose-page") != 0)
		return false;
	/* The stack is already in use. Do not replace it or unlock it
	 * on return. Keep the existing region locks until their wipes. */
	for (i = 0; i < map.count; i++)
	{
		const struct kinfo_vmentry *e = &map.entries[i];

		if (extent(e) && !(e->kve_etype & KVE_ET_HOLE) &&
			writable(e) && !e->kve_wired_count && !lock_entry(e))
		{
			fprintf(stderr, "FAIL lock size=%zu errno=%d\n",
				extent(e), errno);
			return false;
		}
	}
	if (mlockall(MCL_FUTURE) != 0 ||
		!check_future(&map, page, control != NULL) ||
		getrlimit(RLIMIT_MEMLOCK, &after) ||
		limit.rlim_cur != after.rlim_cur ||
		limit.rlim_max != after.rlim_max)
		return false;
	printf("wired writable=%zu unwired=%zu stack=%zu "
		"concealed-regions=%zu future=ok core=0/0 limits=unchanged\n",
		map.writable, map.unwired, extent(map.stack), count + 3);
	if (control)
		puts("lost-page=refused admitted=0");
	return true;
}
