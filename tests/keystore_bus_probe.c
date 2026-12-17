/* This program is free software. You can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 2 of the License, or
 * (at your option) any later version.
 */
#include "config.h"

#include <assert.h>
#include <dbus/dbus.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

/* Test only. Public sequence numbers on a disposable, activation-free
 * bus. No desktop credentials, provider APIs or session bus discovery. */
#define TRIAL "org.fvwm.Test.ClipboardProvider"
#define METHOD "Confirm"

static DBusConnection *connect_peer(const char *address)
{
	DBusConnection *peer = dbus_connection_open_private(address, NULL);

	assert(peer != NULL);
	dbus_connection_set_exit_on_disconnect(peer, FALSE);
	assert(dbus_bus_register(peer, NULL));
	return peer;
}

static void close_peer(DBusConnection *peer)
{
	dbus_connection_close(peer);
	dbus_connection_unref(peer);
}

static void check_owner(DBusConnection *client, DBusConnection *peer)
{
	const char *name = TRIAL;
	const char *owner = NULL;
	DBusMessage *call = dbus_message_new_method_call(
		DBUS_SERVICE_DBUS, DBUS_PATH_DBUS, DBUS_INTERFACE_DBUS,
		"GetNameOwner");
	DBusMessage *reply;

	assert(call != NULL);
	assert(dbus_message_append_args(call,
		DBUS_TYPE_STRING, &name, DBUS_TYPE_INVALID));
	reply = dbus_connection_send_with_reply_and_block(
		client, call, 3000, NULL);
	assert(reply != NULL);
	assert(dbus_message_get_args(reply, NULL,
		DBUS_TYPE_STRING, &owner, DBUS_TYPE_INVALID));
	assert(strcmp(owner, dbus_bus_get_unique_name(peer)) == 0);
	dbus_message_unref(reply);
	dbus_message_unref(call);
}

static DBusMessage *receive_message(DBusConnection *peer)
{
	/* Allow the connection's initial name signals. Bound idle waits
	 * separately from the whole-fixture timeout. */
	for (int i = 0; i < 24; i++)
	{
		DBusMessage *msg = dbus_connection_pop_message(peer);

		if (msg == NULL)
		{
			assert(dbus_connection_read_write(peer, 250));
			continue;
		}
		if (dbus_message_get_type(msg) != DBUS_MESSAGE_TYPE_SIGNAL)
		{
			return msg;
		}
		dbus_message_unref(msg);
	}
	return NULL;
}

static void exchange(DBusConnection *client, DBusConnection *provider,
	DBusConnection *current, dbus_uint32_t request)
{
	DBusMessage *call, *incoming, *response, *reply;
	dbus_uint32_t serial = 0;
	dbus_uint32_t echoed = 0;

	check_owner(client, provider);
	call = dbus_message_new_method_call(TRIAL, "/Trial", TRIAL, METHOD);
	assert(call != NULL);
	dbus_message_set_auto_start(call, FALSE);
	assert(dbus_message_append_args(call, DBUS_TYPE_UINT32,
		&request, DBUS_TYPE_INVALID));
	assert(dbus_connection_send(client, call, &serial));
	dbus_connection_flush(client);
	dbus_message_unref(call);
	incoming = receive_message(provider);
	assert(incoming && dbus_message_is_method_call(incoming, TRIAL, METHOD));
	assert(dbus_message_has_sender(incoming,
		dbus_bus_get_unique_name(client)));
	assert(dbus_message_get_args(incoming, NULL,
		DBUS_TYPE_UINT32, &echoed, DBUS_TYPE_INVALID));
	assert(echoed == request);
	if (provider != current)
	{
		/* Keep the old connection open to deliver the pending reply
		 * only after a different connection owns the service. */
		assert(dbus_bus_release_name(provider, TRIAL, NULL) ==
			DBUS_RELEASE_NAME_REPLY_RELEASED);
		assert(!dbus_bus_name_has_owner(client, TRIAL, NULL));
		assert(dbus_bus_request_name(current, TRIAL,
			DBUS_NAME_FLAG_DO_NOT_QUEUE, NULL) ==
			DBUS_REQUEST_NAME_REPLY_PRIMARY_OWNER);
	}
	check_owner(client, current);
	response = dbus_message_new_method_return(incoming);
	assert(response && dbus_message_append_args(response,
		DBUS_TYPE_UINT32, &echoed, DBUS_TYPE_INVALID));
	assert(dbus_connection_send(provider, response, NULL));
	dbus_connection_flush(provider);
	dbus_message_unref(response);
	dbus_message_unref(incoming);
	reply = receive_message(client);
	assert(reply && dbus_message_get_type(reply) ==
		DBUS_MESSAGE_TYPE_METHOD_RETURN);
	assert(dbus_message_get_reply_serial(reply) == serial);
	assert(dbus_message_has_sender(reply, dbus_bus_get_unique_name(provider)));
	assert(dbus_message_get_args(reply, NULL,
		DBUS_TYPE_UINT32, &echoed, DBUS_TYPE_INVALID));
	assert(echoed == request);
	assert(!!dbus_message_has_sender(reply,
		dbus_bus_get_unique_name(current)) == (provider == current));
	dbus_message_unref(reply);
}

int main(int argc, char **argv)
{
	char address[256];
	char directory[192];
	DBusConnection *client, *first, *second;
	int length;

	assert(argc == 2 && strcmp(argv[1], "--private-trial-bus") == 0);
	assert(getuid() != 0 && getuid() == geteuid());
	assert(!getenv("DBUS_SESSION_BUS_ADDRESS") && !getenv("DISPLAY"));
	assert(getcwd(directory, sizeof(directory)) != NULL);
	assert(strpbrk(directory, ",;:%=") == NULL);
	length = snprintf(address, sizeof(address),
		"unix:path=%s/home/trial.sock", directory);
	assert(length > 0 && (size_t)length < sizeof(address));
	alarm(15);
	client = connect_peer(address);
	assert(!dbus_bus_name_has_owner(client, TRIAL, NULL));
	assert(!dbus_bus_name_has_owner(client, "org.freedesktop.secrets", NULL));
	first = connect_peer(address);
	second = connect_peer(address);
	assert(dbus_bus_request_name(first, TRIAL, DBUS_NAME_FLAG_DO_NOT_QUEUE,
		NULL) == DBUS_REQUEST_NAME_REPLY_PRIMARY_OWNER);
	exchange(client, first, first, 1);
	exchange(client, first, second, 2);
	exchange(client, second, second, 3);
	printf("synthetic-bus client=%s first=%s replacement=%s "
		"current=2 obsolete=1\n", dbus_bus_get_unique_name(client),
		dbus_bus_get_unique_name(first), dbus_bus_get_unique_name(second));
	close_peer(first);
	close_peer(second);
	close_peer(client);
	alarm(0);
	return 0;
}
