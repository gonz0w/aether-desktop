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
#include <signal.h>
#include <stdio.h>
#include <unistd.h>
#include "keystore_argon2_hooks.h"
#include "keystore_openbsd_memory.h"
#include "keystore_test_region.h"

enum { WORK_BYTES = 64 * 1024 * 1024 };
static const uint8_t marker[] = "FVWM-X public keystore probe only";
static const uint8_t reference[32] = {
	0x65, 0xeb, 0x98, 0x64, 0xa3, 0x8c, 0x8e, 0xf5,
	0xc1, 0x74, 0xe1, 0x35, 0xae, 0xd3, 0xb9, 0xd0,
	0x40, 0x4f, 0x01, 0xa2, 0x6d, 0x71, 0x52, 0x45,
	0x14, 0xe7, 0x66, 0x10, 0xb6, 0x7a, 0x2c, 0x7b
};

static bool zeroed(const void *object, size_t bytes)
{
	const volatile unsigned char *p = object;
	unsigned char mask = 0;

	while (bytes--)
		mask |= *p++;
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

/* Zero is reserved for EOF. No pipe carries input or key bytes. */
static int receive(int fd)
{
	unsigned char code;
	ssize_t n;

	do
	{
		n = read(fd, &code, 1);
	} while (n < 0 && errno == EINTR);
	return n == 0 ? 0 : n == 1 && code ? code : -1;
}

struct observation {
	void *audit, *matrix;
	int command, event;
	const void *live[SITE_COUNT];
	unsigned wiped[SITE_COUNT], passes, copies;
	bool revoked, lost;
};

/* Hooks run synchronously in one disposable child. Use only live,
 * explicitly identified objects from the public test invocation. */
static struct observation *active;

static void require(bool condition)
{
	if (!condition)
		_exit(72);
}

static void check_range(enum site which, const void *object, size_t bytes)
{
	static const size_t sizes[SITE_COUNT] = {
		sizeof(crypto_blake2b_ctx), 4, 72, 1024, 1024, 1024, WORK_BYTES
	};

	require(active && (unsigned)which < SITE_COUNT && sizes[which] == bytes);
	if (which == MATRIX)
		require(object == active->matrix &&
			openbsd_memory_check(active->audit));
	else
		require(openbsd_wired_stack(active->audit, object, bytes));
}

void observe_live(enum site which, const void *object, size_t bytes)
{
	check_range(which, object, bytes);
	require(!active->live[which] && !zeroed(object, bytes));
	active->live[which] = object;
}

void observe_zero(enum site which, const void *object, size_t bytes)
{
	check_range(which, object, bytes);
	if ((which != CONTEXT && which != WORD) || active->live[which])
		require(active->live[which] == object);
	require(zeroed(object, bytes));
	active->live[which] = NULL;
	active->wiped[which]++;
}

void observe_public_copy(const crypto_blake2b_ctx *ctx)
{
	const unsigned char *input = (const unsigned char *)ctx->input;

	/* Six parameter words and the length precede the public marker. */
	check_range(CONTEXT, ctx, sizeof(*ctx));
	require(ctx->input_idx == 28 + sizeof(marker) - 1 &&
		memcmp(input + 28, marker, sizeof(marker) - 1) == 0);
	require(!active->wiped[CONTEXT] && !active->copies);
	active->copies++;
	active->live[CONTEXT] = ctx;
}

void observe_round(unsigned pass, const void *tmp, size_t bytes,
	const void *current)
{
	struct observation *o = active;
	const unsigned char *matrix;
	size_t index;
	int reply;

	require(o && pass == o->passes && pass < 2);
	matrix = o->matrix;
	index = (pass + 1) * 16384 + 8192;
	check_range(TEMP, tmp, bytes);
	require(current == matrix + index * 1024 && !zeroed(tmp, bytes) &&
		!zeroed(current, bytes) && o->copies == 1 &&
		o->wiped[INITIAL] == 1 && o->wiped[AREA] == 1 &&
		!o->wiped[TEMP] && !o->wiped[MATRIX]);
	o->passes++;
	require(send_code(o->event, '1' + pass));
	if (o->revoked)
		return;
	reply = receive(o->command);
	require(reply == 'G' || reply == 'R' || reply == 0);
	o->revoked = reply != 'G';
	o->lost = reply == 0;
}

static bool counts(const struct observation *o)
{
#ifdef OBSERVED
	static const unsigned expected[SITE_COUNT] = {64, 13, 1, 1, 1, 1, 1};

	return o->passes == 2 && o->copies == 1 &&
		memcmp(o->wiped, expected, sizeof(expected)) == 0;
#else
	return !o->passes && !o->copies;
#endif
}

static bool derive(struct observation *o, void *slot, size_t page,
	uint8_t *output)
{
	uint8_t salt[16];
	crypto_argon2_config config = {CRYPTO_ARGON2_ID, 65536, 2, 1};
	crypto_argon2_inputs inputs = {slot, salt, sizeof(marker) - 1, 16};
	crypto_argon2_extras extras = {0};
	size_t i;
	int reply;

	if (!send_code(o->event, 'Y') || receive(o->command) != 'S' ||
		memcmp(slot, marker, sizeof(marker) - 1) ||
		!openbsd_memory_check(o->audit))
		return false;
	for (i = 0; i < sizeof(salt); i++)
		salt[i] = (uint8_t)i;
	active = o;
	crypto_argon2(output, 32, o->matrix, config, inputs, extras);
	active = NULL;
	if (!counts(o) || !zeroed(o->matrix, WORK_BYTES) ||
		crypto_verify32(output, reference) || !openbsd_memory_check(o->audit))
		return false;
	crypto_wipe(&inputs, sizeof(inputs));
	crypto_wipe(output, 32);
	explicit_bzero(slot, page);
	if (!zeroed(output, 32) || !zeroed(slot, page))
		return false;
	printf("matched=1 passes=%u copies=%u contexts=%u words=%u "
		"paired=%u matrix=%u\n", o->passes, o->copies,
		o->wiped[CONTEXT], o->wiped[WORD], o->wiped[INITIAL] +
		o->wiped[AREA] + o->wiped[TEMP] + o->wiped[FINAL],
		o->wiped[MATRIX]);
	if (!o->revoked)
	{
		if (!send_code(o->event, 'P'))
			return false;
		reply = receive(o->command);
		if (reply != 'F' && reply != 0)
			return false;
		o->revoked = o->lost = reply == 0;
	}
	return true;
}

static bool worker(void *slot, size_t page, int command, int event)
{
	struct observation o = {.command = command, .event = event};
	size_t scratch = openbsd_snapshot_bytes();
	void *state = NULL;
	bool ok = false;

	alarm(30);
	if (trial_protect(slot, page))
		return false;
	if (trial_map(&state, page, 0) || trial_map(&o.audit, scratch, 0) ||
		trial_map(&o.matrix, WORK_BYTES, 0) ||
		!openbsd_memory_start(o.audit, &slot, 1, page, state,
			o.matrix, WORK_BYTES, NULL))
		goto done;
	ok = derive(&o, slot, page, state);
done:
	if (trial_release(slot, page))
		ok = false;
	if (state && trial_release(state, page))
		ok = false;
	if (o.matrix && trial_release(o.matrix, WORK_BYTES))
		ok = false;
	if (ok && !openbsd_memory_check(o.audit))
		ok = false;
	if (o.audit && trial_release(o.audit, scratch))
		ok = false;
	return ok && send_code(event, o.lost ? 'L' : o.revoked ? 'R' : 'Z');
}

enum action { NORMAL, CANCEL, WORKER_LOSS, CONTROL_LOSS, BOTH_LOST };
struct scenario {
	const char *name;
	enum action action;
	unsigned point;
};
static const struct scenario cases[] = {
#ifdef OBSERVED
	{"complete", NORMAL, 0},
	{"cancel-first", CANCEL, 1},
	{"cancel-second", CANCEL, 2},
	{"worker-first", WORKER_LOSS, 1},
	{"worker-second", WORKER_LOSS, 2},
	{"controller-first", CONTROL_LOSS, 1},
	{"controller-second", CONTROL_LOSS, 2},
	{"controller-precommit", CONTROL_LOSS, 3},
	{"both-second", BOTH_LOST, 2},
#else
	{"baseline", NORMAL, 0},
#endif
};

/* Only this child holds the writing end of the worker's authority
 * pipe. It is created before the harness maps any public input. */
static bool controller(int script, int command)
{
	int code;

	alarm(35);
	if (receive(script) != 'S' || !send_code(command, 'S'))
		return false;
	for (;;)
	{
		code = receive(script);
		if (code == 'X')
			return true;
		if (code == 'R' || code == 'F')
			return send_code(command, code);
		if (code != 'G' || !send_code(command, 'G'))
			return false;
	}
}

struct run {
	pid_t control, worker;
	int script, event;
	unsigned rounds;
	bool revoked, clean, approved;
};

static bool drive(struct run *run, const struct scenario *test)
{
	int code;

	if (!send_code(run->script, 'S'))
		return false;
#ifdef OBSERVED
	for (unsigned pass = 1; pass <= 2; pass++)
	{
		if (receive(run->event) != (int)('0' + pass))
			return false;
		run->rounds++;
		if (run->revoked)
			continue;
		if (test->point != pass)
		{
			if (!send_code(run->script, 'G'))
				return false;
			continue;
		}
		run->revoked = true;
		switch (test->action)
		{
		case CANCEL:
			if (!send_code(run->script, 'R'))
				return false;
			break;
		case CONTROL_LOSS:
			if (kill(run->control, SIGKILL))
				return false;
			break;
		case WORKER_LOSS:
		case BOTH_LOST:
			/* Keep the worker at the in-loop barrier until death. */
			if (kill(run->worker, SIGKILL))
				return false;
			if (test->action == BOTH_LOST)
				return kill(run->control, SIGKILL) == 0;
			return send_code(run->script, 'X');
		default:
			return false;
		}
	}
#endif
	if (!run->revoked)
	{
		if (receive(run->event) != 'P')
			return false;
		if (test->point == 3)
		{
			run->revoked = true;
			if (kill(run->control, SIGKILL))
				return false;
		}
		else if (!send_code(run->script, 'F'))
			return false;
	}
	code = receive(run->event);
	if (code != (test->action == CANCEL ? 'R' : run->revoked ? 'L' : 'Z'))
		return false;
	run->clean = true;
	run->approved = code == 'Z';
	return true;
}

enum outcome { FAILED, EXITED, KILLED };

static enum outcome reap(pid_t child)
{
	int status;
	pid_t result;

	do
	{
		result = waitpid(child, &status, 0);
	} while (result < 0 && errno == EINTR);
	if (result != child)
		return FAILED;
	if (WIFSIGNALED(status) && WTERMSIG(status) == SIGKILL)
		return KILLED;
	return WIFEXITED(status) && WEXITSTATUS(status) == 0 ? EXITED : FAILED;
}

/* The outer test harness retains a read-only cleanup alias. It reaps
 * both direct children even if the controller itself disappears. */
static bool run_case(const struct scenario *test, size_t page)
{
	struct run run = {0};
	int script[2], authority[2], event[2];
	void *slot = NULL;
	bool dead_worker = test->action == WORKER_LOSS ||
		test->action == BOTH_LOST;
	bool dead_control = test->action == CONTROL_LOSS ||
		test->action == BOTH_LOST;
	enum outcome control_exit, worker_exit;
	bool ok, residual, blocked, published;

	if (pipe(script) || pipe(authority) || pipe(event))
		return false;
	run.control = fork();
	if (run.control < 0)
		return false;
	if (!run.control)
	{
		close(script[1]);
		close(authority[0]);
		close(event[0]);
		close(event[1]);
		_exit(controller(script[0], authority[1]) ? 0 : 1);
	}
	close(script[0]);
	close(authority[1]);
	run.script = script[1];
	run.event = event[0];
	if (trial_map(&slot, page, 1) || (run.worker = fork()) < 0)
	{
		close(run.script);
		reap(run.control);
		if (slot)
			trial_release(slot, page);
		return false;
	}
	if (!run.worker)
	{
		close(run.script);
		close(run.event);
		_exit(worker(slot, page, authority[0], event[1]) ? 0 : 1);
	}
	close(authority[0]);
	close(event[1]);
	ok = receive(run.event) == 'Y';
	if (ok)
	{
		memcpy(slot, marker, sizeof(marker) - 1);
		ok = mprotect(slot, page, PROT_READ) == 0 && drive(&run, test);
	}
	close(run.script);
	if (receive(run.event) != 0)
		ok = false;
	close(run.event);
	control_exit = reap(run.control);
	worker_exit = reap(run.worker);
	if (worker_exit == FAILED)
		return false;
	if (control_exit != (dead_control ? KILLED : EXITED) ||
		worker_exit != (dead_worker ? KILLED : EXITED))
		ok = false;
	residual = !zeroed(slot, page);
	if (residual != dead_worker ||
		(residual && memcmp(slot, marker, sizeof(marker) - 1)))
		ok = false;
	if (mprotect(slot, page, PROT_READ | PROT_WRITE) ||
		trial_release(slot, page))
		ok = false;
	blocked = !ok || !run.clean || control_exit != EXITED ||
		worker_exit != EXITED;
	published = !blocked && !run.revoked && run.approved;
	if (!ok || published != (test->action == NORMAL) ||
		blocked != (dead_worker || dead_control) ||
		run.clean != !dead_worker)
		return false;
	printf("case=%s checkpoints=%u worker-killed=%d control-killed=%d "
		"residual=%d reaped=2 page-clean=1 published=%d blocked=%d\n",
		test->name, run.rounds, dead_worker, dead_control, residual,
		published, blocked);
	return true;
}

int main(void)
{
	long page = sysconf(_SC_PAGESIZE);
	struct rlimit core = {0, 0};
	size_t i;

	if (page <= 0 || (size_t)page < sizeof(marker) ||
		getuid() == 0 || getuid() != geteuid() ||
		setrlimit(RLIMIT_CORE, &core) || signal(SIGPIPE, SIG_IGN) == SIG_ERR ||
		setvbuf(stdout, NULL, _IONBF, 0))
		return 1;
	alarm(240);
	for (i = 0; i < sizeof(cases) / sizeof(cases[0]); i++)
	{
		printf("start=%s\n", cases[i].name);
		if (!run_case(&cases[i], (size_t)page))
		{
			fprintf(stderr, "FAIL case=%s errno=%d\n",
				cases[i].name, errno);
			return 1;
		}
	}
	puts("active-complete");
	return 0;
}
