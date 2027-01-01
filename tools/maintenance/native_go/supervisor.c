/* This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2, or any later version.
 */
#include "config.h"
#include <stdint.h>

/* ABI 2, supervised byte streams v1. Keep the wire oracle independent
 * of the Go program and compare every retained byte before reclaim.
 */
static const unsigned char request[] =
	"{\"operation\":\"status\",\"system\":\"Aether\",\"version\":1}";
static const unsigned char response[] =
	"{\"version\":1,\"result\":{\"cpu\":null,\"memory\":null,"
	"\"network\":\"Unavailable\",\"battery\":null}}\n";

enum {
	LAUNCH = 0x20000, QUERY, RECLAIM, FINISH = 0x20006,
	FEED = 0x20008, READ_OUTPUT, YIELD_CPU = 0x1fffe,
	END = 256, ATTEMPTS = 1024
};

#ifdef HOST_TEST
extern int64_t invoke(uint64_t op, uint64_t handle, uint64_t arg);
#else
static int64_t invoke(uint64_t op, uint64_t handle, uint64_t arg)
{
	uint64_t ready;
	uint64_t result = op;
	register uint64_t kind __asm__("r8");

	__asm__ volatile ("int $0x81"
		: "+a"(result), "=d"(ready), "=r"(kind)
		: "D"(handle), "S"(arg)
		: "rcx", "memory", "cc");
	/* Only the query reports readiness and termination kind. */
	if (op == QUERY && (int64_t)result > 0 && (ready || kind != 1))
		return -1;
	return (int64_t)result;
}
#endif

static int feed(uint64_t handle, unsigned value)
{
	for (unsigned i = 0; i < ATTEMPTS; i++) {
		int64_t rc = invoke(FEED, handle, value);

		if (rc != -11)
			return rc == 0;
		invoke(YIELD_CPU, 0, 0);
	}
	return 0;
}

static int generation(uint64_t handle, int invalid)
{
	const uint64_t out = UINT64_C(1) << 32;
	unsigned length = invalid ? 0 : sizeof(response) - 1;
	int64_t state = 0;

	for (unsigned i = 0; i < sizeof(request) - 1; i++)
		if (!feed(handle, request[i]))
			return 1;
	if ((invalid && !feed(handle, 'x')) || !feed(handle, END))
		return 2;

	for (unsigned i = 0; i < ATTEMPTS; i++) {
		state = invoke(QUERY, handle, 0);
		if (state != 0)
			break;
		invoke(YIELD_CPU, 0, 0);
	}
	/* The query encodes normal exit as status + 1. */
	if (state != (invalid ? 66 : 1))
		return 3;
	for (unsigned i = 0; i < length; i++)
		if (invoke(READ_OUTPUT, handle, out | i) != response[i])
			return 4;
	if (invoke(READ_OUTPUT, handle, out | length) != END ||
	    invoke(READ_OUTPUT, handle, out * 2) != END ||
	    invoke(FEED, handle, 0) != -32)
		return 5;
	if (invoke(RECLAIM, handle, 0) != 0 ||
	    invoke(QUERY, handle, 0) != -9 ||
	    invoke(READ_OUTPUT, handle, out) != -9)
		return 6;
	return 0;
}

#ifdef HOST_TEST
int supervise(uint64_t abi, uint64_t factory)
#else
static int supervise(uint64_t abi, uint64_t factory)
#endif
{
	uint64_t previous = 0;

	if (abi != 2 || factory != 0xa001 || invoke(LAUNCH, 0, 0) != -13)
		return 10;
	for (int invalid = 0; invalid < 2; invalid++) {
		int64_t worker = invoke(LAUNCH, factory, 0);
		int error;

		if (worker <= 0 || (uint64_t)worker == previous ||
		    (previous && invoke(QUERY, previous, 0) != -9))
			return 11;
		error = generation(worker, invalid);
		if (error)
			return 20 + 10 * invalid + error;
		previous = worker;
	}
	return 100;
}

#ifndef HOST_TEST
__attribute__((section(".text.entry"), noreturn))
void _start(uint64_t abi, uint64_t factory)
{
	invoke(FINISH, supervise(abi, factory), 0);
	__builtin_trap();
}
#endif
