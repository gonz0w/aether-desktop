# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2, or any later version.
"""Shared source archive policy and Meson's private distribution hook."""
import os
from pathlib import Path
import shutil
import sys

EXCLUDE = frozenset({
    '.git', '.github', '.planning', '.gsd', '.agents', '.codex',
    'dev-docs', 'AGENTS.md', '.disabled-travis.yml', '.DS_Store',
    '.clang-format', '.editorconfig', '.gitignore', '.mailmap',
})


def excluded(parts):
    return parts[0] in EXCLUDE or '.DS_Store' in parts


def filter_stage(build, stage, source):
    # Only touch Meson's disposable project copy, never the checkout.
    parent = build.resolve(strict=True) / 'meson-dist'
    root = stage.resolve(strict=True)
    checkout = source.resolve(strict=True)
    if (parent.is_symlink() or stage.is_symlink() or root.parent != parent
            or not root.name.startswith('fvwm3-') or root == checkout
            or root in checkout.parents or (root / '.git').exists()
            or not (root / 'meson.build').is_file()):
        raise ValueError('expected a private fvwm3 Meson distribution stage')

    def fail(error):
        raise error

    for directory, dirs, files in os.walk(root, onerror=fail):
        base = Path(directory)
        for name in dirs[:] + files:
            path = base / name
            if not excluded(path.relative_to(root).parts):
                continue
            if name in dirs:
                dirs.remove(name)
            if path.is_symlink() or not path.is_dir():
                path.unlink()
            else:
                shutil.rmtree(path)


if __name__ == '__main__':
    try:
        filter_stage(*(Path(os.environ[key]) for key in
                       ('MESON_BUILD_ROOT', 'MESON_DIST_ROOT', 'MESON_SOURCE_ROOT')))
    except (KeyError, OSError, ValueError) as error:
        sys.exit(f'distribution stage: {error}')
