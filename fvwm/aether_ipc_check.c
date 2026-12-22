/* This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2, or any later version.
 */
#include "config.h"
#ifdef AETHER_DESKTOP_IPC
#include "libs/aether_ipc_check.h"
#include "libs/fd_safety.h"
#include <fcntl.h>
#include <stdio.h>
#include <sys/wait.h>
#include <sys/socket.h>
#include <sys/un.h>
#include "libs/Module.h"

#include "fvwm/module_records.h"
#include "fvwm/module_interface.h"
#include "fvwm/functions.h"
#include <sys/stat.h>

/* Keep the headless workload independent of the display while exercising
 * the regular incremental receiver, module dispatcher and output queue. */
static int dispatch_command(
	fmodule *module, char command[256], const char *expected)
{
	fmodule_input *input = NULL;
	fmodule_input_status status = FMODULE_INPUT_INCOMPLETE;
	for (unsigned attempt = 0; attempt < 65536 &&
	     status == FMODULE_INPUT_INCOMPLETE; ++attempt)
		status = module_receive(module, &input);
	if (status != FMODULE_INPUT_READY)
		return 0;
	if (MOD_IS_RETIRED(module) || input->window != None ||
	    strlen(input->command) >= 256)
	{
		module_input_discard(input);
		return 0;
	}
	strcpy(command, input->command);
	/* The harness has no display. Admit only this non-X workload before
	 * entering the unrestricted production command engine. */
	int allowed = expected != NULL ? !strcmp(command, expected) :
		!strcmp(command, ModuleFinishedStartupResponse) ||
		!strcmp(command, "SetEnv FVWMMFL_SOCKET " AETHER_IPC_SERVICE) ||
		(!strncmp(command, "SET_MASK ", 9) && command[9] &&
		 strspn(command + 9, "0123456789") == strlen(command + 9));
	if (!allowed)
	{
		module_input_discard(input);
		return 0;
	}
	module_input_execute(input);
	/* A short nonblocking write can leave normal reply queue work. */
	for (unsigned attempt = 0; attempt < 65536 &&
	     MOD_PIPEQUEUE_BYTES(module); ++attempt)
		FlushMessageQueue(module);
	return !MOD_IS_RETIRED(module) && !MOD_PIPEQUEUE_BYTES(module);
}

static int read_line(int fd, char line[2048])
{
	size_t length = 0;
	for (unsigned attempt = 0; attempt < 65536 && length < 2047; ++attempt)
	{
		ssize_t count = read(fd, line + length, 2047 - length);
		if (count < 0 && errno == EAGAIN)
			continue;
		if (count <= 0 || (size_t)count > 2047 - length)
			return 0;
		length += (size_t)count;
		/* The peer sends one greeting, then waits for our request. It
		 * sends one reply, then waits for the core pipe to close. */
		if (line[length - 1] == '\n')
		{
			line[length - 1] = 0;
			return memchr(line, '\n', length - 1) == NULL &&
				memchr(line, 0, length - 1) == NULL;
		}
	}
	return 0;
}

int fvwm_aether_ipc_check(void)
{
	int to_module[2] = {-1, -1}, from_module[2] = {-1, -1};
	int client = -1, result = 10, status = 0;
	int inherited[2] = {-1, -1};
	fmodule *module = NULL;
	struct stat node;
	pid_t child;
	if (!fvwm_pipe_cloexec(to_module) ||
	    !fvwm_pipe_cloexec(from_module) ||
	    socketpair(AF_UNIX, SOCK_STREAM | SOCK_NONBLOCK, 0, inherited) ||
	    inherited[0] != 16 || inherited[1] != 17 ||
	    !fvwm_fd_set_cloexec(inherited[0], true))
		goto done;
	aether_ipc_mark(161);
	child = fork();
	if (child < 0)
	{
		result = 11;
		goto done;
	}
	if (child == 0)
	{
		char writer[16], reader[16];
		char *args[] = {AETHER_IPC_MODULE, writer, reader,
			"none", "0", "0", NULL};
		if (close(to_module[1]) || close(from_module[0]) ||
		    !fvwm_fd_set_cloexec(from_module[1], false) ||
		    !fvwm_fd_set_cloexec(to_module[0], false))
			_exit(12);
		snprintf(writer, sizeof(writer), "%d", from_module[1]);
		snprintf(reader, sizeof(reader), "%d", to_module[0]);
		execvp(args[0], args);
		_exit(13);
	}
	if (close(to_module[0]) || close(from_module[1]) ||
	    close(inherited[1]))
	{
		result = 14;
		goto done;
	}
	to_module[0] = from_module[1] = -1;
	inherited[1] = -1;
	aether_ipc_mark(162);
	char tag[sizeof(AETHER_IPC_INHERITED)];
	if (!aether_ipc_transfer(inherited[0], tag, sizeof(tag), 0) ||
	    memcmp(tag, AETHER_IPC_INHERITED, sizeof(tag)) ||
	    !aether_ipc_eof(inherited[0]) || close(inherited[0]))
		goto done;
	inherited[0] = -1;
	functions_init();
	module = module_create();
	MOD_READFD(module) = from_module[0];
	MOD_WRITEFD(module) = to_module[1];
	char command[256];
	unsigned masks = 0, environment = 0;
	result = 15;
	for (unsigned i = 0; i < 8; ++i)
	{
		if (!dispatch_command(module, command, NULL))
			goto done;
		if (!strcmp(command, ModuleFinishedStartupResponse))
			break;
		if (!strncmp(command, "SET_MASK ", 9))
			++masks;
		else if (!strcmp(command, "SetEnv FVWMMFL_SOCKET " AETHER_IPC_SERVICE))
			++environment;
		else
			goto done;
	}
	if (masks != 2 || environment != 1 ||
	    strcmp(command, ModuleFinishedStartupResponse) ||
	    getenv("FVWMMFL_SOCKET") == NULL ||
	    strcmp(getenv("FVWMMFL_SOCKET"), AETHER_IPC_SERVICE) ||
	    !IS_MESSAGE_SELECTED(module, MX_REPLY) ||
	    stat(AETHER_IPC_SERVICE, &node) || !S_ISSOCK(node.st_mode) ||
	    (node.st_mode & 0777) != 0600)
		goto done;
	aether_ipc_mark(170);
	client = socket(AF_UNIX, SOCK_STREAM | SOCK_NONBLOCK, 0);
	if (client < 0)
		goto done;
	struct sockaddr_un address = {.sun_family = AF_UNIX};
	strcpy(address.sun_path, AETHER_IPC_SERVICE);
	result = 16;
	if (connect(client, (struct sockaddr *)&address, sizeof(address)))
		goto done;
	char line[2048];
	if (!read_line(client, line) || !strstr(line, "\"connection_profile\":") ||
	    !strstr(line, "\"request_version\":1"))
		goto done;
	aether_ipc_mark(171);
	char request[] = "SetEnv AETHER_DISPATCH_RESULT applied\n"
		"request " AETHER_IPC_REQUEST;
	if (!aether_ipc_transfer(client, request, sizeof(request) - 1, 1))
		goto done;
	result = 17;
	if (!dispatch_command(module, command,
	    "SetEnv AETHER_DISPATCH_RESULT applied") ||
	    strcmp(command, "SetEnv AETHER_DISPATCH_RESULT applied") ||
	    getenv("AETHER_DISPATCH_RESULT") == NULL ||
	    strcmp(getenv("AETHER_DISPATCH_RESULT"), "applied"))
		goto done;
	aether_ipc_mark(173);
	if (!dispatch_command(module, command,
	    "Send_Reply MFL_RPC_1 0000000000000001 barrier") ||
	    strcmp(command, "Send_Reply MFL_RPC_1 0000000000000001 barrier"))
		goto done;
	aether_ipc_mark(165);
	result = 19;
	if (!read_line(client, line) || strcmp(line, AETHER_IPC_REPLY))
		goto done;
	/* Closing core input exercises the ordinary module EOF callback. */
	if (close(to_module[1]))
		goto done;
	to_module[1] = -1;
	MOD_WRITEFD(module) = -1;
	if (!aether_ipc_eof(client) || !aether_ipc_eof(from_module[0]))
		goto done;
	aether_ipc_mark(167);
	result = 20;
	for (unsigned attempt = 0; attempt < 65536; ++attempt)
	{
		pid_t waited = waitpid(child, &status, WNOHANG);
		if (waited == child)
		{
			if (WIFEXITED(status) && WEXITSTATUS(status) == 0)
				result = 0;
			break;
		}
		if (waited < 0 && errno != EAGAIN)
			break;
	}
	if (result == 0)
	{
		aether_ipc_mark(168);
		if (stat(AETHER_IPC_SERVICE, &node) == 0 || errno != ENOENT)
			result = 24;
		else
			aether_ipc_mark(174);
	}
done:
	if (module != NULL)
	{
		/* Pipe arrays retain ownership for the common cleanup below. */
		MOD_READFD(module) = MOD_WRITEFD(module) = -1;
		module_destroy(module);
	}
	for (unsigned i = 0; i < 2; ++i)
		if (inherited[i] >= 0)
			close(inherited[i]);
	if (client >= 0 && close(client) && result == 0)
		result = 21;
	for (unsigned i = 0; i < 2; ++i)
	{
		if (to_module[i] >= 0 && close(to_module[i]) && result == 0)
			result = 22;
		if (from_module[i] >= 0 && close(from_module[i]) && result == 0)
			result = 23;
	}
	return result;
}
#endif
