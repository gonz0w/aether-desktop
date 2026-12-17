#ifndef KEYSTORE_TEST_REGION_H
#define KEYSTORE_TEST_REGION_H

#include <sys/types.h>
#include <sys/mman.h>
#include <errno.h>
#include <stddef.h>
#include <string.h>

/* Private probes only. Mirror the platform policy in libs/content_payload.c
 * for these page-sized test mappings. Never fall back to pageable storage.
 * The mapping flags apply at creation and remain on the inherited mapping.
 * Each process must establish its own lock after fork. */
static int trial_lock_attempted;

static int trial_protect(void *p, size_t bytes)
{
#if defined(MADV_DONTDUMP)
	if (madvise(p, bytes, MADV_DONTDUMP) != 0)
		return -1;
#elif defined(MADV_NOCORE)
	if (madvise(p, bytes, MADV_NOCORE) != 0)
		return -1;
#elif !defined(MAP_CONCEAL) && !defined(MAP_NOCORE)
#error Regional dump exclusion is required for the keystore probes
#endif
	trial_lock_attempted = 1;
	return mlock(p, bytes);
}

static int trial_map(void **out, size_t bytes, int shared)
{
	int flags = MAP_ANON | (shared ? MAP_SHARED : MAP_PRIVATE);
	void *p;

	*out = NULL;
	trial_lock_attempted = 0;
#if defined(MAP_CONCEAL)
	flags |= MAP_CONCEAL;
#elif defined(MAP_NOCORE)
	flags |= MAP_NOCORE;
#endif
	p = mmap(NULL, bytes, PROT_READ | PROT_WRITE, flags, -1, 0);
	if (p == MAP_FAILED)
		return -1;
	if (trial_protect(p, bytes) != 0)
	{
		int error = errno;

		if (munmap(p, bytes) != 0)
		{
			trial_lock_attempted = 0;
			return -1;
		}
		errno = error;
		return -1;
	}
	*out = p;
	return 0;
}

static int trial_release(void *p, size_t bytes)
{
	const volatile unsigned char *data = p;
	unsigned char remaining = 0;
	size_t i;
	int status;

	explicit_bzero(p, bytes);
	for (i = 0; i < bytes; i++)
		remaining |= data[i];
	status = munlock(p, bytes);
	if (munmap(p, bytes) != 0 || remaining != 0)
		return -1;
	return status;
}

#endif
