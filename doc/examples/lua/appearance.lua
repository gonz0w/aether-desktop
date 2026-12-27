-- This program is free software under the GNU General Public License,
-- version 2 or (at your option) any later version.

-- Edit the two choices. Keep the current palette in automatic mode.
local choices = {
    dark = "ink",
    light = "dune",
}

local palette, appearance = ...
return choices[appearance] or palette
