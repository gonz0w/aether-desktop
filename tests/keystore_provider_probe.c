/* This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2 of the License, or
 * (at your option) any later version.
 */
#include "config.h"
#include <errno.h>
#include <signal.h>
#include <stdbool.h>
#include <stdio.h>
#include <string.h>
#include <sys/socket.h>
#include <sys/wait.h>
#include <unistd.h>

/* Public numeric policy experiment only: no provider, credential, key,
 * protected transport, user account or production authorization is tested.
 * One unchanged client talks to a separately scripted adversarial peer. */
enum approval { DENIED, CACHED, FRESH };
enum interruption { NONE, CANCEL, REVOKE, LOSS, REPLACE };
struct message {
	unsigned id, consumer, store, generation, operation, provider, approval;
};
struct client {
	unsigned serial, generation, provider;
	bool desktop_unlocked, pending, granted;
	struct message request, grant;
};
struct script {
	struct message request, reply;
};

/* These expected inputs and deliberately hostile replies are independent
 * of the client's approval predicate. No echo server manufactures success. */
#define REQUEST(i, g, p) {i, 1, 7, g, 1, p, DENIED}
#define REPLY(i, c, s, g, o, p, a) {i, c, s, g, o, p, a}
static const struct script script[] = {
	{REQUEST(1, 1, 1), REPLY(1, 1, 7, 1, 1, 1, FRESH)},
	{REQUEST(2, 1, 1), REPLY(2, 1, 7, 1, 1, 1, DENIED)},
	{REQUEST(3, 1, 1), REPLY(3, 1, 7, 1, 1, 1, FRESH)},
	{REQUEST(4, 1, 1), REPLY(4, 1, 7, 1, 1, 1, FRESH)},
	{REQUEST(5, 2, 1), REPLY(5, 1, 7, 2, 1, 1, CACHED)},
	{REQUEST(6, 2, 1), REPLY(6, 1, 7, 2, 1, 1, FRESH)},
	{REQUEST(7, 2, 1), REPLY(7, 1, 8, 2, 1, 1, FRESH)},
	{REQUEST(8, 2, 1), REPLY(8, 1, 7, 1, 1, 1, FRESH)},
	{REQUEST(9, 2, 1), REPLY(9, 1, 7, 2, 2, 1, FRESH)},
	{REQUEST(10, 2, 1), REPLY(10, 2, 7, 2, 1, 1, FRESH)},
	{REQUEST(11, 2, 1), REPLY(10, 1, 7, 2, 1, 1, FRESH)},
	{REQUEST(12, 2, 1), REPLY(12, 1, 7, 2, 1, 1, FRESH)},
	{REQUEST(13, 3, 2), REPLY(13, 1, 7, 3, 1, 2, FRESH)},
	{REQUEST(14, 4, 3), REPLY(14, 1, 7, 4, 1, 2, FRESH)},
	{REQUEST(15, 4, 3), REPLY(15, 1, 7, 4, 1, 3, FRESH)}
};

static volatile sig_atomic_t peer_pid;

static void timeout(int signal_number)
{
	int status;
	pid_t peer = (pid_t)peer_pid;

	(void)signal_number;
	if (peer > 0)
	{
		/* Check child ownership before killing: main may have reaped it. */
		if (waitpid(peer, &status, WNOHANG) == 0)
		{
			kill(peer, SIGKILL);
			while (waitpid(peer, &status, 0) < 0 && errno == EINTR)
				;
		}
	}
	_exit(124);
}

static bool send_packet(int fd, const void *packet, size_t size)
{
	return send(fd, packet, size, 0) == (ssize_t)size;
}

static bool receive_packet(int fd, void *packet, size_t size)
{
	unsigned char buffer[sizeof(struct message) + 1];

	if (size > sizeof(struct message) ||
		recv(fd, buffer, size + 1, 0) != (ssize_t)size)
		return false;
	memcpy(packet, buffer, size);
	return true;
}

static bool same_scope(struct message a, struct message b)
{
	return a.id == b.id && a.consumer == b.consumer && a.store == b.store &&
		a.generation == b.generation && a.operation == b.operation &&
		a.provider == b.provider;
}

static void approval_peer(int fd)
{
	const unsigned ready = 1;
	unsigned release;
	struct message request;

	for (size_t i = 0; i < sizeof(script) / sizeof(script[0]); i++)
	{
		if (!receive_packet(fd, &request, sizeof(request)) ||
			!same_scope(request, script[i].request) ||
			request.approval != DENIED ||
			!send_packet(fd, &ready, sizeof(ready)) ||
			!receive_packet(fd, &release, sizeof(release)) ||
			release != 2 ||
			!send_packet(fd, &script[i].reply, sizeof(request)))
			_exit(2);
	}
	close(fd);
	_exit(0);
}

static void client_revoke(struct client *client)
{
	client->generation++;
	client->pending = client->granted = false;
	client->desktop_unlocked = false;
}

static bool begin(struct client *client, unsigned consumer, unsigned store,
	unsigned operation)
{
	if (!client->desktop_unlocked || !client->provider || client->pending ||
		consumer != 1 || store != 7 || operation != 1)
		return false;
	client->granted = false;
	client->pending = true;
	client->request = (struct message){++client->serial, consumer, store,
		client->generation, operation, client->provider, DENIED};
	return true;
}

static bool accept_reply(struct client *client, struct message reply)
{
	bool accepted = client->pending && client->desktop_unlocked &&
		client->provider && reply.approval == FRESH &&
		same_scope(reply, client->request) &&
		reply.generation == client->generation &&
		reply.provider == client->provider;

	client->pending = false;
	client->granted = accepted;
	if (accepted)
		client->grant = reply;
	return accepted;
}

static bool authorized(const struct client *client, unsigned consumer,
	unsigned store, unsigned operation)
{
	return client->granted && client->desktop_unlocked &&
		client->grant.consumer == consumer && client->grant.store == store &&
		client->grant.operation == operation &&
		client->grant.provider == client->provider &&
		client->grant.generation == client->generation;
}

static bool exchange(int fd, struct client *client,
	enum interruption interruption, bool expected)
{
	unsigned ready, release = 2;
	struct message reply;

	if (!begin(client, 1, 7, 1) ||
		!send_packet(fd, &client->request, sizeof(client->request)) ||
		!receive_packet(fd, &ready, sizeof(ready)) || ready != 1)
		return false;
	/* The peer cannot send its approval until after this state transition. */
	if (interruption == CANCEL)
		client->pending = false;
	if (interruption == REVOKE || interruption == LOSS ||
		interruption == REPLACE)
		client_revoke(client);
	if (interruption == LOSS)
		client->provider = 0;
	if (interruption == REPLACE)
		client->provider = 3;
	return send_packet(fd, &release, sizeof(release)) &&
		receive_packet(fd, &reply, sizeof(reply)) &&
		accept_reply(client, reply) == expected &&
		client->granted == expected;
}

int main(int argc, char **argv)
{
	struct client client = {.generation = 1};
	struct sigaction action = {0};
	sigset_t signals;
	int sockets[2], status, result = 1;
	pid_t peer, waited;

	if (argc != 2 || strcmp(argv[1], "--synthetic-provider-policy"))
		return 2;
	action.sa_handler = timeout;
	if (sigemptyset(&action.sa_mask) < 0 ||
		sigemptyset(&signals) < 0 || sigaddset(&signals, SIGALRM) < 0 ||
		sigprocmask(SIG_UNBLOCK, &signals, NULL) < 0 ||
		sigaction(SIGALRM, &action, NULL) < 0 ||
		signal(SIGPIPE, SIG_IGN) == SIG_ERR ||
		socketpair(AF_UNIX, SOCK_DGRAM, 0, sockets) < 0)
		return 2;
	peer = fork();
	if (peer < 0)
	{
		close(sockets[0]);
		close(sockets[1]);
		return 2;
	}
	if (!peer)
	{
		close(sockets[0]);
		alarm(8);
		approval_peer(sockets[1]);
	}
	peer_pid = peer;
	alarm(10);
	close(sockets[1]);
#define CHECK(condition) do { if (!(condition)) goto cleanup; } while (0)
	CHECK(!begin(&client, 1, 7, 1) && client.serial == 0);
	client.desktop_unlocked = true;
	CHECK(!begin(&client, 1, 7, 1) && client.serial == 0);
	client.provider = 1;
	CHECK(!client.granted && client.serial == 0);
	CHECK(!begin(&client, 2, 7, 1) && !begin(&client, 1, 8, 1) &&
		!begin(&client, 1, 7, 2) && client.serial == 0);
	CHECK(exchange(sockets[0], &client, NONE, true));
	CHECK(authorized(&client, 1, 7, 1) &&
		!authorized(&client, 2, 7, 1) && !authorized(&client, 1, 8, 1) &&
		!authorized(&client, 1, 7, 2));
	CHECK(exchange(sockets[0], &client, NONE, false));
	CHECK(exchange(sockets[0], &client, CANCEL, false));
	CHECK(exchange(sockets[0], &client, REVOKE, false));
	CHECK(!begin(&client, 1, 7, 1) && client.serial == 4);
	client.desktop_unlocked = true;
	CHECK(!client.granted && client.serial == 4);
	CHECK(exchange(sockets[0], &client, NONE, false)); /* Cached. */
	CHECK(exchange(sockets[0], &client, NONE, true)); /* Fresh. */
	for (unsigned i = 0; i < 5; i++)
		CHECK(exchange(sockets[0], &client, NONE, false));
	CHECK(exchange(sockets[0], &client, LOSS, false));
	client.desktop_unlocked = true;
	CHECK(!begin(&client, 1, 7, 1) && !client.granted);
	client.provider = 2;
	CHECK(exchange(sockets[0], &client, REPLACE, false));
	client.desktop_unlocked = true;
	CHECK(!client.granted);
	CHECK(exchange(sockets[0], &client, NONE, false)); /* Wrong provider. */
	CHECK(exchange(sockets[0], &client, NONE, true));
	CHECK(authorized(&client, 1, 7, 1) && client.serial == 15);
	result = 0;

cleanup:
	close(sockets[0]);
	if (result)
		kill(peer, SIGKILL);
	do {
		waited = waitpid(peer, &status, 0);
	} while (waited < 0 && errno == EINTR);
	peer_pid = 0;
	alarm(0);
	if (waited != peer || !WIFEXITED(status) || WEXITSTATUS(status) != 0)
		result = 1;
	if (result)
		fputs("keystore-provider: synthetic policy failed\n", stderr);
	else
		puts("keystore-provider-v1 synthetic-policy PASS");
	return result;
}
