# SPDX-License-Identifier: GPL-2.0-or-later
"""Read-only host reconciliation of the registered #684 stage and spent kit."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest.mock import patch


HERE = Path(__file__).resolve().parent
DESKTOP = HERE.parents[2]
AETHER = 'd3b2ebd5b333fd1e2799ab9ac14d697c7960c6d0'
KIT = 'eaf9db499a17d3d5a8f79df372dc2fa6152c03add85c41ccbccf245e1de2490c'
OBSERVER = '37a8318de6f9fac25832e77a6911fd8b2eb243c458fb884302ad29a38e351b08'
WINDOW = '0a25572b3cb09429de8e175a88882201ffac8e56efcb04e343fd46c3f5e6923e'
ADAPTER = '1f73e2f42ad662f123f3b3b3170519e6bbb67a16adeec87426fc76d68c3f1793'


def check(ok, message):
    if not ok:
        raise ValueError(message)


def pinned(path, expected):
    check(path.is_file() and not path.is_symlink(), path.name)
    data = path.read_bytes()
    check(hashlib.sha256(data).hexdigest() == expected, path.name)
    return data


def selection(registry, pins):
    check(pins == registry.OFFLINE_SLATE_ORDER and registry.offline_slate(pins, False),
          'different selection')
    try:
        registry.offline_slate(pins, True)
    except ValueError:
        return
    raise ValueError('network mode accepted')


def corpus():
    sys.path.insert(0, str(DESKTOP / 'tests/live_x'))
    import compatibility_live

    with tempfile.TemporaryDirectory() as scratch:
        compatibility_live.stage(compatibility_live.FIXTURES, Path(scratch))
    return compatibility_live.FROZEN


def prepare(root):
    def git(*args):
        return subprocess.check_output(['git', *args], cwd=root, text=True).strip()

    check(git('rev-parse', 'HEAD') == AETHER and not git('status', '--porcelain'),
          'expected clean registered Aether checkout')
    sys.path.insert(0, str(root / 'scripts'))
    import audit_desktop as audit
    import desktop_selection as registry
    import personal_vm_kit as media

    stage = root / 'userland/build/iso29'
    logs = root / 'zig-out/iso29'
    kit = stage / 'serial-kit'
    host = json.loads(pinned(HERE / 'host.json',
        'eb4ad639f93da7c282ade48fe53717b8b5396c0de5b7d40f4d3ab466020a90a9'))
    pins = host['sha256']
    pair = pins['origins.json'], pins['payloads.json']
    selection(registry, pair)
    for other in (registry.PLANNED_OFFLINE, registry.PLANNED_NETWORK):
        for mixed in (other, (other[0], pair[1]), (pair[0], other[1])):
            try:
                selection(registry, mixed)
            except ValueError:
                continue
            raise ValueError('accepted another or mixed selection')
    pinned(HERE / 'pair.json', pins['pair.json'])
    plan = json.loads(pinned(HERE / 'personal-slate-plan.json', pins['personal-slate-plan.json']))
    check(plan['commit'] == host['desktop'] and len(plan['argv']) == 9
          and plan['argv'] == audit.personal_plan()['argv'], 'personal launch')
    # The stock audit defaults to the earlier personal plan. Bind only this
    # capture to the registered order pair, without changing either checkout.
    with patch.object(audit, 'PLAN_SHA', pins['personal-slate-plan.json']), \
            patch.object(audit, 'personal_plan', return_value=plan):
        rows, _, snapshot, assets = audit.capture(stage / 'visible-pkg', pair)
    check(snapshot == host['snapshot_sha256'] and len(rows) == 131, 'package drift')
    programs = {name: row['sha256'] for name, row in rows.items() if row['mode'] == '0755'}
    check(len(programs) == 6, 'executable inventory')

    receipt = json.loads(pinned(logs / 'receipt.json',
        '138c98dc43797881c9275684a59d2223c8471dfac8a895a1c1ac418ccfdb29d8'))
    spec = json.loads(pinned(kit / 'kit.json', KIT))
    check(receipt['pin'] == KIT and spec == receipt['kit'] and 'private_peer' not in spec
          and set(spec['inputs']) == {'system', 'seed', 'peer'}, 'offline kit')
    seed, boot = media.validate(kit, KIT)
    check(seed == spec['seed'] and boot == receipt['boot'], 'media mismatch')
    for name, digest in receipt['files'].items():
        pinned(root / name, digest)
    peer = pinned(kit / 'cold/owner.bin', host['fit']['raw_sha256'])
    check(spec['inputs']['peer'] == host['fit']['raw_sha256'] and
          media.verify_map(kit / 'cold/install/bin/aether', peer) == spec['mapped'],
          'owner mapping')
    payload = pinned(kit / 'seed/native-c.bin', spec['inputs']['seed'])
    pinned(kit / 'cold/native-c.bin', spec['inputs']['system'])
    check(len(payload) <= 8388608 and media.vm.guest_seconds('package-seed', True) == 1500,
          'installer limits')
    pinned(logs / 'window.py', WINDOW)
    pinned(DESKTOP / 'tools/maintenance/aether_host.py', OBSERVER)
    pinned(HERE / 'host_gate.py', ADAPTER)
    claim = json.loads((logs / 'claimed29.json').read_bytes())
    check(claim['kit'] == KIT and claim['driver'] == receipt['files']['zig-out/iso29/check29.py'],
          'expected spent attempt receipt')
    return dict(aether=AETHER, desktop=host['desktop'], snapshot=snapshot,
                corpus=corpus(), module_probe_present=any(
                    Path(path).name == 'module-fd-probe' for path in rows),
                payload_count=len(rows), launch=plan['argv'],
                manifest=pair[0], payloads=pair[1], programs=programs,
                embedded=assets, installer_bytes=len(payload), kit=KIT,
                controller_base=WINDOW, observer=OBSERVER, adapter=ADAPTER,
                media=receipt['files'],
                scope='host-only', previous_attempt='spent', qualified=False)


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('usage: checkpoint.py AETHER_CHECKOUT')
    print(json.dumps(prepare(Path(sys.argv[1]).resolve()), indent=2, sort_keys=True))
