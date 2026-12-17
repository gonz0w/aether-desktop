#ifndef KEYSTORE_OPENBSD_MEMORY_H
#define KEYSTORE_OPENBSD_MEMORY_H

#include <stdbool.h>
#include <stddef.h>

/* Test-only, single-threaded, disposable worker. A non-NULL control
 * never admits a request. The worker exits with its stack still wired. */
size_t openbsd_snapshot_bytes(void);
bool openbsd_memory_start(void *scratch, void **slots, size_t count,
	size_t page, void *state, void *matrix, size_t bytes,
	const char *control);
bool openbsd_memory_check(void *scratch);
bool openbsd_wired_stack(void *scratch, const void *object, size_t bytes);

#endif
