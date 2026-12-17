/* This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2 of the License, or
 * (at your option) any later version.
 */
#include "config.h"
#include <sys/types.h>
#include <sys/resource.h>
#include <sys/wait.h>
#include <errno.h>
#include <poll.h>
#include <signal.h>
#include <stdio.h>
#include <unistd.h>
#include <monocypher.h>
#include "keystore_monocypher.h"
#include "keystore_openbsd_memory.h"
#include "keystore_test_region.h"

/* Fixed public setup only. Each case starts a new isolated session.
 * Its native controller owns one protected request page and never maps
 * the worker's data key, candidate or derivation area. */
enum scenario {
	ACCEPT, INVALID, CANCEL, DISCONNECT, CRASH, TIMEOUT, PRESSURE, FULL
};
enum { MIB = 1024 * 1024, MATRIX = MONO_MATRIX_BYTES };
static const char *const names[] = {
	"accept", "invalid", "cancel", "disconnect", "crash", "timeout",
	"pressure", "full"
};

static bool zeroed(const void *p, size_t bytes)
{
	const volatile unsigned char *data = p;
	unsigned char mask = 0;
	size_t i;

	for (i = 0; i < bytes; i++)
		mask |= data[i];
	return mask == 0;
}

static bool send_code(int fd, unsigned char code)
{
	ssize_t n;

	do
	{
		n = write(fd, &code, 1);
	} while (n < 0 && errno == EINTR);
	return n == 1;
}

static bool receive(int fd, int expected)
{
	unsigned char code;
	ssize_t n;

	do
	{
		n = read(fd, &code, 1);
	} while (n < 0 && errno == EINTR);
	return expected < 0 ? n == 0 : n == 1 && code == expected;
}

/* Only the prototype translation unit redirects crypto_wipe here.
 * Monocypher itself is unmodified. One callback context per disposable
 * single-threaded worker. Never inspect a returned stack frame. */
struct observation {
	void *audit, *matrix;
	int command, reply;
	enum scenario test;
	unsigned stack, matrices;
	bool failed;
};
static struct observation *active;

void trial_wipe(void *object, size_t bytes)
{
	static const size_t sizes[] = {
		sizeof(crypto_argon2_inputs), 36, 36, 32, 32, 32,
		sizeof(struct mono_store)
	};
	struct observation *o = active;
	size_t index;

	/* First setup wipe follows the synchronous derivation. Hold the
	 * child at that exact point while the controller revokes or kills. */
	if (o && !o->stack && (o->test == CANCEL || o->test == CRASH))
	{
		if (!send_code(o->reply, 'K') || !receive(o->command, 'R'))
			o->failed = true;
	}
	crypto_wipe(object, bytes);
	if (!o)
		_exit(71);
	if (!zeroed(object, bytes))
		o->failed = true;
	/* The invalid confirmation reaches only the last three locals. */
	index = o->stack + (o->test == INVALID ? 4 : 0);
	if (object == o->matrix && bytes == MATRIX && index == 7)
		o->matrices++;
	else if (index < 7 && !o->matrices && sizes[index] == bytes &&
		openbsd_wired_stack(o->audit, object, bytes))
		o->stack++;
	else
		o->failed = true;
}

static bool run_setup(struct observation *o, struct mono_store *state,
	struct mono_request *request, size_t page)
{
	bool prepared;
	unsigned expected = o->test == INVALID ? 3 : 7;

	if (!send_code(o->reply, 'Y') || !receive(o->command, 'S') ||
		!openbsd_memory_check(o->audit))
		return false;
	active = o;
	prepared = mono_apply(state, request, o->matrix, MATRIX);
	active = NULL;
	if (o->failed || o->stack != expected || o->matrices != 1 ||
		prepared != (o->test != INVALID) || mono_open(state) ||
		!openbsd_memory_check(o->audit))
		return false;
	if (prepared != state->initialized)
		return false;
	explicit_bzero(request, page);
	if (!zeroed(request, page))
		return false;
	printf("wipes stack=%u matrix=%u input=zero\n", o->stack, o->matrices);
	if (!send_code(o->reply, prepared ? 'P' : 'D'))
		return false;
	if (o->test == DISCONNECT)
		return receive(o->command, -1);
	/* The timeout control deliberately withholds cleanup here. */
	return receive(o->command, 'F');
}

static bool worker(enum scenario test, void *slot, size_t page,
	int command, int reply)
{
	struct observation o = {.test = test, .command = command, .reply = reply};
	struct rlimit limit, after;
	void *state = NULL, *load = NULL;
	size_t extra = test == FULL ? 24 * MIB : test == PRESSURE ? 8 * MIB : 0;
	size_t scratch = openbsd_snapshot_bytes();
	bool ok = false;

	alarm(30);
	if (trial_protect(slot, page) || getrlimit(RLIMIT_MEMLOCK, &limit))
		return false;
	if (trial_map(&state, page, 0) || trial_map(&o.audit, scratch, 0))
		goto done;
	if (extra)
	{
		if (trial_map(&load, extra, 0))
			goto done;
		memset(load, 0x5a, extra);
	}
	if (trial_map(&o.matrix, MATRIX, 0))
	{
		ok = test == FULL && trial_lock_attempted && errno == EAGAIN &&
			!o.matrix && limit.rlim_cur < MATRIX + extra;
		if (ok)
			printf("matrix=refused extra=%zu admitted=0\n", extra);
		goto done;
	}
	if (test == FULL || !openbsd_memory_start(o.audit, &slot, 1, page,
		state, o.matrix, MATRIX, NULL))
		goto done;
	ok = run_setup(&o, state, slot, page);
done:
	if (trial_release(slot, page))
		ok = false;
	if (state && trial_release(state, page))
		ok = false;
	if (o.matrix && trial_release(o.matrix, MATRIX))
		ok = false;
	if (load && trial_release(load, extra))
		ok = false;
	if (ok && test != FULL && !openbsd_memory_check(o.audit))
		ok = false;
	if (o.audit && trial_release(o.audit, scratch))
		ok = false;
	if (getrlimit(RLIMIT_MEMLOCK, &after) ||
		after.rlim_cur != limit.rlim_cur || after.rlim_max != limit.rlim_max)
		ok = false;
	return ok && send_code(reply, 'Z');
}

static void fill(struct mono_request *request, bool invalid)
{
	request->op = MONO_SETUP;
	request->consumer = 1;
	request->store = 7;
	request->replacement_len = request->confirm_len = 32;
	memset(request->replacement, 'A', 32);
	memset(request->confirm, invalid ? 'B' : 'A', 32);
}

struct session {
	bool busy, revoked, prepared, cleanup, blocked;
};

static bool admit(struct session *s)
{
	if (s->busy || s->blocked)
		return false;
	*s = (struct session){.busy = true};
	return true;
}

static bool publishable(const struct session *s)
{
	return !s->busy && !s->blocked && !s->revoked && s->prepared &&
		s->cleanup;
}

static bool supervise(struct session *s, enum scenario test, pid_t child,
	void *slot, size_t page, int *command, int reply)
{
	struct pollfd monitor = {.fd = reply, .events = POLLIN};

	if (test == FULL)
	{
		s->revoked = true;
		return receive(reply, 'Z');
	}
	if (!receive(reply, 'Y'))
		return false;
	fill(slot, test == INVALID);
	if (mprotect(slot, page, PROT_READ) || !send_code(*command, 'S'))
		return false;
	if (test == CANCEL || test == CRASH)
	{
		if (!receive(reply, 'K'))
			return false;
		s->revoked = true;
		if (test == CRASH)
			return kill(child, SIGKILL) == 0;
		if (!send_code(*command, 'R'))
			return false;
	}
	if (!receive(reply, test == INVALID ? 'D' : 'P'))
		return false;
	s->prepared = test != INVALID;
	if (publishable(s) || admit(s))
		return false;
	if (test == TIMEOUT)
	{
		if (poll(&monitor, 1, 200) != 0)
			return false;
		s->revoked = true;
		return kill(child, SIGKILL) == 0;
	}
	if (test == DISCONNECT)
	{
		int fd = *command;

		s->revoked = true;
		*command = -1;
		if (close(fd))
			return false;
	}
	else if (!send_code(*command, 'F'))
		return false;
	return receive(reply, 'Z');
}

static bool run_case(enum scenario test, size_t page)
{
	struct session s = {0};
	void *slot = NULL;
	int command[2], reply[2], status;
	pid_t child, waited;
	bool ok, clean, residual, killed = test == CRASH || test == TIMEOUT;
	bool success = test == ACCEPT || test == PRESSURE;

	if (!admit(&s) || pipe(command) || pipe(reply))
		return false;
	if (trial_map(&slot, page, 1))
		return false;
	child = fork();
	if (child == -1)
	{
		trial_release(slot, page);
		return false;
	}
	if (!child)
	{
		close(command[1]);
		close(reply[0]);
		_exit(worker(test, slot, page, command[0], reply[1]) ? 0 : 1);
	}
	close(command[0]);
	close(reply[1]);
	ok = supervise(&s, test, child, slot, page, &command[1], reply[0]);
	if (command[1] >= 0)
		close(command[1]);
	if (!receive(reply[0], -1))
		ok = false;
	close(reply[0]);
	do
	{
		waited = waitpid(child, &status, 0);
	} while (waited < 0 && errno == EINTR);
	if (waited != child)
		return false;
	clean = WIFEXITED(status) && WEXITSTATUS(status) == 0;
	if (killed ? !WIFSIGNALED(status) || WTERMSIG(status) != SIGKILL : !clean)
		ok = false;
	/* Only after reaping may the controller inspect and reclaim its
	 * alias. A dead worker cannot confirm erasure of private memory. */
	residual = !zeroed(slot, page);
	if (residual != (test == CRASH))
		ok = false;
	if (mprotect(slot, page, PROT_READ | PROT_WRITE) ||
		trial_release(slot, page))
		ok = false;
	s.cleanup = ok && clean;
	s.blocked = !s.cleanup;
	s.busy = false;
	if (!ok || publishable(&s) != success || s.blocked != killed)
		return false;
	printf("case=%s published=%d residual=%d reaped=1 "
		"page-clean=1 blocked=%d\n", names[test], publishable(&s),
		residual, s.blocked);
	return admit(&s) == !killed && !publishable(&s);
}

int main(void)
{
	long page = sysconf(_SC_PAGESIZE);
	struct rlimit core = {0, 0};
	enum scenario test;

	if (page <= 0 || (size_t)page < sizeof(struct mono_request) ||
		(size_t)page < sizeof(struct mono_store) ||
		getuid() == 0 || getuid() != geteuid() ||
		setrlimit(RLIMIT_CORE, &core) || signal(SIGPIPE, SIG_IGN) == SIG_ERR ||
		setvbuf(stdout, NULL, _IONBF, 0))
		return 1;
	alarm(180);
	for (test = ACCEPT; test <= FULL; test++)
	{
		printf("start=%s\n", names[test]);
		if (!run_case(test, (size_t)page))
		{
			fprintf(stderr, "FAIL case=%s errno=%d\n", names[test], errno);
			return 1;
		}
	}
	puts("lifetime-complete");
	return 0;
}
