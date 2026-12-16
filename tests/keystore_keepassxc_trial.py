# This program is free software. You can redistribute it and/or modify it
# under the terms of the GNU General Public License, version 2 or later.
"""Public test record only. Run in a disposable guest with no desktop."""

import base64
import contextlib
import os
from pathlib import Path
import re
import select
import subprocess as sp
import sys
import tempfile
import time
import uuid


def require(condition, stage):
    if not condition:
        raise RuntimeError(stage)


def provision():
    # Import a public XML fixture through the provider's own CLI. Only the
    # inner group is exposed, with a single known nonsecret test marker.
    group = uuid.UUID(int=74)
    encoded = base64.b64encode(group.bytes).decode()
    Path("public.xml").write_text(f"""<KeePassFile>
<Meta><DatabaseName>FVWM74</DatabaseName><CustomData>
<Item><Key>FDO_SECRETS_EXPOSED_GROUP</Key><Value>{{{group}}}</Value></Item>
</CustomData></Meta>
<Root><Group><UUID>EjRWeJCrze8SNFZ4kKvN7w==</UUID><Name>Root</Name>
<Group><UUID>{encoded}</UUID><Name>Trial</Name>
<Entry><UUID>EREREREREREREREREREREQ==</UUID>
<String><Key>Title</Key><Value>Test74</Value></String>
<String><Key>Password</Key><Value>FVWM-PUBLIC-74</Value></String>
</Entry></Group></Group></Root></KeePassFile>""")
    settings = Path("home/.config/keepassxc")
    settings.mkdir(parents=True)
    (settings / "keepassxc.ini").write_text("""[General]
ConfigVersion=2
UpdateCheckMessageShown=true
[GUI]
CheckForUpdates=false
[FdoSecrets]
Enabled=true
ConfirmAccessItem=true
ShowNotification=false
""")
    public_input = b"public-fixture-only-74\n"
    sp.run(["keepassxc-cli", "import", "-p", "public.xml", "fvwm74.kdbx"],
           input=public_input * 2, check=True, timeout=90)
    return public_input


def wait_for(check, process, seconds, stage):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        if process.poll() is not None:
            raise RuntimeError(f"{stage} exited with status {process.returncode}")
        if check():
            return
        time.sleep(0.2)
    raise RuntimeError(stage + " timeout")


def bus_owner():
    reply = sp.run(["dbus-send", "--session", "--print-reply",
                    "--dest=org.freedesktop.DBus", "/org/freedesktop/DBus",
                    "org.freedesktop.DBus.NameHasOwner",
                    "string:org.freedesktop.secrets"],
                   capture_output=True, timeout=5, check=True)
    return b"boolean true" in reply.stdout


@contextlib.contextmanager
def service(argv, **kwargs):
    proc = sp.Popen(argv, **kwargs)
    try:
        yield proc
    finally:
        if proc.poll() is None:
            proc.terminate()
        try:
            proc.wait(timeout=6)
        except sp.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=6)


def windows(provider, pattern):
    result = sp.run(["xdotool", "search", "--onlyvisible", "--all", "--pid",
                     str(provider.pid), "--name", pattern],
                    text=True, capture_output=True, timeout=5)
    require(result.returncode in (0, 1) and not result.stderr, "window query")
    return result.stdout.splitlines()


def read_line(client):
    require(select.select([client.stdout], [], [], 55)[0], "probe wait")
    line = client.stdout.readline(256).decode().strip()
    print(client.pid, line, flush=True)
    return line


@contextlib.contextmanager
def connection(binary, provider):
    env = {"FVWM_TEST_PROVIDER_PID": str(provider.pid)}
    with service([binary, "--private-keepassxc-test"], stdin=sp.PIPE,
                 stdout=sp.PIPE, bufsize=0, env=env) as client:
        ready = re.fullmatch(r"READY (:[0-9.]+) (:[0-9.]+)", read_line(client))
        require(ready, "client startup")
        yield client, ready.groups()
        client.stdin.close()
        require(client.wait(timeout=10) == 0, "client shutdown")


def request(client, provider, serial, key):
    pattern = "KeePassXC.*Access Request"
    require(not windows(provider, pattern), "old dialog")
    client.stdin.write(b"request\n")
    require(read_line(client) == f"REQUEST {serial}", "wrong request")
    end = time.monotonic() + 50
    prompted = False
    while not select.select([client.stdout], [], [], 0.1)[0]:
        require(time.monotonic() < end and provider.poll() is None, "reply")
        matches = windows(provider, pattern)
        if not matches:
            continue
        require(len(matches) == 1 and not prompted, "unexpected dialog")
        require(key in ("Return", "Escape"), "unexpected key")
        print(client.pid, "dialog", serial, key, flush=True)
        sp.run(["xdotool", "windowfocus", "--sync", matches[0],
                "key", "--clearmodifiers", key], check=True, timeout=5)
        prompted = True
        wait_for(lambda: not windows(provider, pattern), provider, 8, "dismiss")
    result = read_line(client)
    require(result in (f"RESULT {serial} approved", f"RESULT {serial} denied"),
            "invalid response")
    return prompted, result.endswith(" approved")


def exercise(binary, provider):
    with connection(binary, provider) as (first, names):
        prompted, granted = request(first, provider, 1, "Return")
        if not prompted or not granted:
            return "initial-approval-unproven"
        with connection(binary, provider) as (second, other):
            require(names[0] != other[0] and names[1] == other[1], "owner")
            prompted, allowed = request(second, provider, 1, "Escape")
            if allowed or not prompted:
                return "separate-prompt-and-refusal-unproven"
        # Model a local lock/unlock. Do not lock the user's other collections,
        # restart a client or replace its bus or Secret Service session.
        granted = False
        print("local grant revoked, provider and client retained", flush=True)
        prompted, granted = request(first, provider, 2, "Return")
        if granted and not prompted:
            return "rejected-cached-access"
        if not prompted or not granted:
            return "reauthorization-unproven"
        return "fresh-dialog-observed"


def trial(binary):
    public_input = provision()
    display = ":1074"
    lock = Path("/tmp/.X1074-lock")
    require(not lock.exists() and not Path("/tmp/.X11-unix/X1074").exists(),
            "display busy")
    with contextlib.ExitStack() as stack:
        server = stack.enter_context(service(
            ["Xvfb", display, "-nolisten", "tcp", "-screen", "0",
             "1024x768x24", "-noreset"]))
        os.environ["DISPLAY"] = display
        wait_for(lambda: lock.exists() and lock.read_text().strip() ==
                 str(server.pid) and Path("/tmp/.X11-unix/X1074").is_socket(),
                 server, 30, "Xvfb")
        address = "unix:path=" + str(Path.cwd() / "home/trial.sock")
        Path("bus.conf").write_text(f"""<busconfig>
<type>session</type><listen>{address}</listen><auth>EXTERNAL</auth>
<policy context="default"><allow user="*"/><allow own="*"/>
<allow send_destination="*"/><allow receive_sender="*"/></policy>
</busconfig>""")
        daemon = stack.enter_context(service(
            ["dbus-daemon", "--config-file=bus.conf", "--nofork"]))
        os.environ["DBUS_SESSION_BUS_ADDRESS"] = address
        wait_for(lambda: Path("home/trial.sock").is_socket(), daemon, 15, "bus")
        require(not bus_owner(), "existing provider")
        provider = stack.enter_context(service(
            ["keepassxc", "--pw-stdin", "fvwm74.kdbx"], stdin=sp.PIPE))
        provider.stdin.write(public_input)
        provider.stdin.close()
        print("provider", provider.pid, flush=True)
        wait_for(bus_owner, provider, 45, "Secret Service")
        wait_for(lambda: windows(provider, "^FVWM74 - KeePassXC"), provider,
                 55, "database")
        result = exercise(binary, provider)
        require(provider.poll() is None and bus_owner(), "provider lost")
        print("observation", result, flush=True)


def main():
    require(sys.argv[1:] == ["--disposable-guest"] and os.getuid() != 0 and
            os.getuid() == os.geteuid() and not sys.flags.optimize, "test only")
    require(not any(k in os.environ for k in
                    ("DISPLAY", "DBUS_SESSION_BUS_ADDRESS",
                     "DBUS_SYSTEM_BUS_ADDRESS", "XAUTHORITY")), "live session")
    binary = str(Path("probe").resolve(strict=True))
    os.umask(0o077)
    with tempfile.TemporaryDirectory(prefix="fv74-", dir=".") as tmp:
        original = Path.cwd()
        try:
            os.chdir(tmp)
            home = Path.cwd() / "home"
            home.mkdir()
            os.environ.clear()
            os.environ.update(PATH="/usr/local/bin:/usr/X11R6/bin:/usr/bin:/bin",
                              HOME=str(home), TMPDIR=str(home),
                              XDG_RUNTIME_DIR=str(home), LC_ALL="C",
                              QT_ACCESSIBILITY="0", QT_QPA_PLATFORM="xcb")
            trial(binary)
        finally:
            os.chdir(original)
    print("fixture removed", flush=True)


if __name__ == "__main__":
    main()
