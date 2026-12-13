/* This program is free software under the GNU General Public License,
 * version 2 or any later version. */
#include "config.h"
#include <stdio.h>
#include <sys/resource.h>
#include <sys/wait.h>
#include <unistd.h>

int main(int argc, char **argv)
{
	struct rusage u;
	int status;

	if (argc != 7)
		return 1;
	pid_t child = fork();
	if (child < 0)
		return 1;
	if (child == 0)
	{
		alarm(5);
		execv(argv[1], argv + 1);
		_exit(127);
	}
	if (wait4(child, &status, 0, &u) < 0 || !WIFEXITED(status) ||
	    WEXITSTATUS(status) != 0)
		return 1;
	fprintf(stderr, "rss %ld\n", u.ru_maxrss);
	return 0;
}
