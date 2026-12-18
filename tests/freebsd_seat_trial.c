/* This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2 of the License, or
 * (at your option) any later version.
 */
#include "config.h"
#include <sys/types.h>
#include <sys/consio.h>
#include <sys/ioctl.h>
#include <sys/param.h>
#include <sys/proc.h>
#include <sys/procctl.h>
#include <sys/procdesc.h>
#include <sys/socket.h>
#include <sys/stat.h>
#include <sys/sysctl.h>
#include <sys/uio.h>
#include <sys/user.h>
#include <sys/wait.h>
#include <dev/evdev/input.h>
#include <err.h>
#include <errno.h>
#include <fcntl.h>
#include <libutil.h>
#include <poll.h>
#include <pwd.h>
#include <security/pam_appl.h>
#include <security/openpam.h>
#include <signal.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <termios.h>
#include <unistd.h>

/* Only run through the seat test scripts in a fresh disposable guest.
 * VT numbers are one-based. Only verified foreground login or PAM
 * prompts on the guard or independent PTY receive responses. */
#define LOGIN "seat225"
#define DESKTOP "/dev/ttyv8"
#define GUARD "/dev/ttyv9"
#define MODULES "/root/r1-seat-input-20261218/modules"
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
	if (!prompt->answer)
		return openpam_ttyconv(count, messages, answers, NULL);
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

static void become_user(const struct login_session *session)
{
	require(setgroups(1, &session->gid) == 0 && setgid(session->gid) == 0 &&
		setuid(session->uid) == 0 && getuid() == session->uid &&
		geteuid() != 0, "drop identity");
}

static void drop_identity(const struct login_session *session)
{
	become_user(session);
	require(open(GUARD, O_RDWR | O_NOCTTY) == -1 && errno == EACCES,
		"guard device permissions");
}

/* A persistent OS login canary, separate from the disposable VT
 * controller. The private endpoint and unreaped child pin its lifetime. */
static void start_login(struct login_session *session, char *password,
	bool graphical, bool returning)
{
	int pair[2];

	require(socketpair(AF_UNIX, SOCK_SEQPACKET, 0, pair) == 0,
		"login channel");
	session->leader = spawn();
	if (!session->leader)
	{
		int fd, sock, tty;
		unsigned int challenge;

		explicit_bzero(password, PASSWORD_BYTES + 1);
		close(pair[0]);
		require(setsid() == getpid() && setlogin(LOGIN) == 0,
			"login session");
		fd = terminal(DESKTOP, HOME_VT);
		require(ioctl(fd, TIOCSCTTY, 0) == 0, "controlling tty");
		/* The replacement canary must not inherit the old login
		 * channel, a tablet grab or a recovery endpoint. */
		sock = fcntl(pair[1], F_DUPFD, 5);
		tty = fcntl(fd, F_DUPFD, 5);
		require(sock >= 0 && tty >= 0 && dup2(sock, 3) == 3 &&
			dup2(tty, 4) == 4, "client descriptors");
		closefrom(5);
		drop_identity(session);
		if (graphical)
		{
			require(setenv("DISPLAY", ":98", 1) == 0, "display");
			execl("./client", "client", returning ?
				"--disposable-return" : "--disposable", (char *)NULL);
			_exit(1);
		}
		while (read(3, &challenge, sizeof(challenge)) ==
			sizeof(challenge))
		{
			const char *login = getlogin();

			require(login && !strcmp(login, LOGIN) &&
				getsid(0) == getpid() && tcgetsid(4) == getpid() &&
				getuid() == session->uid, "live login");
			require(write(3, &challenge, sizeof(challenge)) ==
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
		challenge_login(session, arc4random() | 8);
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
			arc4random() | 8), "release binding");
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

static void run_xorg(bool devices, bool keep_tty)
{
	closefrom(3);
	if (devices)
	{
		require(setenv("LD_LIBRARY_PATH", MODULES, 1) == 0,
			"private driver libraries");
		execl("/usr/local/libexec/Xorg", "Xorg", ":98", "vt9",
			"-nolisten", "tcp", "-noreset", "-auth",
			getenv("XAUTHORITY"), "-logfile", getenv("SEAT_XLOG"),
			"-config", getenv("SEAT_CONFIG"), "-modulepath",
			MODULES ",/usr/local/lib/xorg/modules",
			keep_tty ? "-keeptty" : (char *)NULL, (char *)NULL);
		_exit(1);
	}
	execl("/usr/local/libexec/Xorg", "Xorg", ":98", "vt9",
		"-nolisten", "tcp", "-noreset", "-auth",
		getenv("XAUTHORITY"), "-logfile", getenv("SEAT_XLOG"),
		(char *)NULL);
	_exit(1);
}

static pid_t start_graphics(struct login_session *session, char *password,
	bool devices)
{
	pid_t server;
	int fd;
	vtmode_t mode;

	server = spawn();
	if (!server)
	{
		explicit_bzero(password, PASSWORD_BYTES + 1);
		run_xorg(devices, false);
	}
	require(current(session), "managed desktop");
	fd = terminal(DESKTOP, HOME_VT);
	require(active(fd) == HOME_VT && ioctl(fd, VT_GETMODE, &mode) == 0 &&
		mode.mode == VT_PROCESS, "Xorg VT ownership");
	close(fd);
	sample("desktop");
	require(challenge_login(session, 1), "initial frame");
	return server;
}

static void stop_graphics(struct login_session *session, pid_t server)
{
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
}

static void graphical_trial(struct login_session *session, char *password)
{
	pid_t server = start_graphics(session, password, false);
	int fd;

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
	stop_graphics(session, server);
	require(!return_to_login(session, password), "stale login refusal");
	held();
	close(session->channel);
	puts("graphical processes gone, valid PAM, return refused EBUSY");
}

/* The only authority in this branch arms the guard and authenticates.
 * No successful verdict grants permission to clear the switch flag. */
static void lose_authority(const struct login_session *session,
	const char *password)
{
	int sync[2];
	pid_t owner;

	require(current(session) && pipe(sync) == 0, "authority barrier");
	owner = spawn();
	if (!owner)
	{
		close(sync[0]);
		graphical_guard();
		sample("guard");
		require(!authenticate("invalid-fixture-response", session->uid,
			GUARD), "denied authentication");
		held();
		puts("PAM denied, VT9 refused EBUSY");
		sample("denied");
		require(authenticate(password, session->uid, GUARD) &&
			challenge_login(session, arc4random() | 8),
			"fresh PAM and live session");
		held();
		puts("PAM accepted, live desktop, VT9 refused EBUSY");
		sample("authenticated");
		notify(sync[1]);
		for (;;)
			pause();
	}
	close(sync[1]);
	ready(sync[0]);
	close(sync[0]);
	require(kill(owner, SIGKILL) == 0, "kill seat authority");
	reap_killed(owner);
	held();
	require(current(session), "original desktop still alive");
	puts("authority dead, live desktop refused EBUSY");
	sample("authority-dead");
}

/* Bind each observation to our unreaped child, its executable and
 * the foreground process group of the actual guard terminal. */
static void await_prompt(pid_t child, const char *path, bool hidden)
{
	int proc[] = {CTL_KERN, KERN_PROC, KERN_PROC_PID, child};
	int exe[] = {CTL_KERN, KERN_PROC, KERN_PROC_PATHNAME, child};
	struct stat st;
	int status;

	for (int i = 0; i < 100; i++)
	{
		struct kinfo_proc info;
		char image[MAXPATHLEN];
		size_t n = sizeof(info), len = sizeof(image);

		require(waitpid(child, &status, WNOHANG) == 0, "prompt died");
		if (sysctl(proc, 4, &info, &n, NULL, 0) == 0 &&
			n == sizeof(info) && info.ki_pid == child &&
			info.ki_uid == 0 && info.ki_sid == child &&
			info.ki_pgid == child && info.ki_tpgid == child &&
			stat(GUARD, &st) == 0 && info.ki_tdev == st.st_rdev &&
			st.st_uid == 0 && !(st.st_mode & 077) &&
			sysctl(exe, 4, image, &len, NULL, 0) == 0 &&
			len > 0 && len <= sizeof(image) && !image[len - 1] &&
			!strcmp(image, path))
		{
			struct termios term;
			int fd = terminal(GUARD, GATE_VT);
			bool ok = tcgetattr(fd, &term) == 0 &&
				(!hidden || !(term.c_lflag & ECHO));

			close(fd);
			if (ok)
			{
				held();
				printf("VT10 foreground %s%s, EBUSY\n", path,
					hidden ? " echo off" : "");
				return;
			}
		}
		usleep(50000);
	}
	errx(1, "missing foreground %s on root-only VT10", path);
}

static pid_t start_prompt(char *password, bool retry)
{
	pid_t child;
	int fd;

	held();
	fd = terminal(GUARD, GATE_VT);
	require(tcflush(fd, TCIFLUSH) == 0, "discard prior input");
	close(fd);
	child = spawn();
	if (!child)
	{
		char *env[] = {"PATH=/usr/bin:/bin", NULL};

		explicit_bzero(password, PASSWORD_BYTES + 1);
		closefrom(3);
		execle("/usr/libexec/getty", "getty", "Pc", "ttyv9",
			(char *)NULL, env);
		_exit(1);
	}
	await_prompt(child, "/usr/libexec/getty", false);
	sample(retry ? "retry-getty" : "getty");
	await_prompt(child, "/usr/bin/login", true);
	sample(retry ? "retry-login" : "login");
	return child;
}

static void stop_prompt(pid_t child)
{
	require(kill(child, SIGKILL) == 0, "interrupt login");
	reap_killed(child);
	held();
	puts("login interrupted, kernel still refused EBUSY");
}

/* Separate from the interrupted login prompts. Exercise a new PAM
 * decision and a new unprivileged session without starting a shell. */
static void fresh_session(const struct login_session *old, char *password)
{
	int sync[2], status;
	pid_t child, outsider;

	held();
	require(pipe(sync) == 0, "fresh session barrier");
	child = spawn();
	if (!child)
	{
		int fd, reopened;
		const char *name;

		close(sync[0]);
		require(setsid() == getpid(), "fresh session");
		fd = terminal(GUARD, GATE_VT);
		require(ioctl(fd, TIOCSCTTY, 0) == 0 &&
			tcflush(fd, TCIFLUSH) == 0, "fresh controlling VT");
		require(authenticate(password, old->uid, GUARD),
			"fresh recovery authentication");
		explicit_bzero(password, PASSWORD_BYTES + 1);
		held();
		require(setlogin(LOGIN) == 0 && tcgetsid(fd) == getpid(),
			"recovery login identity");
		/* FreeBSD devfs permits access to one's controlling tty.
		 * Keep the original descriptor open through observation. */
		become_user(old);
		reopened = terminal(GUARD, GATE_VT);
		name = getlogin();
		require(name && !strcmp(name, LOGIN) &&
			getsid(0) == getpid() && tcgetsid(fd) == getpid() &&
			tcgetsid(reopened) == getpid(),
			"fresh login");
		close(reopened);
		notify(sync[1]);
		for (;;)
			pause();
	}
	close(sync[1]);
	ready(sync[0]);
	close(sync[0]);
	require(child != old->leader && getsid(child) == child,
		"distinct recovery session");
	held();
	outsider = spawn();
	if (!outsider)
	{
		explicit_bzero(password, PASSWORD_BYTES + 1);
		closefrom(3);
		require(setsid() == getpid(), "independent session");
		drop_identity(old);
		_exit(0);
	}
	require(waitpid(outsider, &status, 0) == outsider &&
		WIFEXITED(status) && WEXITSTATUS(status) == 0,
		"same UID outside recovery session");
	require(waitpid(child, &status, WNOHANG) == 0, "recovery alive");
	held();
	puts("VT10 reopened by recovery session, same UID outside denied");
	puts("fresh PAM and unprivileged VT10 session, VT9 refused EBUSY");
	sample("fresh-session");
	require(kill(child, SIGKILL) == 0, "finish recovery fixture");
	reap_killed(child);
	held();
}

static void guarded_recovery(struct login_session *session, char *password)
{
	pid_t server = start_graphics(session, password, false);

	lose_authority(session, password);
	stop_graphics(session, server);
	close(session->channel);
	stop_prompt(start_prompt(password, false));
	sample("login-dead");
	stop_prompt(start_prompt(password, true));
	fresh_session(session, password);
	puts("recovery complete, no graphical return, guard retained");
}

/* This keyboard exists only in the disposable guest. The host never
 * gets the generated response. There is no arbitrary text input path. */
static void answer_login(pid_t login, char *password, const char *verifier)
{
	static const unsigned int hex[] = {
		0x0b, 0x02, 0x03, 0x04, 0x05, 0x06, 0x07, 0x08,
		0x09, 0x0a, 0x1e, 0x30, 0x2e, 0x20, 0x12, 0x21
	};
	static const char digits[] = "0123456789abcdef";
	int keyboard = open("/dev/vkbdctl", O_RDWR | O_CLOEXEC);
	int status;

	require(keyboard >= 0, "private guest keyboard");
	await_prompt(login, verifier ? verifier : "/usr/bin/login", true);
	/* The return trial requires Return from the same USB keyboard
	 * used for the positive graphical controls. */
	for (size_t i = 0; i < PASSWORD_BYTES + (verifier ? 0u : 1u); i++)
	{
		const char *digit = strchr(digits, password[i]);
		unsigned int codes[2];

		require(digit && (i == PASSWORD_BYTES) == !*digit,
			"fixture response");
		codes[0] = *digit ? hex[digit - digits] : 0x1c;
		codes[1] = codes[0] | 0x80;
		require(waitpid(login, &status, WNOHANG) == 0,
			"live login");
		held();
		require(write(keyboard, codes, sizeof(codes)) ==
			sizeof(codes), "guest keyboard response");
		explicit_bzero(codes, sizeof(codes));
		usleep(30000);
	}
	explicit_bzero(password, PASSWORD_BYTES + 1);
	close(keyboard);
}

static void console_login(uid_t uid, char *password)
{
	int proof, status;
	pid_t login, child;
	struct kinfo_proc info;
	struct stat st;
	size_t n = sizeof(info);
	int proc[] = {CTL_KERN, KERN_PROC, KERN_PROC_PID, 0};
	char done;

	/* Start listening only after reaping every graphical process.
	 * The restricted login program never accepts shell commands. */
	proof = open("console/proof", O_RDWR | O_NOFOLLOW | O_CLOEXEC);
	require(proof >= 0 && fstat(proof, &st) == 0 && S_ISFIFO(st.st_mode),
		"confirmation pipe");
	provision(password);
	login = start_prompt(password, true);
	answer_login(login, password, NULL);
	alarm(20);
	require(read(proof, &child, sizeof(child)) == sizeof(child) && child > 0,
		"login confirmation");
	proc[3] = child;
	require(waitpid(login, &status, WNOHANG) == 0 &&
		sysctl(proc, 4, &info, &n, NULL, 0) == 0 && n == sizeof(info) &&
		info.ki_pid == child && info.ki_ppid == login &&
		info.ki_uid == uid && info.ki_sid == login &&
		info.ki_pgid == info.ki_tpgid &&
		stat(GUARD, &st) == 0 && st.st_uid == uid &&
		info.ki_tdev == st.st_rdev, "authenticated foreground child");
	held();
	puts("stock login accepted, unprivileged foreground on VT10");
	sample("confirmed");
	require(read(proof, &done, 1) == 1 && done == '+',
		"interactive sign-out");
	close(proof);
	require(waitpid(login, &status, 0) == login && WIFEXITED(status) &&
		WEXITSTATUS(status) == 0, "stock logout");
	held();
	sample("signed-out");
	puts("console confirmation and logout complete, VT9 refused EBUSY");
}

static void interactive_trial(struct login_session *session, char *password)
{
	pid_t server = start_graphics(session, password, true);
	pid_t login;

	graphical_guard();
	sample("guard");
	held();
	require(challenge_login(session, 3), "guarded USB input");
	login = start_prompt(password, false);
	require(challenge_login(session, 3), "guarded username");
	stop_prompt(login);
	stop_graphics(session, server);
	close(session->channel);
	console_login(session->uid, password);
}

/* Reauthenticate without granting the desktop UID a second login or
 * ownership of the guard. Only the disposable supervisor supplies input.
 * PAM reads directly from the foreground terminal, never the X channel. */
static bool console_verdict(const struct login_session *session,
	char *password, bool stopped)
{
	char image[MAXPATHLEN], result;
	int verdict[2], status;
	pid_t child;

	held();
	require(realpath("./trial", image) && pipe(verdict) == 0,
		"verifier channel");
	child = spawn();
	if (!child)
	{
		struct termios term;
		int fd;

		close(verdict[0]);
		close(session->channel);
		if (password)
			explicit_bzero(password, PASSWORD_BYTES + 1);
		require(setsid() == getpid(), "verifier session");
		fd = terminal(GUARD, GATE_VT);
		require(ioctl(fd, TIOCSCTTY, 0) == 0 &&
			tcgetpgrp(fd) == getpid() &&
			tcgetattr(fd, &term) == 0, "foreground PAM terminal");
		term.c_lflag |= ECHO | ICANON;
		require(tcsetattr(fd, TCSAFLUSH, &term) == 0 &&
			dup2(fd, 0) == 0 && dup2(fd, 1) == 1 &&
			dup2(fd, 2) == 2, "PAM terminal");
		close(fd);
		held();
		printf("\033[2J\033[HFreeBSD seat trial\n");
		openpam_ttyconv_timeout = 15;
		result = authenticate(NULL, session->uid, GUARD) ? '+' : '-';
		held();
		require(write(verdict[1], &result, 1) == 1, "PAM result");
		_exit(0);
	}
	close(verdict[1]);
	await_prompt(child, image, true);
	/* A stopped server cannot answer X requests. Keep the client
	 * watch armed and use its independent channel until resume. */
	require(stopped ? current(session) : challenge_login(session, 3),
		"client before PAM response");
	if (password)
	{
		answer_login(child, password, image);
		await_prompt(child, image, true);
		require(stopped ? current(session) : challenge_login(session, 3),
			"client during hidden response");
		sample("submit");
	}
	else
		sample("reject");
	require(read(verdict[0], &result, 1) == 1 &&
		(result == '+' || result == '-') &&
		waitpid(child, &status, 0) == child && WIFEXITED(status) &&
		WEXITSTATUS(status) == 0, "completed PAM transaction");
	close(verdict[0]);
	held();
	require(stopped ? current(session) : challenge_login(session, 3),
		"client after PAM response");
	return result == '+';
}

static void stopped_server(pid_t server)
{
	int proc[] = {CTL_KERN, KERN_PROC, KERN_PROC_PID, server};
	struct kinfo_proc info;
	size_t n = sizeof(info);
	int status;

	require(waitpid(server, &status, WNOHANG | WCONTINUED) == 0 &&
		sysctl(proc, 4, &info, &n, NULL, 0) == 0 && n == sizeof(info) &&
		info.ki_pid == server && info.ki_ppid == getpid() &&
		info.ki_stat == SSTOP && !info.ki_uid && !info.ki_ruid,
		"stopped root Xorg");
}

static void clear_prompt(void)
{
	int gate = terminal(GUARD, GATE_VT);

	held();
	require(tcflush(gate, TCIFLUSH) == 0 &&
		dprintf(gate, "\033[2J\033[H") > 0 && tcdrain(gate) == 0,
		"clear console prompt");
	close(gate);
}

/* Only this guest's unreaped root Xorg child can reconnect the desktop
 * to these devices. Hold it stopped independently of the switch flag.
 * Never resume it on an interrupted or uncertain transfer. */
static void prepare_return(const struct login_session *session, pid_t server)
{
	int status, lock = 1;
	int home = terminal(DESKTOP, HOME_VT);

	clear_prompt();
	require(current(session) && challenge_login(session, 3) &&
		ioctl(home, VT_LOCKSWITCH, &lock) == 0 &&
		kill(server, SIGSTOP) == 0 &&
		waitpid(server, &status, WUNTRACED) == server &&
		WIFSTOPPED(status) && WSTOPSIG(status) == SIGSTOP,
		"hold desktop before transfer");
	stopped_server(server);
	held();
	close(home);
	puts("root Xorg stopped, VT9 prelocked, VT10 held");
}

static void verify_destination(const struct login_session *session,
	pid_t server)
{
	int home = terminal(DESKTOP, HOME_VT);
	vtmode_t mode;

	require(active(home) == HOME_VT &&
		ioctl(home, VT_ACTIVATE, GATE_VT) == -1 && errno == EBUSY &&
		active(home) == HOME_VT && ioctl(home, VT_GETMODE, &mode) == 0 &&
		mode.mode == VT_PROCESS && current(session),
		"pinned destination");
	stopped_server(server);
	close(home);
	puts("VT9 active and locked, original login live, Xorg stopped");
}

/* Specific to the two fixed guest devices. A keyboard grab would also
 * cut off the console. Disable only hkbd's evdev recipient instead.
 * The guest-wide switch is unsuitable for a shared or installed seat. */
enum { HW_MOUSE = 4, HW_KEYBOARD = 8, LAB_MASK = HW_MOUSE | HW_KEYBOARD };

static int recipient_mask(void)
{
	int mask;
	size_t n = sizeof(mask);

	require(sysctlbyname("kern.evdev.rcpt_mask", &mask, &n, NULL, 0) == 0 &&
		n == sizeof(mask), "read guest evdev recipients");
	return mask;
}

static void set_recipients(int from, int to)
{
	require(recipient_mask() == from &&
		sysctlbyname("kern.evdev.rcpt_mask", NULL, NULL, &to,
			sizeof(to)) == 0 && recipient_mask() == to,
		"guest keyboard route");
}

static int isolate_devices(void)
{
	int tablet = open("/dev/input/event4", O_RDONLY | O_CLOEXEC);

	require(tablet >= 0 && ioctl(tablet, EVIOCGRAB, 1) == 0,
		"exclusive guest tablet");
	set_recipients(LAB_MASK, HW_MOUSE);
	puts("tablet held, graphical keyboard delivery off");
	return tablet;
}

static void restore_devices(int tablet)
{
	set_recipients(HW_MOUSE, LAB_MASK);
	require(ioctl(tablet, EVIOCGRAB, 0) == 0 && close(tablet) == 0,
		"release guest tablet");
	puts("evdev recipients restored, tablet released");
}

static void move_stopped(const struct login_session *session, pid_t server)
{
	int unlock = 2;
	int gate;

	stopped_server(server);
	held();
	gate = terminal(GUARD, GATE_VT);
	require(current(session) && active(gate) == GATE_VT &&
		ioctl(gate, VT_LOCKSWITCH, &unlock) == 0, "begin transfer");
	activate(gate, HOME_VT);
	close(gate);
	verify_destination(session, server);
}

/* A prior observation of the right destination never suffices. Use the
 * original unreaped child and its private channel again at release. */
static bool validate_original(const struct login_session *session,
	pid_t server, uid_t leader_uid)
{
	int proc[] = {CTL_KERN, KERN_PROC, KERN_PROC_PID, session->leader};
	struct kinfo_proc info;
	struct stat st;
	size_t n = sizeof(info);

	if (!current(session))
		return false;
	verify_destination(session, server);
	if (stat(DESKTOP, &st) || sysctl(proc, 4, &info, &n, NULL, 0) ||
		n != sizeof(info) || info.ki_ppid != getpid() ||
		info.ki_pid != session->leader || info.ki_sid != session->leader ||
		info.ki_uid != leader_uid || info.ki_tdev != st.st_rdev)
		return false;
	return true;
}

static void confirm_return(const struct login_session *session,
	int tablet, bool manual)
{
	int home, unlock = 2;

	require(challenge_login(session, 3), "input at server reacquisition");
	require(challenge_login(session, 2), "repaint original window");
	if (!manual)
		sample("restored");
	home = terminal(DESKTOP, HOME_VT);
	require(active(home) == HOME_VT && current(session) &&
		tcflush(home, TCIFLUSH) == 0, "restored input destination");
	restore_devices(tablet);
	require(challenge_login(session, manual ? 3 : 4), "no deferred input");
	if (!manual)
	{
		sample("resumed");
		require(challenge_login(session, 1) && current(session),
			"original desktop input restored");
	}
	require(active(home) == HOME_VT &&
		ioctl(home, VT_LOCKSWITCH, &unlock) == 0, "finish transfer");
	close(home);
	if (!manual)
		puts("same live desktop restored, fresh keyboard and pointer");
}

static bool resume_original(const struct login_session *session,
	pid_t server, int tablet)
{
	if (!validate_original(session, server, session->uid))
		return false;
	require(kill(server, SIGCONT) == 0, "commit return");
	confirm_return(session, tablet, false);
	return true;
}

static void return_trial(struct login_session *session, char *password)
{
	int home;
	pid_t server = start_graphics(session, password, true);
	int tablet = isolate_devices();

	graphical_guard();
	sample("guard");
	require(!console_verdict(session, NULL, false), "expected PAM denial");
	puts("interactive PAM denied, VT9 refused EBUSY");
	sample("denied");
	require(console_verdict(session, password, false),
		"fresh interactive PAM");
	puts("interactive PAM and account accepted, VT9 refused EBUSY");
	prepare_return(session, server);
	move_stopped(session, server);
	sample("stopped");
	require(resume_original(session, server, tablet), "resume");

	/* Repeat the December 17 interruption with the extra hold. End
	 * this disposable run without resuming the stranded server. */
	tablet = isolate_devices();
	graphical_guard();
	sample("last-guard");
	provision(password);
	prepare_return(session, server);
	interrupt_release(session, password, AFTER_CLEAR);
	explicit_bzero(password, PASSWORD_BYTES + 1);
	stopped_server(server);
	home = terminal(DESKTOP, HOME_VT);
	require(active(home) == GATE_VT, "interrupted before activation");
	activate(home, HOME_VT);
	close(home);
	verify_destination(session, server);
	sample("interrupted");
	verify_destination(session, server);
	require(challenge_login(session, 0), "reap test WM");
	require(kill(session->leader, SIGKILL) == 0, "end test login");
	reap_killed(session->leader);
	close(session->channel);
	stopped_server(server);
	require(kill(server, SIGKILL) == 0, "retire stopped server");
	reap_killed(server);
	restore_devices(tablet);
	puts("interrupted transfer remained stopped through teardown");
}

/* Only the original two child identities and their live handles cross
 * a crash. The private socket is created before provisioning. Its
 * receiver waits for death, with no copy of a verdict or password. */
struct stranded {
	pid_t server;
	int tablet;
};

static void transfer_handles(int socket, struct login_session *session,
	struct stranded *seat, int *pd, bool sending)
{
	union {
		struct cmsghdr align;
		unsigned char bytes[CMSG_SPACE(3 * sizeof(int))];
	} control = {0};
	pid_t children[2] = {0};
	int handles[3];
	size_t size = (pd ? 3 : 2) * sizeof(int);
	struct iovec data = {children, sizeof(children)};
	struct msghdr msg = {.msg_iov = &data, .msg_iovlen = 1,
		.msg_control = control.bytes, .msg_controllen = CMSG_SPACE(size)};
	struct cmsghdr *c = CMSG_FIRSTHDR(&msg);

	if (sending)
	{
		children[0] = session->leader;
		children[1] = seat->server;
		handles[0] = session->channel;
		handles[1] = seat->tablet;
		if (pd)
			handles[2] = *pd;
		c->cmsg_level = SOL_SOCKET;
		c->cmsg_type = SCM_RIGHTS;
		c->cmsg_len = CMSG_LEN(size);
		memcpy(CMSG_DATA(c), handles, size);
		require(sendmsg(socket, &msg, 0) == sizeof(children),
			"queue recovery handles");
		return;
	}
	require(recvmsg(socket, &msg, MSG_WAITALL) == sizeof(children) &&
		!(msg.msg_flags & (MSG_TRUNC | MSG_CTRUNC)) &&
		CMSG_FIRSTHDR(&msg) == c && c->cmsg_level == SOL_SOCKET &&
		c->cmsg_type == SCM_RIGHTS && c->cmsg_len == CMSG_LEN(size) &&
		!CMSG_NXTHDR(&msg, c) && children[0] > 1 && children[1] > 1 &&
		((children[0] == children[1]) == (pd != NULL)),
		"recover original handles");
	memcpy(handles, CMSG_DATA(c), size);
	session->leader = children[0];
	session->channel = handles[0];
	seat->server = children[1];
	seat->tablet = handles[1];
	close(socket);
	if (pd)
	{
		pid_t target;

		*pd = handles[2];
		require(fcntl(*pd, F_SETFD, FD_CLOEXEC) == 0 &&
			pdgetpid(*pd, &target) == 0 && target == seat->server,
			"adopt original server descriptor");
	}
	require(fcntl(seat->tablet, F_SETFD, FD_CLOEXEC) == 0 &&
		fcntl(session->channel, F_SETFD, FD_CLOEXEC) == 0,
		"private recovery handles");
	stopped_server(seat->server);
	require(current(session), "adopted original login");
	printf("adopted login %d stopped Xorg %d\n", session->leader,
		seat->server);
}

static void devices_held(void)
{
	int probe = open("/dev/input/event4", O_RDONLY | O_CLOEXEC);

	require(probe >= 0 && ioctl(probe, EVIOCGRAB, 1) == -1 &&
		errno == EBUSY && recipient_mask() == HW_MOUSE,
		"retained device isolation");
	close(probe);
}

/* The launcher has no terminal or device handles. With the active
 * supervisor reaped, observe the gap before taking the queued rights. */
static int supervise(struct login_session *session, struct stranded *seat,
	bool destination)
{
	int pair[2], fd;
	int expected = destination ? HOME_VT : GATE_VT;
	int other = destination ? GATE_VT : HOME_VT;
	pid_t owner;

	require(procctl(P_PID, getpid(), PROC_REAP_ACQUIRE, NULL) == 0 &&
		socketpair(AF_UNIX, SOCK_STREAM | SOCK_CLOEXEC, 0, pair) == 0,
		"private recovery launcher");
	owner = spawn();
	if (!owner)
	{
		close(pair[0]);
		return pair[1];
	}
	close(pair[1]);
	reap_killed(owner);
	devices_held();
	fd = terminal(DESKTOP, HOME_VT);
	require(active(fd) == expected && ioctl(fd, VT_ACTIVATE, other) == -1 &&
		errno == EBUSY && active(fd) == expected, "lock after death");
	close(fd);
	printf("supervisor %d dead, VT%d locked, tablet busy, keyboard off\n",
		owner, expected);
	sample(destination ? "lost-destination" : "lost-guard");
	devices_held();
	transfer_handles(pair[0], session, seat, NULL, false);
	return -1;
}

static void crash_owner(void)
{
	require(kill(getpid(), SIGKILL) == 0, "kill supervisor");
	_exit(1);
}

static void refuse_replacement(struct login_session *session,
	struct stranded *seat, char *password)
{
	struct login_session next = {.uid = session->uid, .gid = session->gid};

	seat->tablet = isolate_devices();
	graphical_guard();
	sample("last-guard");
	require(current(session) && authenticate(password, session->uid, GUARD),
		"replacement control PAM");
	explicit_bzero(password, PASSWORD_BYTES + 1);
	prepare_return(session, seat->server);
	move_stopped(session, seat->server);
	/* Change ownership after destination validation, before commit. */
	require(challenge_login(session, 0), "end original WM");
	require(kill(session->leader, SIGKILL) == 0, "end original login");
	reap_killed(session->leader);
	start_login(&next, password, false, false);
	require(next.leader != session->leader && current(&next),
		"replacement owns original terminal");
	require(!resume_original(session, seat->server, seat->tablet),
		"reject replaced login");
	printf("PAM accepted, VT9 login %d replaced by %d same UID %u, "
		"resume refused\n", session->leader, next.leader, next.uid);
	stopped_server(seat->server);
	devices_held();
	sample("replaced");
	require(current(&next), "replacement still live");
	stopped_server(seat->server);
	devices_held();
	require(kill(next.leader, SIGKILL) == 0, "retire replacement");
	reap_killed(next.leader);
	close(next.channel);
	close(session->channel);
	require(kill(seat->server, SIGKILL) == 0, "retire stopped Xorg");
	reap_killed(seat->server);
	restore_devices(seat->tablet);
	puts("replacement refused, Xorg stayed stopped through teardown");
}

static void strand_trial(struct login_session *session, char *password)
{
	struct stranded seat = {0};
	int outer = supervise(session, &seat, true);

	if (outer >= 0)
	{
		int inner = supervise(session, &seat, false);

		if (inner >= 0)
		{
			close(outer);
			provision(password);
			require(authenticate(password, session->uid, DESKTOP),
				"original PAM");
			start_login(session, password, true, true);
			seat.server = start_graphics(session, password, true);
			seat.tablet = isolate_devices();
			transfer_handles(inner, session, &seat, NULL, true);
			graphical_guard();
			sample("guard");
			require(authenticate(password, session->uid, GUARD),
				"initial guard PAM");
			explicit_bzero(password, PASSWORD_BYTES + 1);
			prepare_return(session, seat.server);
			printf("guard PAM accepted, login %d Xorg %d\n",
				session->leader, seat.server);
			crash_owner();
		}
		transfer_handles(outer, session, &seat, NULL, true);
		held();
		provision(password);
		require(!console_verdict(session, NULL, true),
			"fresh console denial");
		puts("recovery PAM denied on VT10");
		sample("denied");
		require(console_verdict(session, password, true),
			"fresh console authentication");
		puts("fresh interactive PAM accepted on VT10");
		clear_prompt();
		devices_held();
		move_stopped(session, seat.server);
		crash_owner();
	}
	/* VT9 has no trusted prompt. Exercise the independent guest
	 * fixture's system PAM path without input on the stranded VT. */
	verify_destination(session, seat.server);
	provision(password);
	require(!authenticate("invalid-fixture-response", session->uid, DESKTOP),
		"independent PAM denial");
	puts("independent PAM denied, stranded server held");
	sample("refused");
	devices_held();
	verify_destination(session, seat.server);
	require(authenticate(password, session->uid, DESKTOP),
		"fresh independent PAM");
	puts("fresh independent PAM accepted");
	require(resume_original(session, seat.server, seat.tablet),
		"recover original desktop");
	refuse_replacement(session, &seat, password);
}

/* The server is the session leader, so the descriptor's target and
 * the login lifetime are one kernel object. Only the client and FVWM
 * run as the test account. No descriptor goes to the desktop. */
static int start_anchor(struct login_session *session, char *password,
	bool manual)
{
	int pair[2], pd;
	pid_t target;

	require(socketpair(AF_UNIX, SOCK_SEQPACKET, 0, pair) == 0,
		"anchor channel");
	session->leader = pdfork(&pd, PD_CLOEXEC);
	require(session->leader >= 0, "session descriptor");
	if (!session->leader)
	{
		int fd, nullfd;

		alarm(140);
		close(pair[0]);
		explicit_bzero(password, PASSWORD_BYTES + 1);
		require(setsid() == getpid() && setlogin(LOGIN) == 0,
			"server session");
		/* Never let desktop processes read or write the SSH prompt. */
		nullfd = open("/dev/null", O_RDWR);
		require(nullfd >= 0 && dup2(nullfd, 0) == 0 &&
			dup2(nullfd, 1) == 1 && (!manual || dup2(nullfd, 2) == 2),
			"isolate terminal");
		close(nullfd);
		fd = terminal(DESKTOP, HOME_VT);
		require(ioctl(fd, TIOCSCTTY, 0) == 0, "server controlling VT");
		if (!spawn())
		{
			int sock = fcntl(pair[1], F_DUPFD, 5);
			int tty = fcntl(fd, F_DUPFD, 5);

			require(sock >= 0 && tty >= 0 && dup2(sock, 3) == 3 &&
				dup2(tty, 4) == 4, "anchor client descriptors");
			closefrom(5);
			drop_identity(session);
			require(setenv("DISPLAY", ":98", 1) == 0, "display");
			execl("./client", "client", "--anchored", (char *)NULL);
			_exit(1);
		}
		run_xorg(true, true);
	}
	close(pair[1]);
	session->channel = pair[0];
	require(pdgetpid(pd, &target) == 0 && target == session->leader &&
		current(session), "server and client share session");
	printf("authenticated login and Xorg share leader %d\n", target);
	if (!manual)
	{
		sample("desktop");
		require(challenge_login(session, 1), "anchor positive control");
	}
	return pd;
}

/* Independent recovery terminal. The manual path uses the operator's
 * pinned SSH PTY throughout, separate from Xorg and both virtual VTs. */
static bool recovery_prompt(uid_t uid)
{
	struct stat in, out;
	char tty[MAXPATHLEN];

	require(ttyname_r(0, tty, sizeof(tty)) == 0 &&
		!strncmp(tty, "/dev/pts/", 9) && tcgetpgrp(0) == getpgrp() &&
		(!getenv("SSH_TTY") || !strcmp(tty, getenv("SSH_TTY"))) &&
		fstat(0, &in) == 0 && fstat(1, &out) == 0 &&
		in.st_rdev == out.st_rdev && !in.st_uid &&
		!(in.st_mode & 007), "private foreground PTY");
	openpam_ttyconv_timeout = 40;
	printf("FreeBSD recovery lab on %s\n", tty);
	puts("Enter the temporary seat225 password. Input stays hidden.");
	return authenticate(NULL, uid, tty);
}

/* FreeBSD waits for pending output before applying TCSAFLUSH.
 * Consume the prompt like a terminal, without retaining its text. */
static void pump_terminal(int master)
{
	struct pollfd fd = {master, POLLIN, 0};
	char discard[512];

	require(poll(&fd, 1, 30) >= 0, "poll terminal");
	if (fd.revents & POLLIN)
	{
		(void)read(master, discard, sizeof(discard));
		explicit_bzero(discard, sizeof(discard));
	}
	if (fd.revents & POLLHUP)
		usleep(10000);
}

/* Only the automated path supplies test input. Never open the SSH
 * terminal here. Do not record PTY contents or password bytes. */
static void exercise_prompt(uid_t uid, const char *answer, bool interrupt)
{
	int master, status;
	struct termios term;
	pid_t child = forkpty(&master, NULL, NULL, NULL);

	require(child >= 0, "private prompt PTY");
	if (!child)
	{
		alarm(15);
		closefrom(3);
		setbuf(stdout, NULL);
		_exit(recovery_prompt(uid) ? 0 : 3);
	}
	for (int i = 0; i < 100; i++)
	{
		require(waitpid(child, &status, WNOHANG) == 0,
			"live PTY verifier");
		if (tcgetattr(master, &term) == 0 && !(term.c_lflag & ECHO))
			break;
		pump_terminal(master);
	}
	require(tcgetattr(master, &term) == 0 && !(term.c_lflag & ECHO),
		"hidden PTY prompt");
	if (interrupt)
	{
		require(kill(child, SIGKILL) == 0, "interrupt PTY prompt");
		reap_killed(child);
		puts("independent prompt interrupted");
	}
	else
	{
		const char *response = answer ? answer : "invalid-fixture";
		size_t n = strlen(response);
		pid_t result = 0;

		require(write(master, response, n) == (ssize_t)n &&
			write(master, "\n", 1) == 1, "PTY input");
		for (int i = 0; i < 300 && !result; i++)
		{
			pump_terminal(master);
			result = waitpid(child, &status, WNOHANG);
		}
		require(result == child && WIFEXITED(status) &&
			WEXITSTATUS(status) == (answer ? 0 : 3), "PTY PAM verdict");
		puts(answer ? "independent PTY PAM accepted" :
			"independent PTY PAM denied");
	}
	close(master);
}

static void manual_auth(uid_t uid)
{
	for (int i = 0; i < 3; i++)
	{
		if (recovery_prompt(uid))
			return;
		puts("Authentication failed. The desktop remains unavailable.");
	}
	errx(1, "No attempts left. Ending the disposable trial.");
}

static void stale_anchor(struct login_session *session, int pd, int tablet,
	char *password)
{
	struct login_session next = {.uid = session->uid, .gid = session->gid};
	int status;

	require(authenticate(password, session->uid, GUARD), "last PAM");
	explicit_bzero(password, PASSWORD_BYTES + 1);
	move_stopped(session, session->leader);
	require(validate_original(session, session->leader, 0),
		"last validation before replacement");
	/* Replace the actual server after the last check. There is no
	 * second userspace PID check between replacement and pdkill. */
	require(challenge_login(session, 0), "retire test WM");
	require(pdkill(pd, SIGKILL) == 0, "end original anchor");
	reap_killed(session->leader);
	close(session->channel);
	start_login(&next, password, false, false);
	require(next.leader != session->leader && current(&next),
		"same account replacement");
	require(kill(next.leader, SIGSTOP) == 0 &&
		waitpid(next.leader, &status, WUNTRACED) == next.leader &&
		WIFSTOPPED(status), "stop replacement");
	require(pdkill(pd, SIGCONT) == -1 && errno == ESRCH &&
		waitpid(next.leader, &status, WCONTINUED | WNOHANG) == 0,
		"kernel refused stale resume");
	printf("retired anchor %d, replacement %d, stale resume ESRCH\n",
		session->leader, next.leader);
	sample("replaced");
	require(waitpid(next.leader, &status, WCONTINUED | WNOHANG) == 0 &&
		kill(next.leader, SIGKILL) == 0, "replacement stayed stopped");
	reap_killed(next.leader);
	close(next.channel);
	close(pd);
	while (waitpid(-1, &status, 0) > 0)
		continue;
	require(errno == ECHILD, "retire anchor children");
	restore_devices(tablet);
}

/* An external test observer knows only PIDs. Neither it nor the
 * desktop holds any process descriptor, tablet or session channel. */
static void lose_receivers(int report, pid_t leader)
{
	pid_t last = spawn();
	pid_t ids[2] = {leader, last};

	if (!last)
	{
		close(report);
		for (;;)
			pause();
	}
	require(write(report, ids, sizeof(ids)) == sizeof(ids), "report PIDs");
	close(report);
	crash_owner();
}

static void observe_loss(pid_t owner, int report, bool manual)
{
	pid_t ids[2];
	int status;

	require(read(report, ids, sizeof(ids)) == sizeof(ids) &&
		ids[0] > 1 && ids[1] > 1, "loss report");
	close(report);
	reap_killed(owner);
	held();
	stopped_server(ids[0]);
	devices_held();
	if (!manual)
		sample("last-receiver");
	require(kill(ids[1], SIGKILL) == 0, "kill final receiver");
	reap_killed(ids[1]);
	/* Closing the last non-daemon process descriptor kills Xorg.
	 * The kernel can reparent it to init before the observer waits. */
	for (int i = 0; i < 150; i++)
	{
		pid_t pid = waitpid(-1, &status, WNOHANG);

		if (pid < 0 && errno == ECHILD && kill(ids[0], 0) == -1 &&
			errno == ESRCH)
			break;
		usleep(20000);
	}
	require(kill(ids[0], 0) == -1 && errno == ESRCH &&
		waitpid(-1, &status, WNOHANG) == -1 && errno == ECHILD,
		"kernel retired server and desktop exited");
	held();
	printf("owner %d and last receiver %d dead, Xorg %d gone, VT10 held\n",
		owner, ids[1], ids[0]);
	if (!manual)
		sample("no-receivers");
	held();
	set_recipients(HW_MOUSE, LAB_MASK);
}

/* Bind each fresh PAM decision to the lab resources observed before
 * authentication. These checks detect changes up to their observation.
 * Only the descriptor lookup and signal share a kernel process lock. */
static const char *const seat_paths[] = {
	DESKTOP, GUARD, "/dev/input/event3", "/dev/input/event4",
	"/etc/master.passwd", "/etc/spwd.db", "/etc/pam.d/system"
};
enum { SEAT_PATHS = sizeof(seat_paths) / sizeof(seat_paths[0]) };

struct seat_attempt {
	struct stat files[SEAT_PATHS];
	bool accepted;
};

static bool same_node(const struct stat *a, const struct stat *b)
{
	return a->st_dev == b->st_dev && a->st_ino == b->st_ino &&
		a->st_rdev == b->st_rdev && a->st_uid == b->st_uid &&
		a->st_gid == b->st_gid && a->st_mode == b->st_mode;
}

static bool seat_matches(const struct seat_attempt *attempt, int tablet)
{
	struct stat now;
	int probe;
	bool busy;

	if (recipient_mask() != HW_MOUSE || fstat(tablet, &now) ||
		!same_node(&attempt->files[3], &now))
		return false;
	for (int i = 0; i < SEAT_PATHS; i++)
	{
		const struct stat *before = &attempt->files[i];

		if (lstat(seat_paths[i], &now) || !same_node(before, &now))
			return false;
		if (S_ISREG(now.st_mode) &&
			(now.st_ctim.tv_sec != before->st_ctim.tv_sec ||
			now.st_ctim.tv_nsec != before->st_ctim.tv_nsec))
			return false;
	}
	probe = open(seat_paths[3], O_RDONLY | O_CLOEXEC);
	if (probe < 0)
		return false;
	busy = ioctl(probe, EVIOCGRAB, 1) == -1 && errno == EBUSY;
	close(probe);
	return busy;
}

static void begin_attempt(struct seat_attempt *attempt, int tablet)
{
	attempt->accepted = false;
	for (int i = 0; i < SEAT_PATHS; i++)
	{
		struct stat *st = &attempt->files[i];

		require(lstat(seat_paths[i], st) == 0 && !st->st_uid &&
			(i < 4 ? S_ISCHR(st->st_mode) : S_ISREG(st->st_mode)),
			"trusted seat node");
		if (i >= 1 && i <= 3)
			require((st->st_mode & 0777) == 0600, "private device");
	}
	require(seat_matches(attempt, tablet), "initial seat ownership");
}

static bool commit_attempt(struct seat_attempt *attempt,
	const struct login_session *session, int pd, int tablet)
{
	pid_t target;

	if (!attempt->accepted)
		return false;
	attempt->accepted = false;
	return pdgetpid(pd, &target) == 0 && target == session->leader &&
		validate_original(session, target, 0) &&
		seat_matches(attempt, tablet) && pdkill(pd, SIGCONT) == 0;
}

/* Change real guest state after successful PAM. Tighten access for
 * the two device tests. Even restoring the old value must not make
 * the spent decision usable. Never run these probes on a human PTY. */
static void stale_attempts(const struct login_session *session,
	int pd, int tablet, char *password)
{
	static const char *const stages[] = {
		"routing-changed", "guard-changed", "account-changed"
	};

	for (int i = 0; i < 3; i++)
	{
		struct seat_attempt attempt;

		begin_attempt(&attempt, tablet);
		exercise_prompt(session->uid, password, false);
		attempt.accepted = true;
		require(validate_original(session, session->leader, 0) &&
			seat_matches(&attempt, tablet), "before seat change");
		if (i == 0)
			set_recipients(HW_MOUSE, 0);
		else if (i == 1)
			require(chmod(GUARD, 0400) == 0, "restrict guard");
		else
			provision(password);
		require(!seat_matches(&attempt, tablet) &&
			!commit_attempt(&attempt, session, pd, tablet),
			"refuse changed seat");
		verify_destination(session, session->leader);
		if (i == 0)
			set_recipients(0, HW_MOUSE);
		else if (i == 1)
			require(chmod(GUARD, 0600) == 0, "restore guard");
		require(!commit_attempt(&attempt, session, pd, tablet),
			"refuse spent authorization");
		devices_held();
		verify_destination(session, session->leader);
		puts("changed seat and repeat refused, server stopped");
		sample(stages[i]);
	}
}

static int stop_anchor(struct login_session *session, char *password,
	bool manual, int handoff, int *tablet)
{
	int pd;

	if (manual)
	{
		puts("Sign in to start the disposable desktop.");
		manual_auth(session->uid);
	}
	else
	{
		provision(password);
		require(authenticate(password, session->uid, DESKTOP), "PAM");
	}
	pd = start_anchor(session, password, manual);
	*tablet = isolate_devices();
	graphical_guard();
	if (!manual)
		sample("guard");
	prepare_return(session, session->leader);
	if (handoff >= 0)
	{
		struct stranded seat = {session->leader, *tablet};

		transfer_handles(handoff, session, &seat, &pd, true);
		close(handoff);
	}
	move_stopped(session, session->leader);
	if (handoff >= 0)
		crash_owner();
	return pd;
}

/* The launcher predates sign-in. It receives no prior verdict or
 * password. Wait for death before using the queued rights. */
static int take_over(struct login_session *session, char *password,
	bool manual, int *tablet)
{
	struct stranded seat = {0};
	int pair[2], pd = -1;
	pid_t owner;

	require(procctl(P_PID, getpid(), PROC_REAP_ACQUIRE, NULL) == 0 &&
		socketpair(AF_UNIX, SOCK_STREAM | SOCK_CLOEXEC, 0, pair) == 0,
		"takeover launcher");
	owner = spawn();
	if (!owner)
	{
		alarm(120);
		close(pair[0]);
		stop_anchor(session, password, manual, pair[1], tablet);
		_exit(1);
	}
	close(pair[1]);
	reap_killed(owner);
	devices_held();
	printf("Original supervisor %d stopped. Recovery supervisor %d "
		"checking the seat.\n", owner, getpid());
	if (!manual)
		sample("lost-destination");
	transfer_handles(pair[0], session, &seat, &pd, false);
	*tablet = seat.tablet;
	verify_destination(session, seat.server);
	devices_held();
	if (!manual)
		provision(password);
	else
		require(tcflush(0, TCIFLUSH) == 0, "discard pre-takeover input");
	puts("Recovery supervisor verified the original desktop.");
	return pd;
}

static void anchor_trial(struct login_session *session, char *password,
	bool loss, bool manual, bool takeover)
{
	int report[2] = {-1, -1};
	struct seat_attempt attempt;
	int pd, tablet;
	pid_t owner;

	require(procctl(P_PID, getpid(), PROC_REAP_ACQUIRE, NULL) == 0,
		"lab observer");
	if (loss)
	{
		require(pipe(report) == 0, "loss observer channel");
		owner = spawn();
		if (owner)
		{
			close(report[1]);
			observe_loss(owner, report[0], manual);
			return;
		}
		alarm(135);
		close(report[0]);
	}
	if (takeover)
		pd = take_over(session, password, manual, &tablet);
	else
		pd = stop_anchor(session, password, manual, -1, &tablet);
	if (manual)
	{
		puts("The desktop is stopped on VT9. Recover it here.");
		begin_attempt(&attempt, tablet);
		manual_auth(session->uid);
	}
	else
	{
		sample("stopped");
		exercise_prompt(session->uid, NULL, true);
		verify_destination(session, session->leader);
		exercise_prompt(session->uid, NULL, false);
		sample("refused");
		verify_destination(session, session->leader);
		if (takeover)
			stale_attempts(session, pd, tablet, password);
		begin_attempt(&attempt, tablet);
		exercise_prompt(session->uid, password, false);
	}
	attempt.accepted = true;
	require(commit_attempt(&attempt, session, pd, tablet),
		"resume bound session leader");
	confirm_return(session, tablet, manual);
	if (manual)
		puts("Original desktop resumed. Running the final loss test.");
	tablet = isolate_devices();
	graphical_guard();
	if (!manual)
		sample("last-guard");
	prepare_return(session, session->leader);
	if (loss)
		lose_receivers(report[1], session->leader);
	else
		stale_anchor(session, pd, tablet, password);
}

int main(int argc, char **argv)
{
	char password[PASSWORD_BYTES + 1];
	char shell[MAXPATHLEN];
	struct login_session session = {0};
	struct passwd *pw;
	int home, gate;
	bool recovery = argc == 2 && !strcmp(argv[1], "--disposable-recovery");
	bool interactive = argc == 2 &&
		!strcmp(argv[1], "--disposable-interactive");
	bool returning = argc == 2 && !strcmp(argv[1], "--disposable-return");
	bool strand = argc == 2 && !strcmp(argv[1], "--disposable-strand");
	bool manual = argc == 2 && !strcmp(argv[1], "--disposable-operator");
	bool takeover = manual || (argc == 2 &&
		!strcmp(argv[1], "--disposable-takeover"));
	bool loss = takeover ||
		(argc == 2 && !strcmp(argv[1], "--disposable-loss"));
	bool anchor = loss || (argc == 2 && !strcmp(argv[1], "--disposable-anchor"));
	bool graphical = recovery || interactive || returning || strand || anchor ||
		(argc == 2 && !strcmp(argv[1], "--disposable-xorg"));

	if (argc != 2 || (!graphical &&
		strcmp(argv[1], "--disposable-freebsd-arm64")) ||
		(graphical && (!getenv("XAUTHORITY") || !getenv("SEAT_XLOG"))) ||
		!getenv("SSH_CONNECTION") || getenv("DISPLAY") || geteuid())
		return 2;
	setbuf(stdout, NULL);
	alarm(graphical ? 145 : 40);
	signal(SIGPIPE, SIG_IGN);
	if (interactive || returning || strand || anchor)
	{
		char directory[MAXPATHLEN];
		int len;

		require(getenv("SEAT_CONFIG") &&
			getcwd(directory, sizeof(directory)) &&
			!strncmp(directory, "/tmp/seat225.", 13),
			"private seat directory");
		len = snprintf(shell, sizeof(shell), "%s/confirm", directory);
		require(len > 0 && (size_t)len < sizeof(shell), "login path");
	}
	pw = getpwnam(LOGIN);
	require(pw && pw->pw_uid > 0 && pw->pw_gid > 0 &&
		!strcmp(pw->pw_shell, interactive ? shell : "/usr/sbin/nologin"),
		"test identity");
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
	if (anchor)
	{
		close(home);
		require(manual == (getenv("SSH_TTY") != NULL), "operator mode");
		anchor_trial(&session, password, loss, manual, takeover);
		explicit_bzero(password, sizeof(password));
		return 0;
	}
	if (strand)
	{
		close(home);
		strand_trial(&session, password);
		return 0;
	}
	provision(password);
	require(authenticate(password, session.uid, DESKTOP), "initial PAM");
	start_login(&session, password, graphical, returning);
	if (graphical)
	{
		close(home);
		if (returning)
			return_trial(&session, password);
		else if (interactive)
			interactive_trial(&session, password);
		else if (recovery)
			guarded_recovery(&session, password);
		else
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
