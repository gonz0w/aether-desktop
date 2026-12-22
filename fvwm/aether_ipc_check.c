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

int fvwm_aether_ipc_check(void)
{
	int to_module[2] = {-1, -1}, from_module[2] = {-1, -1};
	int socket = -1, result = 10, status = 0;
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
	for (unsigned attempt = 0; attempt < 65536; ++attempt)
	{
		socket = aether_socket_connect(AETHER_IPC_SERVICE);
		if (socket >= 0 || errno != EAGAIN)
			break;
	}
	result = 15;
	if (socket < 0)
		goto done;
	char request[] = AETHER_IPC_REQUEST;
	result = 16;
	if (!aether_ipc_transfer(socket, request, sizeof(request) - 1, 1, 1))
		goto done;
	char pipe_request[sizeof(AETHER_IPC_PIPE) - 1];
	result = 17;
	if (!aether_ipc_transfer(from_module[0], pipe_request,
	    sizeof(pipe_request), 0, 0) ||
	    memcmp(pipe_request, AETHER_IPC_PIPE, sizeof(pipe_request)))
		goto done;
	aether_ipc_mark(165);
	char ack[] = AETHER_IPC_ACK;
	result = 18;
	if (!aether_ipc_transfer(to_module[1], ack, sizeof(ack) - 1, 1, 0))
		goto done;
	char response[sizeof(AETHER_IPC_REPLY) - 1];
	result = 19;
	if (!aether_ipc_transfer(socket, response, sizeof(response), 0, 1) ||
	    memcmp(response, AETHER_IPC_REPLY, sizeof(response)) ||
	    !aether_ipc_eof(socket, 1) ||
	    !aether_ipc_eof(from_module[0], 0))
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
	if (socket >= 0 && aether_socket_close(socket) && result == 0)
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
