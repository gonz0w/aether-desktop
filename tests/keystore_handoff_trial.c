/* This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2 of the License, or
 * (at your option) any later version.
 */
#include "config.h"
#include <sys/types.h>
#include <sys/resource.h>
#include <sys/socket.h>
#include <sys/wait.h>
#include <errno.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <monocypher.h>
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

/* Fixed public input only. The inherited stream binds the endpoints.
 * No key is accepted from a named socket or an external caller. */
struct packet {
	uint8_t sender[32], nonce[24], tag[16], text[sizeof(marker) - 1];
};

struct private_state {
	uint8_t secret[32], key[32], input[sizeof(marker) - 1];
	uint8_t transcript[96], output[32];
};

struct endpoint {
	int peer, lab;
	size_t page, bytes;
	struct private_state *state;
	struct packet *packet;
	void *audit, *work;
};

static const uint8_t purpose[] = "KEYSTORE-01/public/clipboard/unlock/v1";

static bool transfer(int fd, void *data, size_t size, bool writing)
{
	uint8_t *p = data;

	while (size)
	{
		ssize_t n = writing ? write(fd, p, size) : read(fd, p, size);

		if (n < 0 && errno == EINTR)
			continue;
		if (n <= 0)
			return false;
		p += n;
		size -= n;
	}
	return true;
}

static bool send_code(int fd, uint8_t code)
{
	return transfer(fd, &code, 1, true);
}

/* Keep malformed input and I/O errors distinct from stream closure. */
static int receive(int fd)
{
	uint8_t code;
	ssize_t n;

	do
	{
		n = read(fd, &code, 1);
	} while (n < 0 && errno == EINTR);
	return !n ? 0 : n == 1 && code ? code : -1;
}

static bool barrier(int lab, uint8_t stage)
{
	return send_code(lab, stage) && receive(lab) == 'G';
}

static bool reserve(void **region, size_t bytes)
{
	return !trial_map(region, bytes, 0) &&
		minherit(*region, bytes, MAP_INHERIT_NONE) == 0 &&
		zeroed(*region, bytes);
}

/* Both public keys have fixed positions, independent of local role.
 * The raw shared secret is never used directly as an AEAD key. */
static bool exchange(struct private_state *s, const uint8_t peer[32])
{
	crypto_x25519(s->transcript, s->secret, peer);
	if (zeroed(s->transcript, 32))
		return false;
	crypto_blake2b(s->key, 32, s->transcript, sizeof(s->transcript));
	crypto_wipe(s->secret, sizeof(s->secret));
	crypto_wipe(s->transcript, sizeof(s->transcript));
	return zeroed(s->secret, sizeof(s->secret)) &&
		zeroed(s->transcript, sizeof(s->transcript));
}

/* The lab selects faults only in the entry child. The worker never
 * sees a scenario number or a requested outcome. */
enum fault { VALID, BAD_TAG, WRONG_PURPOSE, DUPLICATE, STALE };

static int entry(struct endpoint *e, enum fault fault)
{
	struct private_state *s = e->state;
	struct packet *p = e->packet;
	uint8_t *receiver = s->transcript + 64;
	int action;

	if (!transfer(e->peer, receiver, 32, false))
		return -1;
	if (fault == STALE)
		return send_code(e->peer, 'F') ? 'D' : -1;
	arc4random_buf(s->secret, 32);
	crypto_x25519_public_key(p->sender, s->secret);
	memcpy(s->transcript + 32, p->sender, 32);
	if (!exchange(s, receiver) || !openbsd_memory_check(e->audit))
		return -1;
	memcpy(s->input, marker, sizeof(s->input));
	if (!barrier(e->lab, 'E'))
		return -1;
	arc4random_buf(p->nonce, sizeof(p->nonce));
	crypto_aead_lock(p->text, p->tag, s->key, p->nonce,
		purpose, sizeof(purpose) - (fault == WRONG_PURPOSE),
		s->input, sizeof(s->input));
	/* No packet byte can leave until the sender's entire private
	 * state page has been erased and checked in place. */
	explicit_bzero(s, e->page);
	if (!zeroed(s, e->page) || !openbsd_memory_check(e->audit) ||
		!barrier(e->lab, 'S'))
		return -1;
	if (fault == BAD_TAG)
		p->tag[0] ^= 1;
	if (!send_code(e->peer, 'P') ||
		!transfer(e->peer, p, sizeof(*p), true))
		return -1;
	if (fault == DUPLICATE)
	{
		if (!send_code(e->peer, 'P') ||
			!transfer(e->peer, p, sizeof(*p), true))
			return -1;
	}
	else if (!send_code(e->peer, 'A'))
		return -1;
	if (!send_code(e->lab, 'T'))
		return -1;
	action = receive(e->lab);
	if (action == 'X')
		return 'X';
	if (action != 'G' || !send_code(e->peer, 'F') ||
		!barrier(e->lab, 'F'))
		return -1;
	return 'D';
}

static bool derive(struct endpoint *e)
{
	struct private_state *s = e->state;
	uint8_t salt[16];
	crypto_argon2_config cfg = {CRYPTO_ARGON2_ID, 65536, 2, 1};
	crypto_argon2_inputs inputs = {s->input, salt, sizeof(s->input), 16};
	crypto_argon2_extras extras = {0};
	size_t i;

	if (memcmp(s->input, marker, sizeof(s->input)) ||
		!openbsd_memory_check(e->audit))
		return false;
	for (i = 0; i < sizeof(salt); i++)
		salt[i] = (uint8_t)i;
	crypto_argon2(s->output, 32, e->work, cfg, inputs, extras);
	crypto_wipe(&inputs, sizeof(inputs));
	crypto_wipe(s->input, sizeof(s->input));
	return !crypto_verify32(s->output, reference) &&
		zeroed(s->input, sizeof(s->input)) && zeroed(e->work, e->bytes) &&
		openbsd_memory_check(e->audit);
}

static int worker(struct endpoint *e)
{
	struct private_state *s = e->state;
	struct packet *p = e->packet;
	uint8_t *receiver = s->transcript + 64;
	int code;

	if (!barrier(e->lab, 'W'))
		return -1;
	arc4random_buf(s->secret, 32);
	crypto_x25519_public_key(receiver, s->secret);
	if (!transfer(e->peer, receiver, 32, true) || !barrier(e->lab, 'Q'))
		return -1;
	code = receive(e->peer);
	if (!code)
		return 'N';
	if (code == 'F')
		return 'R';
	if (code != 'P' || !transfer(e->peer, p, sizeof(*p), false))
		return -1;
	code = receive(e->peer);
	if (code == 'P')
		return 'B';
	if (code != 'A')
		return -1;
	memcpy(s->transcript + 32, p->sender, 32);
	if (!exchange(s, p->sender))
		return -1;
	code = crypto_aead_unlock(s->input, p->tag, s->key, p->nonce,
		purpose, sizeof(purpose), p->text, sizeof(p->text));
	crypto_wipe(s->key, sizeof(s->key));
	if (!zeroed(s->key, sizeof(s->key)))
		return -1;
	if (code)
		return zeroed(s->input, sizeof(s->input)) ? 'I' : -1;
	if (!derive(e) || !barrier(e->lab, 'K'))
		return -1;
	/* Even a queued final grant needs a separate cleanup receipt. */
	code = receive(e->peer);
	if (!code)
		return 'L';
	if (code != 'F')
		return -1;
	code = receive(e->peer);
	if (!code)
		return 'U';
	return code == 'C' && receive(e->peer) == 0 ? 'Z' : -1;
}

static bool endpoint(int peer, int lab, size_t page, bool sender,
	enum fault fault)
{
	struct endpoint e = {.peer = peer, .lab = lab, .page = page,
		.bytes = sender ? page : WORK_BYTES};
	void *state = NULL, *packet = NULL;
	int result = -1;

	alarm(30);
	if (reserve(&state, page) && reserve(&packet, page) &&
		reserve(&e.audit, openbsd_snapshot_bytes()) &&
		(sender || reserve(&e.work, e.bytes)) &&
		openbsd_memory_start(e.audit, &packet, sender ? 0 : 1,
			page, state, sender ? packet : e.work, e.bytes, NULL))
	{
		e.state = state;
		e.packet = packet;
		result = sender ? entry(&e, fault) : worker(&e);
	}
	if (state && trial_release(state, page))
		result = -1;
	if (packet && trial_release(packet, page))
		result = -1;
	if (e.work && trial_release(e.work, e.bytes))
		result = -1;
	if (result > 0 && !openbsd_memory_check(e.audit))
		result = -1;
	if (e.audit && trial_release(e.audit, openbsd_snapshot_bytes()))
		result = -1;
	if (result < 0 || (sender && result == 'D' && fault == VALID &&
		!send_code(peer, 'C')))
		return false;
	return close(peer) == 0 && send_code(lab, result);
}

struct scenario {
	const char *name;
	enum fault fault;
	int stop;
	bool kill_entry, kill_worker;
	int expected;
};

static const struct scenario cases[] = {
	{"complete", VALID, 0, false, false, 'Z'},
	{"bad-tag", BAD_TAG, 0, false, false, 'I'},
	{"wrong-purpose", WRONG_PURPOSE, 0, false, false, 'I'},
	{"duplicate", DUPLICATE, 0, false, false, 'B'},
	{"entry-sealed", VALID, 'S', true, false, 'N'},
	{"entry-key", VALID, 'K', true, false, 'L'},
	{"entry-grant", VALID, 'F', true, false, 'U'},
	{"worker-key", VALID, 'K', false, true, 0},
	{"both-input", VALID, 'E', true, true, 0},
	{"both-sealed", VALID, 'S', true, true, 0},
	{"both-queued", VALID, 'T', true, true, 0},
	{"both-key", VALID, 'K', true, true, 0},
	{"both-grant", VALID, 'F', true, true, 0},
	{"restart-stale", STALE, 0, false, false, 'R'},
};

struct child {
	pid_t pid;
	int lab;
};

static bool stopped(pid_t pid)
{
	int status;

	return !kill(pid, SIGSTOP) && waitpid(pid, &status, WUNTRACED) == pid &&
		WIFSTOPPED(status) && WSTOPSIG(status) == SIGSTOP;
}

static bool reap(pid_t pid, bool killed)
{
	int status;
	pid_t result;

	do
	{
		result = waitpid(pid, &status, 0);
	} while (result < 0 && errno == EINTR);
	if (result != pid)
		return false;
	if (killed)
		return WIFSIGNALED(status) && WTERMSIG(status) == SIGKILL;
	return WIFEXITED(status) && !WEXITSTATUS(status);
}

/* Hold both endpoints at known stages before either fatal signal.
 * The harness has no copy of their private stream or request pages. */
static bool interrupt(const struct scenario *test, struct child entry_child,
	struct child worker_child)
{
	if (test->kill_entry && test->kill_worker &&
		(!stopped(entry_child.pid) || !stopped(worker_child.pid)))
		return false;
	if (test->kill_entry && kill(entry_child.pid, SIGKILL))
		return false;
	if (test->kill_worker && kill(worker_child.pid, SIGKILL))
		return false;
	if (!test->kill_entry)
		return send_code(entry_child.lab, 'X');
	if (!test->kill_worker)
		return send_code(worker_child.lab, 'G');
	return true;
}

static bool drive(const struct scenario *test, struct child a,
	struct child b, char trace[6])
{
	const char *stages = test->fault == STALE ? "" :
		test->fault == VALID ? "ESTKF" : "EST";
	size_t i;

	for (i = 0; stages[i]; i++)
	{
		int point = stages[i];

		if (receive(point == 'K' ? b.lab : a.lab) != point)
			return false;
		trace[i] = point;
		if (point == test->stop)
			return interrupt(test, a, b);
		/* At T the packet is queued and the worker is waiting.
		 * At K the worker holds the derived key. Keep it waiting
		 * until the sender has queued its grant at F. */
		if (!send_code(point == 'T' ? b.lab : a.lab, 'G'))
			return false;
	}
	if (test->fault == STALE || test->fault == VALID)
		return send_code(b.lab, 'G');
	return send_code(a.lab, 'X');
}

static bool run_case(const struct scenario *test, size_t page)
{
	struct child a = {0}, b = {0};
	int link[2], sender[2], receiver[2];
	int first = -1, second = -1;
	int expected_entry = 'D';
	char trace[6] = {0};
	bool ok = false, a_ok, b_ok, publish;

	if (socketpair(AF_UNIX, SOCK_STREAM, 0, link) ||
		socketpair(AF_UNIX, SOCK_STREAM, 0, sender) ||
		socketpair(AF_UNIX, SOCK_STREAM, 0, receiver))
		return false;
	b.pid = fork();
	if (b.pid < 0)
		return false;
	if (!b.pid)
	{
		close(link[0]);
		close(sender[0]);
		close(sender[1]);
		close(receiver[0]);
		_exit(endpoint(link[1], receiver[1], page, false, VALID) ? 0 : 1);
	}
	close(link[1]);
	close(receiver[1]);
	b.lab = receiver[0];
	/* Complete the worker's reservation before admitting the sender. */
	if (receive(b.lab) == 'W')
		a.pid = fork();
	else
		a.pid = -1;
	if (!a.pid)
	{
		close(b.lab);
		close(sender[0]);
		_exit(endpoint(link[0], sender[1], page, true, test->fault) ?
			0 : 1);
	}
	close(link[0]);
	close(sender[1]);
	a.lab = sender[0];
	if (a.pid > 0 && send_code(b.lab, 'G') && receive(b.lab) == 'Q' &&
		drive(test, a, b, trace))
	{
		first = receive(a.lab);
		second = receive(b.lab);
		ok = first >= 0 && second >= 0 &&
			(!first || receive(a.lab) == 0) &&
			(!second || receive(b.lab) == 0);
	}
	close(a.lab);
	close(b.lab);
	if (!ok)
	{
		if (a.pid > 0)
			kill(a.pid, SIGKILL);
		kill(b.pid, SIGKILL);
	}
	a_ok = a.pid > 0 && reap(a.pid, test->kill_entry);
	b_ok = reap(b.pid, test->kill_worker);
	publish = ok && a_ok && b_ok && first == 'D' && second == 'Z';
	if (test->kill_entry)
		expected_entry = 0;
	else if (test->kill_worker ||
		(test->fault != VALID && test->fault != STALE))
		expected_entry = 'X';
	if (!ok || !a_ok || !b_ok || second != test->expected ||
		first != expected_entry ||
		publish != (test->expected == 'Z'))
		return false;
	printf("case=%s stages=%s entry=%c worker=%c reaped=2 "
		"eof=2 published=%d\n", test->name, *trace ? trace : "-",
		first ? first : '-', second ? second : '-', publish);
	return true;
}

int main(void)
{
	long page = sysconf(_SC_PAGESIZE);
	struct rlimit core = {0, 0};
	size_t i;

	if (page <= 0 || (size_t)page < sizeof(struct private_state) ||
		(size_t)page < sizeof(struct packet) || getuid() == 0 ||
		getuid() != geteuid() || setrlimit(RLIMIT_CORE, &core) ||
		signal(SIGPIPE, SIG_IGN) == SIG_ERR ||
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
	puts("handoff-complete");
	return 0;
}
