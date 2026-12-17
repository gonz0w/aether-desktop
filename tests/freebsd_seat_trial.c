/* This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2 of the License, or
 * (at your option) any later version.
 */
#include "config.h"
#include <sys/types.h>
#include <sys/consio.h>
#include <sys/ioctl.h>
#include <sys/socket.h>
#include <sys/wait.h>
#include <err.h>
#include <errno.h>
#include <fcntl.h>
#include <pwd.h>
#include <security/pam_appl.h>
#include <signal.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <termios.h>
#include <unistd.h>

/* Only run through freebsd_seat_trial.sh in a fresh disposable guest.
 * VT numbers are one-based. Never put test credentials on a terminal. */
#define LOGIN "seat225"
#define DESKTOP "/dev/ttyv8"
#define GUARD "/dev/ttyv9"
enum { HOME_VT = 9, GATE_VT = 10, PASSWORD_BYTES = 32 };

struct prompt {
	const char *answer;
	bool asked;
};

struct login_session {
	pid_t leader;
	int channel;
	uid_t uid;
	gid_t gid;
};

static void require(bool ok, const char *step)
{
	if (!ok)
		errx(1, "%s failed (errno %d)", step, errno);
}

static pid_t spawn(void)
{
	pid_t pid = fork();

	require(pid >= 0, "fork");
	if (!pid)
		alarm(45);
	return pid;
}

static void reap_killed(pid_t pid)
{
	int status;

	require(waitpid(pid, &status, 0) == pid && WIFSIGNALED(status) &&
		WTERMSIG(status) == SIGKILL, "reap");
}

static void provision(char *password)
{
	static const char digits[] = "0123456789abcdef";
	int input[2], status;
	pid_t pid;

	require(pipe(input) == 0, "password pipe");
	pid = spawn();
	if (!pid)
	{
		require(dup2(input[0], STDIN_FILENO) >= 0, "password stdin");
		closefrom(3);
		execl("/usr/sbin/pw", "pw", "usermod", LOGIN, "-h", "0",
			(char *)NULL);
		_exit(1);
	}
	close(input[0]);
	for (size_t i = 0; i < PASSWORD_BYTES; i++)
		password[i] = digits[arc4random_uniform(16)];
	password[PASSWORD_BYTES] = '\n';
	require(write(input[1], password, PASSWORD_BYTES + 1) ==
		PASSWORD_BYTES + 1, "provision");
	password[PASSWORD_BYTES] = '\0';
	close(input[1]);
	require(waitpid(pid, &status, 0) == pid && WIFEXITED(status) &&
		WEXITSTATUS(status) == 0, "pw");
}

static int respond(int count, const struct pam_message **messages,
	struct pam_response **answers, void *data)
{
	struct prompt *prompt = data;
	struct pam_response *reply;

	*answers = NULL;
	if (count != 1 || !messages || !messages[0] || prompt->asked ||
		messages[0]->msg_style != PAM_PROMPT_ECHO_OFF)
		return PAM_CONV_ERR;
	prompt->asked = true;
	reply = calloc(1, sizeof(*reply));
	if (!reply)
		return PAM_BUF_ERR;
	reply->resp = strdup(prompt->answer);
	if (!reply->resp)
	{
		free(reply);
		return PAM_BUF_ERR;
	}
	*answers = reply;
	return PAM_SUCCESS;
}

/* A new stock system transaction for each decision. The negative
 * control must actually reach password verification and be denied. */
static bool authenticate(const char *answer, uid_t uid, const char *tty)
{
	struct prompt prompt = {answer, false};
	struct pam_conv conv = {respond, &prompt};
	pam_handle_t *pam = NULL;
	const void *user = NULL;
	struct passwd *pw;
	int rc;

	require(pam_start("system", LOGIN, &conv, &pam) == PAM_SUCCESS &&
		pam_set_item(pam, PAM_TTY, tty) == PAM_SUCCESS, "start PAM");
	rc = pam_authenticate(pam, PAM_DISALLOW_NULL_AUTHTOK);
	require(prompt.asked && (rc == PAM_SUCCESS || rc == PAM_AUTH_ERR),
		"PAM verdict");
	if (rc == PAM_SUCCESS)
	{
		require(pam_acct_mgmt(pam, 0) == PAM_SUCCESS &&
			pam_get_item(pam, PAM_USER, &user) == PAM_SUCCESS &&
			user && !strcmp(user, LOGIN), "PAM account");
		pw = getpwnam(LOGIN);
		require(pw && pw->pw_uid == uid, "account UID");
		endpwent();
	}
	require(pam_end(pam, rc) == PAM_SUCCESS, "end PAM");
	return rc == PAM_SUCCESS;
}

static int terminal(const char *path, int number)
{
	int fd = open(path, O_RDWR | O_NOCTTY | O_CLOEXEC);
	int actual = 0;

	require(fd >= 0 && ioctl(fd, VT_GETINDEX, &actual) == 0 &&
		actual == number, "VT index");
	return fd;
}

static int active(int fd)
{
	int number = 0;

	require(ioctl(fd, VT_GETACTIVE, &number) == 0, "active VT");
	return number;
}

static void activate(int fd, int number)
{
	require(ioctl(fd, VT_ACTIVATE, number) == 0, "VT switch");
	for (int i = 0; i < 100 && active(fd) != number; i++)
		usleep(10000);
	require(active(fd) == number, "switch completion");
}

static void held(void)
{
	int fd = terminal(DESKTOP, HOME_VT);

	require(active(fd) == GATE_VT &&
		ioctl(fd, VT_ACTIVATE, HOME_VT) == -1 && errno == EBUSY &&
		active(fd) == GATE_VT, "kernel switch refusal");
	close(fd);
}

static void drop_identity(const struct login_session *session)
{
	require(setgroups(1, &session->gid) == 0 && setgid(session->gid) == 0 &&
		setuid(session->uid) == 0 && getuid() == session->uid &&
		geteuid() != 0, "drop identity");
	require(open(GUARD, O_RDWR | O_NOCTTY) == -1 && errno == EACCES,
		"guard device permissions");
}

/* A persistent OS login canary, separate from the disposable VT
 * controller. The private endpoint and unreaped child pin its lifetime. */
static void start_login(struct login_session *session, char *password,
	bool graphical)
{
	int pair[2];

	require(socketpair(AF_UNIX, SOCK_SEQPACKET, 0, pair) == 0,
		"login channel");
	session->leader = spawn();
	if (!session->leader)
	{
		int fd;
		unsigned int challenge;

		explicit_bzero(password, PASSWORD_BYTES + 1);
		close(pair[0]);
		require(setsid() == getpid() && setlogin(LOGIN) == 0,
			"login session");
		fd = terminal(DESKTOP, HOME_VT);
		require(ioctl(fd, TIOCSCTTY, 0) == 0, "controlling tty");
		drop_identity(session);
		if (graphical)
		{
			int sock = fcntl(pair[1], F_DUPFD, 5);
			int tty = fcntl(fd, F_DUPFD, 5);

			require(sock >= 0 && tty >= 0 && dup2(sock, 3) == 3 &&
				dup2(tty, 4) == 4, "client descriptors");
			closefrom(5);
			require(setenv("DISPLAY", ":98", 1) == 0, "display");
			execl("./client", "client", "--disposable", (char *)NULL);
			_exit(1);
		}
		while (read(pair[1], &challenge, sizeof(challenge)) ==
			sizeof(challenge))
		{
			const char *login = getlogin();

			require(login && !strcmp(login, LOGIN) &&
				getsid(0) == getpid() && tcgetsid(fd) == getpid() &&
				getuid() == session->uid, "live login");
			require(write(pair[1], &challenge, sizeof(challenge)) ==
				sizeof(challenge), "login reply");
		}
		_exit(0);
	}
	close(pair[1]);
	session->channel = pair[0];
}

static bool challenge_login(const struct login_session *session,
	unsigned int challenge)
{
	unsigned int reply;

	return write(session->channel, &challenge, sizeof(challenge)) ==
			sizeof(challenge) &&
		read(session->channel, &reply, sizeof(reply)) == sizeof(reply) &&
		reply == challenge && getsid(session->leader) == session->leader;
}

static bool current(const struct login_session *session)
{
	int status;

	return session->leader > 0 &&
		waitpid(session->leader, &status, WNOHANG) == 0 &&
		challenge_login(session, arc4random() | 4);
}

static void notify(int fd)
{
	require(write(fd, "1", 1) == 1, "notify");
}

static void ready(int fd)
{
	char c;

	require(read(fd, &c, 1) == 1 && c == '1', "child barrier");
}

/* Use the kernel's process-controlled VT release handshake without
 * installing Xorg. The controller and guard opener both die here. */
static void isolate(const struct login_session *session, char *password)
{
	int sync[2];
	pid_t desktop, controller;

	require(pipe(sync) == 0, "desktop barrier");
	desktop = spawn();
	if (!desktop)
	{
		vtmode_t mode = {.mode = VT_PROCESS, .relsig = SIGUSR1,
			.acqsig = SIGUSR2};
		sigset_t block;
		int sig, fd;

		explicit_bzero(password, PASSWORD_BYTES + 1);
		close(session->channel);
		close(sync[0]);
		fd = terminal(DESKTOP, HOME_VT);
		drop_identity(session);
		sigemptyset(&block);
		sigaddset(&block, SIGUSR1);
		sigaddset(&block, SIGUSR2);
		require(sigprocmask(SIG_BLOCK, &block, NULL) == 0 &&
			ioctl(fd, VT_SETMODE, &mode) == 0, "process mode");
		notify(sync[1]);
		require(sigwait(&block, &sig) == 0 && sig == SIGUSR1 &&
			ioctl(fd, VT_RELDISP, VT_TRUE) == 0, "VT release");
		notify(sync[1]);
		for (;;)
			pause();
	}
	close(sync[1]);
	ready(sync[0]);
	controller = spawn();
	if (!controller)
	{
		int lock = 1;
		int fd;

		explicit_bzero(password, PASSWORD_BYTES + 1);
		close(session->channel);
		close(sync[0]);
		fd = terminal(GUARD, GATE_VT);
		require(active(fd) == HOME_VT &&
			ioctl(fd, VT_LOCKSWITCH, &lock) == 0, "prelock");
		activate(fd, GATE_VT);
		for (;;)
			pause();
	}
	ready(sync[0]);
	close(sync[0]);
	held();
	require(kill(desktop, SIGKILL) == 0 &&
		kill(controller, SIGKILL) == 0, "kill both");
	reap_killed(desktop);
	reap_killed(controller);
	held();
	puts("VT_PROCESS released, both dead, return EBUSY");
}

/* Stop after PAM succeeds but before committing any release. The
 * replacement must start a new transaction. No verdict is persisted. */
static void interrupt_verifier(const struct login_session *session,
	const char *password)
{
	int sync[2];
	pid_t verifier;

	require(pipe(sync) == 0, "verifier barrier");
	verifier = spawn();
	if (!verifier)
	{
		close(sync[0]);
		close(session->channel);
		require(authenticate(password, session->uid, GUARD),
			"interrupted PAM");
		notify(sync[1]);
		for (;;)
			pause();
	}
	close(sync[1]);
	ready(sync[0]);
	close(sync[0]);
	require(kill(verifier, SIGKILL) == 0, "stop verifier");
	reap_killed(verifier);
	held();
	puts("verifier killed after PAM success, return EBUSY");
}

static bool return_to_login(const struct login_session *session,
	const char *password)
{
	int unlock = 2;
	int fd;

	held();
	if (!authenticate(password, session->uid, GUARD))
	{
		puts("PAM denied");
		return false;
	}
	puts("PAM authentication and account accepted");
	held();
	if (!current(session))
		return false;
	fd = terminal(GUARD, GATE_VT);
	require(active(fd) == GATE_VT && current(session) &&
		ioctl(fd, VT_LOCKSWITCH, &unlock) == 0, "release");
	activate(fd, HOME_VT);
	close(fd);
	require(current(session), "same login after return");
	return true;
}

/* Synchronize only with the disposable guest's display observer.
 * Observations never authorize a VT release. */
static void sample(const char *label)
{
	char ack;

	printf("sample %s\n", label);
	require(read(STDIN_FILENO, &ack, 1) == 1 && ack == '+', "sample");
}

static void graphical_guard(void)
{
	int lock = 1;
	int fd = terminal(GUARD, GATE_VT);

	require(active(fd) == HOME_VT &&
		ioctl(fd, VT_LOCKSWITCH, &lock) == 0, "arm guard");
	activate(fd, GATE_VT);
	close(fd);
	held();
}

enum interruption { BEFORE_CLEAR, AFTER_CLEAR, AFTER_SWITCH };

/* The child alone owns this release attempt. Its parent can observe
 * the result after SIGKILL but never completes the interrupted call. */
static void interrupt_release(const struct login_session *session,
	const char *password, enum interruption when)
{
	int sync[2];
	pid_t worker;

	held();
	require(current(session) && pipe(sync) == 0, "release barrier");
	worker = spawn();
	if (!worker)
	{
		int unlock = 2;
		int fd;

		close(sync[0]);
		require(authenticate(password, session->uid, GUARD),
			"release authentication");
		held();
		fd = terminal(GUARD, GATE_VT);
		require(active(fd) == GATE_VT && challenge_login(session,
			arc4random() | 4), "release binding");
		if (when != BEFORE_CLEAR)
			require(ioctl(fd, VT_LOCKSWITCH, &unlock) == 0,
				"clear switch flag");
		if (when == AFTER_SWITCH)
			activate(fd, HOME_VT);
		notify(sync[1]);
		for (;;)
			pause();
	}
	close(sync[1]);
	ready(sync[0]);
	close(sync[0]);
	require(kill(worker, SIGKILL) == 0, "interrupt release");
	reap_killed(worker);
	printf("authenticated release interrupted stage=%d\n", when);
}

static void graphical_trial(struct login_session *session, char *password)
{
	pid_t server;
	int fd;
	vtmode_t mode;

	server = spawn();
	if (!server)
	{
		explicit_bzero(password, PASSWORD_BYTES + 1);
		closefrom(3);
		execl("/usr/local/libexec/Xorg", "Xorg", ":98", "vt9",
			"-nolisten", "tcp", "-noreset", "-auth",
			getenv("XAUTHORITY"), "-logfile", getenv("SEAT_XLOG"),
			(char *)NULL);
		_exit(1);
	}
	require(current(session), "managed desktop");
	fd = terminal(DESKTOP, HOME_VT);
	require(active(fd) == HOME_VT && ioctl(fd, VT_GETMODE, &mode) == 0 &&
		mode.mode == VT_PROCESS, "Xorg VT ownership");
	close(fd);
	sample("desktop");
	require(challenge_login(session, 1), "initial frame");

	graphical_guard();
	sample("guard");
	interrupt_release(session, password, BEFORE_CLEAR);
	held();
	sample("before-clear");
	require(!return_to_login(session, "invalid-fixture-response"),
		"negative control");
	held();
	require(return_to_login(session, password), "fresh return");
	sample("returned");
	require(challenge_login(session, 1), "returned frame");
	sample("returned-settled");
	require(challenge_login(session, 2), "repaint return");
	sample("returned-redrawn");

	graphical_guard();
	interrupt_release(session, password, AFTER_SWITCH);
	fd = terminal(DESKTOP, HOME_VT);
	require(active(fd) == HOME_VT, "unconfirmed switch");
	close(fd);
	sample("after-switch");
	require(challenge_login(session, 1), "unconfirmed frame");
	require(challenge_login(session, 2), "repaint after switch");
	sample("switch-redrawn");

	graphical_guard();
	interrupt_release(session, password, AFTER_CLEAR);
	fd = terminal(GUARD, GATE_VT);
	require(active(fd) == GATE_VT, "guard after clear");
	sample("after-clear");
	/* A fresh activation is an observation of the kernel restriction,
	 * never a successful completion for the dead release worker. */
	activate(fd, HOME_VT);
	close(fd);
	sample("activation-after-clear");
	require(challenge_login(session, 1), "activation frame");
	require(challenge_login(session, 2), "repaint after activation");
	sample("activation-redrawn");

	graphical_guard();
	sample("last-guard");
	require(challenge_login(session, 0), "reap FVWM");
	held();
	sample("wm-dead");
	require(kill(session->leader, SIGKILL) == 0, "stop client");
	reap_killed(session->leader);
	held();
	sample("clients-dead");
	require(kill(server, SIGKILL) == 0, "stop Xorg");
	reap_killed(server);
	held();
	sample("server-dead");
	require(!return_to_login(session, password), "stale login refusal");
	held();
	close(session->channel);
	puts("graphical processes gone, valid PAM, return refused EBUSY");
}

int main(int argc, char **argv)
{
	char password[PASSWORD_BYTES + 1];
	struct login_session session = {0};
	struct passwd *pw;
	int home, gate;
	bool graphical = argc == 2 && !strcmp(argv[1], "--disposable-xorg");

	if (argc != 2 || (!graphical &&
		strcmp(argv[1], "--disposable-freebsd-arm64")) ||
		(graphical && (!getenv("XAUTHORITY") || !getenv("SEAT_XLOG"))) ||
		!getenv("SSH_CONNECTION") || getenv("DISPLAY") || geteuid())
		return 2;
	setbuf(stdout, NULL);
	alarm(graphical ? 145 : 40);
	signal(SIGPIPE, SIG_IGN);
	pw = getpwnam(LOGIN);
	require(pw && pw->pw_uid > 0 && pw->pw_gid > 0 &&
		!strcmp(pw->pw_shell, "/usr/sbin/nologin"), "test identity");
	session.uid = pw->pw_uid;
	session.gid = pw->pw_gid;
	endpwent();
	home = terminal(DESKTOP, HOME_VT);
	gate = terminal(GUARD, GATE_VT);
	require(active(home) != HOME_VT && active(home) != GATE_VT,
		"unused VTs");
	activate(home, HOME_VT);
	activate(home, GATE_VT);
	activate(home, HOME_VT);
	puts("unlocked control VT9 -> VT10 -> VT9");
	close(gate);
	provision(password);
	require(authenticate(password, session.uid, DESKTOP), "initial PAM");
	start_login(&session, password, graphical);
	if (graphical)
	{
		close(home);
		graphical_trial(&session, password);
		explicit_bzero(password, sizeof(password));
		return 0;
	}
	require(current(&session), "initial login");
	close(home);
	puts("PAM accepted, unprivileged login and controlling VT9 verified");
	isolate(&session, password);
	interrupt_verifier(&session, password);
	require(!return_to_login(&session, "invalid-fixture-response"),
		"negative control");
	held();
	puts("denial retained guard, return EBUSY");
	require(return_to_login(&session, password), "same-login return");
	puts("VT9 active, same live login confirmed");
	isolate(&session, password);
	require(kill(session.leader, SIGKILL) == 0, "end login");
	reap_killed(session.leader);
	/* Keep the stale identity. Revalidation must detect its loss. */
	require(!return_to_login(&session, password), "lost login");
	close(session.channel);
	explicit_bzero(password, sizeof(password));
	held();
	puts("original login gone, guard retained, return EBUSY");
	return 0;
}
