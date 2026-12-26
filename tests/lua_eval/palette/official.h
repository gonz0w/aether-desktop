#ifndef LUA_EVAL_PALETTE_OFFICIAL_H
#define LUA_EVAL_PALETTE_OFFICIAL_H

#include <stddef.h>

int palette_evaluate(const char *source, size_t length, const char *palette,
	const char *appearance, int instructions, int budget_exit,
	char *out, size_t capacity);

#endif
