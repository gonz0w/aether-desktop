-- This program is free software under the GNU General Public License,
-- version 2 or (at your option) any later version.

-- Synthetic preferences only. No desktop state or external side effects.
initialized = true
return function(fail)
    if fail then
        local absent = nil
        absent()
    end
    if io or os or package or debug or require or load or dofile then
        return "unexpected library"
    end
    local event = {
        id = "18446744073709551615",
        generation = "9007199254740993",
        palette = "DARK"
    }
    local value = string.lower(event.palette)
    if offer(event.id, 9007199254740993, value) then return "numeric ID" end
    if offer(event.id, event.generation .. "\0", value) then return "suffix" end
    if not offer(event.id, event.generation, value) then return "lost ID" end
    if offer(event.id, event.generation, value) then return "over budget" end

    local support = "no-coroutine"
    if coroutine then
        local task = coroutine.create(function()
            coroutine.yield(event.id)
            return event.generation
        end)
        local first, id = coroutine.resume(task)
        local second, generation = coroutine.resume(task)
        if not first or not second or id ~= event.id or
            generation ~= event.generation or coroutine.status(task) ~= "dead" then
            return "resume failed"
        end
        support = "coroutine"
    end
    return table.concat({"ok", support}, ":")
end
