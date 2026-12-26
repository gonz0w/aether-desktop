/* This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2 of the License, or
 * (at your option) any later version.
 */
#include "config.h"
#include <stdbool.h>
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "lua.h"
#include "lauxlib.h"
#include "workload.h"

enum { allocation_limit = 256 * 1024 };

struct budget
{
	size_t live;
	size_t peak;
	unsigned int denials;
	unsigned int hook_calls;
	bool invalid;
	bool system_failure;
};

static void *allocate(void *context, void *prior, size_t old, size_t size)
{
	struct budget *budget = context;
	void *replacement;

	/* Lua supplies a type tag as old when no previous block exists. */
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
		budget->denials++;
		return NULL;
	}
	replacement = realloc(prior, size);
	if (!replacement)
	{
		budget->system_failure = true;
		return NULL;
	}
	budget->live = budget->live - old + size;
	if (budget->live > budget->peak)
		budget->peak = budget->live;
	return replacement;
}

static bool matches_string(lua_State *state, int index, const char *expected)
{
	size_t length = 0;
	const char *value;

	if (lua_type(state, index) != LUA_TSTRING)
		return false;
	value = lua_tolstring(state, index, &length);
	return value && length == strlen(expected) &&
		memcmp(value, expected, length) == 0;
}

static void instruction_limit(lua_State *state, lua_Debug *record)
{
	void *context = NULL;
	struct budget *budget;

	(void)record;
	(void)lua_getallocf(state, &context);
	budget = context;
	budget->hook_calls++;
	lua_pushliteral(state, "instruction budget exceeded");
	(void)lua_error(state);
}

static int run_mode(lua_State *state, const char *mode)
{
	/* The compiled chunk at slot one survives each protected invocation. */
	lua_pushvalue(state, 1);
	lua_pushstring(state, mode);
	return lua_pcall(state, 1, 1, 0);
}

static bool recover_state(lua_State *state)
{
	if (lua_gettop(state) != 1 || !lua_isfunction(state, 1) ||
		run_mode(state, "recover") != LUA_OK ||
		lua_gettop(state) != 2 ||
		!matches_string(state, 2, "9007199254740993"))
		return false;
	lua_settop(state, 1);
	return true;
}

static bool checkpoint(const char *message)
{
	if (puts(message) == EOF || fflush(stdout) != 0)
		return false;
	return getchar() == '\n';
}

int main(void)
{
	struct budget budget = {0};
	lua_State *state = lua_newstate(allocate, &budget, 0);
	int status;
	int result = 1;

	if (!state)
		return result;
	if (luaL_loadbufferx(state, workload, sizeof(workload) - 1,
		"budget", "t") != LUA_OK ||
		lua_gettop(state) != 1 || !lua_isfunction(state, 1) ||
		budget.denials != 0 || !checkpoint("ready"))
		goto out;
	lua_sethook(state, instruction_limit, LUA_MASKCOUNT, 1000);
	status = run_mode(state, "cpu");
	lua_sethook(state, NULL, 0, 0);
	if (status != LUA_ERRRUN || lua_gettop(state) != 2 ||
		!matches_string(state, 2, "instruction budget exceeded") ||
		budget.hook_calls != 1 || budget.denials != 0)
		goto out;
	lua_settop(state, 1);
	if (!recover_state(state))
		goto out;
	status = run_mode(state, "memory");
	if (status != LUA_ERRMEM || lua_gettop(state) != 2 ||
		budget.denials == 0 || budget.peak > allocation_limit ||
		!checkpoint("denied"))
		goto out;
	lua_settop(state, 1);
	/* Retire the failed callback's unreachable table within the same cap. */
	(void)lua_gc(state, LUA_GCCOLLECT);
	if (!recover_state(state))
		goto out;
	lua_settop(state, 0);
	if (lua_gettop(state) == 0)
		result = 0;
out:
	lua_close(state);
	if (budget.live != 0 || budget.invalid || budget.system_failure)
		result = 1;
	if (result == 0 && puts("ok:cpu:denied:recovered") == EOF)
		result = 1;
	return result;
}
