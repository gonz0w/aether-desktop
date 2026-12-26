//go:build officiallua

/* This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2 of the License, or
 * (at your option) any later version.
 */
#include "config.h"
#include <limits.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdlib.h>
#include <string.h>

#include "lua.h"
#include "lauxlib.h"
#include "official.h"

enum { allocation_limit = 256 * 1024 };

struct budget
{
	size_t live;
	int exit_code;
	bool denied;
	bool invalid;
	bool failed;
};

struct palette_input
{
	const char *source;
	size_t length;
	const char *palette;
	const char *appearance;
};

static void *allocate(void *context, void *prior, size_t old, size_t size)
{
	struct budget *budget = context;
	void *replacement;

	/* A null block carries a Lua type tag in old, not an allocation size. */
	if (!prior)
		old = 0;
	if (old > budget->live || budget->live > allocation_limit)
	{
		budget->invalid = true;
		return NULL;
	}
	if (size == 0)
	{
		free(prior);
		budget->live -= old;
		return NULL;
	}
	if (size > old && size - old > allocation_limit - budget->live)
	{
		budget->denied = true;
		return NULL;
	}
	replacement = realloc(prior, size);
	if (!replacement)
	{
		budget->failed = true;
		return NULL;
	}
	budget->live = budget->live - old + size;
	return replacement;
}

static void instruction_limit(lua_State *state, lua_Debug *record)
{
	void *context = NULL;
	struct budget *budget;

	(void)record;
	(void)lua_getallocf(state, &context);
	budget = context;
	/* Lua error handlers cannot turn exhaustion into a successful reply. */
	_Exit(budget->exit_code);
}

static int evaluate_source(lua_State *state)
{
	const struct palette_input *input = lua_touserdata(state, 1);

	if (luaL_loadbufferx(state, input->source, input->length,
		"palette", "t") != LUA_OK)
		return lua_error(state);
	/* The outer protected call covers string allocation as well as execution. */
	lua_pushstring(state, input->palette);
	lua_pushstring(state, input->appearance);
	if (lua_pcall(state, 2, 1, 0) != LUA_OK)
		return lua_error(state);
	return 1;
}

int palette_evaluate(const char *source, size_t length, const char *palette,
	const char *appearance, int instructions, int budget_exit,
	char *out, size_t capacity)
{
	struct budget budget = {.exit_code = budget_exit};
	struct palette_input input = {source, length, palette, appearance};
	lua_State *state;
	const char *value;
	size_t bytes = 0;
	int result = -1;

	if (!source || length == 0 || !palette || !appearance || !out ||
		capacity == 0 || instructions <= 0 || budget_exit <= 0 ||
		budget_exit > 255)
		return result;
	state = lua_newstate(allocate, &budget, 0);
	if (!state)
		return result;
	/* Fresh states have stack room for these two nonallocating pushes. */
	lua_pushcfunction(state, evaluate_source);
	lua_pushlightuserdata(state, &input);
	lua_sethook(state, instruction_limit, LUA_MASKCOUNT, instructions);
	if (lua_pcall(state, 1, 1, 0) != LUA_OK || lua_gettop(state) != 1 ||
		lua_type(state, 1) != LUA_TSTRING || budget.denied ||
		budget.invalid || budget.failed)
		goto out;
	value = lua_tolstring(state, 1, &bytes);
	if (!value || bytes == 0 || bytes > capacity || bytes > INT_MAX)
		goto out;
	memcpy(out, value, bytes);
	result = (int)bytes;
out:
	lua_close(state);
	if (budget.live != 0 || budget.denied || budget.invalid || budget.failed)
		result = -1;
	return result;
}
