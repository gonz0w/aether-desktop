/* This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2 of the License, or
 * (at your option) any later version.
 */
#include "config.h"
#include <sys/types.h>
#include <fcntl.h>
#include <pwd.h>
#include <stdio.h>
#include <string.h>
#include <termios.h>
#include <unistd.h>

/* The disposable login's entire command set is one confirmation.
 * Only the supervisor can read the FIFO in the root-owned home. */
int main(void)
{
	struct passwd *pw = getpwuid(getuid());
	const char *tty = ttyname(STDIN_FILENO);
	const char *name = getlogin();
	pid_t pid = getpid();
	int proof;
	char answer[4];

	alarm(15);
	if (!getuid() || geteuid() != getuid() || !pw ||
		strcmp(pw->pw_name, "seat225") || !name ||
		strcmp(name, pw->pw_name) || !tty || strcmp(tty, "/dev/ttyv9") ||
		getsid(0) != getppid() || tcgetsid(STDIN_FILENO) != getppid() ||
		tcgetpgrp(STDIN_FILENO) != getpgrp())
		return 1;
	proof = open("proof", O_WRONLY | O_NOFOLLOW | O_CLOEXEC);
	if (proof < 0)
		return 1;
	printf("\033[2J\033[HConsole login confirmed. Type y to sign out.\n");
	if (fflush(stdout) || write(proof, &pid, sizeof(pid)) != sizeof(pid) ||
		!fgets(answer, sizeof(answer), stdin) || strcmp(answer, "y\n"))
		return 1;
	printf("\033[2J\033[HSigned out.\n");
	return fflush(stdout) || write(proof, "+", 1) != 1;
}
