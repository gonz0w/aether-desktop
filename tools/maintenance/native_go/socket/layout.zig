// SPDX-License-Identifier: GPL-2.0-or-later
const std = @import("std");
const elf = @import("native_elf.zig");
const launch = @import("native_launch.zig");

test "stock desktop programs fit their individual slots" {
    const programs = .{ "fvwm3", "FvwmDesktop", "fvwm-desktop-worker" };
    const selected = if (@import("selection.zig").server) programs ++ .{"Xvfb"} else programs;
    inline for (selected) |name| {
        const allocator = std.testing.allocator;
        const data = try std.Io.Dir.cwd().readFileAlloc(
            std.testing.io,
            name,
            allocator,
            .limited(elf.desktop_limits.file_bytes),
        );
        defer allocator.free(data);
        const image = try elf.parseDesktop(data);
        try launch.layout(&image);
        const pages = try launch.backingPages(&image);
        try std.testing.expect(pages <= elf.desktop_limits.pages);
        std.debug.print("\n{s} entry=0x{x} pages={d}\n", .{ name, image.entry, pages });
    }
}
