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
static int inheritance;
static unsigned closed_calls;

int fcntl(int fd, int command, ...)
{
	assert(command == F_GETFD && (fd == 16 || fd == 2));
	if (fd == 16)
	{
		errno = inheritance == 2 ? EIO : EBADF;
		return inheritance == 1 ? 0 : -1;
	}
	return inheritance == 3 ? FD_CLOEXEC : 0;
}

int close(int fd)
{
	assert(fd == 2);
	++closed_calls;
	return inheritance == 4 ? -1 : 0;
}

ssize_t write(int fd, const void *data, size_t length)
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
	const char *expected = inheritance ? AETHER_IPC_INHERITED : record;
	assert(memcmp(data, expected + offset, length) == 0);
	offset += length;
	return length;
}

ssize_t read(int fd, void *data, size_t length)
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

static void test_installed_module(void)
{
	const char *dir = "/usr/local/libexec/fvwm3/1.1.6";

#ifdef AETHER_PANEL_MANAGER
	assert(aether_ipc_module_selected(dir, "FvwmDesktop"));
	assert(aether_ipc_module_selected(
		NULL, "/usr/local/libexec/fvwm3/1.1.6/FvwmDesktop"));
	assert(!aether_ipc_module_selected(dir, "FvwmMFL"));
	assert(!aether_ipc_module_selected(dir, AETHER_IPC_MODULE));
	assert(!aether_ipc_module_selected(NULL, "FvwmDesktop"));
	assert(!aether_ipc_module_selected("/tmp", "FvwmDesktop"));
	assert(!aether_ipc_module_selected(dir, "./FvwmDesktop"));
	assert(!aether_ipc_module_selected(dir, "FvwmDesktop.extra"));
#else
	assert(!aether_ipc_module_selected(dir, "FvwmDesktop"));
	assert(aether_ipc_module_selected(dir, "FvwmMFL"));
	assert(aether_ipc_module_selected(NULL, AETHER_IPC_MODULE));
#endif
	assert(!aether_ipc_module_selected(NULL, "FvwmMFL"));
	assert(!aether_ipc_module_selected("", "FvwmMFL"));
	assert(!aether_ipc_module_selected("/tmp", "FvwmMFL"));
	assert(!aether_ipc_module_selected(dir, "FvwmMFL.extra"));
	assert(!aether_ipc_module_selected(dir, "./FvwmMFL"));
	assert(!aether_ipc_module_selected(dir, "/tmp/FvwmMFL"));
	assert(!aether_ipc_module_selected(dir, "FvwmPager"));
}

int main(void)
{
	char buffer[sizeof(record) - 1] = {0};

	test_installed_module();
	assert(aether_ipc_service_selected("/tmp/f", NULL));
	assert(!aether_ipc_service_selected("/tmp/f", "1"));
	assert(!aether_ipc_service_selected("/tmp/f", ""));
	assert(!aether_ipc_service_selected(NULL, NULL));
	assert(!aether_ipc_service_selected("", NULL));
	assert(!aether_ipc_service_selected("/tmp/f/", NULL));
	assert(!aether_ipc_service_selected("/tmp/f.extra", NULL));
	assert(!aether_ipc_service_selected("/tmp/X0", NULL));
	for (int stage = 102; stage <= 106; ++stage)
	{
#ifdef AETHER_STARTUP_DIAGNOSTICS
		assert(fvwm_startup_failure_status(stage) == stage);
#else
		assert(fvwm_startup_failure_status(stage) == 1);
#endif
	}
	for (mode = 0; mode <= 4; ++mode)
	{
		calls = 0;
		offset = 0;
		assert(aether_ipc_transfer(2, (void *)record,
			sizeof(record) - 1, 1) == (mode == 0));
		assert(calls <= 65536);
		if (mode == 1)
			assert(calls == 65536);
		if (mode == 2)
			assert(calls == 2);
		calls = 0;
		offset = 0;
		assert(aether_ipc_transfer(2, buffer,
			sizeof(buffer), 0) == (mode == 0));
		if (mode == 0)
		{
			assert(memcmp(buffer, record, sizeof(buffer)) == 0);
			assert(aether_ipc_eof(2));
		}
	}
	mode = 0;
	calls = 0;
	offset = 0;
	assert(!aether_ipc_eof(2));
	mode = 1;
	calls = 0;
	assert(!aether_ipc_eof(2) && calls == 65536);
	for (inheritance = 1; inheritance <= 5; ++inheritance)
	{
		mode = 0;
		calls = closed_calls = 0;
		offset = 0;
		assert(aether_ipc_inherited_check(16, 2) == (inheritance == 5));
		assert(closed_calls == (inheritance >= 4));
	}
	return 0;
}
#endif
