#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Build the separate persistent FVWM module and worker development pair."""
from functools import partial

import aether_go as native
import aether_go_sockets as sockets

if __name__ == '__main__':
    native.build_cli(__doc__, partial(sockets.stage, live=True), partial(sockets.build, live=True))
