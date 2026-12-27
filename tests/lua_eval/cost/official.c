/* This program is free software; you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation; either version 2 of the License, or
 * (at your option) any later version.
 */
#include "config.h"
#include <stdbool.h>
#include <stddef.h>
#include <stdio.h>
#include <string.h>

#include "lua.h"
#include "lauxlib.h"
#include "workload.h"

static bool invoke(lua_State *state, const char *appearance,
	const char *expected)
{
	const char *value;
	size_t length = 0;

	if (lua_gettop(state) != 1 || !lua_isfunction(state, 1))
		return false;
	/* Preserve the compiled chunk below the protected callback frame. */
	lua_pushvalue(state, 1);
	lua_pushliteral(state, "grove");
	lua_pushstring(state, appearance);
	if (lua_pcall(state, 2, 1, 0) != LUA_OK ||
		lua_gettop(state) != 2 || lua_type(state, 2) != LUA_TSTRING)
		return false;
	value = lua_tolstring(state, 2, &length);
	if (!value || length != strlen(expected) ||
		memcmp(value, expected, length) != 0)
		return false;
	lua_pop(state, 1);
	return lua_gettop(state) == 1 && lua_isfunction(state, 1);
}

static bool checkpoint(const char *message)
{
	if (puts(message) == EOF || fflush(stdout) != 0)
		return false;
	return getchar() == '\n';
}

int main(void)
{
	static const char *const appearances[] = {"dark", "light", "auto"};
	static const char *const palettes[] = {"ink", "dune", "grove"};
	lua_State *state = luaL_newstate();
	int result = 1;

	if (!state)
		return result;
	if (luaL_loadbufferx(state, workload, sizeof(workload) - 1,
		"palette-cost", "t") != LUA_OK ||
		!invoke(state, "dark", "ink") || !checkpoint("ready"))
		goto out;
	for (unsigned int i = 0; i < 10000; i++)
		if (!invoke(state, appearances[i % 3], palettes[i % 3]))
			goto out;
	if (checkpoint("done"))
		result = 0;
out:
	lua_close(state);
	return result;
}
