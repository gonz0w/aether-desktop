/* This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2 of the License, or
 * (at your option) any later version.
 */
#include "config.h"
#include <sys/types.h>
#include <sys/resource.h>
#include <errno.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>
#include "keystore_test_region.h"

#if defined(TRIAL_PHC) && !defined(TRIAL_MONO)
#include <argon2.h>
#elif defined(TRIAL_MONO) && !defined(TRIAL_PHC)
#include <monocypher.h>
#else
#error Select exactly one public fixture implementation
#endif

/* Fixed public data only. The callback API has no caller context, so this
 * single-operation test owns one static record. No concurrent calls occur.
 * Matrix protection does not establish protection of library stack copies. */
enum { MATRIX_BYTES = 64U * 1024U * 1024U, KEY_BYTES = 32 };
static struct {
	void *memory;
	size_t bytes;
	unsigned attempts, allocations, releases, invocations;
	bool deny, library_zero, cleanup_failed;
} trial;

static bool is_zero(const void *memory, size_t bytes)
{
	const volatile unsigned char *p = memory;
	unsigned char combined = 0;
	size_t i;

	for (i = 0; i < bytes; i++)
		combined |= p[i];
	return combined == 0;
}

static int allocate_matrix(uint8_t **memory, size_t bytes)
{
	void *mapped = NULL;

	*memory = NULL;
	trial.attempts++;
	if (trial.deny || bytes != MATRIX_BYTES || trial.memory ||
		trial_map(&mapped, bytes, 0) != 0)
		return -1;
	memset(mapped, 0xa5, bytes);
	trial.memory = mapped;
	trial.bytes = bytes;
	trial.allocations++;
	*memory = mapped;
	return 0;
}

static void release_matrix(uint8_t *memory, size_t bytes)
{
	if (memory != trial.memory || bytes != trial.bytes || !memory)
	{
		trial.cleanup_failed = true;
		return;
	}
	trial.library_zero = is_zero(memory, bytes);
	if (trial_release(memory, bytes) != 0)
		trial.cleanup_failed = true;
	trial.memory = NULL;
	trial.bytes = 0;
	trial.releases++;
}

static int derive(unsigned char output[KEY_BYTES])
{
	unsigned char password[] = "FVWM-X public keystore probe only";
	unsigned char salt[16];
	size_t i;
	int result;

	for (i = 0; i < sizeof(salt); i++)
		salt[i] = (unsigned char)i;
#if defined(TRIAL_PHC)
	argon2_context context = {
		.out = output, .outlen = KEY_BYTES,
		.pwd = password, .pwdlen = sizeof(password) - 1,
		.salt = salt, .saltlen = sizeof(salt),
		.t_cost = 2, .m_cost = 64U * 1024U,
		.lanes = 1, .threads = 1, .version = ARGON2_VERSION_13,
		.allocate_cbk = allocate_matrix, .free_cbk = release_matrix,
		.flags = ARGON2_DEFAULT_FLAGS
	};

	trial.invocations++;
	result = argon2id_ctx(&context) == ARGON2_OK ? 0 : -1;
#else
	uint8_t *memory = NULL;
	crypto_argon2_config config = {
		.algorithm = CRYPTO_ARGON2_ID, .nb_blocks = 64U * 1024U,
		.nb_passes = 2, .nb_lanes = 1
	};
	crypto_argon2_inputs inputs = {
		.pass = password, .pass_size = sizeof(password) - 1,
		.salt = salt, .salt_size = sizeof(salt)
	};
	crypto_argon2_extras extras = {0};

	if (allocate_matrix(&memory, MATRIX_BYTES) != 0)
		return -1;
	trial.invocations++;
	crypto_argon2(output, KEY_BYTES, memory, config, inputs, extras);
	release_matrix(memory, MATRIX_BYTES);
	result = 0;
#endif
	return result;
}

static int deny_lock(void)
{
	struct rlimit before, after;
	void *memory = NULL;
	int error, status;

	if (getrlimit(RLIMIT_MEMLOCK, &before) != 0)
		return 1;
	after = before;
	after.rlim_cur = 0;
	if (setrlimit(RLIMIT_MEMLOCK, &after) != 0)
	{
		printf("deny_lock=unavailable errno=%d\n", errno);
		return fflush(stdout) != 0;
	}
	if (getrlimit(RLIMIT_MEMLOCK, &after) != 0 || after.rlim_cur != 0 ||
		after.rlim_max != before.rlim_max)
		return 1;
	errno = 0;
	status = trial_map(&memory, MATRIX_BYTES, 0);
	error = errno;
	if (status == 0)
	{
		if (trial_release(memory, MATRIX_BYTES) != 0)
			return 1;
		fprintf(stderr, "FAIL zero lock limit admitted mapping\n");
		return 1;
	}
	if (memory != NULL || !trial_lock_attempted || error == 0)
		return 1;
	printf("deny_lock=refused errno=%d soft=%llu hard=%llu\n", error,
		(unsigned long long)after.rlim_cur,
		(unsigned long long)after.rlim_max);
	return fflush(stdout) != 0;
}

int main(int argc, char **argv)
{
	unsigned char output[KEY_BYTES], untouched[KEY_BYTES];
	unsigned refused_invocations;
	size_t i;

	if (!getuid() || getuid() != geteuid())
		return 1;
	if (argc == 2 && strcmp(argv[1], "--deny-lock") == 0)
		return deny_lock();
	if (argc != 1)
		return 1;
	memset(output, 0xa5, sizeof(output));
	memcpy(untouched, output, sizeof(output));
	trial.deny = true;
	if (derive(output) == 0 || trial.attempts != 1 ||
		trial.allocations || trial.releases || trial.memory ||
		trial.cleanup_failed || memcmp(output, untouched, sizeof(output)))
	{
		fprintf(stderr, "FAIL allocation refusal\n");
		return 1;
	}
#if defined(TRIAL_MONO)
	if (trial.invocations)
	{
		fprintf(stderr, "FAIL invocation after allocation refusal\n");
		return 1;
	}
#endif
	refused_invocations = trial.invocations;
	memset(&trial, 0, sizeof(trial));
	if (derive(output) != 0 || trial.attempts != 1 ||
		trial.allocations != 1 || trial.releases != 1 || trial.memory ||
		trial.cleanup_failed || trial.invocations != 1)
	{
		if (trial.memory)
			release_matrix(trial.memory, trial.bytes);
		fprintf(stderr, "FAIL derivation or matrix lifecycle\n");
		return 1;
	}
	printf("derived=");
	for (i = 0; i < sizeof(output); i++)
		printf("%02x", (unsigned int)output[i]);
	if (printf(" matrix=%u allocations=%u releases=%u library_zero=%u"
		" refusal=1 refusal_invocations=%u\n", (unsigned)MATRIX_BYTES,
		trial.allocations, trial.releases, trial.library_zero ? 1U : 0U,
		refused_invocations)
		< 0)
		return 1;
	return fflush(stdout) != 0;
}
