# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2 of the License, or
# (at your option) any later version.
"""Generate a separate, public-fixture-only Monocypher observation build."""
import hashlib
from pathlib import Path

SOURCE = "57eb914fc88136119bd41655cccb8c250048bf54d470540625186f8ab16f64be"

# Insert after one-based lines in the pinned 4.0.3 source. Keep upstream
# statements, including the original cleanup and return paths, intact.
AFTER = {
    54: '#include "keystore_argon2_hooks.h"',
    637: "observe_zero(CONTEXT, ctx, sizeof(*ctx));",
    669: "observe_zero(WORD, buf, sizeof(buf));",
    770: "observe_public_copy(&ctx);",
    786: "observe_live(INITIAL, initial_hash, sizeof(initial_hash));",
    787: """observe_zero(INITIAL, initial_hash, sizeof(initial_hash));
observe_live(AREA, hash_area, sizeof(hash_area));""",
    788: "observe_zero(AREA, hash_area, sizeof(hash_area));",
    893: """if (segment == 0 && slice == pass + 1 && block == 8192)
    observe_round(pass, &tmp, sizeof(tmp), current);""",
    900: "observe_live(TEMP, &tmp, sizeof(tmp));",
    901: "observe_zero(TEMP, &tmp, sizeof(tmp));",
    913: """observe_live(FINAL, final_block, sizeof(final_block));
observe_live(MATRIX, work_area, (size_t)nb_blocks * sizeof(blk));""",
    917: "observe_zero(MATRIX, work_area, (size_t)nb_blocks * sizeof(blk));",
    921: "observe_zero(FINAL, final_block, sizeof(final_block));",
}


def instrument(source):
    if hashlib.sha256(source).hexdigest() != SOURCE:
        raise ValueError("Expected the pinned Monocypher 4.0.3 source")
    result = bytearray()
    for number, line in enumerate(source.splitlines(keepends=True), 1):
        result.extend(line)
        if number in AFTER:
            result.extend((AFTER[number] + "\n").encode("ascii"))
    return bytes(result)


if __name__ == "__main__":
    data = instrument(Path("monocypher.c").read_bytes())
    with Path("observed.c").open("xb") as output:
        output.write(data)
