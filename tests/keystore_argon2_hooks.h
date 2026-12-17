#ifndef KEYSTORE_ARGON2_HOOKS_H
#define KEYSTORE_ARGON2_HOOKS_H

#include <monocypher.h>

/* For the pinned, instrumented public test only. */
enum site { CONTEXT, WORD, INITIAL, AREA, TEMP, FINAL, MATRIX, SITE_COUNT };

void observe_zero(enum site which, const void *object, size_t bytes);
void observe_live(enum site which, const void *object, size_t bytes);
void observe_public_copy(const crypto_blake2b_ctx *ctx);
void observe_round(unsigned pass, const void *tmp, size_t bytes,
	const void *current);

#endif
