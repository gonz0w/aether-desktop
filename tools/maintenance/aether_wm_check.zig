// This program is free software; you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation; either version 2, or any later version.
const std = @import("std");
const loader = @import("native_elf.zig");
const launch = @import("native_launch.zig");
const roles = @import("arch/x86_64/native_fs_roles.zig");

// See AETHER-PACKAGING.md for the unchanged kernel sources and image inputs.
// Run with host Zig only; this checker never transfers control to an ELF entry.
fn inspect(init: std.process.Init, name: []const u8) !void {
    // Read at run time so a cached checker cannot measure a previous build.
    const bytes = try std.Io.Dir.cwd().readFileAlloc(init.io, name, init.gpa, .limited(loader.large_limits.file_bytes));
    defer init.gpa.free(bytes);
    // The diagnostic ceiling does not grant application admission.
    const image = loader.parseWithLimits(bytes, loader.large_limits) catch |err| {
        std.debug.print("{s} bytes={d} diagnostic_parse=rejected ({s}); " ++
            "budgets unavailable, check layout including low address\n", .{
            name, bytes.len, @errorName(err),
        });
        return err;
    };
    var pages: usize = 16;
    var end: usize = 0;
    var low_address_valid = true;
    std.debug.print("{s} bytes={d} entry=0x{x}\n", .{
        name, bytes.len, image.entry,
    });
    for (image.segments[0..image.count], 0..) |segment, index| {
        const segment_pages =
            (segment.address % 4096 + segment.memsz + 4095) / 4096;
        pages += segment_pages;
        end = @max(end, segment.address + segment.memsz);
        low_address_valid = low_address_valid and
            segment.address >= loader.application_low;
        std.debug.print("  PT_LOAD[{d}] address=0x{x} offset=0x{x} " ++
            "filesz={d} memsz={d} flags=0x{x} pages={d}\n", .{
            index,         segment.address, segment.offset, segment.filesz,
            segment.memsz, segment.flags,   segment_pages,
        });
    }
    const exclusive_end = (end + 4095) & ~@as(usize, 4095);
    try launch.layout(&image);
    if (try launch.backingPages(&image) != pages) return error.PageMismatch;
    std.debug.print("  layout=accepted slot_pages={d} fits_slot={}\n", .{
        roles.application_pages, pages <= roles.application_pages,
    });
    const ordinary = if (loader.parse(bytes)) |_| true else |_| false;
    const application = if (loader.parseApplication(bytes)) |_| true else |_| false;
    const window = if (loader.applicationWindow(&image)) |_| true else |_| false;
    std.debug.print("  pages={d} (includes 16 allowance) " ++
        "minimum_file_bytes={d} minimum_pages={d} " ++
        "minimum_exclusive_page_aligned_end=0x{x} low_address_valid={}\n", .{
        pages, bytes.len, pages, exclusive_end, low_address_valid,
    });
    std.debug.print("  ordinary={} application={} current_window={} " ++
        "(low=0x{x} end=0x{x})\n", .{
        ordinary,               application,            window,
        loader.application_low, loader.application_end,
    });

    // Hold the other budget exact so each refusal isolates one boundary.
    const exact = loader.Limits{ .file_bytes = bytes.len, .pages = pages };
    _ = try loader.parseWithLimits(bytes, exact);
    if (loader.parseWithLimits(bytes, .{
        .file_bytes = bytes.len - 1,
        .pages = pages,
    })) |_| return error.OneFewerByteAccepted else |_| {}
    if (loader.parseWithLimits(bytes, .{
        .file_bytes = bytes.len,
        .pages = pages - 1,
    })) |_| return error.OneFewerPageAccepted else |_| {}
    std.debug.print("  exact_budgets=accepted one_fewer_byte=rejected " ++
        "one_fewer_page=rejected\n", .{});

    // Proposed desktop profile, checked independently of current admission.
    _ = try loader.parseWithLimits(bytes, .{
        .file_bytes = 5 * 1024 * 1024,
        .pages = 1280,
    });
    if (!low_address_valid or exclusive_end > 0x800000)
        return error.OutsideProposedWindow;
    std.debug.print("  proposed_file_pages_window=fit\n", .{});
}

// Check the capacity of the existing packed format with representative
// paths and descriptors. Its closed package selector grants no desktop exec.
fn packedProbe(argv: []const []const u8) !void {
    const env = [_][]const u8{ "DISPLAY=:0", "FVWM_USERDIR=/tmp/f", "FVWMMFL_SOCKET_PATH=/tmp/f" };
    var raw = [_]u8{0} ** launch.query_record_size;
    raw[0] = @intCast(argv.len);
    raw[2] = env.len;
    raw[6] = 1;
    var used: u16 = 0;
    for ([_][]const []const u8{ argv, &env }, 0..) |strings, group| {
        for (strings, 0..) |value, i| {
            const offset = 16 + (group * 20 + i) * 2;
            std.mem.writeInt(u16, raw[offset..][0..2], used, .little);
            @memcpy(raw[128 + used ..][0..value.len], value);
            used += @intCast(value.len + 1);
        }
    }
    std.mem.writeInt(u16, raw[4..6], used, .little);
    const parsed = try launch.queryArguments(&raw);
    std.debug.print("packed {s} argc={d} envc={d} used={d} accepted\n", .{
        argv[0], parsed.argc, parsed.envc, parsed.used,
    });
}

pub fn main(init: std.process.Init) !void {
    try inspect(init, "fvwm3");
    try inspect(init, "FvwmMFL");
    // Even the minimal module argv constructed by fvwm/module_list.c
    // contains six entries. Keep their contents empty to isolate the count.
    var raw = [_]u8{0} ** launch.record_size;
    raw[0] = 4;
    _ = try launch.arguments(&raw);
    raw[0] = 6;
    if (launch.arguments(&raw)) |_| return error.RecheckModuleArgv else |_| {}
    std.debug.print("launch_record argc=4 accepted argc=6 rejected\n", .{});
    const modules = "/usr/local/libexec/fvwm3/1.1.6";
    try packedProbe(&.{ "/usr/local/bin/fvwm3", "-d", ":0", "-c", "ModulePath " ++ modules, "-c", "AddToFunc StartFunction I Module FvwmMFL" });
    try packedProbe(&.{ modules ++ "/FvwmMFL", "4", "5", "none", "0x0", "0x0" });
}
