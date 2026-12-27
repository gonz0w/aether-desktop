-- This program is free software under the GNU General Public License,
-- version 2 or (at your option) any later version.
local palette, appearance = ...
if appearance == "dark" then
    return "ink"
elseif appearance == "light" then
    return "dune"
end
return palette
