// SPDX-License-Identifier: GPL-2.0-or-later
const elf = @import("native_elf.zig");
const launch = @import("native_launch.zig");

test "status worker fits supervised startup" {
    const image = try elf.parseWithLimits(@embedFile("worker"), .{});
    try launch.layout(&image);
    if (try launch.backingPages(&image) > 128) return error.InvalidLaunch;
}
