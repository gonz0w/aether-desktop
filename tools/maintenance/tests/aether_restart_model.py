# SPDX-License-Identifier: GPL-2.0-or-later
"""Host-only transition model for the two-client Restart proposal.

No process, X or file operations. One step consumes one synthetic credit.
The record projects just the order fields from fvwm/session.c.
"""
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Pins:
    manager: str
    module: str
    launch: str  # Includes the closed environment.
    slate: str


@dataclass(frozen=True)
class Client:
    xid: int
    connection: int
    terminal: int
    pty: int
    shell: int


@dataclass(frozen=True)
class Seat:
    server: int
    display: int
    epoch: int
    clients: tuple[Client, Client]
    stack: tuple[int, int]
    serial: int


@dataclass(frozen=True)
class Manager:
    pid: int
    channel: int
    sequence: int


@dataclass(frozen=True)
class Module:
    generation: int
    pipes: tuple[int, int]
    socket: int


@dataclass(frozen=True)
class Receipt:
    pid: int
    image: str
    sequence: int
    token: int


def distinct_live(values):
    return len(values) == 2 and min(values) > 0 and len(set(values)) == 2


def record(order):
    return ('[FVWM_VERSION] model\n[MAPPING_ORDER]\n' +
            ''.join(f'[CLIENT] {xid:x}\n' for xid in order) +
            '[GLOBAL]\n').encode('ascii')


@dataclass(frozen=True)
class Session:
    pins: Pins
    seat: Seat
    manager: Manager
    module: Module
    order: tuple[int, int]
    credits: int
    capacity: int
    phase: str = 'active'
    saved: bytes = b''
    token: int = 0
    replacements: int = 0
    retired: tuple = ()
    failure: str = ''

    def reserve(self, caller, epoch, pins, *, command='Restart', ready=True,
                exchange=True, spare_module=True):
        # Only this fixture has two surviving clients. Refusal is inert.
        clients = self.seat.clients
        xids = tuple(c.xid for c in clients)
        if (self.phase != 'active' or caller != self.manager or
                self.manager.pid <= 0 or
                not 0 <= self.manager.sequence < 2**64 - 1 or
                not 0 < self.manager.channel < 2**64 - 1 or
                not 0 < self.module.generation < 2**64 - 1 or
                not distinct_live(self.module.pipes) or self.module.socket <= 0 or
                min(self.seat.server, self.seat.display, self.seat.serial, epoch) <= 0 or
                epoch != self.seat.epoch or pins != self.pins or
                command != 'Restart' or not (ready and exchange and spare_module) or
                not distinct_live(xids) or
                not distinct_live(tuple(c.connection for c in clients)) or
                not distinct_live(tuple(c.terminal for c in clients)) or
                not distinct_live(tuple(c.pty for c in clients)) or
                not distinct_live(tuple(c.shell for c in clients)) or
                any(not 0 < xid <= 0xffffffff for xid in xids) or
                sorted(xids) != sorted(self.order) or
                sorted(xids) != sorted(self.seat.stack) or
                self.capacity < len(record(self.order)) or self.credits < 7):
            return self
        return replace(self, phase='reserved', credits=self.credits - 1)

    def cancel(self):
        return replace(self, phase='active') if self.phase == 'reserved' else self

    def _advance(self, phase, **changes):
        return replace(self, phase=phase, credits=self.credits - 1, **changes)

    def _stop(self, reason):
        if self.phase == 'serial':
            return self
        # Retire only live generations. The old module may already be gone.
        resources = (self.manager, *self.seat.clients, self.seat.server, self.seat.display)
        if self.module not in self.retired:
            resources += (self.module,)
        return replace(self, phase='serial', retired=self.retired + resources,
                       failure=reason, saved=b'', token=0)

    def quit(self):
        return self._stop('' if self.phase in ('active', 'reserved', 'restored')
                          else 'interrupted')

    def abort(self, reason):
        if self.phase in ('active', 'restored', 'serial'):
            return self
        if self.phase == 'reserved':
            return self.cancel()
        return self._stop(reason or 'aborted')

    def save(self, data, *, finalized=True):
        if self.phase != 'reserved':
            return self.abort('out of order')
        # Exit hooks have now run. From here a failure requires containment.
        if (not finalized or len(data) > self.capacity or
                data != record(self.order)):
            return self._stop('invalid state')
        return self._advance('saved', saved=bytes(data))

    def freeze(self, token, *, drained=True, threads=0, pending=False):
        if self.phase != 'saved':
            return self.abort('out of order')
        if not drained or threads or pending or not 0 < token < 2**63:
            return self._stop('cannot freeze')
        return self._advance('frozen', token=token, retired=(self.module,))

    def commit(self, receipt):
        if self.phase != 'frozen':
            return self.abort('out of order')
        expected = Receipt(self.manager.pid, self.pins.manager,
                           self.manager.sequence + 1, self.token)
        if receipt != expected:
            return self._stop('unconfirmed replacement')
        return self._advance('committed', replacements=1)

    def publish(self, successor, *, confirmed=True):
        if self.phase != 'committed':
            return self.abort('out of order')
        expected = replace(self.manager, sequence=self.manager.sequence + 1,
                           channel=self.manager.channel + 1)
        if not confirmed or successor != expected:
            return self._stop('unconfirmed publication')
        return self._advance('published', manager=successor, token=0)

    def renew(self, caller, module, image, *, greeted=True):
        if self.phase != 'published':
            return self.abort('out of order')
        old = self.module
        if (caller != self.manager or image != self.pins.module or
                module.generation != old.generation + 1 or
                not distinct_live(module.pipes) or
                set(module.pipes) & set(old.pipes) or
                module.socket == old.socket or module.socket <= 0):
            return self._stop('invalid module')
        state = self._advance('renewed', module=module)
        return state if greeted else state._stop('module startup')

    def restore(self, caller, observed, *, ready=True, globals_loaded=True):
        if self.phase != 'renewed':
            return self.abort('out of order')
        if (caller != self.manager or observed != self.seat or
                not ready or not globals_loaded or
                self.saved != record(self.order)):
            return self._stop('lost continuity')
        # Model CaptureAllWindows starting in root stacking order and
        # restore_restart_client_order prepending survivors in reverse.
        clients = list(observed.stack)
        for line in reversed(self.saved.splitlines()):
            if line.startswith(b'[CLIENT] '):
                xid = int(line.split()[1], 16)
                clients.remove(xid)
                clients.insert(0, xid)
        if tuple(clients) != self.order:
            return self._stop('opening order')
        return self._advance('restored', order=tuple(clients), saved=b'')
