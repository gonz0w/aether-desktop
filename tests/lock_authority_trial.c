/* This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2 of the License, or
 * (at your option) any later version.
 */
#include "config.h"
#include <X11/Xatom.h>
#include <X11/Xlib.h>
#include <limits.h>
#include <poll.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/random.h>
#include <sys/socket.h>
#include <unistd.h>

/* Linux Xvfb experiment only. No login or installed unlock interface. */
enum { TAG = 32, NONCE = 16, WAIT_MS = 1500 };

static int descriptor(const char *arg)
{
	char *end;
	long n = strtol(arg, &end, 10);

	return *end || n < 3 || n > INT_MAX ? -1 : (int)n;
}

static bool marked(Display *dpy, const char *marker)
{
	Atom atom = XInternAtom(dpy, "_FVWM_AUTHORITY_TRIAL", True);
	Atom type;
	unsigned char *data = NULL;
	unsigned long count, rest;
	int format;
	bool ok;

	if (ScreenCount(dpy) != 1 || DisplayWidth(dpy, 0) != 800 ||
		DisplayHeight(dpy, 0) != 600 || atom == None)
		return false;
	ok = XGetWindowProperty(dpy, DefaultRootWindow(dpy), atom, 0,
		TAG / 4, False, XA_STRING, &type, &format, &count, &rest,
		&data) == Success && type == XA_STRING && format == 8 &&
		count == TAG && !rest && data && !memcmp(data, marker, TAG);
	if (data)
		XFree(data);
	return ok;
}

static bool handoff(int channel, int fd)
{
	union {
		struct cmsghdr align;
		unsigned char bytes[CMSG_SPACE(sizeof(fd))];
	} control = {0};
	struct iovec io = {.iov_base = "H", .iov_len = 1};
	struct msghdr msg = {
		.msg_iov = &io, .msg_iovlen = 1,
		.msg_control = control.bytes,
		.msg_controllen = sizeof(control.bytes)
	};
	struct cmsghdr *c = CMSG_FIRSTHDR(&msg);

	c->cmsg_level = SOL_SOCKET;
	c->cmsg_type = SCM_RIGHTS;
	c->cmsg_len = CMSG_LEN(sizeof(fd));
	memcpy(CMSG_DATA(c), &fd, sizeof(fd));
	return sendmsg(channel, &msg, MSG_NOSIGNAL) == 1;
}

static int acquire(const char *name, const char *marker, int channel)
{
	XSetWindowAttributes attrs = {
		.background_pixel = 0x142130, .override_redirect = True
	};
	Display *dpy;
	Window cover;
	int fd;

	if (*name != ':' || !name[1] || strlen(name) > 6 ||
		strspn(name + 1, "0123456789") != strlen(name + 1))
		_exit(2);
	dpy = XOpenDisplay(name);
	if (!dpy || !marked(dpy, marker))
		_exit(2);
	cover = XCreateWindow(dpy, DefaultRootWindow(dpy), 0, 0, 800, 600,
		0, CopyFromParent, InputOutput, CopyFromParent,
		CWBackPixel | CWOverrideRedirect, &attrs);
	XMapRaised(dpy, cover);
	if (XGrabKeyboard(dpy, cover, False, GrabModeAsync, GrabModeAsync,
		CurrentTime) != GrabSuccess ||
		XGrabPointer(dpy, cover, False, 0, GrabModeAsync, GrabModeAsync,
			None, None, CurrentTime) != GrabSuccess)
		_exit(3);
	XSync(dpy, True);
	fd = ConnectionNumber(dpy);
	/* Quiesce Xlib permanently. Neither holder may ungrab, issue X
	 * requests or run XCloseDisplay after sharing the connection. */
	if (!handoff(channel, fd))
		_exit(4);
	return fd;
}

static bool matches(int channel, int fd, const struct ucred *peer,
	const unsigned char *expected, size_t length)
{
	struct pollfd watch[] = {
		{.fd = channel, .events = POLLIN},
		{.fd = fd, .events = POLLRDHUP}
	};
	union {
		struct cmsghdr align;
		unsigned char bytes[CMSG_SPACE(sizeof(struct ucred))];
	} control = {0};
	unsigned char packet[1 + TAG + NONCE];
	struct iovec io = {.iov_base = packet, .iov_len = sizeof(packet)};
	struct msghdr msg = {
		.msg_iov = &io, .msg_iovlen = 1,
		.msg_control = control.bytes,
		.msg_controllen = sizeof(control.bytes)
	};
	struct cmsghdr *c;
	struct ucred sender;

	if (poll(watch, 2, WAIT_MS) != 1 || watch[0].revents != POLLIN ||
		recvmsg(channel, &msg, MSG_DONTWAIT) != (ssize_t)length ||
		(msg.msg_flags & (MSG_TRUNC | MSG_CTRUNC)))
		return false;
	c = CMSG_FIRSTHDR(&msg);
	if (!c || c->cmsg_level != SOL_SOCKET ||
		c->cmsg_type != SCM_CREDENTIALS ||
		c->cmsg_len != CMSG_LEN(sizeof(sender)) ||
		CMSG_NXTHDR(&msg, c))
		return false;
	memcpy(&sender, CMSG_DATA(c), sizeof(sender));
	return sender.pid == peer->pid && sender.uid == peer->uid &&
		sender.gid == peer->gid && !memcmp(packet, expected, length);
}

/* The pinned peer is the test verifier. Its assertion authenticates
 * no user. A fresh per-holder challenge prevents a queued old verdict
 * from authorizing a later attempt or the other holder. */
static bool approved(int channel, int fd, const struct ucred *peer,
	const char *attempt)
{
	unsigned char expected[1 + TAG + NONCE] = {'Q'};
	unsigned char challenge[1 + NONCE] = {'C'};

	memcpy(expected + 1, attempt, TAG);
	if (!matches(channel, fd, peer, expected, 1 + TAG) ||
		getrandom(challenge + 1, NONCE, 0) != NONCE ||
		send(channel, challenge, sizeof(challenge), MSG_NOSIGNAL)
			!= sizeof(challenge))
		return false;
	expected[0] = 'Y';
	memcpy(expected + 1 + TAG, challenge + 1, NONCE);
	return matches(channel, fd, peer, expected, sizeof(expected));
}

int main(int argc, char **argv)
{
	int channel, fd, enabled = 1;
	struct ucred peer;
	socklen_t size = sizeof(peer);

	if (argc != 6 || getenv("DISPLAY") || geteuid() == 0 ||
		strlen(argv[4]) != TAG || strlen(argv[5]) != TAG)
		return 2;
	alarm(20); /* Lab escape only. Expiry can expose the test desktop. */
	channel = descriptor(argv[2]);
	if (channel < 0 || getsockopt(channel, SOL_SOCKET, SO_PEERCRED,
		&peer, &size) || size != sizeof(peer) ||
		peer.pid != getppid() || peer.uid != getuid() ||
		setsockopt(channel, SOL_SOCKET, SO_PASSCRED,
			&enabled, sizeof(enabled)))
		return 2;
	if (!strcmp(argv[1], "owner"))
		fd = acquire(argv[3], argv[4], channel);
	else if (!strcmp(argv[1], "keeper"))
	{
		fd = descriptor(argv[3]);
		if (fd < 0 || fd == channel ||
			send(channel, "K", 1, MSG_NOSIGNAL) != 1)
			return 2;
	}
	else
		return 2;
	if (approved(channel, fd, &peer, argv[5]) &&
		send(channel, "A", 1, MSG_NOSIGNAL) == 1)
		_exit(0);
	/* A failed verdict is terminal. Keep the descriptor until the
	 * private harness tears us down. EOF is never an approval. */
	fputs("parked\n", stderr);
	for (;;)
		pause();
}
