# SPDX-License-Identifier: GPL-2.0-or-later
"""Exercise the manager's native config transport with literal peer replies."""
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


HEADER = r'''
#include <stdint.h>
struct aefd_native { int unused; };
struct aefd_client { int live; };
struct aefd_context {
    int state;
    struct aefd_client client;
    struct aefd_native native;
};
struct aefd_startup { int phase; struct aefd_context context; };
struct aefd_fork_context { struct aefd_startup boot; };
struct aefd_fork_context *aefd_shell_fork_context(void);
int aefd_native_enter(struct aefd_native *);
int aefd_native_control(struct aefd_native *, const unsigned char[32],
                        unsigned char[32]);
void aefd_native_leave(struct aefd_native *);
'''

HARNESS = r'''
#include "fd-fork-stage.h"
#include <assert.h>
#include <stdlib.h>
#include <string.h>

int fvwm_aether_config(unsigned char[4096]);
static struct aefd_fork_context context;
static const char *scenario;
static unsigned length, offset, calls, enters, leaves;
static int active;

struct aefd_fork_context *aefd_shell_fork_context(void) { return &context; }
int aefd_native_enter(struct aefd_native *native)
{
    assert(native == &context.boot.context.native);
    assert(!active && !enters && !leaves);
    enters++;
    if (!strcmp(scenario, "enter"))
        return -16;
    active = 1;
    return 0;
}
void aefd_native_leave(struct aefd_native *native)
{
    assert(native == &context.boot.context.native && active && !leaves);
    leaves++;
    active = 0;
}
int aefd_native_control(struct aefd_native *native,
                        const unsigned char request[32], unsigned char reply[32])
{
    assert(native == &context.boot.context.native && active && !leaves);
    unsigned char expected[32] = {0x4b, 0x53, 0, 0, 18};
    for (unsigned i = 0; i < 4; i++)
        expected[8 + i] = (unsigned char)(offset >> (8 * i));
    expected[12] = 16;
    assert(!memcmp(request, expected, sizeof expected));
    calls++;
    if (!strcmp(scenario, "transport") ||
        (!strcmp(scenario, "partial") && calls == 2))
        return -1;
    memset(reply, 0, 32);
    unsigned count = length - offset < 16 ? length - offset : 16;
    reply[0] = (unsigned char)count;
    for (unsigned i = 0; i < count; i++)
        reply[16 + i] = (unsigned char)('a' + (offset + i) % 26);
    if (!strcmp(scenario, "header"))
        reply[4] = 1;
    if (!strcmp(scenario, "tail"))
        reply[16 + count] = 1;
    if (!strcmp(scenario, "nul"))
        reply[16] = 0;
    if (!strcmp(scenario, "negative")) {
        int32_t denied = -13;
        memcpy(reply, &denied, sizeof denied);
    }
    if (!strcmp(scenario, "oversized"))
        reply[0] = 17;
    if (!strcmp(scenario, "partial-header") && calls == 2)
        reply[15] = 1;
    offset += count;
    return 0;
}
int main(int argc, char **argv)
{
    assert(argc == 7);
    scenario = argv[1];
    length = (unsigned)strtoul(argv[2], NULL, 10);
    int wanted = (int)strtol(argv[3], NULL, 10);
    unsigned expected_calls = (unsigned)strtoul(argv[4], NULL, 10);
    unsigned expected_enters = (unsigned)strtoul(argv[5], NULL, 10);
    unsigned expected_leaves = (unsigned)strtoul(argv[6], NULL, 10);
    context.boot.phase = strcmp(scenario, "phase") ? 2 : 1;
    context.boot.context.state = strcmp(scenario, "state") ? 1 : 0;
    context.boot.context.client.live = strcmp(scenario, "closed") != 0;
    struct {
        unsigned char before[16], bytes[4096], after[16];
    } output;
    memset(&output, 0x55, sizeof output);
    assert(fvwm_aether_config(output.bytes) == wanted);
    assert(calls == expected_calls && enters == expected_enters);
    assert(leaves == expected_leaves && !active);
    for (unsigned i = 0; i < 16; i++)
        assert(output.before[i] == 0x55 && output.after[i] == 0x55);
    for (unsigned i = 0; i < sizeof output.bytes; i++) {
        unsigned char value = wanted >= 0 && i < (unsigned)wanted
            ? (unsigned char)('a' + i % 26) : 0;
        assert(output.bytes[i] == value);
    }
    return 0;
}
'''


@unittest.skipUnless(shutil.which('cc'), 'a host C compiler is required')
class AetherConfigTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary = tempfile.TemporaryDirectory(prefix='aether-config-')
        cls.addClassCleanup(cls.temporary.cleanup)
        directory = Path(cls.temporary.name)
        (directory / 'config.h').write_text('')
        (directory / 'fd-fork-stage.h').write_text(HEADER)
        (directory / 'peer.c').write_text(HARNESS)
        cls.program = directory / 'config-test'
        source = Path(__file__).resolve().parents[1] / 'aether_config.c'
        result = subprocess.run([
            shutil.which('cc'), '-std=c11', '-Wall', '-Wextra', '-Werror',
            '-I', str(directory), str(source), str(directory / 'peer.c'),
            '-o', str(cls.program),
        ], capture_output=True, text=True, timeout=30)
        if result.returncode:
            raise RuntimeError(result.stdout + result.stderr)

    def check_reply(self, scenario, length=3, result=-1, calls=1,
                    enters=1, leaves=1):
        completed = subprocess.run([
            str(self.program), scenario, str(length), str(result), str(calls),
            str(enters), str(leaves),
        ], capture_output=True, text=True, timeout=5)
        self.assertEqual(completed.returncode, 0,
                         completed.stdout + completed.stderr)

    def test_empty_short_exact_and_maximum_config(self):
        for length in (0, 3, 16, 4095):
            with self.subTest(length=length):
                self.check_reply('normal', length=length, result=length,
                                 calls=length // 16 + 1)

    def test_full_page_cannot_overwrite_string_terminator(self):
        self.check_reply('normal', length=4096, calls=256)

    def test_malformed_replies_do_not_publish(self):
        for scenario in ('header', 'tail', 'nul', 'negative', 'oversized',
                         'transport'):
            with self.subTest(scenario=scenario):
                self.check_reply(scenario)

    def test_incomplete_read_is_cleared(self):
        for scenario in ('partial', 'partial-header'):
            with self.subTest(scenario=scenario):
                self.check_reply(scenario, length=20, calls=2)

    def test_failed_entry_does_not_call_or_publish(self):
        self.check_reply('enter', calls=0, leaves=0)
        for scenario in ('phase', 'state', 'closed'):
            with self.subTest(scenario=scenario):
                self.check_reply(scenario, calls=0, enters=0, leaves=0)


if __name__ == '__main__':
    unittest.main()
