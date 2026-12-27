/* This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2, or any later version.
 */
#include "config.h"

#include <event2/buffer.h>
#include <event2/bufferevent.h>
#include <event2/event.h>
#include <event2/listener.h>

/* Aether's application loader requires one nonempty PT_TLS segment. */
static _Thread_local volatile unsigned tls_marker = 17;

/* Link witness for FvwmMFL's queue, event base, listener and socket
 * bufferevent consumers. Never executed as part of the cross-build. */
int main(void)
{
	struct event_base *base = NULL;
	struct bufferevent *bev = NULL;
	struct evconnlistener *listener = NULL;
	struct evbuffer *queue = NULL;
	int result = 1;

	if (tls_marker != 17)
		return 1;
	base = event_base_new();
	if (!base)
		goto done;
	queue = evbuffer_new();
	if (!queue || evbuffer_add(queue, "probe\n", 6))
		goto done;
	bev = bufferevent_socket_new(base, -1, BEV_OPT_CLOSE_ON_FREE);
	if (!bev)
		goto done;
	/* A disabled listener with no fd links the real implementation without
	 * creating or binding a socket, should this witness be run separately. */
	listener = evconnlistener_new(base, NULL, NULL, LEV_OPT_DISABLED, 0, -1);
	if (!listener)
		goto done;
	result = evbuffer_get_length(queue) != 6;
done:
	if (listener)
		evconnlistener_free(listener);
	if (bev)
		bufferevent_free(bev);
	if (queue)
		evbuffer_free(queue);
	if (base)
		event_base_free(base);
	return result;
}
