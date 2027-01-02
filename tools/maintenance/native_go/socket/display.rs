// SPDX-License-Identifier: GPL-2.0-or-later
// Host-only X11 peer. Drive the same bounded socket as the installed server.
use super::desktop_socket::{Socket, X_SERVER};

fn call(s: &mut Socket, role: usize, op: u32, fd: u32, n: usize, data: &[u8]) -> (i32, [u8; 32]) {
    let mut f = [0; 32];
    for (i, v) in [0x534b, op, fd, n as u32].into_iter().enumerate() {
        f[i * 4..i * 4 + 4].copy_from_slice(&v.to_le_bytes());
    }
    f[16..16 + data.len()].copy_from_slice(data);
    let r = s.request(role, &f);
    (i32::from_le_bytes(r[..4].try_into().unwrap()), r)
}
pub fn setup(s: &mut Socket) -> u32 {
    s.admit(X_SERVER, 11).unwrap();
    let listener = call(s, X_SERVER, 1, 16, 1, &[]).0 as u32;
    assert_eq!(call(s, X_SERVER, 2, listener, 7, b"/tmp/X0").0, 0);
    assert_eq!(call(s, X_SERVER, 3, listener, 1, &[]).0, 0);
    let manager = call(s, 0, 1, 16, 1, &[]).0 as u32;
    assert_eq!(call(s, 0, 4, manager, 7, b"/tmp/X0").0, 0);
    assert!(call(s, X_SERVER, 5, listener, 17, &[]).0 > 0);
    listener
}

#[derive(Default)]
pub struct Display {
    pub client: u32,
    peer: u32,
    requests: Vec<u8>,
    response: Vec<u8>,
    consumed: usize,
}

const WINDOW: u32 = 0x400001;
const GC: u32 = 0x400002;
fn words(out: &mut Vec<u8>, values: &[u32]) {
    for v in values {
        out.extend(v.to_le_bytes());
    }
}

impl Display {
    pub fn accept(&mut self, s: &mut Socket, client: u32) {
        assert_eq!(self.client, 0);
        self.client = client;
        let peer = call(s, X_SERVER, 5, 1, 18, &[]).0;
        assert!(peer > 0);
        self.peer = peer as u32;
        // One four-byte vendor, one format, one screen, depth and visual.
        words(
            &mut self.response,
            &[
                0xb0001,
                29 << 16,
                1,
                0x400000,
                0x1fffff,
                0,
                4 | 65535 << 16,
                257,
                0,
                0,
                0x74736574,
                0x202018,
                0,
                42,
                43,
                0xffffff,
                0,
                0,
                320 | 240 << 16,
                0,
                0,
                44,
                0x1180000,
                24 | 1 << 16,
                0,
                44,
                0x1000804,
                0xff0000,
                0xff00,
                0xff,
                0,
            ],
        );
        assert_eq!(self.response.len(), 124);
    }

    pub fn pump(&mut self, s: &mut Socket) {
        let (n, r) = call(s, X_SERVER, 7, self.peer, 16, &[]);
        assert!(n == -11 || n > 0);
        if n > 0 {
            self.requests.extend(&r[16..16 + n as usize]);
            assert!(self.requests.len() <= 196);
            if self.requests.len() == 84 {
                // Expose, secondary button, out-of-bounds, wrong window,
                // synthetic button, then one genuine primary click.
                words(
                    &mut self.response,
                    &[12, WINDOW, 0, 32 | 24 << 16, 0, 0, 0, 0],
                );
                if !cfg!(readback) {
                    for (kind, w, x) in [
                        (0x304, WINDOW, 4),
                        (0x104, WINDOW, 32),
                        (0x104, 42, 4),
                        (0x184, WINDOW, 4),
                        (0x104, WINDOW, 4),
                    ] {
                        words(
                            &mut self.response,
                            &[kind, 0, 42, w, 0, 0, x | 5 << 16, 1 << 16],
                        );
                    }
                }
            }
        }
        if cfg!(readback) && self.requests.len() == 160 && self.response.len() == 156 {
            words(
                &mut self.response,
                &[0x51801, 1, 44, 0, 0, 0, 0, 0, 0xffffff],
            );
        }
        if cfg!(readback) && self.requests.len() == 180 && self.response.len() == 192 {
            words(&mut self.response, &[0x61801, 1, 44, 0, 0, 0, 0, 0, 0]);
        }
        if self.requests.len() >= 12 && self.consumed < self.response.len() {
            let bytes = &self.response[self.consumed..];
            let part = &bytes[..bytes.len().min(16)];
            let n = call(s, X_SERVER, 6, self.peer, part.len(), part).0;
            if n != -11 {
                assert!(n > 0);
                self.consumed += n as usize;
            }
        }
    }

    pub fn finish(&self, s: &mut Socket) {
        assert_eq!(
            self.consumed,
            if cfg!(readback) { 228 } else { 124 + 6 * 32 }
        );
        let mut expected = Vec::new();
        words(
            &mut expected,
            &[
                0xb006c,
                0,
                0,
                0xb0001,
                WINDOW,
                42,
                0,
                32 | 24 << 16,
                1 << 16,
                0,
                2562,
                0,
                1,
                32772,
                0x50037,
                GC,
                WINDOW,
                4,
                0xffffff,
                0x20008,
                WINDOW,
            ],
        );
        for _ in 0..if cfg!(readback) { 1 } else { 2 } {
            words(&mut expected, &[0xe0041, WINDOW, GC]);
            for (x, y) in [
                (22, 15),
                (19, 18),
                (12, 18),
                (9, 15),
                (9, 9),
                (12, 6),
                (19, 6),
                (23, 10),
                (17, 10),
                (23, 10),
                (23, 4),
            ] {
                words(&mut expected, &[x | y << 16]);
            }
        }
        if cfg!(readback) {
            for y in [6, 12] {
                words(
                    &mut expected,
                    &[0x50249, WINDOW, 15 | y << 16, 0x10001, 0xffffff],
                );
            }
        }
        assert_eq!(self.requests, expected);
        assert_eq!(call(s, X_SERVER, 7, self.peer, 1, &[]).0, 0);
    }
}
