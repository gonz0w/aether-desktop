# This program is free software under the GNU General Public License,
# version 2 or (at your option) any later version.
"""Keyboard access to localized application lists on a short X screen."""
from collections import Counter
import time

from live_x_harness import wait_for_predicate

SCREEN = (1600, 600)
LABELS = {
    'fr': 'Éditeur de documents et de présentations',
    'de': 'Arbeitsbereich für gemeinsame Projektplanung',
    'es': 'Edición de documentos y presentaciones',
    'da': 'Værktøjer til fælles projektplanlægning',
    'ru': 'Редактор документов и презентаций',
    'uk': 'Редактор документів і презентацій',
    'sv': 'Verktyg för gemensam projektplanering',
    'ka': 'დოკუმენტებისა და პრეზენტაციების რედაქტორი',
}


def applications(apps, markers, count, language):
    markers.mkdir()
    names = []
    for number in range(1, count + 1):
        # The untranslated middle entry must fall back to Name. All other
        # default labels sort in reverse order relative to the local ones.
        fallback = f'{number:02d} Project notes' if number == 10 else f'Default {99-number}'
        name = f'{number:02d} {LABELS[language]}'
        localized = '' if number == 10 else f'Name[{language}]={name}\n'
        names.append(name if localized else fallback)
        (apps / f'app-{number}.desktop').write_text(
            '[Desktop Entry]\nType=Application\nName=' + fallback + '\n' + localized +
            f'Exec=/usr/bin/touch {markers / str(number)}\n', encoding='utf-8')
    return names


def exercise(view, colors, out, result, markers, pixels, capture, ratio):
    def wait(label, predicate):
        return wait_for_predicate(label, predicate, time.monotonic() + 8, process=view.core)

    def menus():
        found = {}
        for w in view.children(view.client.root):
            a = view.attributes(w)
            if a and a.map_state == 2 and a.save_under and a.width > 20:
                found[w] = (w, a.width, a.height)
        return found

    def open_root():
        view.pointer.motion(30, 30)
        view.chord('space')
        menu, = wait('short launcher', menus).values()
        wait('launcher grab', view.pointer.grabbed)
        return menu

    def child(parent):
        existing = set(menus())
        assert parent[0] in existing
        view.key('Right')

        def opened():
            return next((m for w, m in menus().items() if w not in existing), None)

        return wait('submenu after Right', opened)

    def closed():
        wait('launcher release', lambda: not menus() and not view.pointer.grabbed())

    accent, active, text = (int(colors[k][1:], 16) for k in ('accent', 'on_accent', 'text'))
    frames = result['frames'] = {}

    def selected(menu, name, last):
        w, width, height = menu

        def painted():
            rows = pixels(view, *menu)
            fill = [y for y, row in enumerate(rows) if row.count(accent) > width // 2]
            if not fill:
                return None
            top, bottom = fill[0], fill[-1]
            if (last and bottom < height - 6) or (not last and top > height // 4):
                return None
            if any(active in row for row in rows[top:bottom + 1]):
                return rows, top, bottom

        rows, top, bottom = wait(name + ' selection', painted)
        digest = capture(out / (name + '.png'), rows)
        a = view.attributes(w)
        assert a and 0 <= a.x <= SCREEN[0] - width and 0 <= a.y <= SCREEN[1] - height
        assert bottom - top + 1 >= 6 * result['scale_quarters']
        assert ratio(active, accent) >= 4.5
        frame = dict(size=[width, height], origin=[a.x, a.y], band=[top, bottom],
                     selected_ratio=ratio(active, accent), sha256=digest)
        if name != 'last':
            ordinary = rows[:top] if last else rows[bottom + 1:]
            histogram = Counter(p for row in ordinary for p in row)
            bg = histogram.most_common(1)[0][0]
            assert histogram[text] and ratio(text, bg) >= 4.5 and ratio(accent, bg) >= 3
            frame.update(normal_ratio=ratio(text, bg), fill_ratio=ratio(accent, bg))
        frames[name] = frame
        return rows[top:bottom + 1]

    activated = result['activated'] = []

    def activate(number):
        view.key('Return')
        closed()
        wait('private application marker', (markers / str(number)).exists)
        activated.append(number)
        assert sorted(int(p.name) for p in markers.iterdir()) == activated

    flat = result['entries'] == 20
    root = open_root()
    view.key('Home')
    if flat:
        selected(root, 'flat', False)
        view.key('End')
        continuation = child(root)
        view.key('Home')
        selected(continuation, 'more', False)
        if result['scale_quarters'] > 4:
            view.key('End')
            continuation = child(continuation)
            view.key('Home')
            selected(continuation, 'more2', False)
        view.key('End')
        session = child(continuation)
        view.key('Home')
        via_more = selected(session, 'session', False)
        view.key('Escape')
        closed()
        # Compare the highlighted label against a direct opening. The
        # translucent area outside this row can show its parent underneath.
        view.pointer.motion(30, 30)
        view.key('F8')
        direct, = wait('direct Session', menus).values()
        wait('direct grab', view.pointer.grabbed)
        view.key('Home')
        assert session[1:] == direct[1:]
        assert selected(direct, 'direct', False) == via_more
        view.key('Escape')
        closed()
        assert not list(markers.iterdir())
        open_root()
        view.key('Home')
        activate(1)
    else:
        first = child(root)
        view.key('Home')
        selected(first, 'first', False)
        # Even at 2x the first ten entries precede More. Activate the
        # untranslated item to check its binding independently of the text.
        for _ in range(9):
            view.key('Down')
        activate(10)
        root = open_root()
        view.key('Home')
        first = child(root)
        view.key('End')
        continuation = child(first)
        view.key('End')
        selected(continuation, 'continued', True)
        activate(20)
        root = open_root()
        view.key('Home')
        view.key('Down')
        last = child(root)
        view.key('End')
        selected(last, 'last', True)
        activate(21)
    open_root()
    view.key('Escape')
    closed()
    assert sorted(int(p.name) for p in markers.iterdir()) == activated
