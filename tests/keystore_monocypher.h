#ifndef KEYSTORE_MONOCYPHER_H
#define KEYSTORE_MONOCYPHER_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

/* Internal fixture worker only. Callers supply protected, zero-initialized
 * state and disjoint protected input/workspace. No installed or public
 * interface. State is native memory and has no serialized representation. */
enum mono_op { MONO_SETUP, MONO_UNLOCK, MONO_CHANGE, MONO_RECOVER };
enum { MONO_MATRIX_BYTES = 64U * 1024U * 1024U };

struct mono_request {
	enum mono_op op;
	uint32_t consumer, store;
	size_t current_len, replacement_len, confirm_len;
	uint8_t current[1024], replacement[1024], confirm[1024], recovery[32];
	bool enrolled;
};

struct mono_store {
	uint32_t version, suite, consumer, store;
	uint8_t salt[16];
	uint8_t pass_nonce[24], pass_tag[16], pass_sealed[32];
	uint8_t recovery_nonce[24], recovery_tag[16], recovery_sealed[32];
	uint8_t active_key[32];
	bool initialized, enrolled, unlocked;
};

struct mono_marker {
	uint8_t nonce[24], tag[16], sealed[32];
};

bool mono_apply(struct mono_store *store, const struct mono_request *request,
	void *matrix, size_t matrix_size);
bool mono_open(const struct mono_store *store);
void mono_relock(struct mono_store *store);

/* Fixed synthetic record only. Proves key continuity without exporting keys. */
bool mono_mark(const struct mono_store *store, struct mono_marker *marker);
bool mono_matches(const struct mono_store *store,
	const struct mono_marker *marker);

#endif
