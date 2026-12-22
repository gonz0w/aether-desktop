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

/* Consume the module's native command frame without assuming pipe reads
 * match its write boundaries. No command reaches the graphical engine. */
static int read_command(int fd, char command[256])
{
	unsigned long header[2], continuation;
	if (!aether_ipc_transfer(fd, header, sizeof(header), 0) ||
	    header[0] != 0 || header[1] == 0 || header[1] >= 256 ||
	    !aether_ipc_transfer(fd, command, header[1], 0) ||
	    !aether_ipc_transfer(fd, &continuation, sizeof(continuation), 0) ||
	    continuation != 1 || memchr(command, 0, header[1]))
		return 0;
	command[header[1]] = 0;
	return 1;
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
	pid_t child;
	if (!fvwm_pipe_cloexec(to_module) ||
	    !fvwm_pipe_cloexec(from_module))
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
	if (close(to_module[0]) || close(from_module[1]))
	{
		result = 14;
		goto done;
	}
	to_module[0] = from_module[1] = -1;
	aether_ipc_mark(162);
	char command[256];
	unsigned masks = 0, environment = 0;
	result = 15;
	for (unsigned i = 0; i < 8; ++i)
	{
		if (!read_command(from_module[0], command))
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
	    strcmp(command, ModuleFinishedStartupResponse))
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
	char request[] = "request " AETHER_IPC_REQUEST;
	if (!aether_ipc_transfer(client, request, sizeof(request) - 1, 1))
		goto done;
	result = 17;
	if (!read_command(from_module[0], command) ||
	    strcmp(command, "Send_Reply MFL_RPC_1 0000000000000001 barrier"))
		goto done;
	aether_ipc_mark(165);
	/* Send the same native packet header and three metadata words used
	 * by the core's Send_Reply path. The barrier payload is its real tag. */
	unsigned long packet[FvwmPacketMaxSize];
	int words = fvwm_aether_reply_packet(packet,
		command + strlen("Send_Reply "));
	if (words < FvwmPacketHeaderSize + 4 || words > FvwmPacketMaxSize)
		goto done;
	result = 18;
	if (!aether_ipc_transfer(to_module[1], packet,
	    packet[2] * sizeof(unsigned long), 1))
		goto done;
	result = 19;
	if (!read_line(client, line) || strcmp(line, AETHER_IPC_REPLY))
		goto done;
	/* Closing core input exercises the ordinary module EOF callback. */
	if (close(to_module[1]))
		goto done;
	to_module[1] = -1;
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
		aether_ipc_mark(168);
done:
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
