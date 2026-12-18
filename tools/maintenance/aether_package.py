#!/usr/bin/env python3
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2, or any later version.
"""Plan the first Aether Desktop package or inspect a stationary Meson stage."""
import argparse
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys

from common import ROOT, source_file
from docs import manual_manifest
from go_version import REQUIREMENT, supported_version
from source import file_identity, go_metadata

OPTIONS = {
    'prefix': '/usr/local', 'bindir': 'bin', 'libexecdir': 'libexec',
    'datadir': 'share', 'mandir': 'share/man', 'wrap_mode': 'nodownload',
    'auto_features': 'disabled', 'mandoc': True, 'htmldoc': False,
    'png': 'enabled', 'freetype': 'enabled', 'xcursor': 'enabled',
    'xrender': 'enabled', 'xfixes': 'enabled', 'session-dbus': 'disabled',
    'settings-portal': False, 'lucide-menu-icons': False,
    'png-security-backport': False, 'text-graphemes': 'disabled',
    'bidi': 'auto', 'iconv': 'auto', 'nls': 'auto', 'sm': 'auto',
    'svg': 'auto', 'xpm': 'auto',
}
# Meson CPU family, ELF e_machine and Go GOARCH use different vocabularies.
CPUS = {'x86_64': (62, 'amd64'), 'aarch64': (183, 'arm64')}
C_REQUIREMENTS = [
    'fontconfig', 'ice', 'libevent >=2.0', 'x11 with XKB', 'xft', 'xrandr >=1.5',
    'xt', 'xtrans', 'xext', 'libpng >=1.6.59', 'freetype2', 'xcursor', 'xrender',
    'xfixes',
]
GO_MODULE = 'github.com/fvwmorg/FvwmPrompt'


def plan():
    version = source_file(ROOT, '.current-version').read_text().strip()
    if not re.fullmatch(r'[0-9]+(?:\.[0-9]+)+', version):
        raise ValueError('invalid module version')
    prefix = OPTIONS['prefix']
    modules = f'libexec/fvwm3/{version}'
    data = 'share/fvwm3'
    files = {}

    def add(directory, kind, names):
        for name in names:
            path = f'{prefix}/{directory}/{name}'
            if path in files:
                raise ValueError(f'duplicate package member {path}')
            mode = '0755' if kind in ('go', 'c', 'perl', 'shell') else '0644'
            files[path] = {'mode': mode, 'kind': kind}

    add('bin', 'c', ['fvwm3', 'fvwm-root'])
    add(modules, 'c', [
        'FvwmAnimate', 'FvwmAuto', 'FvwmBacker', 'FvwmButtons', 'FvwmEvent',
        'FvwmForm', 'FvwmIconMan', 'FvwmIdent', 'FvwmMFL', 'FvwmPager',
        'FvwmPinboard', 'FvwmRearrange', 'FvwmScript', 'FvwmTray',
        'fvwm-clipboard-capture', 'fvwm-desktop-capture', 'fvwm-file-transfer',
        'fvwm-image-svg-worker', 'fvwm-native-settings', 'fvwm-session-bus',
        'fvwm-settings-portal', 'fvwm-startup-launch',
    ])
    for directory, name, cmd in [
            ('bin', 'FvwmCommand', 'fvwmcommand'),
            ('bin', 'FvwmPrompt', None),
            ('bin', 'fvwm-clipboard', 'fvwmclipboard'),
            ('bin', 'fvwm-file-browser', 'fvwmfilebrowser'),
            ('bin', 'fvwm-menu-desktop', 'fvwmmenudesktop'),
            ('bin', 'fvwm-menu-directory', 'fvwmmenudirectory'),
            ('bin', 'fvwm-menu-xlock', 'fvwmmenuxlock'),
            ('bin', 'fvwm-pinboard', 'fvwmpinboard'),
            ('bin', 'fvwm-session', 'fvwmsession'),
            (modules, 'FvwmDesktop', 'fvwmdesktop'),
            (modules, 'fvwm-desktop-worker', 'fvwmdesktopworker'),
            (data, 'fvwm-script-ComExample', 'fvwmscriptcom')]:
        add(directory, 'go', [name])
        files[f'{prefix}/{directory}/{name}']['go_package'] = './cmd/' + cmd if cmd else '.'

    add('bin', 'perl', ['fvwm-perllib'])
    add(modules, 'perl', ['FvwmPerl'])
    add(modules, 'shell', ['FvwmTalk'])
    add(data, 'perl-data', ['fvwm-menu-desktop-config.fpl'])
    add(data + '/perllib', 'perl-data', [
        'General/FileSystem.pm', 'General/Parse.pm', 'FVWM/Commands.pm',
        'FVWM/Constants.pm', 'FVWM/Event.pm', 'FVWM/EventNames.pm',
        'FVWM/Module.pm', 'FVWM/Module/Terminal.pm', 'FVWM/Module/Toolkit.pm',
        'FVWM/Tracker.pm', 'FVWM/Tracker/Colorsets.pm', 'FVWM/Tracker/GlobalConfig.pm',
        'FVWM/Tracker/ModuleConfig.pm', 'FVWM/Tracker/PageInfo.pm',
        'FVWM/Tracker/Scheduler.pm', 'FVWM/Tracker/WindowList.pm',
    ])
    add(data, 'config', ['ConfigFvwm' + n for n in
                         ('Backer', 'Buttons', 'Defaults', 'IconMan', 'Ident', 'Pager')])
    add(data, 'config', ['FvwmForm-' + n for n in (
        'Capture', 'Desktop', 'Form', 'QuitVerify', 'Rlogin', 'RootCursor',
        'Talk', 'TalkHelp', 'XDGMenuHelp', 'XDGOptionsHelp')])
    add(data, 'config', ['FvwmScript-' + n for n in (
        'BaseConfig', 'BellSetup', 'Buttons', 'Colorset', 'ComExample', 'Date',
        'FileBrowser', 'Find', 'KeyboardSetup', 'PointerSetup', 'Quit',
        'ScreenDump', 'ScreenSetup', 'WidgetDemo')])
    add(data + '/default-config', 'defaults',
        ['config', 'desktop.fvwm', 'fvwm-x.png', 'palettes.json'] +
        [f'wallpapers/{palette}-{variant}.png' for palette in
         ('slate', 'dune', 'grove', 'ink') for variant in ('light', 'dark')])
    add('share/applications', 'entry', ['fvwm-file-browser.desktop'])
    add('share/xsessions', 'entry', ['fvwm3.desktop'])
    manuals = manual_manifest()
    add('share/man/man1', 'manual',
        [name + '.1' for name in manuals['pages'] + manuals['split_pages']])

    vendor = 'bin/FvwmPrompt/vendor/'
    notices = ['COPYING', 'THIRD_PARTY_NOTICES.md'] + [vendor + name for name in (
        'github.com/ergochat/readline/LICENSE', 'github.com/fatih/color/LICENSE.md',
        'github.com/mattn/go-colorable/LICENSE', 'github.com/mattn/go-isatty/LICENSE',
        'golang.org/x/sys/LICENSE', 'golang.org/x/text/LICENSE')]
    return {
        'schema': 'aether-desktop-inventory-v1', 'version': version,
        'target': 'x86_64-aether', 'qualified': False, 'options': OPTIONS,
        'host_tools': ['C11 compiler for target', 'Meson >=1.5.1', 'Ninja',
                       'pkg-config', 'Python 3', 'Perl', 'sed', 'Asciidoctor',
                       REQUIREMENT],
        'target_development': C_REQUIREMENTS,
        'external_runtime': ['X.Org', 'fonts', 'keymaps', 'terminal', 'Zsh',
                             'sh', 'Perl for compatibility helpers',
                             'gzip for compressed images when configured'],
        'go_inputs': go_metadata(ROOT, 'bin/FvwmPrompt/go.mod'),
        'source_notices': {name: file_identity(source_file(ROOT, name)) for name in notices},
        'headless_probe': [f'{prefix}/bin/fvwm3', f'{prefix}/{modules}/FvwmMFL',
                           f'{prefix}/bin/FvwmCommand'],
        'files': files,
    }


def c_targets(receipt):
    # Meson also names the static library fvwm3. Only select executables.
    return sorted(Path(path).name + ':executable'
                  for path, entry in receipt['files'].items() if entry['kind'] == 'c')


def runtime_files(receipt):
    # Meson's runtime tag includes the configured Perl script in bindir.
    # Freeze its members independently of the build we are checking.
    names = {
        'fvwm3', 'fvwm-root', 'fvwm-perllib', 'fvwm-image-svg-worker',
        'FvwmAnimate', 'FvwmAuto', 'FvwmBacker', 'FvwmButtons', 'FvwmEvent',
        'FvwmForm', 'FvwmIconMan', 'FvwmIdent', 'FvwmMFL', 'FvwmPager',
        'FvwmRearrange', 'FvwmScript',
    }
    return {path: entry for path, entry in receipt['files'].items()
            if Path(path).name in names}


def c_versions(rows):
    versions = {}
    required = {spec.split()[0] for spec in C_REQUIREMENTS}
    for row in rows:
        name = row['name']
        if name not in required:
            continue
        version = row['version']
        if name in versions or not isinstance(version, str) or not re.fullmatch(
                r'[0-9][A-Za-z0-9._+~-]{0,79}', version):
            raise ValueError(f'conflicting or unknown Meson dependency: {name}')
        versions[name] = version
    missing = sorted(required - versions.keys())
    if missing:
        raise ValueError('missing Meson dependencies: ' + ', '.join(missing))
    for spec in C_REQUIREMENTS:
        if ' >=' not in spec:
            continue
        name, minimum = spec.split(' >=')
        floor = tuple(map(int, minimum.split('.')))
        actual = re.match(r'[0-9]+(?:\.[0-9]+)*', versions[name])[0]
        parts = tuple(map(int, actual.split('.')))
        if (parts + (0,) * len(floor))[:len(floor)] < floor:
            raise ValueError(f'{spec} required, found {versions[name]}')
    return versions


def check_machine(path, cpu):
    with path.open('rb') as stream:
        header = stream.read(64)
    if (len(header) != 64 or not header.startswith(b'\x7fELF\x02\x01')
            or int.from_bytes(header[18:20], 'little') != CPUS[cpu][0]):
        raise ValueError(f'{path}: expected little-endian ELF64 for {cpu}')


def libraries(files, system, cpu, sysroot, libdirs):
    """Resolve ELF names against an explicit, stationary target library tree."""
    root = sysroot.resolve(strict=True)
    if not root.is_dir() or (system != 'linux' and root == Path('/')):
        raise ValueError('expected a dedicated target sysroot')

    def target(name):
        path = Path(name)
        if (path.anchor != '/' or str(path) != name or '..' in path.parts):
            raise ValueError(f'expected an absolute target path: {name}')
        return root / path.relative_to('/')

    def resolve(path):
        try:
            real = path.resolve(strict=True)
        except FileNotFoundError as exc:
            raise ValueError(f'missing target file or directory: {path}') from exc
        if not real.is_relative_to(root):
            raise ValueError(f'path outside sysroot: {path}')
        return real

    for directory in libdirs:
        if not resolve(target(directory)).is_dir():
            raise ValueError(f'expected target library directory: {directory}')

    def locate(name):
        if name.startswith('/'):
            return name, resolve(target(name))
        for directory in libdirs:
            logical = str(Path(directory) / name)
            candidate = target(logical)
            if candidate.is_symlink() or candidate.exists():
                return logical, resolve(candidate)
        raise ValueError(f'missing target library: {name}')

    result = {}
    pending = set()

    def require(entry):
        pending.update(entry.get('needed', []))
        if entry.get('interpreter'):
            pending.add(entry['interpreter'])

    for entry in files.values():
        require(entry)
    while pending:
        name = min(pending)
        pending.remove(name)
        if name in result:
            continue
        if len(result) >= 256:
            raise ValueError('too many target libraries')
        logical, path = locate(name)
        if not path.is_file():
            raise ValueError(f'expected a target library: {logical}')
        check_machine(path, cpu)
        entry = linkage(path, system, library=name)
        result[name] = dict(entry, path=logical, **file_identity(path))
        require(entry)
    return result


def tool(command):
    # Use host readers, never ldd or a staged executable. No SDK downloads.
    result = subprocess.run(command, capture_output=True, text=True, timeout=15,
                            env=dict(os.environ, LC_ALL='C', GOTOOLCHAIN='local',
                                     GOPROXY='off', GOTELEMETRY='off'))
    if result.returncode or result.stderr:
        raise ValueError(f'{command[0]} failed on {command[-1]}: {result.stderr[:300]}')
    return result.stdout


def go_info(path, package, system, arch):
    output = tool(['go', 'version', '-m', str(path)])
    lines = output.splitlines()
    expected = GO_MODULE + (package[1:] if package != '.' else '')
    if not lines or '\tpath\t' + expected not in lines:
        raise ValueError(f'{path}: expected Go package {expected}')
    version = supported_version(lines[0].rsplit(': ', 1)[-1])
    settings = dict(re.findall(r'^\tbuild\t(GOOS|GOARCH|CGO_ENABLED)=(\S+)$', output, re.M))
    if settings.get('GOOS') != system or settings.get('GOARCH') != arch:
        raise ValueError(f'{path}: Go build does not target {system}/{arch}')
    return dict(settings, version=version)


def linkage(path, system, library=None):
    text = tool(['readelf', '-W', '-h', '-l', '-d', str(path)])
    if not re.search(r'^\s*Type:\s+(EXEC|DYN)\b', text, re.M):
        raise ValueError(f'{path}: expected executable ELF')
    if library:
        if (not re.search(r'^\s*Type:\s+DYN\b', text, re.M)
                or re.search(r'\(FLAGS_1\).*\bPIE\b', text)):
            raise ValueError(f'{path}: expected a shared object')
        # A loader can have several path aliases. NEEDED names, on the
        # other hand, must agree with the object's declared identity.
        if not library.startswith('/') and '(SONAME)' in text:
            names = re.findall(r'\(SONAME\)\s+Library soname: \[([^\]]+)\]', text)
            if names != [library]:
                raise ValueError(f'{path}: expected SONAME {library}')
    if '(RPATH)' in text or '(RUNPATH)' in text:
        raise ValueError(f'{path}: unexpected runtime library search path')
    loaders = re.findall(r'\[Requesting program interpreter: ([^\]]+)\]', text)
    needed = re.findall(r'\(NEEDED\)\s+Shared library: \[([^\]]+)\]', text)
    if (len(loaders) > 1 or any(not name.startswith('/') for name in loaders)
            or text.count('(NEEDED)') != len(needed)
            or any('/' in entry or entry in ('.', '..') for entry in needed)):
        raise ValueError(f'{path}: invalid interpreter or library name')
    if system == 'aether' and any('ld-linux' in lib or lib == 'libc.so.6'
                                  for lib in loaders + needed):
        raise ValueError(f'{path}: unexpected Linux loader or libc')
    return {'interpreter': loaders[0] if loaders else None, 'needed': sorted(needed)}


def scan(stage, files, system, cpu):
    """Compare exact installed leaves. The caller owns a stationary private tree."""
    if stage.is_symlink() or not stage.is_dir():
        raise ValueError('expected a real DESTDIR directory')
    found = {}
    dirs = {str(p) for name in files for p in Path(name).parents}

    def visit(directory):
        for path in directory.iterdir():
            name = '/' + path.relative_to(stage).as_posix()
            st = path.lstat()
            if stat.S_ISLNK(st.st_mode):
                raise ValueError(f'{name}: symlink in stage')
            if stat.S_ISDIR(st.st_mode) and name in dirs:
                visit(path)
            elif name not in files or not stat.S_ISREG(st.st_mode) or st.st_nlink != 1:
                raise ValueError(f'{name}: unexpected member or file type')
            elif f'{stat.S_IMODE(st.st_mode):04o}' != files[name]['mode'] or not st.st_size:
                raise ValueError(f'{name}: wrong mode or empty file')
            else:
                found[name] = path

    visit(stage)
    missing = sorted(files.keys() - found.keys())
    if missing:
        raise ValueError(f'missing {len(missing)} files including {missing[0]}')
    arch = CPUS[cpu][1]
    result = {}
    for name, path in sorted(found.items()):
        entry = dict(files[name], **file_identity(path))
        kind = entry['kind']
        if kind in ('go', 'c'):
            check_machine(path, cpu)
            entry.update(linkage(path, system))
            if kind == 'go':
                entry['go'] = go_info(path, entry['go_package'], system, arch)
        elif kind in ('perl', 'shell'):
            with path.open('rb') as stream:
                line = stream.readline(256)
            interpreter = b'perl' if kind == 'perl' else b'sh'
            if not re.fullmatch(rb'#!/(?:[^/\s]+/)*' + interpreter + rb'(?: -w)?\n', line):
                raise ValueError(f'{name}: unexpected {kind} interpreter')
            entry['shebang'] = line.decode().rstrip()
        elif kind == 'defaults':
            source = name.split('/share/fvwm3/', 1)[1]
            if entry['sha256'] != file_identity(source_file(ROOT, source))['sha256']:
                raise ValueError(f'{name}: differs from shipped default')
        result[name] = entry
    return result


def inspect(build, stage, linux, runtime_only=False, sysroot=None, libdirs=()):
    if (sysroot is None) != (not libdirs):
        raise ValueError('supply --sysroot and --libdir together')

    def unique_keys(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f'duplicate Meson field: {key}')
            result[key] = value
        return result

    def metadata(key):
        path = build / 'meson-info' / ('intro-' + key + '.json')
        if not path.is_file():
            raise ValueError(f'missing Meson metadata: {path}')
        if path.stat().st_size > 4 * 1024 * 1024:
            raise ValueError(f'oversized Meson metadata: {key}')
        return json.loads(path.read_bytes(), object_pairs_hook=unique_keys)

    # In a cross build the host runs the installed programs.
    host = metadata('machines')['host']
    system = 'linux' if linux else 'aether'
    cpu = host['cpu_family']
    if (host['system'] != system or host['endian'] != 'little' or cpu not in CPUS
            or (not linux and cpu != 'x86_64')):
        raise ValueError(f'expected {system} host for selected package profile')
    options = unique_keys((row['name'], row['value']) for row in metadata('buildoptions'))
    for name, value in OPTIONS.items():
        if type(options.get(name)) is not type(value) or options[name] != value:
            raise ValueError(f'Meson option {name} must be {value!r}')
    receipt = plan()
    installed = metadata('installed')
    if not isinstance(installed, dict) or sorted(installed.values()) != sorted(receipt['files']):
        raise ValueError('Meson install destinations differ from package plan')
    receipt['observed'] = {
        'system': system, 'cpu': cpu, 'development_only': linux,
        'runtime_only': runtime_only, 'c_versions': c_versions(metadata('dependencies')),
    }
    files = runtime_files(receipt) if runtime_only else receipt['files']
    receipt['files'] = scan(stage.absolute(), files, system, cpu)
    if sysroot is not None:
        receipt['observed']['library_dirs'] = list(libdirs)
        receipt['libraries'] = libraries(receipt['files'], system, cpu, sysroot, libdirs)
    receipt['total_bytes'] = sum(row['bytes'] for row in receipt['files'].values())
    return receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='action', required=True)
    commands.add_parser('plan', help='print the expected inventory without a build')
    commands.add_parser('c-targets', help='print Meson executable selectors for C programs')
    check = commands.add_parser('inspect', help='check a fresh Meson DESTDIR')
    check.add_argument('--build', type=Path, required=True)
    check.add_argument('--destdir', type=Path, required=True)
    check.add_argument('--linux-development', action='store_true')
    check.add_argument('--runtime-only', action='store_true',
                       help='check only the incomplete Meson runtime tag')
    check.add_argument('--sysroot', type=Path, help='audit ELF libraries under this root')
    check.add_argument('--libdir', action='append', default=[],
                       help='absolute library directory on target, in search order')
    args = parser.parse_args()
    try:
        if args.action == 'c-targets':
            print(' '.join(c_targets(plan())))
            return
        result = plan() if args.action == 'plan' else inspect(
            args.build, args.destdir, args.linux_development,
            args.runtime_only, args.sysroot, args.libdir)
    except (OSError, ValueError, KeyError, TypeError, RuntimeError,
            subprocess.TimeoutExpired) as exc:
        parser.exit(1, f'package inventory: {exc}\n')
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
