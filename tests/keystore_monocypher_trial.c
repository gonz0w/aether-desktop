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
#include <string.h>
#include <time.h>
#include <unistd.h>
#include "keystore_monocypher.h"
#include "keystore_test_region.h"
#ifdef KEYSTORE_OPENBSD_MEMORY
#include "keystore_openbsd_memory.h"
#endif

/* Fixed public script, no real entry adapter. The driver starts a clean
 * worker before filling any slots. Only the worker maps the store and KDF
 * memory. One inherited page per transaction avoids reusing an alias. */
enum { MATRIX = MONO_MATRIX_BYTES, CLIPBOARD = 1, STORE = 7 };
enum action {
	ENROLL, BAD_CONFIRM, REPEAT_SETUP, OPEN, WRONG_PASS, FOREIGN,
	SWAP_STORE, TAMPER, WRONG_CHANGE, CHANGE, INTERRUPT, RECOVER,
	BAD_RECOVERY, OLD_SESSION, WRONG_OPERATION, RELATCH, DISCONNECT
};
enum word { NONE, FIRST, SECOND, THIRD, WRONG };
struct transaction {
	enum action action;
	enum word current, replacement;
	bool prepared, published, unlocked;
};
static const struct transaction script[] = {
	{BAD_CONFIRM, NONE, FIRST, false, false, false},
	{ENROLL, NONE, FIRST, true, true, false},
	{REPEAT_SETUP, NONE, SECOND, false, false, false},
	{FOREIGN, FIRST, NONE, false, false, false},
	{SWAP_STORE, FIRST, NONE, false, false, false},
	{WRONG_OPERATION, FIRST, NONE, false, false, false},
	{OLD_SESSION, FIRST, NONE, false, false, false},
	{WRONG_PASS, WRONG, NONE, false, false, false},
	{TAMPER, FIRST, NONE, false, false, false},
	{OPEN, FIRST, NONE, true, true, true},
	{WRONG_CHANGE, WRONG, SECOND, false, false, true},
	{INTERRUPT, FIRST, THIRD, true, false, false},
	{OPEN, FIRST, NONE, true, true, true},
	{CHANGE, FIRST, SECOND, true, true, false},
	{WRONG_PASS, FIRST, NONE, false, false, false},
	{RELATCH, SECOND, NONE, true, false, false},
	{OPEN, SECOND, NONE, true, true, true},
	{BAD_RECOVERY, NONE, THIRD, false, false, false},
	{RECOVER, NONE, THIRD, true, true, false},
	{WRONG_PASS, SECOND, NONE, false, false, false},
	{OPEN, THIRD, NONE, true, true, true},
	{DISCONNECT, THIRD, NONE, true, false, false}
};
#define COUNT (sizeof(script) / sizeof(script[0]))

struct slot {
	unsigned sequence, generation;
	struct mono_request input;
};
struct workspace {
	struct mono_store live, staged;
	struct mono_marker marker;
	struct mono_request scratch;
	bool marked;
};

static bool transfer(int fd, bool sending, unsigned char *code)
{
	ssize_t n;

	do
	{
		n = sending ? write(fd, code, 1) : read(fd, code, 1);
	} while (n < 0 && errno == EINTR);
	return n == 1;
}

static bool send_code(int fd, unsigned char code)
{
	return transfer(fd, true, &code);
}

static bool expect(int fd, unsigned char code)
{
	unsigned char value;

	return transfer(fd, false, &value) && value == code;
}

static size_t put_word(uint8_t *out, enum word index)
{
	static const char *const words[] = {
		"", "public first", "public second", "public third", "other"
	};
	size_t len = strlen(words[index]);

	memcpy(out, words[index], len);
	return len;
}

static enum mono_op expected_op(enum action action)
{
	switch (action)
	{
	case BAD_CONFIRM:
	case ENROLL:
	case REPEAT_SETUP:
		return MONO_SETUP;
	case WRONG_CHANGE:
	case WRONG_OPERATION:
	case CHANGE:
	case INTERRUPT:
		return MONO_CHANGE;
	case BAD_RECOVERY:
	case RECOVER:
		return MONO_RECOVER;
	default:
		return MONO_UNLOCK;
	}
}

static void fill(struct slot *slot, size_t i, unsigned generation)
{
	const struct transaction *t = &script[i];
	struct mono_request *r = &slot->input;
	size_t j;

	slot->sequence = (unsigned)i + 1;
	slot->generation = generation - (t->action == OLD_SESSION);
	r->consumer = CLIPBOARD + (t->action == FOREIGN);
	r->store = STORE + (t->action == SWAP_STORE);
	r->current_len = put_word(r->current, t->current);
	r->replacement_len = put_word(r->replacement, t->replacement);
	r->confirm_len = put_word(r->confirm,
		t->action == BAD_CONFIRM ? WRONG : t->replacement);
	r->op = t->action == WRONG_OPERATION ?
		MONO_UNLOCK : expected_op(t->action);
	r->enrolled = r->op == MONO_SETUP;
	if (r->enrolled || r->op == MONO_RECOVER)
	{
		for (j = 0; j < sizeof(r->recovery); j++)
			r->recovery[j] = (uint8_t)(j + 1);
		if (t->action == BAD_RECOVERY)
			r->recovery[0] ^= 1;
	}
}

static bool expired(const struct timespec *start)
{
	struct timespec now;

	return clock_gettime(CLOCK_MONOTONIC, &now) != 0 ||
		now.tv_sec - start->tv_sec > 30 ||
		(now.tv_sec - start->tv_sec == 30 &&
		 now.tv_nsec >= start->tv_nsec);
}

static bool check_marker(struct workspace *w, bool unlocked)
{
	if (mono_open(&w->live) != unlocked)
		return false;
	if (!unlocked)
		return !mono_matches(&w->live, &w->marker);
	if (!w->marked)
	{
		if (!mono_mark(&w->live, &w->marker))
			return false;
		w->marked = true;
	}
	if (!mono_matches(&w->live, &w->marker))
		return false;
	w->marker.tag[0] ^= 1;
	if (mono_matches(&w->live, &w->marker))
		return false;
	w->marker.tag[0] ^= 1;
	return true;
}

/* The parent can revoke while the worker computes. A prepared candidate
 * never becomes live without a matching completion from this channel. */
static bool exercise(struct workspace *w, void *matrix, void **slots,
	size_t page, int input, int output, void *audit)
{
	unsigned generation = 1;
	size_t i;

#ifndef KEYSTORE_OPENBSD_MEMORY
	(void)audit;
#endif
	for (i = 0; i < COUNT; i++)
	{
		const struct transaction *t = &script[i];
		struct slot *slot = slots[i];
		struct timespec start;
		unsigned char result;
		bool prepared = false, publish = false;

		if (!expect(input, (unsigned char)(i + 1)) ||
			clock_gettime(CLOCK_MONOTONIC, &start) != 0)
			return false;
#ifdef KEYSTORE_OPENBSD_MEMORY
		if (!openbsd_memory_check(audit))
			return false;
#endif
		if (t->action == BAD_RECOVERY || t->action == DISCONNECT)
			mono_relock(&w->live);
		memcpy(&w->staged, &w->live, sizeof(w->staged));
		if (t->action == TAMPER)
			w->staged.pass_tag[0] ^= 1;
		if (!send_code(output, 'B'))
			return false;
		if (slot->sequence == i + 1 && slot->generation == generation &&
			slot->input.consumer == CLIPBOARD &&
			slot->input.store == STORE &&
			slot->input.op == expected_op(t->action))
			prepared = mono_apply(&w->staged, &slot->input,
				matrix, MATRIX);
		slots[i] = NULL;
		if (trial_release(slot, page) != 0 ||
			prepared != t->prepared || expired(&start))
			return false;
		if (t->action == DISCONNECT)
		{
			ssize_t n;

			do
			{
				n = read(input, &result, 1);
			} while (n < 0 && errno == EINTR);
			if (n != 0)
				return false;
			mono_relock(&w->live);
		}
		else
		{
			if (!send_code(output, prepared ? 'P' : 'D') ||
				!transfer(input, false, &result) || expired(&start))
				return false;
			if (result == 'R')
			{
				generation++;
				mono_relock(&w->live);
			}
			else if (result == i + 1)
				publish = prepared;
			else
				return false;
		}
#ifdef KEYSTORE_OPENBSD_MEMORY
		if (!openbsd_memory_check(audit) || expired(&start))
			return false;
#endif
		if (publish)
			memcpy(&w->live, &w->staged, sizeof(w->live));
		explicit_bzero(&w->staged, sizeof(w->staged));
		if (publish != t->published || !check_marker(w, t->unlocked) ||
			!send_code(output, 'A'))
			return false;
	}
	mono_relock(&w->live);
	return w->marked && check_marker(w, false);
}

static bool controls(struct workspace *w, void *matrix)
{
	struct mono_request *r = &w->scratch;
	size_t limit = sizeof(r->replacement);

	r->consumer = CLIPBOARD;
	r->store = STORE;
	r->op = MONO_SETUP;
	if (mono_apply(&w->live, r, matrix, MATRIX))
		return false;
	r->replacement_len = r->confirm_len = limit + 1;
	if (mono_apply(&w->live, r, matrix, MATRIX))
		return false;
	r->replacement_len = r->confirm_len = limit;
	memset(r->replacement, 'a', limit);
	memset(r->confirm, 'a', limit);
	r->replacement[1] = r->confirm[1] = 0;
	if (mono_apply(&w->live, r, matrix, MATRIX))
		return false;
	r->replacement[1] = r->confirm[1] = 0xc2;
	if (mono_apply(&w->live, r, matrix, MATRIX))
		return false;
	r->replacement[2] = r->confirm[2] = 0xa2;
	if (mono_apply(&w->live, r, matrix, MATRIX - 1) ||
		!mono_apply(&w->live, r, matrix, MATRIX) ||
		mono_open(&w->live) || w->live.enrolled)
		return false;
	memcpy(&w->staged, &w->live, sizeof(w->live));
	r->op = MONO_RECOVER;
	if (mono_apply(&w->live, r, matrix, MATRIX) ||
		memcmp(&w->staged, &w->live, sizeof(w->live)) != 0)
		return false;
	r->op = MONO_UNLOCK;
	r->current_len = limit;
	memcpy(r->current, r->replacement, limit);
	if (!mono_apply(&w->live, r, matrix, MATRIX) || !mono_open(&w->live))
		return false;
	mono_relock(&w->live);
	explicit_bzero(w, sizeof(*w));
	return true;
}

static bool worker(void **slots, size_t page, int input, int output,
	const char *control)
{
	void *state = NULL, *matrix = NULL, *audit = NULL;
	bool ok = false;
#ifndef KEYSTORE_OPENBSD_MEMORY
	bool locked = false;
#endif
	size_t i;

	alarm(120);
	for (i = 0; i < COUNT; i++)
		if (trial_protect(slots[i], page) != 0)
			goto done;
	if (trial_map(&state, page, 0) || trial_map(&matrix, MATRIX, 0))
		goto done;
#ifdef KEYSTORE_OPENBSD_MEMORY
	if (trial_map(&audit, openbsd_snapshot_bytes(), 0) ||
		!openbsd_memory_start(audit, slots, COUNT, page, state,
			matrix, MATRIX, control))
		goto done;
	if (control)
	{
		ok = true;
		goto done;
	}
#else
	(void)control;
	/* Measure process coverage separately. Only public fixtures may
	 * proceed on a platform without a working whole-process lock. */
	locked = mlockall(MCL_CURRENT | MCL_FUTURE) == 0;
	printf("worker whole-lock=%d errno=%d public-only=1\n",
		locked, locked ? 0 : errno);
#endif
	if (fflush(stdout) != 0 || !controls(state, matrix))
		goto done;
#ifdef KEYSTORE_OPENBSD_MEMORY
	if (!openbsd_memory_check(audit))
		goto done;
#endif
	if (!send_code(output, 'Y'))
		goto done;
	ok = exercise(state, matrix, slots, page, input, output, audit);
#ifdef KEYSTORE_OPENBSD_MEMORY
	if (ok && openbsd_memory_check(audit))
		printf("checked before-use=%zu completion=%zu final=ok\n",
			COUNT, COUNT);
	else
		ok = false;
#endif
done:
	if (state && trial_release(state, page))
		ok = false;
	if (matrix && trial_release(matrix, MATRIX))
		ok = false;
	for (i = 0; i < COUNT; i++)
		if (slots[i] && trial_release(slots[i], page))
			ok = false;
#ifndef KEYSTORE_OPENBSD_MEMORY
	if (locked && munlockall())
		ok = false;
#else
	if (ok && !control && !openbsd_memory_check(audit))
		ok = false;
	if (audit && trial_release(audit, openbsd_snapshot_bytes()))
		ok = false;
#endif
	return ok;
}

static bool drive(void **slots, size_t page, int *command, int reply)
{
	unsigned generation = 1;
	size_t i;

	if (!expect(reply, 'Y'))
		return false;
	for (i = 0; i < COUNT; i++)
	{
		const struct transaction *t = &script[i];
		unsigned char code = (unsigned char)(i + 1);

		fill(slots[i], i, generation);
		if (munlock(slots[i], page) || munmap(slots[i], page))
			return false;
		slots[i] = NULL;
		if (!send_code(*command, code) || !expect(reply, 'B'))
			return false;
		if (t->action == DISCONNECT)
		{
			int status = close(*command);

			*command = -1;
			if (status != 0)
				return false;
		}
		else
		{
			if (t->action == INTERRUPT || t->action == RELATCH)
			{
				generation++;
				code = 'R';
			}
			if (!expect(reply, t->prepared ? 'P' : 'D') ||
				!send_code(*command, code))
				return false;
		}
		if (!expect(reply, 'A'))
			return false;
	}
	return true;
}

static bool deny_lock(size_t page)
{
	struct rlimit limit, after;
	void *slot;

	if (getrlimit(RLIMIT_MEMLOCK, &limit))
		return false;
	limit.rlim_cur = 0;
	if (setrlimit(RLIMIT_MEMLOCK, &limit) ||
		getrlimit(RLIMIT_MEMLOCK, &after) || after.rlim_cur ||
		after.rlim_max != limit.rlim_max)
		return false;
	if (trial_map(&slot, page, 1) == 0)
	{
		trial_release(slot, page);
		return false;
	}
	return !slot && trial_lock_attempted;
}

int main(int argc, char **argv)
{
	long size = sysconf(_SC_PAGESIZE);
	const char *control = NULL;
	struct rlimit core;
	void *slots[COUNT] = {0};
	int command[2], reply[2], status;
	pid_t child, waited;
	size_t page, i;
	bool ok = false;

	if (size <= 0 || (size_t)size < sizeof(struct workspace) ||
		(size_t)size < sizeof(struct slot) ||
		getrlimit(RLIMIT_CORE, &core) || core.rlim_cur ||
		getuid() == 0 || getuid() != geteuid() ||
		signal(SIGPIPE, SIG_IGN) == SIG_ERR)
		return 1;
	alarm(150);
	page = (size_t)size;
	if (argc == 2 && strcmp(argv[1], "--deny-lock") == 0)
	{
		if (!deny_lock(page))
			return 1;
		puts("zero-limit=refused before-worker=1");
		return 0;
	}
#ifdef KEYSTORE_OPENBSD_MEMORY
	if (argc == 2)
		control = argv[1];
	if (setvbuf(stdout, NULL, _IONBF, 0) != 0)
		return 1;
#endif
	if ((argc != 1 && !control) || pipe(command) || pipe(reply))
		return 1;
	for (i = 0; i < COUNT; i++)
		if (trial_map(&slots[i], page, 1))
			goto done;
	child = fork();
	if (child == -1)
		goto done;
	if (!child)
	{
		close(command[1]);
		close(reply[0]);
		ok = worker(slots, page, command[0], reply[1], control);
		_exit(ok && fflush(stdout) == 0 ? 0 : 1);
	}
	close(command[0]);
	close(reply[1]);
	ok = control || drive(slots, page, &command[1], reply[0]);
	if (command[1] >= 0)
		close(command[1]);
	close(reply[0]);
	do
	{
		waited = waitpid(child, &status, 0);
	} while (waited < 0 && errno == EINTR);
	if (waited != child || !WIFEXITED(status) || WEXITSTATUS(status))
		ok = false;
done:
	for (i = 0; i < COUNT; i++)
		if (slots[i] && trial_release(slots[i], page))
			ok = false;
	if (!ok)
	{
		fprintf(stderr, "FAIL prototype transaction or cleanup\n");
		return 1;
	}
	if (control)
	{
		puts("control cleanup=ok");
		return 0;
	}
	printf("page=%zu matrix=%u controls=ok no-recovery=denied\n",
		page, (unsigned)MATRIX);
	printf("transactions=%zu change=ok recovery=ok continuity=ok "
		"revoked=2 eof=discarded cleanup=ok\n", COUNT);
	return fflush(stdout) != 0;
}
