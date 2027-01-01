/* This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2, or any later version.
 */
#include "config.h"
#include <assert.h>
#include <stdint.h>
#include <string.h>

extern int supervise(uint64_t abi, uint64_t factory);

enum fault {
	NONE, BUSY, STUCK, CORRUPT, EXTRA, STDERR_DATA, WRONG_EXIT,
	STALE, SAME_HANDLE, NO_RECLAIM, BAD_SUFFIX
};

static struct {
	enum fault fault;
	unsigned launches, releases, bytes, waits, polls;
	uint64_t live;
	int sealed;
} model;

int64_t invoke(uint64_t op, uint64_t handle, uint64_t arg)
{
	static const char input[] =
		"{\"operation\":\"status\",\"system\":\"Aether\",\"version\":1}x";
	static const char reply[] =
		"{\"version\":1,\"result\":{\"cpu\":null,\"memory\":null,"
		"\"network\":\"Unavailable\",\"battery\":null}}\n";
	unsigned index = (uint32_t)arg;

	if (op == 0x1fffe)
		return 0;
	if (op == 0x20000) {
		if (handle != 0xa001)
			return -13;
		assert(!model.live && model.launches < 2);
		model.launches++;
		model.bytes = model.sealed = model.polls = 0;
		model.live = model.fault == SAME_HANDLE ? 1 : model.launches;
		return model.live;
	}
	if (!model.live || handle != model.live)
		return model.fault == STALE ? 0 : -9;
	switch (op) {
	case 0x20008:
		if (model.sealed)
			return -32;
		if (model.fault == BUSY || !model.waits++)
			return -11;
		if (arg == 256) {
			assert(model.bytes == sizeof(input) - 3 + model.launches);
			model.sealed = 1;
		} else {
			assert(model.bytes < sizeof(input) - 1);
			assert(arg == (unsigned char)input[model.bytes++]);
		}
		return 0;
	case 0x20001:
		assert(model.sealed);
		if (model.fault == STUCK || !model.polls++)
			return 0;
		if (model.launches == 2)
			return model.fault == BAD_SUFFIX ? 1 : 66;
		return model.fault == WRONG_EXIT ? 66 : 1;
	case 0x20009:
		assert(model.sealed);
		if (arg >> 32 == 2)
			return model.fault == STDERR_DATA ? '!' : 256;
		assert(arg >> 32 == 1);
		if (model.launches == 2 || index >= sizeof(reply) - 1)
			return model.fault == EXTRA ? '!' : 256;
		return model.fault == CORRUPT ? '!' : reply[index];
	case 0x20002:
		if (model.fault == NO_RECLAIM)
			return -1;
		model.live = 0;
		model.releases++;
		return 0;
	default:
		assert(0);
		return -1;
	}
}

int main(void)
{
	assert(supervise(1, 0xa001) == 10);
	assert(supervise(2, 0) == 10);
	for (int fault = NONE; fault <= BAD_SUFFIX; fault++) {
		memset(&model, 0, sizeof(model));
		model.fault = fault;
		int result = supervise(2, 0xa001);

		if (fault == NONE)
			assert(result == 100 && model.releases == 2);
		else
			assert(result != 100);
	}
	return 0;
}
