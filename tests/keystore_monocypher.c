/* This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2 of the License, or
 * (at your option) any later version.
 */
#include "config.h"
#include <string.h>
#include <unistd.h>
#include <monocypher.h>
#include "keystore_monocypher.h"

enum { FORMAT_VERSION = 1, SUITE = 1, PASS_ROLE = 1, RECOVERY_ROLE = 2,
	MARKER_ROLE = 3, CONTEXT_BYTES = 36 };

static void store_u32(uint8_t *out, uint32_t value)
{
	unsigned i;

	for (i = 0; i < 4; i++)
		out[i] = (uint8_t)(value >> (8 * i));
}

static void context(uint8_t ad[CONTEXT_BYTES], const struct mono_store *store,
	uint32_t role)
{
	memset(ad, 0, CONTEXT_BYTES);
	memcpy(ad, "KEYSTORE-01", 11);
	store_u32(ad + 12, store->version);
	store_u32(ad + 16, store->suite);
	store_u32(ad + 20, store->consumer);
	store_u32(ad + 24, store->store);
	store_u32(ad + 28, role);
	store_u32(ad + 32, store->enrolled ? 1 : 0);
}

static bool valid_store(const struct mono_store *store)
{
	return store && store->initialized && store->version == FORMAT_VERSION &&
		store->suite == SUITE && store->consumer && store->store;
}

static bool valid_text(const uint8_t *text, size_t length)
{
	size_t i = 0;
	uint32_t value, minimum;
	unsigned continuation;

	if (length > 1024)
		return false;
	while (i < length)
	{
		value = text[i++];
		if (value == 0)
			return false;
		if (value < 0x80)
			continue;
		if (value >= 0xc2 && value <= 0xdf)
		{
			continuation = 1;
			minimum = 0x80;
			value &= 0x1f;
		}
		else if (value >= 0xe0 && value <= 0xef)
		{
			continuation = 2;
			minimum = 0x800;
			value &= 0x0f;
		}
		else if (value >= 0xf0 && value <= 0xf4)
		{
			continuation = 3;
			minimum = 0x10000;
			value &= 0x07;
		}
		else
			return false;
		if (continuation > length - i)
			return false;
		while (continuation--)
		{
			if ((text[i] & 0xc0) != 0x80)
				return false;
			value = (value << 6) | (text[i++] & 0x3f);
		}
		if (value < minimum || value > 0x10ffff ||
			(value >= 0xd800 && value <= 0xdfff))
			return false;
	}
	return true;
}

static bool valid_request(const struct mono_request *request)
{
	size_t i;
	uint8_t difference = 0;

	if (!request || !request->consumer || !request->store ||
		!valid_text(request->current, request->current_len) ||
		!valid_text(request->replacement, request->replacement_len) ||
		!valid_text(request->confirm, request->confirm_len))
		return false;
	if (request->op == MONO_UNLOCK)
		return request->current_len != 0;
	if (request->op != MONO_SETUP && request->op != MONO_CHANGE &&
		request->op != MONO_RECOVER)
		return false;
	if (!request->replacement_len ||
		request->replacement_len != request->confirm_len ||
		(request->op == MONO_CHANGE && !request->current_len))
		return false;
	for (i = 0; i < request->replacement_len; i++)
		difference |= request->replacement[i] ^ request->confirm[i];
	return difference == 0;
}

static bool blank_store(const struct mono_store *store)
{
	const uint8_t *bytes = (const uint8_t *)store;
	uint8_t combined = 0;
	size_t i;

	for (i = 0; i < sizeof(*store); i++)
		combined |= bytes[i];
	return combined == 0;
}

static void derive(uint8_t key[32], const uint8_t *pass, size_t length,
	const uint8_t salt[16], void *matrix)
{
	crypto_argon2_config config = {
		.algorithm = CRYPTO_ARGON2_ID, .nb_blocks = 65536,
		.nb_passes = 2, .nb_lanes = 1
	};
	crypto_argon2_inputs inputs = {
		.pass = pass, .salt = salt, .pass_size = (uint32_t)length,
		.salt_size = 16
	};
	crypto_argon2_extras extras = {0};

	crypto_argon2(key, 32, matrix, config, inputs, extras);
	crypto_wipe(&inputs, sizeof(inputs));
}

static bool open_binding(uint8_t data[32], const struct mono_store *store,
	const uint8_t key[32], bool recovery)
{
	uint8_t ad[CONTEXT_BYTES];
	int result;

	context(ad, store, recovery ? RECOVERY_ROLE : PASS_ROLE);
	result = crypto_aead_unlock(data,
		recovery ? store->recovery_tag : store->pass_tag, key,
		recovery ? store->recovery_nonce : store->pass_nonce,
		ad, sizeof(ad),
		recovery ? store->recovery_sealed : store->pass_sealed, 32);
	crypto_wipe(ad, sizeof(ad));
	return result == 0;
}

static bool seal_binding(struct mono_store *store, const uint8_t data[32],
	const uint8_t key[32], bool recovery)
{
	uint8_t ad[CONTEXT_BYTES], verified[32];
	uint8_t *nonce = recovery ? store->recovery_nonce : store->pass_nonce;
	bool result = false;

	if (getentropy(nonce, 24) != 0)
		goto done;
	context(ad, store, recovery ? RECOVERY_ROLE : PASS_ROLE);
	crypto_aead_lock(recovery ? store->recovery_sealed : store->pass_sealed,
		recovery ? store->recovery_tag : store->pass_tag, key, nonce,
		ad, sizeof(ad), data, 32);
	result = open_binding(verified, store, key, recovery) &&
		crypto_verify32(data, verified) == 0;
done:
	crypto_wipe(ad, sizeof(ad));
	crypto_wipe(verified, sizeof(verified));
	return result;
}

bool mono_apply(struct mono_store *store, const struct mono_request *request,
	void *matrix, size_t matrix_size)
{
	struct mono_store candidate = {0};
	uint8_t data[32] = {0}, key[32] = {0};
	bool result = false;

	if (!store || !matrix || (uintptr_t)matrix % _Alignof(uint64_t) ||
		matrix_size < MONO_MATRIX_BYTES ||
		!valid_request(request))
		goto done;
	if (request->op == MONO_SETUP)
	{
		if (!blank_store(store))
			goto done;
		candidate.version = FORMAT_VERSION;
		candidate.suite = SUITE;
		candidate.consumer = request->consumer;
		candidate.store = request->store;
		candidate.initialized = true;
		candidate.enrolled = request->enrolled;
		if (getentropy(data, sizeof(data)) != 0)
			goto done;
	}
	else
	{
		if (!valid_store(store) || request->consumer != store->consumer ||
			request->store != store->store)
			goto done;
		if (request->op == MONO_RECOVER)
		{
			if (!store->enrolled ||
				!open_binding(data, store, request->recovery, true))
				goto done;
		}
		else
		{
			derive(key, request->current, request->current_len,
				store->salt, matrix);
			if (!open_binding(data, store, key, false))
				goto done;
		}
		if (request->op == MONO_UNLOCK)
		{
			memcpy(store->active_key, data, sizeof(data));
			store->unlocked = true;
			result = true;
			goto done;
		}
		candidate = *store;
		crypto_wipe(candidate.active_key, sizeof(candidate.active_key));
		candidate.unlocked = false;
	}
	if (getentropy(candidate.salt, sizeof(candidate.salt)) != 0)
		goto done;
	derive(key, request->replacement, request->replacement_len,
		candidate.salt, matrix);
	if (!seal_binding(&candidate, data, key, false))
		goto done;
	if (request->op == MONO_SETUP && candidate.enrolled &&
		!seal_binding(&candidate, data, request->recovery, true))
		goto done;
	*store = candidate;
	result = true;
done:
	crypto_wipe(data, sizeof(data));
	crypto_wipe(key, sizeof(key));
	crypto_wipe(&candidate, sizeof(candidate));
	if (matrix && matrix_size >= MONO_MATRIX_BYTES)
		crypto_wipe(matrix, MONO_MATRIX_BYTES);
	return result;
}

bool mono_open(const struct mono_store *store)
{
	return valid_store(store) && store->unlocked;
}

void mono_relock(struct mono_store *store)
{
	if (!store)
		return;
	crypto_wipe(store->active_key, sizeof(store->active_key));
	store->unlocked = false;
}

static const uint8_t marker_text[] = "KEYSTORE-01 synthetic continuity";
_Static_assert(sizeof(marker_text) - 1 == 32, "synthetic marker length");

bool mono_mark(const struct mono_store *store, struct mono_marker *marker)
{
	struct mono_marker candidate = {0};
	uint8_t ad[CONTEXT_BYTES];
	bool result = false;

	if (!mono_open(store) || !marker ||
		getentropy(candidate.nonce, sizeof(candidate.nonce)) != 0)
		goto done;
	context(ad, store, MARKER_ROLE);
	crypto_aead_lock(candidate.sealed, candidate.tag, store->active_key,
		candidate.nonce, ad, sizeof(ad), marker_text,
		sizeof(marker_text) - 1);
	*marker = candidate;
	result = true;
done:
	crypto_wipe(ad, sizeof(ad));
	crypto_wipe(&candidate, sizeof(candidate));
	return result;
}

bool mono_matches(const struct mono_store *store,
	const struct mono_marker *marker)
{
	uint8_t ad[CONTEXT_BYTES], plain[32];
	bool result = false;

	if (!mono_open(store) || !marker)
		goto done;
	context(ad, store, MARKER_ROLE);
	result = crypto_aead_unlock(plain, marker->tag, store->active_key,
		marker->nonce, ad, sizeof(ad), marker->sealed, sizeof(plain)) == 0 &&
		crypto_verify32(plain, marker_text) == 0;
done:
	crypto_wipe(ad, sizeof(ad));
	crypto_wipe(plain, sizeof(plain));
	return result;
}
