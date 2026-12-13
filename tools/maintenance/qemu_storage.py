# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2, or any later version.
"""Read-only QEMU job admission over explicitly owned generated roots."""
from pathlib import Path
import os
import shutil
import stat
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'temper'))
import storage_guard as guard

GIB = 1024**3
RESERVE = 200 * GIB


def canonical_root(checkout):
    checkout = Path(checkout).resolve()
    if not (checkout / '.git').exists():
        return checkout  # Exported source fixtures have no linked Git worktrees.
    result = subprocess.run(['git', 'rev-parse', '--git-common-dir'], cwd=checkout,
        capture_output=True, text=True, check=True, timeout=10)
    common = Path(result.stdout.strip())
    if not common.is_absolute():
        common = checkout / common
    return common.resolve().parent


def remap(path, checkout, canonical):
    path = Path(os.path.abspath(path))
    try:
        return canonical / 'builddir' / path.relative_to(checkout / 'builddir')
    except ValueError:
        return path


def anchor(path):
    """Find a real existing directory without creating output to measure it."""
    path = Path(path)
    while True:
        try:
            info = path.lstat()
        except FileNotFoundError:
            if path.parent == path:
                raise
            path = path.parent
            continue
        if not stat.S_ISDIR(info.st_mode):
            raise ValueError('storage root/ancestor must be a real directory')
        return path



def check_groups(groups, budget, reserve):
    """One aggregate byte budget; each filesystem keeps its own free reserve."""
    problems = guard.check_capacity(sum(g['allocated'] for g in groups),
        sum(g['free'] for g in groups), sum(g['peak'] for g in groups), budget, 0)
    for group in groups:
        problems.extend(guard.check_capacity(group['allocated'], group['free'],
                                             group['peak'], budget, reserve))
    if problems:
        raise ValueError('storage preflight: ' + '; '.join(problems))


def preflight(args, checkout, output_peak, cache_peak):
    """Return checked destinations and receipt. Never allocate or delete output.

    This is a point-in-time estimate, not a quota, reservation or concurrent lock.
    Explicit external roots must include every retained external job/cache root;
    the gate cannot discover unlisted arbitrary files elsewhere on the host.
    """
    checkout = Path(checkout).resolve()
    canonical = canonical_root(checkout)
    budget = getattr(args, 'image_budget_gib', 20)
    if type(budget) is not int or budget <= 0:
        raise ValueError('image budget must be a positive integer GiB value')
    output = remap(args.output, checkout, canonical)
    cache = remap(args.cache, checkout, canonical)
    roots = [canonical / 'builddir'] + [
        remap(path, checkout, canonical) for path in getattr(args, 'storage_root', [])]
    for root in roots:
        if root.is_symlink() or any(root.resolve() == owner or
                root.resolve() in owner.parents for owner in (checkout, canonical)):
            raise ValueError('storage root must not alias or contain source')
    roots = sorted(set(root.resolve() for root in roots))
    for root in roots:
        for owner in (checkout, canonical):
            if owner in root.parents and not root.is_relative_to(owner / 'builddir'):
                raise ValueError('storage root inside source must be under builddir')
    groups = {}
    for root in roots:
        existing = anchor(root)
        device = existing.stat().st_dev
        group = groups.setdefault(device, dict(roots=[], existing=[],
            allocated=0, free=shutil.disk_usage(existing).free, peak=0))
        group['roots'].append(str(root))
        if root.exists():
            group['existing'].append(root)
    for path, peak in ((output, output_peak), (cache, cache_peak)):
        owners = [root for root in roots if path == root or root in path.parents]
        if not owners:
            raise ValueError('output/cache must be covered by an explicit storage root')
        owner = max(owners, key=lambda root: len(root.parts))
        current = path
        while current != owner:
            if current.is_symlink():
                raise ValueError('output/cache path must not traverse symlinks')
            current = current.parent
        device = anchor(path).stat().st_dev
        if device not in groups:
            raise ValueError('mounted output/cache needs its own explicit storage root')
        groups[device]['peak'] += peak
    for group in groups.values():
        group['allocated'] = guard.allocated_bytes(group.pop('existing'))
    values = list(groups.values())
    check_groups(values, budget * GIB, RESERVE)
    receipt = dict(allocated_bytes=sum(g['allocated'] for g in values),
        peak_bytes=output_peak + cache_peak, budget_bytes=budget * GIB,
        reserve_bytes=RESERVE, filesystems=values)
    return output, cache, receipt
