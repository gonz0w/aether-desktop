#ifndef FVWM_AETHER_IPC_CHECK_H
#define FVWM_AETHER_IPC_CHECK_H

#ifdef AETHER_DESKTOP_IPC
#include <aether_desktop_socket.h>
#include <errno.h>
#include <stddef.h>
#include <string.h>
#include <unistd.h>

int fvwm_aether_ipc_check(void);
int aether_event_pair_ready(void);
int fvwm_aether_reply_packet(unsigned long *packet, const char *reply);
void aether_ipc_mark(unsigned char mark);

#define AETHER_IPC_MODULE "/usr/local/libexec/fvwm3/1.1.6/FvwmMFL"
#define AETHER_IPC_SERVICE "/tmp/f"
#define AETHER_IPC_REQUEST \
	"{\"version\":1,\"id\":\"joint-439\",\"method\":\"barrier\"}\n"
#define AETHER_IPC_REPLY \
	"{\"reply\":{\"version\":1,\"id\":\"joint-439\",\"status\":\"ok\"," \
	"\"result\":{\"state\":\"processed\",\"asynchronous_completion\":\"unknown\"}}}"

/* Every operation may make a short transfer. Empty reads before the exact
 * record is complete are failures. The Owner schedules both authenticated
 * callers between requests, including requests that return EAGAIN. */
static inline int aether_ipc_transfer(
	int endpoint, void *buffer, size_t length, int writing)
{
	size_t offset = 0;
	unsigned char *bytes = buffer;
	for (unsigned attempt = 0; offset < length && attempt < 65536; ++attempt)
	{
		ssize_t count;
		size_t wanted = length - offset;
		if (wanted > 16)
			wanted = 16;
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

static inline int aether_ipc_eof(int endpoint)
{
	unsigned char byte;
	for (unsigned attempt = 0; attempt < 65536; ++attempt)
	{
		ssize_t count = read(endpoint, &byte, 1);
		if (count < 0 && errno == EAGAIN)
			continue;
		return count == 0;
	}
	return 0;
}
#endif
#endif
