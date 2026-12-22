/* This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2, or any later version.
 */
#include "config.h"
#ifdef AETHER_DESKTOP_IPC
#include <assert.h>
#include "libs/aether_ipc_check.h"

static const char record[] = AETHER_IPC_REQUEST;
static unsigned calls;
static size_t offset;
static int mode;

ssize_t aether_socket_send(int fd, const void *data, size_t length)
{
	assert(fd == 2 && length > 0 && length <= 16);
	++calls;
	if (mode == 1 || calls == 1)
	{
		errno = EAGAIN;
		return -1;
	}
	if (mode == 2)
	{
		errno = EIO;
		return -1;
	}
	if (mode == 3)
		return 0;
	if (mode == 4)
		return length + 1;
	if (length > 3)
		length = 3;
	assert(memcmp(data, record + offset, length) == 0);
	offset += length;
	return length;
}

ssize_t aether_socket_recv(int fd, void *data, size_t length)
{
	assert(fd == 2 && length > 0 && length <= 16);
	++calls;
	if (mode == 1 || calls == 1)
	{
		errno = EAGAIN;
		return -1;
	}
	if (mode == 2)
	{
		errno = EIO;
		return -1;
	}
	if (mode == 3 || offset == sizeof(record) - 1)
		return 0;
	if (mode == 4)
		return length + 1;
	if (length > 3)
		length = 3;
	if (length > sizeof(record) - 1 - offset)
		length = sizeof(record) - 1 - offset;
	memcpy(data, record + offset, length);
	offset += length;
	return length;
}

int main(void)
{
	char buffer[sizeof(record) - 1] = {0};
	for (mode = 0; mode <= 4; ++mode)
	{
		calls = 0;
		offset = 0;
		assert(aether_ipc_transfer(2, (void *)record,
			sizeof(record) - 1, 1, 1) == (mode == 0));
		assert(calls <= 65536);
		if (mode == 1)
			assert(calls == 65536);
		if (mode == 2)
			assert(calls == 2);
		calls = 0;
		offset = 0;
		assert(aether_ipc_transfer(2, buffer,
			sizeof(buffer), 0, 1) == (mode == 0));
		if (mode == 0)
		{
			assert(memcmp(buffer, record, sizeof(buffer)) == 0);
			assert(aether_ipc_eof(2, 1));
		}
	}
	mode = 0;
	calls = 0;
	offset = 0;
	assert(!aether_ipc_eof(2, 1));
	mode = 1;
	calls = 0;
	assert(!aether_ipc_eof(2, 1) && calls == 65536);
	return 0;
}
#endif
