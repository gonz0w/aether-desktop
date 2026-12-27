// This program is free software; you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation; either version 2, or any later version.
const std = @import("std");
const loader = @import("native_elf.zig");

// Run on the build host only. Never transfer control to an ELF entry.
fn inspect(comptime name: []const u8, required: bool) !void {
    const bytes = @embedFile(name);
    // Use the wider parser solely for measuring an oversized diagnostic.
    const image = try loader.parseWithLimits(bytes, loader.large_limits);
    var pages: usize = 16;
    var end: usize = 0;
    for (image.segments[0..image.count]) |segment| {
        pages += (segment.address % 4096 + segment.memsz + 4095) / 4096;
        end = @max(end, segment.address + segment.memsz);
    }
    const ordinary = if (loader.parse(bytes)) |_| true else |_| false;
    const application = if (loader.parseApplication(bytes)) |_| true else |_| false;
    std.debug.print("{s} bytes={d} pages={d} end=0x{x} ordinary={} application={}\n", .{
        name, bytes.len, pages, end, ordinary, application,
    });
    if (required and !application) return error.ApplicationRejected;
}

pub fn main() !void {
    try inspect("FvwmMFL", true);
    try inspect("x11.elf", true);
    try inspect("xt.elf", true);
    try inspect("xft.elf", true);
    try inspect("combined.elf", false);
}
