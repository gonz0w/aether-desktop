#!/usr/bin/env python3
# This program is free software under the GNU General Public License,
# version 2 or (at your option) any later version.
"""Linux theme profiles for native_surface_acceptance_live --theme-matrix."""
from collections import Counter
import json
import os

from theme_menu_live import (
    CONFIG, Connection, expanded_settings, observe, ratio, reply, request_frame)

PROFILES = {
    f'{palette}-{mode}-{density}-{effect}': (palette, mode, density, effect)
    for palette in ('slate', 'dune', 'grove', 'ink')
    for mode in ('dark', 'light')
    for density in ('compact', 'comfortable')
    for effect in ('opaque', 'tinted', 'high')
}


def settings(profile):
    palette, mode, density, effect = PROFILES[profile]
    return dict(palette=palette, appearance=mode, launcher_density=density,
                transparency=effect != 'opaque', motion=False,
                contrast='high' if effect == 'high' else 'normal')


def prepare(runtime, user, profile, *, build):
    # The uninstalled core checks its install path before reading ModulePath.
    # Use the isolated build only, as in the launcher fixtures.
    os.environ['FVWM_IMAGE_SVG_WORKER'] = str(build.resolve() / 'bin/fvwm-image-svg-worker')
    (user / 'local.config').write_text(''.join(
        f'*FvwmDesktop: {key} {str(value).lower()}\n'
        for key, value in settings(profile).items()) +
        'AddToFunc StartFunction I Module FvwmMFL\n')


def verify_settings(runtime, display, profile, bounded):
    endpoint = runtime.root / ('fvwm_mfl_' + display.replace(':', '_') + '.sock')
    bounded('private MFL endpoint', endpoint.exists)
    rpc = Connection(endpoint)
    expected = settings(profile)
    try:
        rpc.record()
        observe(rpc, 'ready')
        for group, keys in [('appearance', ('palette', 'appearance', 'contrast')),
                            ('desktop', ('launcher_density',)),
                            ('effects', ('motion', 'transparency'))]:
            rpc.send(request_frame(group, resource='settings', scope='group:' + group))
            values = expanded_settings(reply(rpc, group))['settings']
            for key in keys:
                assert values[key]['effective'] == expected[key], (key, values[key])
        rpc.send(request_frame('styles', resource='menu-styles', limit=16))
        style, = (s for s in reply(rpc, 'styles')['menu_styles']
                  if s['name'] == 'SlateLauncherStyle')
        expected['opacity_percent'] = style['opacity_percent']
        assert style['opacity_percent'] == (94 if profile.endswith('-tinted') else 100)
    finally:
        rpc.close()
    return expected


def colors(profile):
    palette, mode, _, effect = PROFILES[profile]
    tokens = json.loads((CONFIG / 'palettes.json').read_text())[palette][mode]
    values = {k: int(v[1:], 16) for k, v in tokens.items()}
    if effect == 'high':
        surface = 0 if mode == 'dark' else 0xffffff
        text = 0xffffff - surface
        accent = values['accent']
        if ratio(accent, surface) < 4.5:
            accent = text
        values.update(surface=surface, text=text, raised=surface, muted=text,
                      accent=accent, on_accent=max((0, 0xffffff), key=lambda c: ratio(c, accent)))
    return values


def measure(rows, phase, profile):
    """Use the observed field and solid glyph pixels, excluding highlight fills."""
    colorset = colors(profile)
    counts = Counter(p for line in rows for p in line)
    background = counts.most_common(1)[0][0]
    text = colorset['text']
    assert counts[text] >= 12, (phase, hex(text), counts.most_common(5))
    contrast = ratio(text, background)
    assert contrast >= 4.5, (phase, contrast)
    result = dict(field=f'{background:06x}', text=f'{text:06x}', contrast=contrast)
    if phase == 'session-menu':
        muted = colorset['muted']
        assert counts[muted] >= 12
        result['muted_contrast'] = ratio(muted, background)
        assert result['muted_contrast'] >= 4.5, result
    return result
