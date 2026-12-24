/* This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2, or any later version.
 */
#include "config.h"
#ifdef AETHER_DESKTOP_IPC
#include "libs/aether_ipc_check.h"
#include <sys/socket.h>
#include <sys/time.h>
#include <time.h>
#include <errno.h>

struct event_base;
int __real_evsig_init_(struct event_base *base);
int __wrap_evsig_init_(struct event_base *base);
int __wrap_evutil_make_internal_pipe_(int pair[2]);
int __wrap_gettimeofday(struct timeval *out, void *zone);

/* The installed service subscribes to no signals. X11 and MFL each
 * need a listener and two connected ends, filling the Owner's six slots.
 * The pinned event base initializes both signal descriptors to -1. */
int __wrap_evsig_init_(struct event_base *base)
{
	if (aether_ipc_installed_service())
		return 0;
	return __real_evsig_init_(base);
}

/* poll_init in the pinned libevent ignores evsig_init_ failure. The
 * single-base diagnostic must check that the wakeup pair was created. */
static int pair_ready;

int aether_event_pair_ready(void)
{
	return pair_ready;
}

/* Libevent creates a wakeup pair when initializing its poll backend,
 * even without a signal subscription. Both service pipes already belong
 * to the module protocol. Use libevent's socketpair alternative directly. */
int __wrap_evutil_make_internal_pipe_(int pair[2])
{
	pair[0] = pair[1] = -1;
	int result = socketpair(AF_UNIX,
		SOCK_STREAM | SOCK_CLOEXEC | SOCK_NONBLOCK, 0, pair);
	pair_ready = result == 0;
	return result;
}

/* Timers run on CLOCK_MONOTONIC. Libevent also samples wall time for
 * its cache and weak poll-order seed without checking for failure.
 * The pinned musl gettimeofday ignores clock_gettime failure too.
 * Initialize both fields even while wall time is unavailable. */
int __wrap_gettimeofday(struct timeval *out, void *zone)
{
	struct timespec now;

	if (out == NULL)
		return 0;
	*out = (struct timeval){0};
	if (zone != NULL)
	{
		errno = ENOTSUP;
		return -1;
	}
	if (clock_gettime(CLOCK_REALTIME, &now) < 0)
		return -1;
	out->tv_sec = now.tv_sec;
	out->tv_usec = now.tv_nsec / 1000;
	return 0;
}
#endif
