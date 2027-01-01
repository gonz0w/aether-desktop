#!/usr/bin/env python3
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2 of the License, or
# (at your option) any later version.
"""Check actual Script TextField shaping and the disabled legacy control."""
import argparse
import ctypes as C
from pathlib import Path
import shutil
import time

from geometry_transition_live import Client
from live_x_harness import HarnessRuntime, start_display_server, wait_for_predicate
from mfl_stream_live import Connection
from selection_live import Button, Event, Key
from script_text_list_live import XError
from text_evidence import attempt, scroll_columns, text_receipt
from theme_menu_live import capture


VALUES = ["אבג", "abc אבג xyz", "HEAD " + "abcdefghij " * 16 + "אבג TAIL",
          "Ae\u0301", "👩\u200d💻", "ABCDE"]
# Xlib uses the fixed alias for Latin and the matching Unicode face for
# Hebrew. The encoding hint controls Script's character indexing.
CORE_FONT = "fixed,-misc-fixed-medium-r-semicondensed--13-120-75-75-c-60-iso10646-1/UTF-8"


def check_core_cells(home, end, rows):
    """Reject byte-wise advances and repeated missing-glyph boxes."""
    if end - home != 3 * 6:
        raise ValueError("expected three six-pixel Hebrew cells")
    # The 6x13 core font has ascent 11. Stop before the caret at y=16.
    cells = {tuple(pixel for row in rows[5:16] for pixel in row[x:x+6])
             for x in range(home, end, 6)}
    if len(cells) != 3 or not all(any(cell) for cell in cells):
        raise ValueError("expected three distinct nonblank Hebrew cells")


def run(args):
    out = attempt(args.artifacts_dir.resolve())
    evidence = dict(shaped_expectations=args.shaping,
        font=args.font, locale=args.locale, operations=[], carets=[], captures=[],
        limits=dict(keys=256, width=800, height=600,
                    installed_or_physical_qualified=False))
    binaries = {"fvwm3": args.fvwm, "FvwmMFL": args.mfl, "FvwmScript": args.script}
    sources = ("tests/live_x/script_shaping_live.py",
               "modules/FvwmScript/Widgets/TextField.c",
               "modules/FvwmScript/Widgets/script_shaping.c")
    captures = {"selection-bcd.png", "long-home.png", "long-scrolled.png"}
    if args.shaping:
        captures.update({"rtl-left.png", "mixed-65361.png", "mixed-65363.png"})
    with text_receipt(out, evidence, binaries, "FvwmScript", sources, captures):
        exercise(args, out, evidence)
        if evidence["unexpected_x_errors"]:
            raise RuntimeError(f"unexpected X errors: {evidence['unexpected_x_errors']}")


def exercise(args, out, evidence):
    with HarnessRuntime(prefix="fvwm-script-shaping-") as runtime:
        connection = client = None
        try:
            # Resolve both module names only from the selected binaries.
            modules = runtime.root / "modules"
            modules.mkdir()
            for name, path in (("FvwmScript", args.script), ("FvwmMFL", args.mfl)):
                (modules / name).symlink_to(path.resolve(strict=True))
            _, display = start_display_server(runtime, "Xvfb",
                ["Xvfb", "-screen", "0", "800x600x24", "-noreset"],
                "xserver.log", time.monotonic() + 10)
            title = "ScriptShapingProbe"
            config = runtime.root / "config"
            config.write_text(f"ModulePath {modules}\n"
                "Style * TileCascadePlacement\n"
                f'*FvwmScript: KeyboardFocus "{title}"\n'
                "AddToFunc StartFunction I Module FvwmMFL\n")
            core = runtime.start("core", [str(args.fvwm), "-d", display,
                "-f", str(config)], "core.log", runtime.environment({
                    "FVWMMFL_SOCKET_PATH": str(runtime.root),
                    "LC_ALL": args.locale, "LANG": args.locale,
                    "XMODIFIERS": "@im=none"}))
            endpoint = runtime.root / f"fvwm_mfl_{display.replace(':', '_')}.sock"
            wait_for_predicate("Script shaping endpoint", endpoint.exists,
                time.monotonic() + 10, process=core)
            connection = Connection(endpoint)
            connection.record()
            connection.send(b"set echo\n")
            connection.echo("script-shaping-ready")
            client = Client(display)
            x, d = client.x, client.display
            ptr, win = C.c_void_p, C.c_ulong
            signatures = {
                "XFetchName": ([ptr, win, C.POINTER(ptr)], C.c_int),
                "XKeysymToKeycode": ([ptr, win], C.c_uint),
                "XSendEvent": ([ptr, win, C.c_int, C.c_long,
                    C.POINTER(Event)], C.c_int),
                "XWarpPointer": ([ptr, win, win, C.c_int, C.c_int,
                    C.c_uint, C.c_uint, C.c_int, C.c_int], C.c_int),
                "XGetImage": ([ptr, win, C.c_int, C.c_int, C.c_uint,
                    C.c_uint, win, C.c_int], ptr),
                "XGetPixel": ([ptr, C.c_int, C.c_int], win),
                "XDestroyImage": ([ptr], C.c_int),
                "XFetchBuffer": ([ptr, C.POINTER(C.c_int), C.c_int], ptr),
                "XClearArea": ([ptr, win, C.c_int, C.c_int, C.c_uint,
                    C.c_uint, C.c_int], C.c_int),
            }
            for name, (arguments, result) in signatures.items():
                getattr(x, name).argtypes = arguments
                getattr(x, name).restype = result

            scanning = False
            unexpected_errors = []
            error_callback = C.CFUNCTYPE(C.c_int, ptr, C.POINTER(XError))

            @error_callback
            def x_error(display, pointer):
                error = pointer.contents
                # A window may vanish after its parent was enumerated.
                if not (scanning and error.error_code == 3 and
                        error.request_code in (15, 20)):
                    unexpected_errors.append((error.error_code,
                        error.request_code, error.minor_code, error.resourceid))
                return 0

            x.XSetErrorHandler.argtypes = [error_callback]
            x.XSetErrorHandler.restype = ptr
            previous_error_handler = x.XSetErrorHandler(x_error)

            def children(window):
                root, parent, count = win(), win(), C.c_uint()
                items = C.POINTER(win)()
                valid = x.XQueryTree(d, window, C.byref(root), C.byref(parent),
                    C.byref(items), C.byref(count))
                assert valid or scanning, window
                try:
                    assert count.value <= 128
                    return list(items[:count.value]) if count.value else []
                finally:
                    if items:
                        x.XFree(items)

            def named():
                nonlocal scanning
                scanning = True
                try:
                    queue = [(client.root, 0)]
                    while queue:
                        window, depth = queue.pop()
                        value = ptr()
                        if x.XFetchName(d, window, C.byref(value)) and value:
                            try:
                                if C.string_at(value).decode("utf-8", "replace") == title:
                                    return window
                            finally:
                                x.XFree(value)
                        if depth < 5:
                            queue.extend((child, depth + 1) for child in children(window))
                    return None
                finally:
                    scanning = False

            report = runtime.root / "field-report"
            script = runtime.root / title
            cases = ""
            for index, value in enumerate(VALUES):
                cases += (f"{index + 10} :\nBegin\n ChangeTitle 1 {{{value}}}\n"
                    " ChangeValue 1 0\n ChangeMinValue 1 0\n"
                    " ChangeMaxValue 1 0\n"
                    f" WriteToFile $file {{case-{index + 10}}}\nEnd\n")
            cases += ("20 :\nBegin\n ChangeValue 1 5\n ChangeMinValue 1 5\n"
                " WriteToFile $file {case-20}\nEnd\n")
            cases += ("21 :\nBegin\n ChangeValue 1 2\n ChangeMinValue 1 2\n"
                " WriteToFile $file {case-21}\nEnd\n")
            # The report binding shares the X event stream with editing. A
            # module-pipe query alone can overtake pending synthetic X events.
            script.write_text(f"WindowTitle {{{title}}}\nWindowSize 360 90\n"
                f"Font \"{args.font}\"\nForeColor {{white}}\nBackColor {{black}}\n"
                "HilightColor {gray}\nShadowColor {gray}\nInit\nBegin\n"
                f" Set $file={{{report}}}\n Key F12 N 1 1 {{}}\n"
                " WriteToFile $file {ready}\nEnd\nWidget 1\nProperty\n"
                " Type TextField\n Position 10 10\n Size 320 40\n"
                " Title {seed}\n Value 0\nMain\nCase message of\n"
                "1 :\nBegin\n WriteToFile $file {state|} (GetTitle 1) {|} "
                "(GetValue 1) {|} (GetMinValue 1) {|} (GetMaxValue 1)\nEnd\n"
                + cases + "End\n")
            connection.send(("Module FvwmScript " + str(script) + "\n").encode())
            parent = wait_for_predicate("Script shaping window", named,
                time.monotonic() + 10, process=core)
            field = wait_for_predicate("Script TextField child", lambda:
                children(parent)[0] if len(children(parent)) == 1 else None,
                time.monotonic() + 5, process=core)
            key_count = 0

            def key(symbol, state=0):
                nonlocal key_count
                key_count += 1
                assert key_count <= evidence["limits"]["keys"]
                code = x.XKeysymToKeycode(d, symbol)
                assert code
                event = Event()
                event.key = Key(type=2, display=d, window=parent,
                    subwindow=field, root=client.root, keycode=code,
                    state=state, same_screen=1)
                assert x.XSendEvent(d, parent, 0, 1, C.byref(event))
                x.XSync(d, 0)

            def lines(prefix):
                return [line for line in report.read_bytes().splitlines()
                        if line.startswith(prefix)] if report.exists() else []

            def observe(label):
                before = len(lines(b"state|"))
                key(0xffc9)  # F12 acknowledges earlier editing through the same queue.
                wait_for_predicate("Script TextField report", lambda:
                    len(lines(b"state|")) == before + 1,
                    time.monotonic() + 5, process=core)
                parts = lines(b"state|")[-1].split(b"|")
                assert len(parts) == 5, parts
                result = (parts[1].decode("utf-8"), *map(int, parts[2:]))
                evidence["operations"].append(dict(label=label,
                    title_hex=parts[1].hex(), caret=result[1],
                    selection=result[2], legacy_scroll=result[3]))
                return result

            def command(number):
                observe("before-command")
                prefix = f"case-{number}".encode()
                before = len(lines(prefix))
                connection.send(f"SendToModule FvwmScript SendString 1 {number}\n".encode())
                wait_for_predicate("mutate Script TextField", lambda:
                    len(lines(prefix)) == before + 1,
                    time.monotonic() + 5, process=core)

            def reset(index):
                command(index + 10)
                assert observe("reset-%d" % index)[:3] == (VALUES[index], 0, 0)

            def raster():
                _, _, width, height = client.geometry(field)
                assert 0 < width <= 800 and 0 < height <= 600
                image = x.XGetImage(d, field, 0, 0, width, height, win(-1).value, 2)
                assert image
                try:
                    return [[x.XGetPixel(image, xx, yy) for xx in range(width)]
                            for yy in range(height)]
                finally:
                    x.XDestroyImage(image)

            def caret(label):
                # Match the complete foreground V below the text baseline,
                # without consulting font advances or candidate layout APIs.
                rows = raster()
                # A fixed-font A also contains this pattern. Require a unique
                # first marker, then stay on its row in this unchanged field.
                scan = ([evidence["carets"][0]["y"]] if evidence["carets"]
                        else range(5, len(rows) - 2))
                found = [(xx, yy) for yy in scan
                    for xx in range(2, len(rows[0]) - 2)
                    if all((rows[yy + dy][xx + dx] == 0xffffff) ==
                        (abs(dx) == dy) for dy in range(3)
                        for dx in range(-2, 3))]
                assert len(found) == 1, (label, found)
                xx, yy = found[0]
                evidence["carets"].append(dict(label=label, x=xx, y=yy))
                return xx, yy, rows

            def click(xx, button=1):
                x.XWarpPointer(d, 0, field, 0, 0, 0, 0, xx, 5)
                x.XSync(d, 0)
                px, py, _, _ = client.geometry(field)
                for kind, mask in ((4, 1 << 2), (5, 1 << 3)):
                    event = Event()
                    event.button = Button(type=kind, display=d, window=parent,
                        subwindow=field, root=client.root, x=px + xx, y=py + 5,
                        button=button, same_screen=1)
                    assert x.XSendEvent(d, parent, 0, mask, C.byref(event))
                x.XSync(d, 0)

            def screenshot(label, rows):
                path = out / (label + ".png")
                evidence["captures"].append(dict(name=path.name,
                    sha256=capture(path, rows)))

            reset(0)
            home, _, _ = caret("rtl-home")
            key(0xff51)
            position = 1 if args.shaping else 0
            assert observe("rtl-left")[:3] == (VALUES[0], position, position)
            if args.shaping:
                left, _, rows = caret("rtl-left")
                assert left < home
                screenshot("rtl-left", rows)
            key(0xff57)
            observe("rtl-end")
            end, _, rtl_rows = caret("rtl-end")
            if args.font == CORE_FONT:
                check_core_cells(home, end, rtl_rows)
            key(0xff53)
            position = 2 if args.shaping else 3
            assert observe("rtl-right")[:3] == (VALUES[0], position, position)
            if args.shaping:
                assert caret("rtl-right")[0] > end
                for symbol, expected in ((0xff51, 6), (0xff53, 7)):
                    reset(1)
                    command(20)
                    assert observe("mixed-position-five")[:3] == (VALUES[1], 5, 5)
                    before, _, _ = caret("mixed-before")
                    key(symbol)
                    assert observe("mixed-visual-arrow")[:3] == (
                        VALUES[1], expected, expected)
                    after, _, rows = caret("mixed-after")
                    assert after < before if symbol == 0xff51 else after > before
                    screenshot("mixed-%d" % symbol, rows)

            for index, wanted in ((3, "A" if args.shaping else "Ae"),
                                  (4, "" if args.shaping else "👩\u200d")):
                reset(index)
                key(0xff57)
                key(0xff08)
                result = observe("cluster-delete-%d" % index)
                assert result[:3] == (wanted, len(wanted), len(wanted)), result

            reset(3)
            key(0xff53)  # After the independent ASCII prefix A.
            assert observe("forward-delete-start")[:3] == (VALUES[3], 1, 1)
            key(0xffff)
            wanted = "A" if args.shaping else "A\u0301"
            assert observe("forward-delete-cluster")[:3] == (wanted, 1, 1)

            if args.shaping:
                reset(3)
                command(21)
                assert observe("script-interior")[:3] == (VALUES[3], 2, 2)
                key(0xff08)
                assert observe("interior-delete")[:3] == ("A", 1, 1)
            reset(5)
            key(0xff53)
            assert observe("selection-start")[:3] == ("ABCDE", 1, 1)
            left, _, _ = caret("selection-start")
            for _ in range(3):
                key(0xff53)
            assert observe("selection-end")[:3] == ("ABCDE", 4, 4)
            right, _, _ = caret("selection-end")
            if args.font == CORE_FONT:
                assert right - left == 18, "expected three six-pixel Latin cells"
            click(left)
            assert observe("selection-anchor")[:3] == ("ABCDE", 1, 1)
            click(right, button=3)
            selected = observe("selection-copy")
            assert selected[:3] == ("ABCDE", 1, 4), selected
            screenshot("selection-bcd", raster())
            length = C.c_int()
            cut = x.XFetchBuffer(d, C.byref(length), 0)
            assert cut
            try:
                assert C.string_at(cut, length.value) == b"BCD"
            finally:
                x.XFree(cut)
            key(ord("x"))
            assert observe("selection-replacement")[:3] == ("AxE", 2, 2)

            reset(2)
            home_x, _, initial = caret("long-home")
            screenshot("long-home", initial)
            key(0xff57)
            result = observe("long-end")
            assert result[:3] == (VALUES[2], len(VALUES[2]), len(VALUES[2]))
            edge, baseline, rows = caret("long-end")
            screenshot("long-scrolled", rows)
            evidence["scroll_changed_columns"] = scroll_columns(
                initial, rows, home_x, edge)
            if args.shaping:
                click(edge)
                assert observe("scrolled-pointer")[:3] == result[:3]
                assert caret("scrolled-pointer")[0] == edge
                x.XClearArea(d, field, edge, baseline, 1, 1, 1)
                x.XSync(d, 0)
                wait_for_predicate("Script caret repaint", lambda:
                    raster() == rows, time.monotonic() + 3, process=core)
                assert observe("expose-preserves-title")[:3] == result[:3]
            connection.echo("script-shaping-core-responsive")
            connection.send(b"KillModule FvwmScript\n")
            wait_for_predicate("Script shaping exit", lambda: named() is None,
                time.monotonic() + 5, process=core)
            x.XSync(d, 0)
            evidence["keys"] = key_count
        finally:
            if connection:
                connection.close()
            if client:
                client.close()
            if "previous_error_handler" in locals():
                x.XSetErrorHandler.argtypes = [ptr]
                x.XSetErrorHandler(previous_error_handler)
                evidence["unexpected_x_errors"] = unexpected_errors
            for path in runtime.root.iterdir():
                if path.is_file():
                    shutil.copy2(path, out / path.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("fvwm", "mfl", "script", "artifacts-dir"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--shaping", action="store_true")
    fonts = parser.add_mutually_exclusive_group()
    fonts.add_argument("--font", default="xft:DejaVu Sans:pixelsize=16")
    fonts.add_argument("--core-fallback", dest="font", action="store_const",
                       const=CORE_FONT, help="check the mixed 6x13 X11 font set")
    parser.add_argument("--locale", default="C.UTF-8")
    options = parser.parse_args()
    for name in ("fvwm", "mfl", "script", "artifacts_dir"):
        setattr(options, name, getattr(options, name).resolve())
    run(options)
