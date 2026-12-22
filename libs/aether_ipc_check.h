#ifndef FVWM_AETHER_IPC_CHECK_H
#define FVWM_AETHER_IPC_CHECK_H

#ifdef AETHER_DESKTOP_IPC
#include <aether_desktop_socket.h>
#include <errno.h>
#include <stddef.h>
#include <string.h>
#include <unistd.h>

int fvwm_aether_ipc_check(void);
int mfl_aether_ipc_check(int argc, char **argv);
void aether_ipc_mark(unsigned char mark);

#define AETHER_IPC_MODULE "/usr/local/libexec/fvwm3/1.1.6/FvwmMFL"
#define AETHER_IPC_SERVICE "/tmp/f"
#define AETHER_IPC_REQUEST \
	"{\"version\":1,\"id\":\"joint-437\",\"method\":\"barrier\"}\n"
#define AETHER_IPC_REPLY \
	"{\"version\":1,\"id\":\"joint-437\",\"ok\":true}\n"
#define AETHER_IPC_PIPE "joint-437\n"
#define AETHER_IPC_ACK "ack:joint-437\n"

/* Every operation may make a short transfer. Empty reads before the exact
 * record is complete are failures. The Owner schedules both authenticated
 * callers between requests, including requests that return EAGAIN. */
static inline int aether_ipc_transfer(
	int endpoint, void *buffer, size_t length, int writing, int socket)
{
	size_t offset = 0;
	unsigned char *bytes = buffer;
	for (unsigned attempt = 0; offset < length && attempt < 65536; ++attempt)
	{
		ssize_t count;
		size_t wanted = length - offset;
		if (wanted > 16)
			wanted = 16;
		if (socket)
			count = writing ? aether_socket_send(endpoint,
				bytes + offset, wanted) : aether_socket_recv(endpoint,
				bytes + offset, wanted);
		else
			count = writing ? write(endpoint, bytes + offset, wanted) :
				read(endpoint, bytes + offset, wanted);
		if (count < 0 && errno == EAGAIN)
			continue;
		if (count <= 0 || (size_t)count > wanted)
			return 0;
		offset += (size_t)count;
	}
	return offset == length;
}

static inline int aether_ipc_eof(int endpoint, int socket)
{
	unsigned char byte;
	for (unsigned attempt = 0; attempt < 65536; ++attempt)
	{
		ssize_t count = socket ? aether_socket_recv(endpoint, &byte, 1) :
			read(endpoint, &byte, 1);
		if (count < 0 && errno == EAGAIN)
			continue;
		return count == 0;
	}
	return 0;
}
#endif
#endif
