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
#include "lualib.h"
#include "workload.h"

struct host_state
{
	unsigned int attempts;
	unsigned int accepted;
};

static bool matches_string(lua_State *state, int index, const char *expected)
{
	size_t length = 0;
	const char *value;

	/* lua_tolstring also converts numbers. Require an actual string first. */
	if (lua_type(state, index) != LUA_TSTRING)
		return false;
	value = lua_tolstring(state, index, &length);
	return value && length == strlen(expected) &&
		memcmp(value, expected, length) == 0;
}

static int offer(lua_State *state)
{
	struct host_state *host = lua_touserdata(state, lua_upvalueindex(1));
	bool accepted = false;

	if (host)
	{
		if (host->attempts < 3 && lua_gettop(state) == 3 &&
			matches_string(state, 1, "18446744073709551615") &&
			matches_string(state, 2, "9007199254740993") &&
			matches_string(state, 3, "dark"))
		{
			host->accepted++;
			accepted = true;
		}
		host->attempts++;
	}
	lua_pushboolean(state, accepted);
	return 1;
}

int main(void)
{
	static const char malformed[] = "return (";
	struct host_state host = {0};
	lua_State *state = luaL_newstate();
	int result = 1;

	if (!state)
		return result;
	luaL_requiref(state, LUA_STRLIBNAME, luaopen_string, 1);
	lua_pop(state, 1);
	luaL_requiref(state, LUA_TABLIBNAME, luaopen_table, 1);
	lua_pop(state, 1);
	luaL_requiref(state, LUA_COLIBNAME, luaopen_coroutine, 1);
	lua_pop(state, 1);
	lua_pushlightuserdata(state, &host);
	lua_pushcclosure(state, offer, 1);
	lua_setglobal(state, "offer");
	if (lua_gettop(state) != 0)
		goto out;
	if (luaL_loadbufferx(state, malformed, sizeof(malformed) - 1,
		"malformed", "t") != LUA_ERRSYNTAX ||
		lua_gettop(state) != 1 || lua_type(state, 1) != LUA_TSTRING)
		goto out;
	lua_settop(state, 0);
	if (luaL_loadbufferx(state, workload, sizeof(workload) - 1,
		"settings-policy", "t") != LUA_OK ||
		lua_gettop(state) != 1 || !lua_isfunction(state, 1) ||
		host.attempts != 0 || host.accepted != 0)
		goto out;
	if (lua_getglobal(state, "initialized") != LUA_TNIL)
		goto out;
	lua_pop(state, 1);
	if (lua_pcall(state, 0, 1, 0) != LUA_OK ||
		lua_gettop(state) != 1 || !lua_isfunction(state, 1) ||
		host.attempts != 0 || host.accepted != 0)
		goto out;
	if (lua_getglobal(state, "initialized") != LUA_TBOOLEAN ||
		!lua_toboolean(state, -1))
		goto out;
	lua_pop(state, 1);
	/* Keep the callback below each call frame so an error can be retired. */
	lua_pushvalue(state, 1);
	lua_pushboolean(state, 1);
	if (lua_pcall(state, 1, 1, 0) != LUA_ERRRUN ||
		lua_gettop(state) != 2 || lua_type(state, 2) != LUA_TSTRING ||
		host.attempts != 0 || host.accepted != 0)
		goto out;
	lua_settop(state, 1);
	if (lua_gettop(state) != 1 || !lua_isfunction(state, 1))
		goto out;
	lua_pushvalue(state, 1);
	lua_pushboolean(state, 0);
	if (lua_pcall(state, 1, 1, 0) != LUA_OK ||
		lua_gettop(state) != 2 ||
		!matches_string(state, 2, "ok:coroutine") ||
		host.attempts != 4 || host.accepted != 1)
		goto out;
	lua_settop(state, 0);
	if (lua_gettop(state) == 0)
		result = 0;
out:
	lua_close(state);
	if (result == 0 && puts("ok:coroutine") == EOF)
		result = 1;
	return result;
}
