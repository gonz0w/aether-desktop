#ifndef FVWM_AETHER_IPC_CHECK_H
#define FVWM_AETHER_IPC_CHECK_H

#if defined(AETHER_PANEL_MANAGER) && !defined(AETHER_DESKTOP_IPC)
#error "The development panel manager requires the desktop process client"
#endif

/* The supervisor can observe exit status without collecting stderr.
 * Keep ordinary and packaged manager exits unchanged outside the probe. */
static inline int fvwm_startup_failure_status(int stage)
{
#if defined(AETHER_DESKTOP_IPC) && defined(AETHER_STARTUP_DIAGNOSTICS)
	return stage;
#else
	(void)stage;
	return 1;
#endif
}

#ifdef AETHER_DESKTOP_IPC
#include <aether_desktop_socket.h>
#include <errno.h>
#include <fcntl.h>
#include <stddef.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

int fvwm_aether_ipc_check(void);
int aether_event_pair_ready(void);
void aether_ipc_mark(unsigned char mark);

#define AETHER_IPC_INHERITED "inherited-444"
#define AETHER_IPC_MODULE_DIR "/usr/local/libexec/fvwm3/1.1.6"
#define AETHER_IPC_MODULE AETHER_IPC_MODULE_DIR "/FvwmMFL"
#ifdef AETHER_PANEL_MANAGER
#define AETHER_START_NAME "FvwmDesktop"
#else
#define AETHER_START_NAME "FvwmMFL"
#endif
#define AETHER_START_MODULE AETHER_IPC_MODULE_DIR "/" AETHER_START_NAME
#define AETHER_IPC_SERVICE "/tmp/f"
#define AETHER_IPC_REQUEST \
	"{\"version\":1,\"id\":\"joint-439\",\"method\":\"barrier\"}\n"
#define AETHER_IPC_REPLY \
	"{\"reply\":{\"version\":1,\"id\":\"joint-439\",\"status\":\"ok\"," \
	"\"result\":{\"state\":\"processed\",\"asynchronous_completion\":\"unknown\"}}}"

/* The installed process profile has one packaged module and no access(2).
 * Select its exact name only. The Owner still decides whether exec is valid. */
static inline int aether_ipc_module_selected(
	const char *path, const char *name)
{
	return !strcmp(name, AETHER_START_MODULE) ||
		(path && !strcmp(path, AETHER_IPC_MODULE_DIR) &&
		 !strcmp(name, AETHER_START_NAME));
}

/* The installed Owner binds a single endpoint to the committed module.
 * Other path values retain their ordinary directory semantics. */
static inline int aether_ipc_service_selected(
	const char *path, const char *probe)
{
	return !probe && path && !strcmp(path, AETHER_IPC_SERVICE);
}

static inline int aether_ipc_installed_service(void)
{
	return aether_ipc_service_selected(
		getenv("FVWMMFL_SOCKET_PATH"), getenv("AETHER_IPC_CHECK"));
}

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
/* Called before the module allocates any new descriptors after exec. */
static inline int aether_ipc_inherited_check(int closed, int inherited)
{
	return fcntl(closed, F_GETFD) == -1 && errno == EBADF &&
		fcntl(inherited, F_GETFD) == 0 &&
		aether_ipc_transfer(inherited, (void *)AETHER_IPC_INHERITED,
			sizeof(AETHER_IPC_INHERITED), 1) && close(inherited) == 0;
}
#endif
#endif
