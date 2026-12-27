# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 2 or any later version.
"""Private test resources for visual XIM and live font withdrawal."""
import hashlib
from pathlib import Path
import shutil
import subprocess
from xml.sax.saxutils import escape


def contrast_theme(root):
    theme = root / 'data/fcitx5/themes/form-contrast'
    theme.mkdir(parents=True)
    (theme / 'theme.conf').write_text(
        '[Metadata]\nName=Form Contrast\nVersion=1\n'
        '[InputPanel]\nNormalColor=#000000\nHighlightColor=#ffffff\n'
        'HighlightBackgroundColor=#000000\n'
        '[InputPanel/Background]\nColor=#ffffff\nBorderColor=#000000\n'
        '[InputPanel/Highlight]\nColor=#000000\n'
        '[InputPanel/TextMargin]\nLeft=5\nRight=5\nTop=5\nBottom=5\n')


def font_match(environment):
    return Path(subprocess.run(
        ['fc-match', '-f', '%{file}', 'DejaVu Sans Mono'],
        env=environment, text=True, capture_output=True, check=True,
        timeout=4).stdout)


def private_fonts(root, environment, mode):
    directory = root / 'form-fonts'
    directory.mkdir()
    source = Path('/usr/share/fonts/truetype/dejavu')
    mono = directory / 'DejaVuSansMono.ttf'
    fallback = directory / 'DejaVuSerif.ttf'
    if mode == 'remove':
        shutil.copyfile(source / mono.name, mono)
    shutil.copyfile(source / fallback.name, fallback)
    cjk = Path('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
    (directory / cjk.name).symlink_to(cjk.resolve(strict=True))
    config = root / 'fonts.conf'
    config.write_text(
        '<fontconfig><dir>' + escape(str(directory)) + '</dir>'
        '<cachedir>' + escape(str(root / 'fc-cache')) + '</cachedir>'
        '<alias><family>DejaVu Sans Mono</family>'
        '<accept><family>DejaVu Serif</family></accept></alias></fontconfig>')
    environment['FONTCONFIG_FILE'] = str(config)
    selected = font_match(environment)
    if selected != (mono if mode == 'remove' else fallback):
        raise RuntimeError(f'unexpected private font {selected}')
    return selected


def observe_font(process, selected, environment, mode):
    # Inspect only the launched Form, never uninstall or truncate a font.
    pid = process.process.pid
    maps = Path(f'/proc/{pid}/maps')
    with maps.open('rb') as stream:
        data = stream.read(1024 * 1024 + 1)
    if len(data) > 1024 * 1024 or str(selected).encode() not in data:
        raise RuntimeError('selected font missing from bounded Form mappings')
    result = dict(pid=pid, mode=mode, mapped=selected.name,
                  sha256=hashlib.sha256(selected.read_bytes()).hexdigest())
    if mode == 'remove':
        selected.unlink()
        matched = font_match(environment)
        if matched != selected.with_name('DejaVuSerif.ttf'):
            raise RuntimeError(f'font fallback failed: {matched}')
        result['after_unlink'] = matched.name
    return result
