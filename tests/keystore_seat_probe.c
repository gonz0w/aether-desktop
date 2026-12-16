/* This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2 of the License, or
 * (at your option) any later version.
 */
#include "config.h"
#include <sys/types.h>
#include <sys/ioctl.h>
#include <errno.h>
#include <stdbool.h>
#include <stdio.h>
#include <unistd.h>
#if defined(__linux__)
#include <pty.h>
#include <linux/vt.h>
#define QUERY_NAME "VT_GETSTATE"
#elif defined(__FreeBSD__)
#include <libutil.h>
#include <sys/consio.h>
#define QUERY_NAME "VT_GETACTIVE"
#elif defined(__OpenBSD__)
#include <time.h>
#include <util.h>
#include <dev/wscons/wsconsio.h>
#define QUERY_NAME "WSDISPLAYIO_GTYPE"
#else
#error Unsupported platform for this disposable seat probe
#endif

/* A fresh PTY supplies a negative control, with no reads, writes, controlling
 * terminal acquisition or session switch. No live trust adapter exists. */
struct observation {
	bool terminal, queried;
	int query_result, query_errno;
};
struct evidence {
	bool terminal, console, attention, exclusive_io;
	bool authenticated_session, verified_return;
	unsigned request_generation, session_generation;
};

static struct observation inspect_descriptor(int fd)
{
	struct observation result = {false, false, -1, 0};
#if defined(__linux__)
	struct vt_stat identity = {0};
#elif defined(__FreeBSD__)
	int identity = 0;
#else
	unsigned int identity = 0;
#endif

	result.terminal = isatty(fd) == 1;
	if (!result.terminal)
		return result;
	/* Only this probe's newly allocated slave PTY reaches the ioctl. */
	result.queried = true;
	errno = 0;
#if defined(__linux__)
	result.query_result = ioctl(fd, VT_GETSTATE, &identity);
#elif defined(__FreeBSD__)
	result.query_result = ioctl(fd, VT_GETACTIVE, &identity);
#elif defined(__OpenBSD__)
	result.query_result = ioctl(fd, WSDISPLAYIO_GTYPE, &identity);
#endif
	if (result.query_result < 0)
		result.query_errno = errno;
	return result;
}

static bool candidate_admit(const struct evidence *evidence)
{
	return evidence->terminal && evidence->console &&
		evidence->attention && evidence->exclusive_io &&
		evidence->authenticated_session && evidence->verified_return &&
		evidence->request_generation != 0 &&
		evidence->request_generation == evidence->session_generation;
}

static bool denial_controls(void)
{
	unsigned test;

	/* Each incomplete premise must deny. The complete synthetic premise
	 * is never submitted as authorization for a real or simulated prompt. */
	for (test = 0; test < 8; test++)
	{
		struct evidence candidate = {true, true, true, true,
			true, true, 1, 1};

		switch (test)
		{
		case 0: candidate.terminal = false; break;
		case 1: candidate.console = false; break;
		case 2: candidate.attention = false; break;
		case 3: candidate.exclusive_io = false; break;
		case 4: candidate.authenticated_session = false; break;
		case 5: candidate.verified_return = false; break;
		case 6: candidate.request_generation = 0; break;
		case 7: candidate.session_generation = 2; break;
		}
		if (candidate_admit(&candidate))
			return false;
	}
	return true;
}

int main(void)
{
	int fds[4] = {-1, -1, -1, -1};
	struct observation terminal = {0}, pipe_end = {0};
	struct evidence current = {0};
	const char *stage = "identity";
	int result = 1;
	size_t i;

	if (getuid() == 0 || getuid() != geteuid())
		goto cleanup;
	stage = "private-pipe";
	if (pipe(fds) != 0)
		goto cleanup;
	stage = "private-pty";
	if (openpty(&fds[2], &fds[3], NULL, NULL, NULL) != 0)
		goto cleanup;
	stage = "descriptor-controls";
	pipe_end = inspect_descriptor(fds[0]);
	terminal = inspect_descriptor(fds[3]);
	if (pipe_end.terminal || pipe_end.queried || !terminal.terminal ||
		!terminal.queried)
		goto cleanup;
	current.terminal = terminal.terminal;
	current.console = terminal.query_result >= 0;
	stage = "entry-refusal";
	if (candidate_admit(&current) || !denial_controls())
		goto cleanup;
	/* A successful identity query alone still supplies no trust evidence. */
	current.console = true;
	if (candidate_admit(&current))
		goto cleanup;
	result = 0;
cleanup:
	for (i = 0; i < sizeof(fds) / sizeof(fds[0]); i++)
		if (fds[i] >= 0 && close(fds[i]) != 0)
		{
			stage = "close";
			result = 1;
		}
	if (result == 0)
	{
		if (printf("seat pty-isatty=1 pipe-isatty=0 pipe-query=0\n"
			"seat query=%s result=%d errno=%d\n"
			"seat denial-controls=8 console-alone=denied "
			"entry=refused "
			"trusted-entry=unqualified\n", QUERY_NAME,
			terminal.query_result, terminal.query_errno) < 0 ||
			fflush(stdout) != 0)
		{
			stage = "output";
			result = 1;
		}
	}
	if (result != 0)
		fprintf(stderr, "FAIL seat %s\n", stage);
	return result;
}
