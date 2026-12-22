/* This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2, or any later version.
 */
#include "config.h"
#ifdef AETHER_DESKTOP_IPC
#include "fvwm/fvwm.h"
#include "libs/Module.h"
#include "libs/aether_ipc_check.h"
#include "request.h"

int mfl_aether_ipc_check(int argc, char **argv)
{
	ModuleArgs *args = ParseModuleArgs(argc, argv, 1);
	int listener = -1, socket = -1, result = 30;
	if (args == NULL || argc != 6 || args->window || args->decoration)
		return result;
	aether_ipc_mark(163);
	listener = aether_socket_listen(AETHER_IPC_SERVICE);
	result = 31;
	if (listener < 0)
		goto done;
	for (unsigned attempt = 0; attempt < 65536; ++attempt)
	{
		socket = aether_socket_accept(listener);
		if (socket >= 0 || errno != EAGAIN)
			break;
	}
	result = 32;
	if (socket < 0)
		goto done;
	result = 38;
	if (aether_socket_close(listener))
		goto done;
	listener = -1;
	char request[sizeof(AETHER_IPC_REQUEST)] = {0};
	struct mfl_request parsed;
	result = 33;
	if (!aether_ipc_transfer(socket, request, sizeof(request) - 1, 0, 1) ||
	    !mfl_request_parse(request, &parsed) ||
	    parsed.kind != MFL_REQUEST_BARRIER || strcmp(parsed.id, "joint-437"))
		goto done;
	aether_ipc_mark(164);
	char pipe_request[] = AETHER_IPC_PIPE;
	result = 34;
	if (!aether_ipc_transfer(args->to_fvwm, pipe_request,
	    sizeof(pipe_request) - 1, 1, 0))
		goto done;
	char ack[sizeof(AETHER_IPC_ACK) - 1];
	result = 35;
	if (!aether_ipc_transfer(args->from_fvwm, ack, sizeof(ack), 0, 0) ||
	    memcmp(ack, AETHER_IPC_ACK, sizeof(ack)))
		goto done;
	aether_ipc_mark(166);
	char response[] = AETHER_IPC_REPLY;
	result = 36;
	if (!aether_ipc_transfer(socket, response, sizeof(response) - 1, 1, 1))
		goto done;
	result = 0;
done:
	if (socket >= 0 && aether_socket_close(socket) && result == 0)
		result = 37;
	if (listener >= 0 && aether_socket_close(listener) && result == 0)
		result = 38;
	if (close(args->to_fvwm) && result == 0)
		result = 39;
	if (close(args->from_fvwm) && result == 0)
		result = 40;
	return result;
}
#endif
