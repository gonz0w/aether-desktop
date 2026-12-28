/* This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2, or any later version.
 */
#include "config.h"
#include <assert.h>
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

/* Linux test double. The target transport has no files or caller argv. */
static void path(char out[512], const char *leaf)
{
	const char *root = getenv("AETHER_RESTART_TEST");
	assert(root && snprintf(out, 512, "%s/%s", root, leaf) < 512);
}
static void receipt(const char *stage)
{
	char name[512];
	path(name, "transport.log");
	FILE *f = fopen(name, "a");
	assert(f && fprintf(f, "%s %ld\n", stage, (long)getpid()) > 0);
	assert(!fclose(f));
}
int aether_restart_reserve(void)
{
	char name[512];
	path(name, "reserved");
	int fd = open(name, O_CREAT | O_EXCL | O_WRONLY, 0600);
	if (fd < 0)
		return -1;
	assert(!close(fd));
	receipt("reserved");
	return 0;
}
int aether_restart_write(const void *data, size_t length)
{
	char name[512];
	path(name, "state");
	FILE *f = fopen(name, "wbx");
	assert(length && length <= 4096 && f);
	assert(fwrite(data, 1, length, f) == length && !fclose(f));
	receipt("saved");
	return 0;
}
int aether_restart_read(void *data, size_t capacity)
{
	char name[512];
	path(name, "state");
	FILE *f = fopen(name, "rb");
	if (!f)
		return 0;
	size_t count = fread(data, 1, capacity, f);
	assert(!ferror(f) && fgetc(f) == EOF && !fclose(f));
	receipt("loaded");
	return (int)count;
}
void aether_restart_progress(unsigned step)
{
	char stage[32];

	assert(step >= 1 && step <= 20);
	snprintf(stage, sizeof(stage), "step-%u", step);
	receipt(stage);
}

int aether_restart_ready(void)
{
	receipt("ready");
	return 0;
}
_Noreturn void aether_restart_replace(void)
{
	char command[8192], *argv[64];
	FILE *f = fopen("/proc/self/cmdline", "rb");
	assert(f);
	size_t length = fread(command, 1, sizeof(command), f), argc = 0, at = 0;
	assert(length && length < sizeof(command) && !ferror(f) && !fclose(f));
	while (at < length)
	{
		assert(argc < 63);
		argv[argc++] = command + at;
		at += strlen(command + at) + 1;
	}
	argv[argc] = NULL;
	receipt("replace");
	execv("/proc/self/exe", argv);
	abort();
}
