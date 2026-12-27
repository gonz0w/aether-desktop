-- This program is free software under the GNU General Public License,
-- version 2 or (at your option) any later version.
local mode = ...
if mode == "cpu" then
    local n = 0
    for i = 1, 100000 do n = n + i end
    return n
elseif mode == "memory" then
    local entries = {}
    for i = 1, 131072 do entries[i] = i end
    return entries
elseif mode == "recover" then
    return "9007199254740993"
end
