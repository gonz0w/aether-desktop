#!/usr/bin/env python3
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2, or any later version.
"""Plan Aether Desktop, inspect a Meson stage or compare a development stage."""
import argparse
from graphlib import TopologicalSorter
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import struct
import subprocess
import sys

from common import ROOT, fresh_output, source_file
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
ET_EXEC = 2
ET_DYN = 3
C_REQUIREMENTS = [
    'fontconfig', 'ice', 'libevent >=2.0', 'x11 with XKB', 'xft', 'xrandr >=1.5',
    'xt', 'xtrans', 'xext', 'libpng >=1.6.59', 'freetype2', 'xcursor', 'xrender',
    'xfixes',
]
INSTALLED_ABI = 'aether-installed-af-unix-v1'
VISIBLE_ARGV_SHA256 = '9e2e8466b558568a0f395e4d14405dd39a2040bcd3f61f0a446ceb9d86dc872a'
VISIBLE_DECORATIONS_SHA256 = '428410f40b3e999109386ee14a99e93e8f273718fa4a1206d7adfbd81b5dfac3'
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


def slate_plan():
    """Select stock Slate startup inputs from the complete Desktop plan."""
    inventory = plan()
    files = inventory['files']
    manager, mfl, client = inventory['headless_probe']
    directory = Path(mfl).parent
    # SetRCDefaults starts MFL before config. SlatePanel starts the bar.
    # Keep both Event instances in order while packaging their image once.
    modules = [
        ('FvwmMFL', []), ('FvwmBacker', []), ('FvwmDesktop', []),
        ('FvwmButtons', ['SlateBar']), ('FvwmEvent', ['SlateTopology']),
        ('FvwmEvent', ['SlateWorkspaces']),
    ]
    instances = [{'path': str(directory / name), 'args': args}
                 for name, args in modules]
    worker = str(directory / 'fvwm-desktop-worker')
    selected = {manager: files[manager], worker: files[worker]}
    for instance in instances:
        path = instance['path']
        selected[path] = files[path]

    # The wider visible fixture may retain its own command probe. Stock
    # startup neither invokes that client nor launches a session wrapper.
    omitted = {
        'FvwmCommand': 'separate command probe',
        'FvwmPrompt': 'interactive command prompt',
        'fvwm-clipboard': 'clipboard client',
        'fvwm-file-browser': 'on-demand file browser',
        'fvwm-menu-desktop': 'standalone menu generator',
        'fvwm-menu-directory': 'standalone menu generator',
        'fvwm-menu-xlock': 'standalone menu generator',
        'fvwm-pinboard': 'optional pinboard',
        'fvwm-session': 'external session entry point',
        'fvwm-script-ComExample': 'script example',
    }
    excluded = {}
    data = Path(OPTIONS['prefix']) / 'share/fvwm3'
    # SetRCDefaults reads this even before choosing a user or stock config.
    defaults = str(data / 'ConfigFvwmDefaults')
    source = 'fvwm/ConfigFvwmDefaults'
    selected[defaults] = dict(files[defaults], source=source,
                              **file_identity(source_file(ROOT, source)))
    for path, entry in files.items():
        if entry['kind'] == 'defaults':
            relative = Path(path).relative_to(data)
            selected[path] = dict(entry, source=str(relative),
                                  **file_identity(source_file(ROOT, relative)))
        elif entry['kind'] == 'go' and path not in selected:
            name = Path(path).name
            if name not in omitted:
                raise ValueError(f'unclassified Slate Go output {path}')
            excluded[path] = omitted.pop(name)
    if omitted or client not in excluded:
        raise ValueError('Slate Go exclusions differ from the inventory')
    return {
        'schema': 'aether-desktop-slate-plan-v1', 'qualified': False,
        'version': inventory['version'], 'target': inventory['target'],
        'manager': manager, 'module_instances': instances, 'worker': worker,
        'files': selected, 'excluded_go': excluded,
        'source_notices': inventory['source_notices'],
    }


def stage_slate_data(output, plan_sha256):
    """Publish the stock configuration and artwork without any executables."""
    stock = slate_plan()
    if hashlib.sha256(render(stock).encode()).hexdigest() != plan_sha256:
        raise ValueError('Slate plan differs from the requested digest')
    with fresh_output(output, ROOT) as out:
        files = copy_slate_data(stock, out)
        result = dict(schema='aether-desktop-slate-data-v1', qualified=False,
                      plan_sha256=plan_sha256, files=files)
        (out / 'receipt.json').write_text(render(result))
    return result


def copy_slate_data(stock, out):
    """Copy the planned data into a private stage before publication."""
    files = {}
    stage = out / 'stage'
    for path, entry in stock['files'].items():
        if entry['kind'] in ('go', 'c'):
            continue
        source = source_file(ROOT, entry['source'])
        dest = stage / path.lstrip('/')
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, dest)
        dest.chmod(int(entry['mode'], 8))
        identity = file_identity(dest)
        if any(entry[key] != value for key, value in identity.items()):
            raise ValueError(f'changed Slate input: {path}')
        files[path] = entry
    for directory in stage.rglob('*'):
        if directory.is_dir():
            directory.chmod(0o755)
    stage.chmod(0o755)
    return files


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
    return int.from_bytes(header[16:18], 'little')


def check_stage_program(path, *, installed):
    # Development can include PIE. The installed process profile uses ET_EXEC.
    elf_type = check_machine(path, 'x86_64')
    allowed = (ET_EXEC,) if installed else (ET_EXEC, ET_DYN)
    if elf_type not in allowed:
        expected = 'EXEC' if installed else 'EXEC or DYN'
        raise ValueError(f'{path}: expected ELF type {expected}')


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


def elf_metadata(path):
    return tool(['readelf', '-W', '-h', '-l', '-d', str(path.absolute())])


def linkage(path, system, library=None, static=False):
    return parse_linkage(path, elf_metadata(path), system, library, static)


def parse_linkage(path, text, system, library, static):
    image_type = re.search(r'^\s*Type:\s+(EXEC|DYN)\b', text, re.M)
    if not image_type or (static and image_type.group(1) != 'EXEC'):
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
    if static and (needed or 'Requesting program interpreter:' in text
                   or re.search(r'^\s*INTERP\b', text, re.M)):
        raise ValueError(f'{path}: expected static ELF without interpreter or libraries')
    return {'interpreter': loaders[0] if loaders else None, 'needed': sorted(needed)}


def staged_paths(stage, files):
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
    return found


def shipped_config_hash(name):
    """Resolve the fixed inventory independently of Meson stage metadata."""
    leaf = Path(name).name
    if leaf == 'ConfigFvwmDefaults':
        source = 'fvwm/' + leaf
    elif leaf.startswith('ConfigFvwm'):
        module = leaf.removeprefix('Config')
        source = f'modules/{module}/{leaf}'
    elif leaf.startswith('FvwmForm-'):
        source = 'modules/FvwmForm/' + leaf
    elif leaf.startswith('FvwmScript-'):
        source = 'modules/FvwmScript/Scripts/' + leaf
    elif leaf == 'fvwm-file-browser.desktop':
        source = 'bin/FvwmPrompt/' + leaf
    elif leaf == 'fvwm3.desktop':
        source = 'contrib/xsession/' + leaf
    else:
        raise ValueError(f'{name}: unknown configuration source')

    # Only these two files are configured for the fixed /usr/local profile.
    if leaf in ('fvwm3.desktop', 'FvwmScript-ComExample'):
        template = source_file(ROOT, source + '.in').read_bytes()
        prefix = OPTIONS['prefix'].encode()
        data = prefix + b'/' + OPTIONS['datadir'].encode()
        if leaf == 'fvwm3.desktop':
            content = template.replace(b'@datadir@', data).replace(
                b'@bindir@', prefix + b'/' + OPTIONS['bindir'].encode())
        else:
            helper = data + b'/fvwm3/fvwm-script-ComExample'
            content = template.replace(b'@COM_HELPER@', helper)
        return hashlib.sha256(content).hexdigest()
    return file_identity(source_file(ROOT, source))['sha256']


def package_input(name, kind, build):
    """Locate files that Meson installs unchanged from source or build."""
    leaf = Path(name).name
    configured = {
        'fvwm-perllib': 'bin/fvwm-perllib',
        'FvwmPerl': 'modules/FvwmPerl/FvwmPerl',
        'FvwmTalk': 'modules/FvwmForm/FvwmTalk',
        'Module.pm': 'perllib/Module.pm',
    }
    directories = {'manual': 'doc', 'go': 'bin/FvwmPrompt'}
    if kind in directories or leaf in configured:
        if build is None:
            raise ValueError(f'{name}: expected a configured build directory')
        if kind in directories:
            return source_file(build, Path(directories[kind]) / leaf)
        return source_file(build, configured[leaf])
    if leaf == 'fvwm-menu-desktop-config.fpl':
        return source_file(ROOT, 'bin/fvwm-menu-desktop-config.fpl.in')
    relative = Path(name).relative_to('/usr/local/share/fvwm3/perllib')
    return source_file(ROOT, Path('perllib') / relative)


def scan(stage, files, system, cpu, static=False, *, build=None):
    found = staged_paths(stage, files)
    arch = CPUS[cpu][1]
    result = {}
    for name, path in sorted(found.items()):
        entry = dict(files[name], **file_identity(path))
        kind = entry['kind']
        if kind in ('go', 'c'):
            check_machine(path, cpu)
            entry.update(linkage(path, system, static=static))
            if kind == 'go':
                entry['go'] = go_info(path, entry['go_package'], system, arch)
        elif kind in ('perl', 'shell'):
            with path.open('rb') as stream:
                line = stream.readline(256)
            interpreter = b'perl' if kind == 'perl' else b'sh'
            if not re.fullmatch(rb'#!/(?:[^/\s]+/)*' + interpreter + rb'(?: -w)?\n', line):
                raise ValueError(f'{name}: unexpected {kind} interpreter')
            entry['shebang'] = line.decode().rstrip()
        elif kind in ('entry', 'config'):
            if entry['sha256'] != shipped_config_hash(name):
                raise ValueError(f'{name}: differs from shipped {kind}')
        elif kind == 'defaults':
            source = name.split('/share/fvwm3/', 1)[1]
            if entry['sha256'] != file_identity(source_file(ROOT, source))['sha256']:
                raise ValueError(f'{name}: differs from shipped default')
        if kind in ('perl', 'shell', 'perl-data', 'manual', 'go'):
            source = package_input(name, kind, build)
            if entry['sha256'] != file_identity(source)['sha256']:
                raise ValueError(f'{name}: differs from {source}')
        result[name] = entry
    return result


def unique_keys(pairs, source='Meson'):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f'duplicate {source} field: {key}')
        result[key] = value
    return result


def pinned_record(path, digest, schema):
    info = path.lstat()
    if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1
            or info.st_size > 4 * 1024 * 1024):
        raise ValueError(f'{path}: expected a private, bounded receipt')
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f'{path}: receipt digest mismatch')
    record = json.loads(data, object_pairs_hook=lambda pairs: unique_keys(pairs, 'receipt'))
    if not isinstance(record, dict) or record.get('schema') != schema:
        raise ValueError(f'{path}: unexpected receipt schema')
    return record


def stage_members(packages, hashes):
    """Project each package tree onto a single target namespace."""
    if not isinstance(packages, list) or not 0 < len(packages) <= 64:
        raise ValueError('invalid development package count')
    if not isinstance(hashes, dict):
        raise ValueError('expected payload file digests')
    members, dependencies, targets, inputs = {}, {}, set(), set()
    identifier = re.compile(r'[A-Za-z0-9][A-Za-z0-9._+-]*')
    for package in packages:
        if not isinstance(package, dict):
            raise ValueError('invalid package record')
        name = package.get('name')
        if (any(not isinstance(s, str) or not identifier.fullmatch(s)
                for s in (name, package.get('version'))) or name in dependencies):
            raise ValueError('invalid or duplicate package identity')
        requires = package.get('depends')
        if (not isinstance(requires, list) or not all(isinstance(s, str) for s in requires)
                or len(set(requires)) != len(requires)):
            raise ValueError(f'{name}: invalid dependencies')
        dependencies[name] = requires
        files = package.get('files')
        if not isinstance(files, list) or not files:
            raise ValueError(f'{name}: expected staged members')
        for item in files:
            if not isinstance(item, dict) or item.get('mode') not in ('0644', '0755'):
                raise ValueError(f'{name}: invalid file record')
            source, target = item.get('input'), item.get('path')
            for field in (source, target):
                if (not isinstance(field, str) or len(field) > 4096 or field.count('/') > 128
                        or not re.fullmatch(r'[A-Za-z0-9._+/-]+', field)
                        or any(part in ('', '.', '..') for part in field.split('/'))):
                    raise ValueError(f'{name}: unsafe member path')
            if target in targets:
                raise ValueError(f'duplicate target path: {target}')
            targets.add(target)
            inputs.add(source)
            members[f'/{name}/{target}'] = dict(
                package=name, path='/' + target, mode=item['mode'], input=source)
    if any(dep not in dependencies for deps in dependencies.values() for dep in deps):
        raise ValueError('missing development package dependency')
    TopologicalSorter(dependencies).prepare()  # Reject cycles before reading staged bytes.
    if any(str(parent) in targets for path in targets for parent in Path(path).parents):
        raise ValueError('file and directory conflict across packages')
    if inputs != hashes.keys():
        raise ValueError('payload inputs differ from package manifest')
    return members, dependencies


def checked_stage_members(stage_root, members, hashes, *, installed=False):
    found = staged_paths(stage_root / 'stage', members)
    for key, path in sorted(found.items()):
        row = members[key]
        target = row['path']
        if path.stat().st_size > 128 * 1024 * 1024:
            raise ValueError(f'{target}: oversized development input')
        identity = file_identity(path)
        if identity['sha256'] != hashes[row['input']]:
            raise ValueError(f'{target}: staged digest mismatch')
        if row['mode'] == '0755':
            check_stage_program(path, installed=installed)
        yield dict(row, **identity)


def compare_stage(stage_root, manifest_sha256, payload_sha256):
    """Compare exact paths and modes without executing staged programs."""
    evidence = stage_root / 'desktop-evidence'
    if stage_root.is_symlink() or evidence.is_symlink():
        raise ValueError('expected private development stage directories')
    manifest = pinned_record(evidence / 'origins.json', manifest_sha256,
                             'aether-desktop-development-v1')
    payload = pinned_record(evidence / 'payloads.json', payload_sha256,
                            'aether-desktop-payloads-v1')
    if payload.get('manifest_sha256') != manifest_sha256:
        raise ValueError('payload belongs to another manifest')
    inventory = plan()
    # Origins pins the exact stdout of the plan command, including the LF.
    plan_sha = hashlib.sha256(render(inventory).encode()).hexdigest()
    desktop = manifest.get('desktop')
    if not isinstance(desktop, dict) or desktop.get('plan_sha256') != plan_sha:
        raise ValueError('development manifest requires a different Desktop plan')
    commit = desktop.get('commit')
    if not isinstance(commit, str) or not re.fullmatch('[0-9a-f]{40}', commit):
        raise ValueError('invalid development source commit')
    hashes = payload.get('files')
    members, _ = stage_members(manifest.get('packages'), hashes)
    planned = inventory['files']
    matched, additional = {}, {}
    for entry in checked_stage_members(stage_root, members, hashes):
        target = entry['path']
        if target in planned:
            if planned[target]['mode'] != entry['mode']:
                raise ValueError(f'{target}: mode differs from Desktop plan')
            matched[target] = dict(entry, **planned[target])
        else:
            additional[target] = entry
    missing, counts = {}, {}
    for target, item in planned.items():
        group = counts.setdefault(item['kind'], dict(planned=0, matched=0, missing=0))
        group['planned'] += 1
        group['matched' if target in matched else 'missing'] += 1
        if target not in matched:
            missing[target] = item
    return dict(schema='aether-desktop-coverage-v1', qualified=False,
                manifest_sha256=manifest_sha256, payload_sha256=payload_sha256,
                plan_sha256=plan_sha, desktop_commit=commit, by_kind=counts,
                matched=matched, missing=missing, additional=additional)


def installed_inputs(candidate, manifest_path, manifest_sha256, payload_path, payload_sha256):
    """Verify four installed inputs against pinned selection and payload records."""
    if candidate.is_symlink() or not candidate.is_dir():
        raise ValueError('expected a private candidate directory')
    manifest = pinned_record(manifest_path, manifest_sha256,
                             'aether-desktop-development-v1')
    payload = pinned_record(payload_path, payload_sha256, 'aether-desktop-payloads-v1')
    if manifest.get('launch_abi') != INSTALLED_ABI:
        raise ValueError('expected the installed AF_UNIX launch profile')
    if payload.get('manifest_sha256') != manifest_sha256:
        raise ValueError('payload belongs to another manifest')
    hashes = payload.get('files')
    members, dependencies = stage_members(manifest.get('packages'), hashes)
    inventory = plan()
    binaries = {name: inventory['files'][name] for name in inventory['headless_probe']
                if inventory['files'][name]['kind'] == 'c'}
    found = staged_paths(candidate / 'stage', binaries)
    expected = {
        'notices/aether/cJSON-LICENSE.txt': (
            'aether-desktop', '/usr/share/licenses/fvwm/aether-desktop/cJSON-LICENSE.txt',
            '0644', candidate / 'cJSON-LICENSE.txt'),
        'notices/aether/compiler-rt-LICENSE.TXT': (
            'xvfb-aether', '/usr/share/licenses/aether/compiler-rt-LICENSE.TXT',
            '0644', candidate / 'compiler-rt-LICENSE.TXT'),
    }
    owners = {'fvwm3': 'aether-desktop', 'FvwmMFL': 'fvwm-mfl'}
    if {Path(name).name for name in binaries} != owners.keys():
        raise ValueError('expected two planned C probe programs')
    for target, path in found.items():
        name = Path(target).name
        expected['installed/' + name] = (owners[name], target, binaries[target]['mode'], path)
    verified = {}
    for source, (owner, target, mode, path) in sorted(expected.items()):
        selected = members.get('/' + owner + target)
        if selected != dict(package=owner, path=target, mode=mode, input=source):
            raise ValueError(f'{source}: differs from the installed selection')
        info = path.lstat()
        if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1
                or not 0 < info.st_size <= 128 * 1024 * 1024):
            raise ValueError(f'{source}: expected a private, bounded candidate file')
        identity = file_identity(path)
        if identity['sha256'] != hashes[source]:
            raise ValueError(f'{source}: candidate digest mismatch')
        if mode == '0755':
            check_stage_program(path, installed=True)
        verified[source] = dict(selected, **identity)
    return verified, members, hashes, dependencies


def verify_pair(candidate, manifest_path, manifest_sha256, payload_path, payload_sha256):
    verified, _, _, _ = installed_inputs(
        candidate, manifest_path, manifest_sha256, payload_path, payload_sha256)
    return dict(schema='aether-desktop-pair-v1', qualified=False,
                launch_abi=INSTALLED_ABI, manifest_sha256=manifest_sha256,
                payload_sha256=payload_sha256, verified=verified)


def visible_manager_argv():
    """Read the frozen v1 input as literal arguments, never shell syntax."""
    path = source_file(ROOT, 'tools/maintenance/aether-visible-manager.argv')
    with path.open('rb') as stream:
        data = stream.read(513)
    if hashlib.sha256(data).hexdigest() != VISIBLE_ARGV_SHA256:
        raise ValueError('visible manager argument file differs from v1')
    argv = data.decode('ascii').splitlines()
    manager, module, _ = plan()['headless_probe']
    if argv[0] != manager or argv[4] != 'ModulePath ' + str(Path(module).parent):
        raise ValueError('visible manager paths differ from the Desktop plan')
    return argv


def core_defaults():
    """Keep the installed core Read bounded and independent of host files."""
    with source_file(ROOT, 'fvwm/ConfigFvwmDefaults').open('rb') as stream:
        data = stream.read(8193)
    if not data or len(data) > 8192 or b'\0' in data:
        raise ValueError('invalid ConfigFvwmDefaults')
    return data


def check_slate_manager(image, profile):
    manager = image.read_bytes()
    if core_defaults() not in manager:
        raise ValueError('missing embedded ConfigFvwmDefaults')
    if profile['config'].encode('ascii') not in manager:
        raise ValueError('missing embedded Slate rules')


def visible_decorations():
    """Propose a stock decoration fragment without changing installed inputs."""
    sources, lines = {}, {}
    for name in ('config', 'desktop.fvwm'):
        relative = 'default-config/' + name
        path = source_file(ROOT, relative)
        with path.open('rb') as stream:
            data = stream.read(65537)
        if len(data) > 65536 or not data.endswith(b'\n') or b'\r' in data:
            raise ValueError('expected bounded LF Slate source ' + relative)
        sources[relative] = dict(bytes=len(data),
                                 sha256=hashlib.sha256(data).hexdigest())
        lines[name] = data.decode('ascii').splitlines()

    def one(name, prefix):
        matches = [line for line in lines[name] if line.startswith(prefix)]
        if len(matches) != 1:
            raise ValueError('expected one Slate declaration ' + prefix)
        return matches[0]

    def section(first, after):
        start = lines['desktop.fvwm'].index(one('desktop.fvwm', first))
        end = lines['desktop.fvwm'].index(one('desktop.fvwm', after))
        if end <= start:
            raise ValueError('Slate declaration order differs')
        return lines['desktop.fvwm'][start:end]

    selected = [one('config', f'Colorset {n} ') for n in range(1, 5)]
    selected += [one('desktop.fvwm', 'Style * BorderWidth '),
                 one('desktop.fvwm', 'Style * BorderColorset ')
                 .removesuffix(', !Icon')]
    selected += section('TitleStyle ', '# Native FVWM menus ')
    selected += section('DestroyFunc SlateMove', 'DestroyFunc SlateSendDesk')
    selected += [line for line in section('DestroyMenu SlateWindow', '# Super+Space:')
                 if 'SlateSendDesk' not in line and not line.endswith(' Stick')]
    selected += [one('desktop.fvwm', f'Mouse 1 {context} A ')
                 for context in ('1', '2', '4', '6', 'T', 'FS')]
    selected += [one('desktop.fvwm', 'Mouse 3 T A '),
                 one('desktop.fvwm', 'Silent Key F4 A M ')]
    config = '\n'.join(line for line in selected if line) + '\n'
    content = config.encode('ascii')
    digest = hashlib.sha256(content).hexdigest()
    # Reviewing the digest is necessary when a selected stock command changes.
    # It also rejects newly added executable commands inside a selected block.
    if digest != VISIBLE_DECORATIONS_SHA256:
        raise ValueError('Slate decoration subset differs from the approved input')
    path = OPTIONS['prefix'] + '/share/fvwm3/aether-decorations.fvwm'
    argv = visible_manager_argv() + ['-c', 'Read ' + path]
    packed, used = pack_visible_launch(argv)
    argv_data = ('\n'.join(argv) + '\n').encode('ascii')
    return dict(schema='aether-desktop-visible-decorations-v1', qualified=False,
                path=path, mode='0644', config=config, bytes=len(content),
                sha256=digest, sources=sources, argv=argv,
                argv_sha256=hashlib.sha256(argv_data).hexdigest(),
                record_sha256=hashlib.sha256(packed).hexdigest(),
                launch_limits=dict(record_bytes=512, argv_capacity=20,
                                   environment_capacity=10, string_capacity=384,
                                   argument_count=len(argv), string_bytes=used))


def pack_visible_launch(argv):
    """Follow Aether native_launch.queryArguments, including reserved bytes."""
    env = ['DISPLAY=:0', 'FVWM_USERDIR=/tmp/f', 'FVWMMFL_SOCKET_PATH=/tmp/f']
    if not argv or not argv[0] or len(argv) > 20 or len(env) > 10:
        raise ValueError('visible launch exceeds the packed vector limits')
    # Offsets in both tables are relative to the shared string area at 128.
    expected = bytearray(512)
    used = 0
    # Bytes 76 through 127 must remain zero.
    for base, strings, maximum in ((16, argv, 160), (56, env, 32)):
        for index, string in enumerate(strings):
            field = string.encode('ascii') + b'\0'
            if '\0' in string or len(field) > maximum or used + len(field) > 384:
                raise ValueError('invalid packed visible launch string')
            struct.pack_into('<H', expected, base + 2 * index, used)
            expected[128 + used:128 + used + len(field)] = field
            used += len(field)
    struct.pack_into('<4H', expected, 0, len(argv), len(env), used, 1)
    return bytes(expected), used


def verify_visible_argv(record, *, slate=False):
    """Match the complete launch.queryArguments v1 record, including padding."""
    info = record.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size != 512:
        raise ValueError('expected a private 512-byte manager launch record')
    with record.open('rb') as stream:
        data = stream.read(513)
    profile = visible_decorations() if slate else None
    argv = profile['argv'] if profile else visible_manager_argv()
    expected, _ = pack_visible_launch(argv)
    if data != expected:
        raise ValueError('packed launch differs from the visible manager contract')
    return dict(schema='aether-desktop-visible-argv-v2' if slate else 'aether-desktop-visible-argv-v1',
                qualified=False,
                argv=argv, argv_sha256=profile['argv_sha256'] if profile else VISIBLE_ARGV_SHA256,
                record_sha256=hashlib.sha256(data).hexdigest())


def visible_linkage(path):
    text = elf_metadata(path)
    result = parse_linkage(path, text, 'aether', library=None, static=True)
    loads = re.findall(r'^\s*LOAD\s+0x[0-9a-fA-F]+\s', text, re.M)
    if not loads or re.search(r'^\s*DYNAMIC\b', text, re.M):
        raise ValueError(f'{path}: expected LOAD segments without DYNAMIC')
    return dict(result, load_segments=len(loads))


def selection_bytes(packages, breakdown):
    return {kind: sum(breakdown[name][kind] for name in packages)
            for kind in ('programs', 'configuration', 'notices')}


def package_costs(dependencies, sizes, breakdown, counts):
    """Compare the file lengths of dependency-complete package selections."""
    selections = {}
    for name in TopologicalSorter(dependencies).static_order():
        included = {name}
        for dependency in dependencies[name]:
            included.update(selections[dependency])
        selections[name] = included

    def detail(names):
        return dict(file_count=sum(counts[owner] for owner in names),
                    by_kind=selection_bytes(names, breakdown))

    results = {}
    for name, included in selections.items():
        additional = {}
        totals = {}
        for base, present in selections.items():
            added = included - present
            additional[base] = dict(packages=sorted(added), **detail(added))
            totals[base] = sum(sizes[owner] for owner in added)
        results[name] = dict(
            depends=sorted(dependencies[name]), includes=sorted(included),
            bytes=sum(sizes[owner] for owner in included), **detail(included),
            additional_bytes_after=totals, additional_after=additional)
    return results


def verify_visible_stage(candidate, stage_root, manifest_sha256, payload_sha256, *,
                         slate=False, static_linkage=False, costs=False):
    """Check the visible selection without starting any staged program."""
    evidence = stage_root / 'desktop-evidence'
    if stage_root.is_symlink() or evidence.is_symlink():
        raise ValueError('expected private installed stage directories')
    verified, members, hashes, dependencies = installed_inputs(
        candidate, evidence / 'origins.json', manifest_sha256,
        evidence / 'payloads.json', payload_sha256)
    expected = {
        'installed/Xvfb': ('xvfb-aether', '/usr/libexec/aether/Xvfb'),
        'installed/go-command-client': (
            'go-command-client', '/usr/libexec/aether/go-command-client'),
        'installed/aether-display': ('aether-display', '/usr/libexec/aether/aether-display'),
        'installed/aether-terminal': ('aether-terminal', '/usr/local/bin/aether-terminal'),
    }
    profile = visible_decorations() if slate else None
    if slate:
        del expected['installed/go-command-client']
        expected['installed/FvwmCommand'] = ('go-command-client', '/usr/local/bin/FvwmCommand')
        image = candidate / 'stage/usr/local/bin/fvwm3'
        check_slate_manager(image, profile)
    for source, row in verified.items():
        if row['mode'] == '0755':
            expected[source] = (row['package'], row['path'])
    owners = {owner for owner, _ in expected.values()}
    launch = None
    fragment = None
    argv_input = 'installed/aether-slate-manager.argv' if slate else 'installed/aether-visible-manager.argv'
    argv_hash = profile['argv_sha256'] if slate else VISIBLE_ARGV_SHA256
    programs = {}
    breakdown = {name: dict(programs=0, configuration=0, notices=0)
                 for name in dependencies}
    counts = dict.fromkeys(dependencies, 0)
    for entry in checked_stage_members(stage_root, members, hashes, installed=True):
        # Count target paths, including distinct copies of one notice input.
        owner = entry['package']
        size = entry['bytes']
        counts[owner] += 1
        by_kind = breakdown[owner]
        source = entry['input']
        if slate and source == 'installed/aether-decorations.fvwm':
            if (entry['package'] != 'aether-desktop' or entry['mode'] != '0644'
                    or entry['path'] != profile['path'] or entry['sha256'] != profile['sha256']):
                raise ValueError('unexpected Slate decoration input')
            fragment = entry
            by_kind['configuration'] += size
            continue
        if source == argv_input:
            if (entry['package'] != 'aether-desktop' or entry['mode'] != '0644'
                    or entry['path'] != '/usr/local/share/fvwm3/aether-visible-manager.argv'
                    or entry['sha256'] != argv_hash):
                raise ValueError('unexpected visible manager launch input')
            visible_manager_argv()
            launch = entry
            by_kind['configuration'] += size
            continue
        if entry['mode'] == '0644':
            if entry['package'] not in owners or not source.startswith('notices/'):
                raise ValueError(f'{source}: unexpected visible session data')
            if not entry['path'].startswith('/usr/share/licenses/'):
                raise ValueError(f"{source}: unexpected notice destination {entry['path']}")
            by_kind['notices'] += size
            continue
        if expected.get(source) != (entry['package'], entry['path']):
            raise ValueError(f'{source}: unexpected visible session program')
        programs[source] = entry
        by_kind['programs'] += size
    if programs.keys() != expected.keys():
        raise ValueError('incomplete visible session program selection')
    if launch is None:
        raise ValueError('missing visible manager launch input')
    if slate and fragment is None:
        raise ValueError('missing Slate decoration input')
    if static_linkage:
        # Inspect the stationary, verified stage only after all pins and roles match.
        for entry in programs.values():
            path = stage_root / 'stage' / entry['package'] / entry['path'].lstrip('/')
            entry['linkage'] = visible_linkage(path)
    by_package = {name: sum(row.values()) for name, row in breakdown.items()}
    result = dict(
        schema='aether-desktop-visible-stage-v3' if slate else 'aether-desktop-visible-stage-v2',
        qualified=False, **({'decorations': fragment} if slate else {}),
        launch_abi=INSTALLED_ABI, manifest_sha256=manifest_sha256,
        payload_sha256=payload_sha256, verified=verified,
        programs=programs, manager_argv=launch, file_count=len(members),
        staged_bytes=dict(total=sum(by_package.values()), by_package=by_package,
                          by_kind=selection_bytes(dependencies, breakdown)))
    if costs:
        result['package_costs'] = package_costs(dependencies, by_package, breakdown, counts)
    return result


def inspect(build, stage, linux, runtime_only=False, sysroot=None, libdirs=(),
            measurement_runtime=False):
    if measurement_runtime and (linux or runtime_only):
        raise ValueError('measurement runtime requires Aether and its exclusive mode')
    if (sysroot is None) != (not libdirs):
        raise ValueError('supply --sysroot and --libdir together')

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
    expected_options = dict(OPTIONS)
    if measurement_runtime:
        expected_options.update(mandoc=False, default_library='static', prefer_static=True)
    for name, value in expected_options.items():
        if type(options.get(name)) is not type(value) or options[name] != value:
            raise ValueError(f'Meson option {name} must be {value!r}')
    receipt = plan()
    destinations = receipt['files']
    if measurement_runtime:
        destinations = {name: row for name, row in destinations.items()
                        if row['kind'] != 'manual'}
        receipt['options'] = {name: options[name] for name in expected_options}
    installed = metadata('installed')
    if not isinstance(installed, dict) or sorted(installed.values()) != sorted(destinations):
        raise ValueError('Meson install destinations differ from package plan')
    receipt['observed'] = {
        'system': system, 'cpu': cpu, 'development_only': linux,
        'runtime_only': runtime_only or measurement_runtime,
        'c_versions': c_versions(metadata('dependencies')),
    }
    files = runtime_files(receipt) if runtime_only or measurement_runtime else receipt['files']
    if measurement_runtime:
        receipt['observed']['measurement_runtime'] = True
    receipt['files'] = scan(stage.absolute(), files, system, cpu,
                            static=measurement_runtime, build=build)
    if sysroot is not None:
        receipt['observed']['library_dirs'] = list(libdirs)
        receipt['libraries'] = libraries(receipt['files'], system, cpu, sysroot, libdirs)
    receipt['total_bytes'] = sum(row['bytes'] for row in receipt['files'].values())
    return receipt


def render(result):
    return json.dumps(result, indent=2, sort_keys=True) + '\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='action', required=True)
    commands.add_parser('slate-plan', help='select stock Slate startup inputs')
    data = commands.add_parser('stage-slate-data', help='stage stock configuration and artwork')
    data.add_argument('--output', type=Path, required=True)
    data.add_argument('--plan-sha256', required=True)
    commands.add_parser('visible-decorations', help='propose stock visible window decorations')
    commands.add_parser('plan', help='print the expected inventory without a build')
    commands.add_parser('c-targets', help='print Meson executable selectors for C programs')
    compare = commands.add_parser('compare-stage', help='compare a pinned Aether development stage')
    compare.add_argument('--stage-root', type=Path, required=True)
    compare.add_argument('--manifest-sha256', required=True)
    compare.add_argument('--payload-sha256', required=True)
    pair = commands.add_parser('verify-pair', help='verify the pinned installed pair and notices')
    pair.add_argument('--candidate', type=Path, required=True)
    pair.add_argument('--manifest', type=Path, required=True)
    pair.add_argument('--manifest-sha256', required=True)
    pair.add_argument('--payload', type=Path, required=True)
    pair.add_argument('--payload-sha256', required=True)
    visible = commands.add_parser('verify-visible-stage', help='verify a staged visible session')
    visible.add_argument('--candidate', type=Path, required=True)
    visible.add_argument('--stage-root', type=Path, required=True)
    visible.add_argument('--manifest-sha256', required=True)
    visible.add_argument('--payload-sha256', required=True)
    visible.add_argument('--package-costs', action='store_true',
                         help='include package dependencies and incremental staged bytes')
    visible.add_argument('--static-linkage', action='store_true',
                         help='check all visible programs with host readelf')
    launch = commands.add_parser('verify-visible-argv', help='verify a packed visible manager launch')
    launch.add_argument('--record', type=Path, required=True)
    for command in (visible, launch):
        command.add_argument('--slate', action='store_true', help='require the Slate selection')
    check = commands.add_parser('inspect', help='check a fresh Meson DESTDIR')
    check.add_argument('--build', type=Path, required=True)
    check.add_argument('--destdir', type=Path, required=True)
    check.add_argument('--linux-development', action='store_true')
    profile = check.add_mutually_exclusive_group()
    profile.add_argument('--runtime-only', action='store_true',
                         help='check only the incomplete Meson runtime tag')
    profile.add_argument('--measurement-runtime', action='store_true',
                         help='check the static Aether runtime tag without manuals')
    check.add_argument('--sysroot', type=Path, help='audit ELF libraries under this root')
    check.add_argument('--libdir', action='append', default=[],
                       help='absolute library directory on target, in search order')
    args = parser.parse_args()
    try:
        if args.action == 'c-targets':
            print(' '.join(c_targets(plan())))
            return
        if args.action == 'compare-stage':
            result = compare_stage(args.stage_root, args.manifest_sha256, args.payload_sha256)
        elif args.action == 'verify-pair':
            result = verify_pair(args.candidate, args.manifest, args.manifest_sha256,
                                 args.payload, args.payload_sha256)
        elif args.action == 'verify-visible-stage':
            result = verify_visible_stage(args.candidate, args.stage_root,
                                          args.manifest_sha256, args.payload_sha256,
                                          slate=args.slate, static_linkage=args.static_linkage,
                                          costs=args.package_costs)
        elif args.action == 'verify-visible-argv':
            result = verify_visible_argv(args.record, slate=args.slate)
        elif args.action == 'stage-slate-data':
            result = stage_slate_data(args.output, args.plan_sha256)
        elif args.action == 'slate-plan':
            result = slate_plan()
        elif args.action == 'visible-decorations':
            result = visible_decorations()
        elif args.action == 'plan':
            result = plan()
        else:
            result = inspect(args.build, args.destdir, args.linux_development,
                             args.runtime_only, args.sysroot, args.libdir,
                             measurement_runtime=args.measurement_runtime)
    except (OSError, ValueError, KeyError, TypeError, RuntimeError,
            subprocess.TimeoutExpired) as exc:
        parser.exit(1, f'package inventory: {exc}\n')
    sys.stdout.write(render(result))


if __name__ == '__main__':
    main()
