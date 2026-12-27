#!/usr/bin/env python3
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License, version 2 or later.
"""Qualify actual palette, overview, inspector and shipped bar AT-SPI controls.

The integration lead runs this on the owned native Linux candidate. Each profile
uses a fresh client process and the continuity harness's exact private Desktop,
core, module relay, accessibility bus, captures and cleanup. No product response
is substituted. Inspector entry uses an explicit test binding to `inspect all`;
it is not evidence of inspector menu entry. Never repair a Form's focus here.

Run once with --build BUILD --artifacts-dir NEW --profiles slate-dark dune-light
classic-large. Preserve failures; one diagnosed repair is the owner's limit.
Use --surfaces inspector bar to resume only those surfaces in a new artifact
directory; omitted surfaces receive no fresh result from that run.
Add --theme-states to compare rendered controls and accessible transitions.
Use --theme-matrix separately to run the complete Linux theme checkpoint.
Each matrix case also observes effective settings and unavailable Session
feedback without initiating an operation on the system.
Generic stale/absence/scale cases reuse their separately recorded evidence.
"""
import argparse
from collections import Counter
from functools import partial
import json
from pathlib import Path
import subprocess
import sys
import time

import theme_matrix_live as matrix

from inspector_live import form_text, inspector_frame
from live_x_harness import wait_for_predicate
from log_echo import echo_messages
from native_control_continuity_live import (
    CALLER, PROFILES, desktop_commands, digest, mapped_root_windows, run)

PALETTE = 'Action palette'
OVERVIEW = 'Window and workspace overview'
INSPECTOR = 'Configuration inspector'
QUERY = 'continuity'
FILTER = 'font'
SURFACES = ('palette', 'overview', 'inspector', 'bar')
STATES = ('VISIBLE', 'SHOWING', 'ENABLED', 'SENSITIVE', 'FOCUSABLE',
          'FOCUSED', 'EDITABLE', 'SELECTABLE', 'SELECTED', 'CHECKED')


def has(assistive, node, state):
    assistive.pump()
    return node.get_state_set().contains(getattr(assistive.Atspi.StateType, state))


def sample(assistive, node):
    value = {'path': node.path, 'name': node.get_name(),
             'role': int(node.get_role()), 'states': {
                 state: has(assistive, node, state) for state in STATES}}
    if node.get_role() == assistive.Atspi.Role.PUSH_BUTTON:
        action = assistive.Atspi.Action
        count = action.get_n_actions(node)
        assert 0 <= count <= 1, value
        value['actions'] = [action.get_action_name(node, i) for i in range(count)]
    return value


def one(assistive, tree, role, name):
    found = [node for node in tree[2] if node.get_role() ==
             getattr(assistive.Atspi.Role, role) and node.get_name() == name]
    assert len(found) == 1, (role, name, len(found))
    return found[0]


def activate(assistive, node):
    # Actions are attempted once. Discovery retries never conceal refusal.
    assert assistive.Atspi.Action.get_n_actions(node) == 1
    assert assistive.Atspi.Action.get_action_name(node, 0)
    assert assistive.Atspi.Action.do_action(node, 0)


def snapshot(assistive, title):
    def discover():
        try:
            tree = assistive.tree(title)
            if tree is None:
                return None
            app, root, controls = tree
            expected = (assistive.Atspi.Role.FRAME if title == 'SlateBar'
                        else assistive.Atspi.Role.DIALOG)
            assert root.get_role() == expected
            value = {'bus': app.app.bus_name, 'root': sample(assistive, root),
                     'controls': [sample(assistive, node) for node in controls]}
            for node, item in zip(controls, value['controls']):
                if node.get_role() == assistive.Atspi.Role.LIST:
                    count = node.get_child_count()
                    assert 0 <= count <= 8192
                    children = [node.get_child_at_index(i) for i in range(count)]
                    if any(child is None for child in children):
                        return None
                    item['rows'] = [sample(assistive, child) for child in children]
            return value
        except assistive.GLib.Error:
            # A replaced Form may retire during discovery. Only this bounded
            # read retries; activate() and all action refusals remain assertions.
            return None
    return wait_for_predicate('assistive snapshot ' + title, discover,
                              time.monotonic() + 6)


def surface_flow(*, args, profile, runtime, view, core, probe, records,
                 assistive, environment, evidence, caller, capture):
    assert assistive is not None
    evidence['scope'] = ('actual native consumer AT-SPI actions and focus return: '
                         + ', '.join(args.surfaces))
    evidence['inputs'][str(Path(__file__).resolve())] = digest(__file__)
    buttons = (args.build / 'modules/FvwmButtons/FvwmButtons').resolve()
    evidence['binaries'][str(buttons)] = digest(buttons)
    result = {'scope': 'optional Form and named command Buttons profiles',
        'selected_surfaces': args.surfaces,
        'omitted_surfaces': [name for name in SURFACES
                             if name not in args.surfaces],
        'exclusions': ['embedded Panel/Tray controls', 'swallowed clients',
            'unnamed and noncommand Buttons records',
            'universal desktop or third-party application accessibility'],
        'reused_cases': 'generic stale, absent bus and scale evidence; not rerun',
        'surfaces': {}}
    evidence['surface_acceptance'] = result
    serial = 0

    def bounded(label, predicate, seconds=6):
        return wait_for_predicate(label, predicate, time.monotonic() + seconds,
                                  process=core)

    if profile in matrix.PROFILES:
        evidence['inputs'][matrix.__file__] = digest(matrix.__file__)
        worker = args.build.resolve() / 'bin/fvwm-image-svg-worker'
        evidence['binaries'][str(worker)] = digest(worker)
        result['settings'] = matrix.verify_settings(runtime, evidence['display'], profile, bounded)

    def render(window, phase, previous=None, minimum=3, menu=False, left=0):
        from theme_menu_live import CONFIG, capture as save, pixels, ratio

        attr = view.attributes(window)
        assert attr and attr.map_state == 2

        if menu and profile in matrix.PROFILES:
            tokens = matrix.colors(profile)
            fill, ink = tokens['accent'], tokens['on_accent']
            assert ratio(fill, ink) >= 4.5
        elif menu:
            palettes = json.loads((CONFIG / 'palettes.json').read_text())
            colors = (palettes['dune']['light'] if profile == 'dune-light'
                      else palettes['slate']['dark'])
            fill, ink = (int(colors[k][1:], 16) for k in ('accent', 'on_accent'))
            assert ratio(fill, ink) >= 4.5

        def read():
            rows = pixels(view, window, attr.width, attr.height)
            if menu:
                # Home can paint the highlight before its label reaches X.
                band = [row for row in rows if row.count(fill) > attr.width // 2]
                # In high contrast the border can match the label ink.
                # Only count lettering inside the highlighted band.
                if len(band) < 24 or sum(row[5:-5].count(ink) for row in band) < 12:
                    return None
            return rows

        rows = bounded(phase + ' painted', read)
        assert any(pixel != rows[0][0] for row in rows for pixel in row), phase
        path = args.artifacts_dir / profile / (phase + '.png')
        result.setdefault('renders', {})[phase] = {
            'size': [attr.width, attr.height], 'sha256': save(path, rows)}
        if profile in matrix.PROFILES and phase in (
                'session-menu', 'bar-session', 'palette-empty', 'overview-empty',
                'inspector-settings', 'session-panel'):
            result['renders'][phase]['roles'] = matrix.measure(rows, phase, profile)
        if previous is not None:
            assert len(rows) == len(previous) and len(rows[0]) == len(previous[0])
            changes = Counter((a, b) for old, new in zip(previous, rows)
                              for a, b in zip(old[left:], new[left:]) if a != b)
            assert changes, phase
            (a, b), count = changes.most_common(1)[0]
            contrast = ratio(a, b)
            result['renders'][phase]['transition'] = {
                'from': f'{a:06x}', 'to': f'{b:06x}', 'pixels': count, 'ratio': contrast}
            assert count >= 12 and contrast >= minimum, (phase, count, contrast)
        return rows

    def local_rect(tree, node):
        api = assistive.Atspi
        frame = api.Component.get_extents(tree[1], api.CoordType.SCREEN)
        rect = api.Component.get_extents(node, api.CoordType.SCREEN)
        x, y = rect.x - frame.x, rect.y - frame.y
        assert 0 <= x <= frame.width - rect.width and 0 <= y <= frame.height - rect.height
        return x, y, rect.width, rect.height

    def opened(title):
        window = view.wait(title)
        bounded(title + ' automatically focused', lambda: view.within(window))
        evidence['focus_samples'].append({'phase': title + ' opened',
            'window': window, 'focus': view.focus(), 'caller': caller})
        return window

    def returned(title):
        bounded(title + ' closes and restores original caller', lambda:
            view.named(title) is None and view.focus() == caller)
        evidence['focus_samples'].append({'phase': title + ' returned',
            'focus': view.focus(), 'caller': caller})

    def text(node):
        return assistive.Atspi.Text.get_text(node, 0, -1)

    def type_ascii(value):
        assert value.isascii() and value.islower() and len(value) <= 32
        for character in value:
            view.key(character)

    def palette_state():
        nonlocal serial
        serial += 1
        assert serial <= 128
        token = 'surface' + str(serial)
        prefix = 'Echo FVWM_PALETTE_STATE ' + token + ' '
        probe.command('SendToModule FvwmDesktop palette-state ' + token)
        command = bounded('actual palette state ' + token, lambda:
            next((line for line in desktop_commands(records)
                  if line.startswith(prefix)), None), 3)
        state = json.loads(bytes.fromhex(command[len(prefix):]))
        return state if state.get('open') and state.get('native_ready') else None

    for surface, title, key in (('palette', PALETTE, 'a'),
                                ('overview', OVERVIEW, 'o')):
        if surface not in args.surfaces:
            continue
        assert view.focus() == caller
        view.chord(key)
        window = opened(title)
        tree = assistive.wait(title, lambda tree: any(
            node.get_role() == assistive.Atspi.Role.LIST and
            node.get_name() == 'Matches' and node.get_child_count() > 0
            for node in tree[2]))
        query = one(assistive, tree, 'TEXT', 'Query')
        assert has(assistive, query, 'EDITABLE')
        bounded(title + ' Query focused', lambda: has(assistive, query, 'FOCUSED'))
        bounded(title + ' initial publication acknowledged', palette_state)
        entry = {'entry': 'shipped Super+' + key, 'window': window,
                 'initial': snapshot(assistive, title)}
        result['surfaces'][title] = entry
        if args.theme_states:
            token = 'zzzznomatchzzzz'
            type_ascii(token)
            bounded(title + ' unmatched query', lambda: text(query) == token)
            view.key('F3')
            empty = assistive.wait(title, lambda t: any(
                n.get_role() == assistive.Atspi.Role.LIST and n.get_name() == 'Matches'
                and n.get_child_count() == 0 for n in t[2]))
            bounded(title + ' empty publication acknowledged', palette_state)
            assert has(assistive, query, 'FOCUSED')
            entry['empty'] = sample(assistive, one(assistive, empty, 'LIST', 'Matches'))
            hint = 'No matches. Clear Query and press F3.'
            help_text = 'Tab: query/list. Arrows: focus. Space: select. Esc: close.'

            def has_hint(tree, name):
                return any(n.get_role() == assistive.Atspi.Role.LABEL and
                           n.get_name() == name for n in tree[2])

            assistive.wait(title, lambda t: has_hint(t, hint))
            entry['empty_hint'] = hint
            render(window, surface + '-empty')
            for _ in token:
                view.key('BackSpace')
            bounded(title + ' editable after no matches', lambda: text(query) == '')
            view.key('F3')
            assistive.wait(title, lambda t: has_hint(t, help_text) and any(
                n.get_role() == assistive.Atspi.Role.LIST and
                n.get_child_count() > 0 for n in t[2]))
            bounded(title + ' cleared filter acknowledged', palette_state)
            evidence['checks'].append(title + ' empty hint and clear/F3 recovery')
        type_ascii(QUERY)
        bounded(title + ' native query text', lambda: text(query) == QUERY)
        activate(assistive, one(assistive, tree, 'PUSH_BUTTON', 'Filter (F3)'))
        tree = assistive.wait(title, lambda tree: any(
            node.get_role() == assistive.Atspi.Role.LIST and
            node.get_child_count() == 1 and
            (child := node.get_child_at_index(0)) is not None and
            child.get_name().startswith('Window: ' + CALLER)
            for node in tree[2]))
        bounded(title + ' filtered publication acknowledged', palette_state)
        listing = one(assistive, tree, 'LIST', 'Matches')
        row = listing.get_child_at_index(0)
        assert row is not None and row.get_role() == assistive.Atspi.Role.LIST_ITEM
        if args.theme_states:
            assert has(assistive, query, 'FOCUSED')
            assert not has(assistive, row, 'FOCUSED')
            query_image = render(window, surface + '-query')
            if surface == 'overview':
                # Metadata survives the paint-only abbreviation. Inspect the
                # trailing three isolated dot strokes within the row itself.
                assert ' role' in row.get_name()
                x, y, width, height = local_rect(tree, row)
                band = query_image[y:y+height]
                background = Counter(p for line in band for p in line[x:x+width]).most_common(1)[0][0]
                # Subpixel antialiasing leaves faint color in the gaps.
                # Count only distinct, high-contrast strokes.
                from theme_menu_live import ratio
                ink_pixels = {p for line in band for p in line[x:x+width]
                              if ratio(p, background) >= 2}
                columns = [i for i in range(x, x + width)
                           if any(line[i] in ink_pixels for line in band)]
                assert columns and columns[-1] < x + width - 1
                strokes = []
                for i in columns:
                    if not strokes or i != strokes[-1][-1] + 1:
                        strokes.append([])
                    strokes[-1].append(i)
                assert len(strokes) >= 3
                for stroke in strokes[-3:]:
                    ink = [j for j, line in enumerate(band)
                           if any(line[i] in ink_pixels for i in stroke)]
                    assert max(ink) - min(ink) < height // 4 and min(ink) >= height // 2, ink
                entry['ellipsis'] = strokes[-3:]
        view.key('Tab')
        if args.theme_states:
            bounded(title + ' focus leaves query', lambda:
                has(assistive, row, 'FOCUSED') and not has(assistive, query, 'FOCUSED'))
            entry['before_space'] = sample(assistive, row)
            assert not entry['before_space']['states']['SELECTED']
            focus_image = render(window, surface + '-focus', query_image)
        view.key('space')
        bounded(title + ' actual selected focused caller row', lambda:
            has(assistive, row, 'SELECTED') and has(assistive, row, 'FOCUSED'))
        assert has(assistive, row, 'SELECTABLE')
        entry['selected'] = snapshot(assistive, title)
        if args.theme_states:
            render(window, surface + '-selected', focus_image, minimum=4.5)
        else:
            entry['capture'] = capture()
        before = len(desktop_commands(records))
        activate(assistive, one(assistive, tree, 'PUSH_BUTTON', 'Activate (Enter)'))
        returned(title)
        entry['core_activation'] = bounded(title + ' real core focus command', lambda:
            next((line for line in desktop_commands(records)[before:]
                  if line.startswith('Send_Palette ') and
                  len(line.split()) == 5 and line.split()[-2] != '-'), None))
        entry['returned_focus'] = view.focus()
        # Reopen independently to qualify the native Escape path as well.
        view.chord(key)
        opened(title)
        view.key('Escape')
        returned(title)
        entry['escape_returned_focus'] = view.focus()
        evidence['checks'].append(title + ': names, roles, query, selected/focused '
            'caller row, real assistive activation/core outcome and Escape return')

    if 'inspector' in args.surfaces:
        # This binding invokes the existing command. It makes no menu-entry claim.
        probe.command('Key F9 A 4 SendToModule FvwmDesktop inspect all')
        view.chord('F9')
        inspector = opened(INSPECTOR)

        def inspection_page(filter_value, previous=None):
            lines = probe.snapshot()
            frame = inspector_frame(lines)
            rendered = form_text(lines)
            expected = 'Snapshot scope: all; filter: ' + filter_value
            if (frame and frame != previous and expected in rendered and
                    'Separate point-in-time observations;' in rendered):
                return {'frame': frame, 'lines': lines, 'rendered': rendered}
            return None

        first = bounded('completed initial native inspector result',
                        lambda: inspection_page(''), 10)
        tree = assistive.wait(INSPECTOR)
        field = one(assistive, tree, 'TEXT', 'Filter')
        assert has(assistive, field, 'EDITABLE')
        choices = [node for node in tree[2]
                   if node.get_role() == assistive.Atspi.Role.RADIO_BUTTON]
        assert {node.get_name() for node in choices} == {
            'All', 'Settings', 'Theme', 'Bindings', 'Layout', 'Sources', 'Commands'}
        assert [node.get_name() for node in choices
                if has(assistive, node, 'CHECKED')] == ['All']
        entry = {'entry': 'test-owned Super+F9 invokes existing inspect all',
                 'initial_result': first, 'initial': snapshot(assistive, INSPECTOR)}
        result['surfaces'][INSPECTOR] = entry

        def focused_control(previous=None):
            def changed(tree):
                focused = [node for node in tree[2]
                           if has(assistive, node, 'FOCUSED')]
                return len(focused) == 1 and focused[0].path != previous

            current = assistive.wait(INSPECTOR, changed)
            focused = [node for node in current[2]
                       if has(assistive, node, 'FOCUSED')]
            assert len(focused) == 1
            return focused[0]

        focused = focused_control()
        entry['initial_focused'] = sample(assistive, focused)
        entry['filter_traversal'] = []
        assert focused.get_role() == assistive.Atspi.Role.RADIO_BUTTON
        assert focused.get_name() == 'All' and has(assistive, focused, 'CHECKED')
        if args.theme_states:
            original = render(inspector, 'inspector-all')
            for node in choices:
                x, y, _, side = local_rect(tree, node)
                # Sample inside the relief and focus rings, before the label.
                mark = [line[x+4:x+side-4] for line in original[y+4:y+side-4]]
                assert len({p for line in mark for p in line}) >= 2, node.get_name()
                center = side // 2 - 4
                assert (mark[center][center] != mark[0][0]) == (node.get_name() == 'All')
            evidence['checks'].append('seven visible radios and one filled center')
            view.key('Tab')
            second = focused_control(focused.path)
            assert second.get_name() == 'Settings'
            assert has(assistive, focused, 'CHECKED') and not has(assistive, second, 'CHECKED')
            moved = render(inspector, 'inspector-focus', original)
            for choice in (second, focused):
                if choice == focused:
                    view.chord('Tab', 'Shift_L')
                    assert focused_control(second.path).path == focused.path
                view.key('space')
                bounded('exclusive ' + choice.get_name(), lambda:
                    [n.path for n in choices if has(assistive, n, 'CHECKED')] == [choice.path]
                    and has(assistive, choice, 'FOCUSED'))
                if choice == second:
                    render(inspector, 'inspector-settings', moved)
        # Choice and Input controls share native source-order Tab traversal. Observe
        # every actual focus transition instead of repairing focus on the Input.
        for step in range(16):
            if focused.path == field.path:
                break
            previous = focused.path
            view.key('Tab')
            focused = focused_control(previous)
            entry['filter_traversal'].append({'key': 'Tab', 'step': step + 1,
                'previous': previous, 'focused': sample(assistive, focused)})
        assert focused.path == field.path and has(assistive, field, 'FOCUSED')
        type_ascii(FILTER)
        bounded('inspector native Filter text', lambda: text(field) == FILTER)
        activate(assistive, one(assistive, tree, 'PUSH_BUTTON', 'Apply'))
        entry['applied_result'] = bounded('completed new filtered native inspector result',
            lambda: inspection_page(FILTER, first['frame']), 10)
        tree = assistive.wait(INSPECTOR, lambda tree: any(
            node.get_role() == assistive.Atspi.Role.TEXT and
            node.get_name() == 'Filter' and text(node) == FILTER for node in tree[2]))
        opened(INSPECTOR)
        entry['applied'] = snapshot(assistive, INSPECTOR)
        if args.theme_states:
            render(view.wait(INSPECTOR), 'inspector-applied')
        else:
            entry['capture'] = capture()
        view.key('Escape')
        returned(INSPECTOR)
        entry['returned_focus'] = view.focus()
        evidence['checks'].append('inspector initial checked Choice focus and '
            'native Tab traversal to editable Filter; real Apply produces new '
            'completed filtered snapshot; Escape return')

    if profile in matrix.PROFILES and 'bar' in args.surfaces:
        title = 'Session and services'
        probe.command('SendToModule FvwmDesktop session-panel')
        # A pending status form can be replaced before keyboard entry.
        tree = assistive.wait(title, lambda t: any(
            n.get_role() == assistive.Atspi.Role.LABEL and
            n.get_name().startswith('Session request unavailable') for n in t[2]))
        panel = opened(title)
        status = one(assistive, tree, 'LABEL', 'No session owner (direct/external login).')
        assert has(assistive, status, 'SHOWING')
        labels = [n.get_name() for n in tree[2] if n.get_role() == assistive.Atspi.Role.LABEL]
        assert not any(label.endswith(('...', '…')) for label in labels), labels
        assert 'Session request unavailable. Apps still run.' in labels, labels
        assert 'Poweroff: session owner unavailable' in labels, labels
        result['session_labels'] = labels
        for name in ('Close', 'Refresh', 'Settings'):
            button = one(assistive, tree, 'PUSH_BUTTON', name)
            assert has(assistive, button, 'ENABLED')
            assert assistive.Atspi.Action.get_n_actions(button) == 1
            local_rect(tree, button)
        render(panel, 'session-panel')
        view.key('Escape')
        returned(title)
        evidence['checks'].append('unmanaged Session status, named actions and Escape')

    if 'bar' in args.surfaces:
        view.chord('F6')
        tree = assistive.wait('SlateBar')
        bar = opened('SlateBar')

        def keyboard_status():
            path = core.log_path.with_name('core-debug.log')

            def messages():
                return [line for line in echo_messages(path.read_text())
                        if line.startswith('FVWM_BUTTONS_KEYBOARD_STATUS ')]

            before = len(messages())
            probe.command('SendToModule SlateBar KeyboardStatus')
            line = bounded('shipped bar native keyboard status', lambda:
                (values[-1] if len(values := messages()) > before else None), 3)
            fields = line.split()
            assert len(fields) == 10 and all(v.isdigit() for v in fields[1:])
            return [int(value) for value in fields[1:]]

        status = keyboard_status()
        assert status[1] == 1 and status[2] == 1 and status[8] == view.focus()
        applications = one(assistive, tree, 'PUSH_BUTTON', 'Applications')
        bounded('shipped Applications actually focused', lambda:
                has(assistive, applications, 'FOCUSED'))
        names = {node.get_name() for node in tree[2]}
        assert {'Applications', 'Windows', '1', '2', '3', '4'} <= names, names
        assert all(node.get_role() == assistive.Atspi.Role.PUSH_BUTTON and
                   node.get_name() for node in tree[2])
        for node in tree[2]:
            if has(assistive, node, 'ENABLED'):
                assert has(assistive, node, 'FOCUSABLE'), node.get_name()
        assert has(assistive, applications, 'ENABLED')
        entry = {'entry': 'shipped Super+F6', 'keyboard_status': status,
            'focused': snapshot(assistive, 'SlateBar'),
            'capture': None if args.theme_states else capture(), 'disabled_controls': [sample(assistive, node)
                for node in tree[2] if not has(assistive, node, 'ENABLED')]}
        result['surfaces']['SlateBar'] = entry
        if args.theme_states:
            check_bar(assistive, tree, view, bar, bounded, render, entry, profile)
            evidence['checks'].append('disabled Tray refusals, target extents, bidirectional '
                                      'bar traversal and Session menu Escape')
        # The shipped disabled button titled Tray is a command record, distinct
        # from embedded b_Tray records excluded by the optional Buttons profile.
        before = mapped_root_windows(view)
        activate(assistive, applications)
        entry['mapped_menu_windows'] = sorted(bounded('assistive Applications opens '
            'real native menu', lambda: mapped_root_windows(view) - before))
        view.key('Escape')
        bounded('Applications Escape returns to bar', lambda:
            not (mapped_root_windows(view) - before) and view.within(bar))
        view.key('Escape')
        bounded('bar Escape returns original caller', lambda: view.focus() == caller)
        entry['returned_focus'] = view.focus()
        evidence['checks'].append('shipped bar named command roles and keyboard '
            'enabled/focused states; real assistive Applications menu; '
            'two Escape caller return')


def check_bar(assistive, tree, view, bar, bounded, render, entry, profile):
    api = assistive.Atspi
    tray = one(assistive, tree, 'PUSH_BUTTON', 'Tray')
    assert not any(has(assistive, tray, state) for state in
                   ('ENABLED', 'SENSITIVE', 'FOCUSABLE', 'FOCUSED'))
    assert api.Action.get_n_actions(tray) == 1
    assert not api.Action.do_action(tray, 0)
    assert not api.Component.grab_focus(tray)
    enabled = [n for n in tree[2] if has(assistive, n, 'ENABLED')]
    assert enabled[-1].path == tree[2][-1].path
    assert enabled[0].get_name() == 'Applications'
    assert enabled[-1].get_name() == 'Session'
    entry['targets'] = []
    for node in tree[2]:
        rect = api.Component.get_extents(node, api.CoordType.SCREEN)
        target = [node.get_name(), rect.x, rect.y, rect.width, rect.height]
        assert rect.width >= 24 and rect.height >= 24, target
        assert 0 <= rect.x <= 1440 - rect.width and 0 <= rect.y <= 1200 - rect.height, target
        if entry['targets']:
            previous = entry['targets'][-1]
            assert rect.x >= previous[1] + previous[3], target
        entry['targets'].append(target)

    def focused(node):
        bounded('unique bar focus ' + node.get_name(), lambda:
            [n.path for n in tree[2] if has(assistive, n, 'FOCUSED')] == [node.path])

    focused(enabled[0])
    first = render(bar, 'bar-applications')
    _, tx, ty, tw, th = next(t for t in entry['targets'] if t[0] == 'Tray')
    # The centered box is separate from the disabled title.
    badge = [line[tx+tw-14:tx+tw-2] for line in first[ty+th//2-6:ty+th//2+6]]
    ink = badge[0][0]
    assert ink != first[ty+th//2][tx+tw-1]
    assert all(line[0] == ink == line[-1] for line in badge)
    assert all(p == ink for p in badge[0] + badge[-1])
    for node in enabled[1:]:
        view.key('Tab')
        focused(node)
    # Exclude the live clock and resource usage from the focus comparison.
    assert view.attributes(bar).x == 0
    render(bar, 'bar-session', first, left=entry['targets'][-1][1])
    before = mapped_root_windows(view)
    activate(assistive, enabled[-1])
    menus = bounded('Session opens', lambda: mapped_root_windows(view) - before)
    assert len(menus) == 1
    view.key('Home')
    menu = next(iter(menus))
    rows = render(menu, 'session-menu', menu=True)
    if profile in matrix.PROFILES:
        matrix.session_navigation(view, menu, rows, profile, bounded, entry)
    view.key('Escape')
    bounded('Session returns to bar', lambda:
        not (mapped_root_windows(view) - before) and view.within(bar))
    focused(enabled[-1])
    for node in reversed(enabled[:-1]):
        view.chord('Tab', 'Shift_L')
        focused(node)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--theme-matrix', action='store_true',
                        help='run all 48 Linux profiles with --theme-states')
    parser.add_argument('--theme-states', action='store_true')
    parser.add_argument('--build', type=Path, required=True)
    parser.add_argument('--artifacts-dir', type=Path, required=True)
    parser.add_argument('--profiles', nargs='+', choices=(*PROFILES, *matrix.PROFILES))
    parser.add_argument('--surfaces', nargs='+', choices=SURFACES,
                        default=list(SURFACES))
    for option in ('desktop', 'worker', 'form', 'capture'):
        parser.add_argument('--' + option, type=Path)
    parser.add_argument('--launcher', type=Path,
                        default=Path('/usr/libexec/at-spi-bus-launcher'))
    parser.set_defaults(atspi=True, clipboard=False, browser_only=False,
                        panel_only=False, focus_only=False)
    args = parser.parse_args()
    if args.profiles is None:
        args.profiles = list(matrix.PROFILES if args.theme_matrix else PROFILES)
    if args.theme_matrix or any(p in matrix.PROFILES for p in args.profiles):
        args.theme_states = True
    if len(args.profiles) > 1:
        arguments = sys.argv[1:]
        if '--profiles' in arguments:
            start = arguments.index('--profiles')
            end = start + 1
            while end < len(arguments) and not arguments[end].startswith('--'):
                end += 1
            arguments = arguments[:start] + arguments[end:]
        for profile in args.profiles:
            result = subprocess.run([sys.executable, str(Path(__file__).resolve()),
                *arguments, '--profiles', profile], check=False)
            if result.returncode:
                return result.returncode
        return 0
    profile = args.profiles[0]
    prepare = partial(matrix.prepare, build=args.build) if profile in matrix.PROFILES else None
    run(args, profile, flow=surface_flow, prepare=prepare)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
