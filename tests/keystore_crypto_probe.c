/* This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2 of the License, or
 * (at your option) any later version.
 */
#include "config.h"
#include <stdbool.h>
#include <stdio.h>
#include <string.h>
#include <sodium.h>

/* Public fixed fixture only. These deterministic values must never be used
 * for real storage. This probe checks interoperability and API refusal,
 * without qualifying protected input, allocation, wiping or key custody. */
enum { KEY_BYTES = 32, NONCE_BYTES = 24, WRAPPED_BYTES = 48 };

static bool unwrap_matches(const unsigned char *wrapped, size_t length,
	const unsigned char *ad, size_t ad_length, const unsigned char *nonce,
	const unsigned char *key, const unsigned char *expected)
{
	unsigned char plain[KEY_BYTES];
	unsigned long long plain_length = 0;
	bool matches;
	int status;

	status = crypto_aead_xchacha20poly1305_ietf_decrypt(plain,
		&plain_length, NULL, wrapped, length, ad, ad_length, nonce, key);
	matches = status == 0 && plain_length == sizeof(plain) &&
		sodium_memcmp(plain, expected, sizeof(plain)) == 0;
	sodium_memzero(plain, sizeof(plain));
	return matches;
}

static bool rejects(const unsigned char *wrapped, size_t length,
	const unsigned char *ad, size_t ad_length, const unsigned char *nonce,
	const unsigned char *key)
{
	unsigned char plain[KEY_BYTES];
	unsigned long long plain_length = 0;
	int status;

	status = crypto_aead_xchacha20poly1305_ietf_decrypt(plain,
		&plain_length, NULL, wrapped, length, ad, ad_length, nonce, key);
	sodium_memzero(plain, sizeof(plain));
	return status == -1;
}

int main(void)
{
	static const unsigned char password[] =
		"FVWM-X public keystore probe only";
	static const unsigned char ad[] =
		"KEYSTORE-01|v=1|consumer=clipboard|store=7|purpose=passphrase|"
		"argon2id=19,t=2,m=65536,p=1";
	static const unsigned char recovery_ad[] =
		"KEYSTORE-01|v=1|consumer=clipboard|store=7|purpose=recovery";
	unsigned char salt[16], nonce[NONCE_BYTES], data[KEY_BYTES];
	unsigned char key[KEY_BYTES], wrong_key[KEY_BYTES];
	unsigned char recovery_key[KEY_BYTES], recovery_nonce[NONCE_BYTES];
	unsigned char wrapped[WRAPPED_BYTES], changed[WRAPPED_BYTES];
	unsigned char recovered[WRAPPED_BYTES], wrong_ad[sizeof(ad)];
	unsigned long long length = 0;
	const char *stage = "initialize";
	int result = 1;
	size_t i;

	if (sodium_init() < 0)
		goto done;
	for (i = 0; i < sizeof(salt); i++)
		salt[i] = (unsigned char)i;
	for (i = 0; i < sizeof(nonce); i++)
	{
		nonce[i] = (unsigned char)(16 + i);
		recovery_nonce[i] = (unsigned char)(48 + i);
	}
	for (i = 0; i < sizeof(data); i++)
	{
		data[i] = (unsigned char)(64 + i);
		recovery_key[i] = (unsigned char)(128 + i);
	}
	stage = "derive";
	if (crypto_pwhash_argon2id(key, sizeof(key), (const char *)password,
		sizeof(password) - 1, salt, 2, 64U * 1024U * 1024U,
		crypto_pwhash_argon2id_ALG_ARGON2ID13) != 0)
		goto done;
	stage = "wrap";
	if (crypto_aead_xchacha20poly1305_ietf_encrypt(wrapped, &length,
		data, sizeof(data), ad, sizeof(ad) - 1, NULL, nonce, key) != 0 ||
		length != sizeof(wrapped))
		goto done;
	stage = "roundtrip";
	if (!unwrap_matches(wrapped, sizeof(wrapped), ad, sizeof(ad) - 1,
		nonce, key, data))
		goto done;
	memcpy(wrong_key, key, sizeof(key));
	wrong_key[0] ^= 1;
	stage = "wrong-key";
	if (!rejects(wrapped, sizeof(wrapped), ad, sizeof(ad) - 1,
		nonce, wrong_key))
		goto done;
	memcpy(wrong_ad, ad, sizeof(ad));
	wrong_ad[0] ^= 1;
	stage = "wrong-ad";
	if (!rejects(wrapped, sizeof(wrapped), wrong_ad, sizeof(ad) - 1,
		nonce, key))
		goto done;
	memcpy(changed, wrapped, sizeof(wrapped));
	changed[sizeof(changed) - 1] ^= 1;
	stage = "tag";
	if (!rejects(changed, sizeof(changed), ad, sizeof(ad) - 1,
		nonce, key))
		goto done;
	stage = "truncation";
	if (!rejects(wrapped, sizeof(wrapped) - 1, ad, sizeof(ad) - 1,
		nonce, key) ||
		!rejects(wrapped, 15, ad, sizeof(ad) - 1, nonce, key))
		goto done;
	stage = "recovery";
	if (crypto_aead_xchacha20poly1305_ietf_encrypt(recovered, &length,
		data, sizeof(data), recovery_ad, sizeof(recovery_ad) - 1,
		NULL, recovery_nonce, recovery_key) != 0 ||
		length != sizeof(recovered) ||
		!unwrap_matches(recovered, sizeof(recovered), recovery_ad,
			sizeof(recovery_ad) - 1, recovery_nonce, recovery_key, data) ||
		!rejects(recovered, sizeof(recovered), ad, sizeof(ad) - 1,
			recovery_nonce, recovery_key))
		goto done;
	printf("wrapped=");
	for (i = 0; i < sizeof(wrapped); i++)
		printf("%02x", (unsigned int)wrapped[i]);
	if (printf(" controls=roundtrip,wrong-key,wrong-ad,tag,truncation,"
		"recovery\n") < 0 || fflush(stdout) != 0)
	{
		stage = "output";
		goto done;
	}
	result = 0;
done:
	sodium_memzero(key, sizeof(key));
	sodium_memzero(wrong_key, sizeof(wrong_key));
	sodium_memzero(recovery_key, sizeof(recovery_key));
	if (result != 0)
		fprintf(stderr, "FAIL %s\n", stage);
	return result;
}
