# SPDX-License-Identifier: GPL-2.0-or-later
"""Exercise the exact bounded record admitted by the diagnostic manager."""
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[3]

HARNESS = r'''
#define _GNU_SOURCE
#include "fvwm/aether_restart.h"
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>

int main(int argc, char **argv)
{
    unsigned char record[AETHER_RESTART_CAPACITY + 1];
    unsigned long windows[2];
    FILE *source, *stream;
    size_t length;
    const char *key = "Silent Key Tab M A MenuClose";
    assert(aether_restart_literal_key(key, 171, 171, 1, 1, 1));
    assert(!aether_restart_literal_key(key, 90, 90, 1, 1, 1));
    assert(!aether_restart_literal_key(key, 211, 211, 1, 1, 1));
    assert(!aether_restart_literal_key(key, 171, 172, 1, 1, 1));
    assert(!aether_restart_literal_key(key, 171, 171, 0, 0, 1));
    assert(!aether_restart_literal_key(key, 171, 171, 1, 2, 1));
    assert(!aether_restart_literal_key(key, 171, 171, 1, 1, 2));
    assert(!aether_restart_literal_key("Silent Key $0", 171, 171, 1, 1, 1));
    assert(!aether_restart_literal_key("Mouse 1", 171, 171, 1, 1, 1));
    assert(argc == 3);
    source = fopen(argv[1], "rb");
    assert(source);
    length = fread(record, 1, sizeof record, source);
    assert(!ferror(source) && !fclose(source));
    assert(aether_restart_record_valid(record, length, "1.1.6", windows)
           == atoi(argv[2]));
    if (atoi(argv[2])) {
        assert(windows[0] == 0x600001 && windows[1] == 0x800001);
        unsigned char saved[AETHER_RESTART_CAPACITY + 1];
        stream = fmemopen(saved, sizeof saved, "w");
        assert(stream && fwrite(record, 1, length, stream) == length);
        assert(!fflush(stream) && ftell(stream) == (long)length);
        assert(!ferror(stream) && !fclose(stream));
        assert(!memcmp(record, saved, length));
    }
    return 0;
}
'''


class RestartRecord(unittest.TestCase):
    def test_complete_bounded_native_record(self):
        compiler = shutil.which('cc')
        self.assertIsNotNone(compiler, 'host C compiler is required')
        evidence = ROOT / 'dev-docs/verification/RESTART-SIZE-2026-12-28.json'
        data = json.loads(evidence.read_bytes())['two']['record'].encode('ascii')
        variants = [(data, True)]
        for bad in (b'', data[:-1],
                    data.split(b'[GLOBAL]')[0] + b'[GLOBAL]\n',
                    data.split(b'  [STYLE]')[0],
                    data.replace(b'  [FLAGS]', b'  [OTHER]', 1),
                    data.replace(b'  [GEOMETRY]', b'  [OTHER]'), data.replace(b'1.1.6', b'1.1.5'),
                    data.replace(b'800001', b'600001'),
                    data.replace(b'800001', b'100000000'),
                    data.replace(b'800001', b'-1'),
                    data.replace(b'800001', b'0'),
                    data.replace(b'[MAPPING_ORDER]\n', b''),
                    data.replace(b'[GLOBAL]\n', b''),
                    data + b'[CLIENT] 1\n', data + b'\0\n',
                    data + b'[GLOBAL]\n', data + b'[FVWM_VERSION] 1.1.6\n'):
            variants.append((bad, False))
        full = data + b'#' * (4096 - len(data) - 1) + b'\n'
        variants += [(full, True), (full + b'\n', False)]
        with tempfile.TemporaryDirectory() as temp:
            directory = Path(temp)
            source = directory / 'probe.c'
            source.write_text(HARNESS)
            binary = directory / 'probe'
            subprocess.run([compiler, '-std=c11', '-Wall', '-Wextra', '-Werror',
                            '-I', str(ROOT), str(source), '-o', str(binary)],
                           check=True, capture_output=True)
            for index, (record, valid) in enumerate(variants):
                path = directory / str(index)
                path.write_bytes(record)
                with self.subTest(index=index, valid=valid):
                    subprocess.run([binary, path, str(int(valid))], check=True,
                                   capture_output=True)


if __name__ == '__main__':
    unittest.main()
