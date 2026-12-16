/* This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2 of the License, or
 * (at your option) any later version.
 */
#include "config.h"
#include "libs/content_payload.h"
#include <inttypes.h>
#include <signal.h>
#include <stdio.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/resource.h>
#include <sys/stat.h>
#include <unistd.h>

#if !defined(CONTENT_REGION_PROBE) || defined(CONTENT_PAYLOAD_TEST)
#error Regional observation requires its direct-syscall test-only entry
#endif
#if !defined(__linux__) && !defined(__FreeBSD__) && !defined(__OpenBSD__)
#error Regional observation is limited to the authorized guest platforms
#endif

/* Uninstalled, non-forking synthetic child. The guest supervisor owns local
 * core-policy preflight, clean environment, fresh private cwd, signal wait,
 * bounded ELF inspection and deletion. Never use clipboard or private bytes.
 * This declaration has no installed header or production-build symbol. */
extern enum content_payload_result content_region_probe_prepare(size_t page,
	struct content_payload_region *region,
	struct content_payload_error *error);

static int fail(const char *message)
{
	fprintf(stderr, "region: %s\n", message);
	return 1;
}

static bool set_access(struct content_payload_region *region, int protection)
{
	if (mprotect(region->data, region->rounded, protection) < 0)
		return false;
	region->closed = protection == PROT_NONE;
	return true;
}

static bool ordinary_prepare(size_t page, struct content_payload_region *region)
{
	region->mapped = 3 * page;
	region->rounded = page;
	region->mapping = mmap(NULL, region->mapped, PROT_NONE,
		MAP_PRIVATE | MAP_ANON, -1, 0);
	if (region->mapping == MAP_FAILED)
	{
		region->mapping = NULL;
		return false;
	}
	region->data = (unsigned char *)region->mapping + page;
	if (!set_access(region, PROT_READ | PROT_WRITE) ||
		mlock(region->data, page) < 0)
		return false;
	region->locked = true;
	return set_access(region, PROT_NONE);
}

static bool verify_pattern(const struct content_payload_region *region,
	unsigned char pattern)
{
	const volatile unsigned char *bytes = region->data;

	/* Force actual reads even when this fixture is built with optimization. */
	for (size_t i = 0; i < region->rounded; i++)
		if (bytes[i] != pattern)
			return false;
	return true;
}

static bool default_abort(void)
{
	struct sigaction action = {0};
	sigset_t signals;

	action.sa_handler = SIG_DFL;
	return sigemptyset(&action.sa_mask) == 0 &&
		sigemptyset(&signals) == 0 &&
		sigaddset(&signals, SIGABRT) == 0 &&
		sigaction(SIGABRT, &action, NULL) == 0 &&
		sigprocmask(SIG_UNBLOCK, &signals, NULL) == 0;
}

int main(int argc, char **argv)
{
	struct content_payload_region regions[2] = {0};
	struct content_payload_error error;
	const unsigned char patterns[2] = {0x53, 0xa7};
	struct rlimit core;
	struct stat directory;
	uid_t uid = getuid();
	long native_page;
	size_t page;

	if (argc != 2 || strcmp(argv[1], "--private-synthetic-region"))
		return fail("explicit synthetic invocation required");
	if (!uid || uid != geteuid())
		return fail("matching nonroot uid/euid required");
	if (stat(".", &directory) < 0 || !S_ISDIR(directory.st_mode) ||
		directory.st_uid != uid || (directory.st_mode & 07777) != 0700)
		return fail("private owned mode-0700 working directory required");
	if (getrlimit(RLIMIT_CORE, &core) < 0 ||
		core.rlim_cur != (rlim_t)33554432 ||
		core.rlim_max != (rlim_t)33554432)
		return fail("inherited 32-MiB core limits required");
	native_page = sysconf(_SC_PAGESIZE);
	if (native_page <= 0 || native_page > 65536 ||
		(native_page & (native_page - 1)))
		return fail("invalid native page size");
	page = (size_t)native_page;
	if (!default_abort())
		return fail("default unblocked abort unavailable");
	if (!ordinary_prepare(page, &regions[0]))
	{
		fail("ordinary preparation failed");
		goto cleanup;
	}
	if (content_region_probe_prepare(page, &regions[1], &error) !=
		CONTENT_PAYLOAD_OK)
	{
		fail("protected preparation failed");
		goto cleanup;
	}
	for (size_t i = 0; i < 2; i++)
	{
		if (!regions[i].mapping || !regions[i].locked ||
			!regions[i].closed || regions[i].rounded != page ||
			regions[i].mapped != 3 * page ||
			regions[i].data !=
				(unsigned char *)regions[i].mapping + page ||
			!set_access(&regions[i], PROT_READ | PROT_WRITE))
		{
			fail("paired geometry or access failed");
			goto cleanup;
		}
		memset(regions[i].data, patterns[i], page);
		if (!verify_pattern(&regions[i], patterns[i]))
		{
			fail("initial public pattern verification failed");
			goto cleanup;
		}
	}
	for (size_t i = 0; i < 2; i++)
		if (!set_access(&regions[i], PROT_NONE))
		{
			fail("paired close failed");
			goto cleanup;
		}
	for (size_t i = 0; i < 2; i++)
		if (!set_access(&regions[i], PROT_READ | PROT_WRITE) ||
			!verify_pattern(&regions[i], patterns[i]))
		{
			fail("reopened public pattern verification failed");
			goto cleanup;
		}
	if (printf("region-v1 %ju %ju %zu %ju %ju %d\n",
		(uintmax_t)getpid(), (uintmax_t)uid, page,
		(uintmax_t)(uintptr_t)regions[0].data,
		(uintmax_t)(uintptr_t)regions[1].data, SIGABRT) < 0 ||
		fflush(stdout) != 0)
	{
		fail("readiness output failed");
		goto cleanup;
	}
	/* Success requires the supervisor's actual SIGABRT wait and ELF verdict. */
	(void)raise(SIGABRT);
	fail("abort returned unexpectedly");

cleanup:
	for (size_t i = 0; i < 2; i++)
		if (regions[i].mapping &&
			munmap(regions[i].mapping, regions[i].mapped) < 0)
			fail("mapping release failed");
	return 1;
}
