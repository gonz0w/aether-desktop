/* This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2, or any later version.
 */
#include "config.h"
#include <stdint.h>
#include <string.h>
#include "fd-fork-stage.h"

/* No path, file handle or mutation selector crosses this channel. The
 * supervisor authenticates the caller independently of the request. */
int fvwm_aether_config(unsigned char buffer[4096])
{
	struct aefd_startup *boot = &aefd_shell_fork_context()->boot;
	struct aefd_native *native = &boot->context.native;
	int offset = 0;

	memset(buffer, 0, 4096);
	if (boot->phase != 2 || boot->context.state != 1 ||
	    !boot->context.client.live || aefd_native_enter(native))
	{
		return -1;
	}
	while (offset < 4096)
	{
		uint32_t header[4] = {0x534b, 18, (uint32_t)offset, 16};
		unsigned char request[32] = {0}, reply[32] = {0};
		int32_t count;

		memcpy(request, header, sizeof header);
		if (aefd_native_control(native, request, reply))
			goto failed;
		memcpy(&count, reply, sizeof count);
		if (count < 0 || count > 16 || count >= 4096 - offset ||
		    memchr(reply + 16, 0, count))
			goto failed;
		for (int i = 4; i < 32; i++)
		{
			if ((i < 16 || i >= 16 + count) && reply[i])
				goto failed;
		}
		memcpy(buffer + offset, reply + 16, count);
		offset += count;
		if (count < 16)
		{
			aefd_native_leave(native);
			return offset;
		}
	}
failed:
	aefd_native_leave(native);
	memset(buffer, 0, 4096);
	return -1;
}
