# SPDX-License-Identifier: GPL-2.0-or-later
"""Exercise a proposed handoff without booting or executing the pinned pair."""
from dataclasses import fields, replace
from itertools import permutations
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from aether_restart_model import Client, Manager, Module, Pins, Receipt, Seat, Session, record

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'tools/maintenance'))
import aether_package as package


class Restart(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        source = ROOT / 'dev-docs/verification/XCB-DEFAULTS-2026-12-28/result.json'
        evidence = json.loads(source.read_bytes())
        programs = evidence['installed']
        cls.pins = Pins(programs['manager']['sha256'], programs['module']['sha256'],
                        evidence['argv_sha256'],
                        evidence['inputs']['profile']['aether-decorations.fvwm'])

    def setUp(self):
        # Synthetic identities. Deliberately make capture order differ from mapping.
        self.clients = (Client(0x600001, 6, 5, 19, 21), Client(0x800001, 8, 7, 20, 22))
        self.order = tuple(c.xid for c in self.clients)
        self.seat = Seat(30, 31, 1, self.clients, self.order[::-1], 13)
        self.old = Manager(40, 1, 0)
        self.new = Manager(40, 2, 1)
        self.module = Module(1, (51, 52), 53)
        self.fresh = Module(2, (54, 55), 56)
        self.data = record(self.order)
        self.active = Session(self.pins, self.seat, self.old, self.module,
                              self.order, 7, len(self.data))
        self.reserved = self.reserve(self.active)
        self.saved = self.reserved.save(self.data)
        self.frozen = self.saved.freeze(90)
        self.receipt = Receipt(self.old.pid, self.pins.manager, 1, 90)
        self.committed = self.frozen.commit(self.receipt)
        self.published = self.committed.publish(self.new)
        self.renewed = self.published.renew(self.new, self.fresh, self.pins.module)
        self.restored = self.renewed.restore(self.new, self.seat)

    def reserve(self, state, **changes):
        request = dict(caller=state.manager, epoch=state.seat.epoch, pins=self.pins)
        return state.reserve(**(request | changes))

    def recovered(self, state):
        self.assertEqual(state.phase, 'serial')
        self.assertTrue(state.failure)
        self.assertEqual(state.seat.serial, self.seat.serial)
        self.assertFalse(state.saved or state.token)
        self.assertLessEqual(state.replacements, 1)
        self.assertCountEqual(state.retired, [*self.clients, self.seat.server, self.seat.display,
                                            state.manager, self.module] +
                              ([self.fresh] if state.module == self.fresh else []))
        self.assertIs(state.quit(), state)
        self.assertIs(self.reserve(state), state)

    def test_pinned_launch_and_slate(self):
        profile = package.visible_decorations()
        self.assertEqual(self.pins.launch, profile['record_sha256'])
        self.assertEqual(self.pins.slate, profile['sha256'])

    def test_one_pinned_restart_then_quit(self):
        steps = [self.active, self.reserved, self.saved, self.frozen, self.committed,
                 self.published, self.renewed, self.restored]
        self.assertEqual([s.phase for s in steps], ['active', 'reserved', 'saved', 'frozen',
                         'committed', 'published', 'renewed', 'restored'])
        self.assertEqual([s.credits for s in steps], list(range(7, -1, -1)))
        for state in steps[1:]:
            self.assertEqual(state.seat, self.seat)
            self.assertEqual(state.manager.pid, self.old.pid)
            self.assertEqual(state.pins, self.pins)
            self.assertIs(self.reserve(state), state)
        self.assertEqual(self.restored.order, self.order)
        self.assertNotEqual(self.restored.order, self.restored.seat.stack)
        self.assertEqual(self.restored.replacements, 1)
        self.assertEqual(self.restored.module, self.fresh)
        self.assertEqual(self.restored.retired, (self.module,))
        self.assertFalse(self.restored.saved or self.restored.token)
        self.assertIs(self.restored.restore(self.new, self.seat), self.restored)
        for state in (self.active, self.restored):
            stopped = state.quit()
            self.assertFalse(stopped.failure)
            self.assertEqual(stopped.replacements, state.replacements)
            self.assertEqual(stopped.phase, 'serial')
            self.assertEqual(len(stopped.retired), len(set(stopped.retired)))

    def test_mapping_and_stacking_are_independent(self):
        for order in permutations(self.order):
            for stack in permutations(self.order):
                seat = replace(self.seat, stack=stack)
                base = replace(self.active, seat=seat, order=order)
                frozen = self.reserve(base).save(record(order)).freeze(90)
                successor = frozen.commit(self.receipt).publish(self.new)
                done = successor.renew(self.new, self.fresh, self.pins.module).restore(self.new, seat)
                self.assertEqual((done.phase, done.order, done.seat.stack),
                                 ('restored', order, stack))

    def test_preflight_refusals_leave_the_manager_live(self):
        for change in [dict(epoch=2), dict(caller=self.new), dict(command='Restart other'),
                       dict(command='Restart --dont-preserve-state'), dict(ready=False),
                       dict(exchange=False), dict(spare_module=False)]:
            self.assertIs(self.reserve(self.active, **change), self.active)
        for field in fields(self.pins):
            bad = replace(self.pins, **{field.name: 'different'})
            self.assertIs(self.reserve(self.active, pins=bad), self.active)
        for bad in [replace(self.active, capacity=len(self.data) - 1),
                    replace(self.active, credits=6),
                    replace(self.active, order=(1, 1)),
                    replace(self.active, manager=replace(self.old, sequence=2**64 - 1)),
                    replace(self.active, module=replace(self.module, generation=2**64 - 1)),
                    replace(self.active, seat=replace(self.seat, clients=self.clients[:1]))]:
            self.assertIs(self.reserve(bad), bad)
        self.assertEqual(self.reserved.cancel(), replace(self.active, credits=6))

    def test_identity_domains(self):
        first, second = self.clients
        for field in fields(first):
            for value in (0, getattr(first, field.name)):
                other = replace(second, **{field.name: value})
                seat = replace(self.seat, clients=(first, other))
                bad = replace(self.active, seat=seat)
                self.assertIs(self.reserve(bad), bad)
        for change in (dict(pid=0), dict(channel=0), dict(channel=2**64 - 1),
                       dict(sequence=-1)):
            bad = replace(self.active, manager=replace(self.old, **change))
            self.assertIs(self.reserve(bad), bad)
        for change in (dict(generation=0), dict(pipes=(51, 51)), dict(socket=0)):
            bad = replace(self.active, module=replace(self.module, **change))
            self.assertIs(self.reserve(bad), bad)
        self.assertEqual(self.saved.freeze(2**63 - 1).phase, 'frozen')
        self.recovered(self.saved.freeze(2**63))

    def test_invalid_state_and_incomplete_shutdown(self):
        for data in (b'', self.data[:-1], self.data + b'!', record(self.order[::-1]),
                     self.data.replace(b'model', b'older'), record(self.order[:1] * 2)):
            self.recovered(self.reserved.save(data))
            self.recovered(replace(self.renewed, saved=data).restore(self.new, self.seat))
        self.recovered(self.reserved.save(self.data, finalized=False))
        self.recovered(self.saved.freeze(0))
        for change in (dict(drained=False), dict(threads=1), dict(pending=True)):
            self.recovered(self.saved.freeze(90, **change))

    def test_ambiguous_commit_and_publication_cannot_replay(self):
        for field in fields(self.receipt):
            bad = replace(self.receipt, **{field.name: None})
            self.recovered(self.frozen.commit(bad))
        self.recovered(self.frozen.commit(None))
        self.recovered(self.committed.commit(self.receipt))
        self.recovered(self.committed.publish(self.new, confirmed=False))
        for bad in (self.old, replace(self.new, pid=41), replace(self.new, channel=1)):
            self.recovered(self.committed.publish(bad))

    def test_only_one_new_module_can_start(self):
        for bad in (self.module, replace(self.fresh, pipes=(51, 55)),
                    replace(self.fresh, pipes=(54, 54)), replace(self.fresh, socket=53)):
            self.recovered(self.published.renew(self.new, bad, self.pins.module))
        self.recovered(self.published.renew(self.old, self.fresh, self.pins.module))
        self.recovered(self.published.renew(self.new, self.fresh, self.pins.manager))
        self.recovered(self.published.renew(self.new, self.fresh, self.pins.module, greeted=False))
        self.recovered(self.renewed.renew(self.new, self.fresh, self.pins.module))

    def test_failed_restore_and_late_replies(self):
        for field in fields(self.clients[0]):
            changed = replace(self.clients[0], **{field.name: 777})
            bad = replace(self.seat, clients=(changed, self.clients[1]))
            self.recovered(self.renewed.restore(self.new, bad))
        for change in (dict(server=41), dict(display=42), dict(serial=14),
                       dict(epoch=2), dict(stack=self.order), dict(clients=())):
            self.recovered(self.renewed.restore(self.new, replace(self.seat, **change)))
        self.recovered(self.renewed.restore(self.old, self.seat))
        self.recovered(self.renewed.restore(self.new, self.seat, ready=False))
        self.recovered(self.renewed.restore(self.new, self.seat, globals_loaded=False))
        for state in (self.saved, self.frozen, self.committed, self.published, self.renewed):
            self.recovered(state.abort('timeout'))
            self.recovered(state.quit())
