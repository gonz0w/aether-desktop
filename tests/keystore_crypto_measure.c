/* This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2 of the License, or
 * (at your option) any later version.
 */
#include "config.h"
#include <sys/types.h>
#include <sys/mman.h>
#include <sys/resource.h>
#include <sys/time.h>
#include <sys/wait.h>
#include <errno.h>
#include <stdio.h>
#include <time.h>
#include <unistd.h>

/* Run only in a disposable, externally time-limited lab with public data.
 * A separate mapping tests capacity, never the actual library workspace. */
static int check_mapping(size_t bytes)
{
	void *p;
	int error;

	p = mmap(NULL, bytes, PROT_READ | PROT_WRITE,
		MAP_ANON | MAP_PRIVATE, -1, 0);
	if (p == MAP_FAILED)
		return -1;
	error = mlock(p, bytes) == 0 ? 0 : errno;
	printf("mlock %zu %d\n", bytes, error);
	if (!error && munlock(p, bytes) != 0)
	{
		munmap(p, bytes);
		return -1;
	}
	return munmap(p, bytes);
}

static long long micros(struct timeval time)
{
	return (long long)time.tv_sec * 1000000 + time.tv_usec;
}

static int measure(const char *path)
{
	struct timespec start, end;
	struct rusage usage;
	pid_t pid, done;
	int status;

	if (fflush(stdout) || clock_gettime(CLOCK_MONOTONIC, &start))
		return -1;
	pid = fork();
	if (pid < 0)
		return -1;
	if (pid == 0)
	{
		execl(path, path, (char *)NULL);
		_exit(127);
	}
	do
	{
		done = wait4(pid, &status, 0, &usage);
	} while (done < 0 && errno == EINTR);
	if (done != pid || clock_gettime(CLOCK_MONOTONIC, &end))
		return -1;
	if (!WIFEXITED(status) || WEXITSTATUS(status) != 0)
	{
		fprintf(stderr, "%s wait status %d\n", path, status);
		return -1;
	}
	printf("sample %s %lld %lld %ld\n", path,
		(long long)(end.tv_sec - start.tv_sec) * 1000000 +
		(end.tv_nsec - start.tv_nsec) / 1000,
		micros(usage.ru_utime) + micros(usage.ru_stime),
		(long)usage.ru_maxrss);
	return 0;
}

int main(void)
{
	const char *paths[] = {"./sodium-probe", "./go-probe"};
	struct rlimit lock;
	long page = sysconf(_SC_PAGESIZE);
	int i;

	if (!getuid() || getuid() != geteuid() || page <= 0 ||
		getrlimit(RLIMIT_MEMLOCK, &lock))
		return 1;
	printf("uid %lu memlock %llu %llu\n", (unsigned long)getuid(),
		(unsigned long long)lock.rlim_cur,
		(unsigned long long)lock.rlim_max);
	if (check_mapping((size_t)page) || check_mapping(64U * 1024U * 1024U))
		return 1;
	for (i = 0; i < 3; i++)
	{
		if (measure(paths[i % 2]) || measure(paths[1 - i % 2]))
			return 1;
	}
	return fflush(stdout) != 0;
}
