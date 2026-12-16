/* This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2 of the License, or
 * (at your option) any later version.
 */
#include "config.h"
#include <sys/types.h>
#include <sys/mman.h>
#include <sys/wait.h>
#include <errno.h>
#include <signal.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>
#include "keystore_test_region.h"

/* This clean lab process has no keys, X connection or input device.
 * Trust flags are scripted premises, never observations of a real seat. */
enum scenario { POSITIVE, WRONG_STORE, WRONG_REQUEST, STALE_GENERATION,
	CANCELLED, RELOCKED, UNKNOWN_STATE, BAD_LENGTH, CHILD_FAILURE };
struct gate {
	bool input, display, known, unlocked, pending;
	uint32_t request, store, generation;
};
struct slot {
	uint32_t request, store, generation, length;
	unsigned char bytes[1024];
};
static const unsigned char marker[] = "public entry fixture";
static volatile sig_atomic_t child_pid;

static void timeout(int number)
{
	pid_t pid = (pid_t)child_pid;
	int status;

	(void)number;
	if (pid > 0 && waitpid(pid, &status, WNOHANG) == 0)
	{
		kill(pid, SIGKILL);
		while (waitpid(pid, &status, 0) < 0 && errno == EINTR)
			;
	}
	_exit(124);
}

static bool token(int fd, bool send)
{
	unsigned char value = 1;
	ssize_t length;

	do
	{
		length = send ? write(fd, &value, 1) : read(fd, &value, 1);
	} while (length < 0 && errno == EINTR);
	return length == 1 && value == 1;
}

static bool admit(struct gate *gate)
{
	if (!gate->input || !gate->display || !gate->known ||
		!gate->unlocked || gate->pending)
		return false;
	gate->pending = true;
	return true;
}

static bool consume(struct gate *gate, const struct slot *slot)
{
	bool valid = gate->pending && gate->input && gate->display &&
		gate->known && gate->unlocked &&
		slot->request == gate->request && slot->store == gate->store &&
		slot->generation == gate->generation && slot->length > 0 &&
		slot->length <= sizeof(slot->bytes);

	gate->pending = false;
	if (!valid || slot->length != sizeof(marker) - 1)
		return false;
	return memcmp(slot->bytes, marker, sizeof(marker) - 1) == 0;
}

static bool admission_controls(void)
{
	struct gate cases[] = {
		{false, true, true, true, false, 1, 7, 1},
		{true, false, true, true, false, 1, 7, 1},
		{true, true, false, true, false, 1, 7, 1},
		{true, true, true, false, false, 1, 7, 1},
		{true, true, true, true, true, 1, 7, 1}
	};
	size_t i;

	for (i = 0; i < sizeof(cases) / sizeof(cases[0]); i++)
		if (admit(&cases[i]))
			return false;
	return true;
}

static bool handoff(enum scenario scenario, size_t page)
{
	struct gate gate = {true, true, true, true, false, 1, 7, 1};
	struct slot *slot;
	void *region = NULL;
	int ready[2], release[2], status = 0;
	pid_t pid, done;
	bool accepted = false, ok = false;

	if (!admit(&gate) || trial_map(&region, page, 1) != 0)
		return false;
	slot = region;
	if (pipe(ready) != 0)
		goto cleanup;
	if (pipe(release) != 0)
	{
		close(ready[0]);
		close(ready[1]);
		goto cleanup;
	}
	pid = fork();
	if (pid == 0)
	{
		bool child_ok;

		close(ready[0]);
		close(release[1]);
		alarm(5);
		child_ok = trial_protect(region, page) == 0 &&
			token(ready[1], true) && token(release[0], false);
		close(ready[1]);
		close(release[0]);
		if (!child_ok)
			_exit(2);
		if (scenario == CHILD_FAILURE)
			_exit(9);
		slot->request = scenario == WRONG_REQUEST ? 2 : 1;
		slot->store = scenario == WRONG_STORE ? 8 : 7;
		slot->generation = scenario == STALE_GENERATION ? 0 : 1;
		slot->length = scenario == BAD_LENGTH ?
			(uint32_t)sizeof(slot->bytes) + 1 : sizeof(marker) - 1;
		memcpy(slot->bytes, marker, sizeof(marker) - 1);
		/* Publication follows surrender of this child's only alias. */
		child_ok = munlock(region, page) == 0;
		if (munmap(region, page) != 0)
			child_ok = false;
		_exit(child_ok ? 0 : 3);
	}
	close(ready[1]);
	close(release[0]);
	if (pid < 0)
	{
		close(ready[0]);
		close(release[1]);
		goto cleanup;
	}
	child_pid = pid;
	ok = token(ready[0], false);
	if (scenario == CANCELLED)
		gate.pending = false;
	if (scenario == UNKNOWN_STATE)
	{
		gate.known = false;
		gate.pending = false;
	}
	if (scenario == RELOCKED)
	{
		gate.generation++;
		gate.unlocked = false;
		gate.pending = false;
		/* A later unlock never restores the former request. */
		gate.unlocked = true;
	}
	if (!token(release[1], true))
		ok = false;
	close(ready[0]);
	close(release[1]);
	do
	{
		done = waitpid(pid, &status, 0);
	} while (done < 0 && errno == EINTR);
	child_pid = 0;
	if (done != pid || !WIFEXITED(status))
		ok = false;
	else if (scenario == CHILD_FAILURE)
		ok = ok && WEXITSTATUS(status) == 9;
	else if (WEXITSTATUS(status) != 0)
		ok = false;
	else if (ok)
	{
		/* No shared metadata or marker is read before confirmed exit. */
		accepted = consume(&gate, slot);
		ok = accepted == (scenario == POSITIVE);
		if (accepted && consume(&gate, slot))
			ok = false;
	}
cleanup:
	if (trial_release(region, page) != 0)
		ok = false;
	return ok;
}

int main(void)
{
	struct sigaction action = {0};
	sigset_t signals;
	long page = sysconf(_SC_PAGESIZE);
	int scenario;

	if (!getuid() || getuid() != geteuid() || page <= 0 ||
		(size_t)page < sizeof(struct slot))
		return 1;
	action.sa_handler = timeout;
	if (sigemptyset(&action.sa_mask) != 0 ||
		sigemptyset(&signals) != 0 ||
		sigaddset(&signals, SIGALRM) != 0 ||
		sigprocmask(SIG_UNBLOCK, &signals, NULL) != 0 ||
		sigaction(SIGALRM, &action, NULL) != 0 ||
		signal(SIGPIPE, SIG_IGN) == SIG_ERR)
		return 1;
	alarm(30);
	if (!admission_controls())
	{
		fprintf(stderr, "FAIL admission\n");
		return 1;
	}
	for (scenario = POSITIVE; scenario <= CHILD_FAILURE; scenario++)
		if (!handoff((enum scenario)scenario, (size_t)page))
		{
			fprintf(stderr, "FAIL handoff %d\n", scenario);
			return 1;
		}
	alarm(0);
	return puts("entry controls=admission,positive,duplicate,store,request,"
		"cancel,generation,relock,unknown,length,child-failure "
		"result=synthetic-only "
		"trusted-entry=unqualified") < 0 || fflush(stdout) != 0;
}
