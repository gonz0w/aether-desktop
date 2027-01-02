// SPDX-License-Identifier: GPL-2.0-or-later
// Host-only FVWM peer. The production pipe identities originate in frame().
pub struct Manager {
    expected: Vec<u8>,
    packets: Vec<u8>,
    at: usize,
    written: usize,
    idle: bool,
}

fn command(out: &mut Vec<u8>, text: &str) {
    out.extend(0u64.to_le_bytes());
    out.extend((text.len() as u64).to_le_bytes());
    out.extend(text.as_bytes());
    out.extend(1u64.to_le_bytes());
}

fn packet(out: &mut Vec<u8>, kind: u64, body: &[u8]) {
    assert_eq!(body.len() % 8, 0);
    for word in [0xffffffff, kind, 4 + body.len() as u64 / 8, 17] {
        out.extend(word.to_le_bytes());
    }
    out.extend(body);
}

impl Manager {
    pub fn new() -> Self {
        let mut expected = Vec::new();
        command(&mut expected, "SET_MASK 4980736");
        command(&mut expected, "Send_ConfigInfo *FvwmDesktop");
        command(&mut expected, "NOP FINISHED STARTUP");
        let mut packets = Vec::new();
        packet(&mut packets, 1 << 18, &[0; 2016]);
        packet(&mut packets, 1 << 19, &[]);
        packet(&mut packets, 1 << 19, &[]);
        let mut body = [0; 32];
        for text in [b"status", b"ignore", b"status"] {
            body[24..30].copy_from_slice(text);
            packet(&mut packets, 1 << 22, &body);
        }
        Self {
            expected,
            packets,
            at: 0,
            written: 0,
            idle: true,
        }
    }

    pub fn request(&mut self, raw: &[u8; 32], short: bool, sent: i32) -> [u8; 32] {
        let mut reply = [0; 32];
        let mut frame = [0; 32];
        let read = raw[0] == 1;
        frame[0] = if read { 1 } else { 2 };
        let startup = super::frame(true);
        frame[4..12].copy_from_slice(if read {
            &startup[224..232]
        } else {
            &startup[272..280]
        });
        let count = raw[12] as usize;
        assert!((1..=16).contains(&count));
        frame[12] = raw[12];
        let n = count.min(if short { 3 } else { 16 });
        if read {
            assert!(self.written >= self.expected.len() - 44);
            if self.at >= 2080 {
                assert_eq!(self.written, self.expected.len());
                assert!(sent >= 56);
            }
            if self.idle {
                reply[..4].copy_from_slice(&(-11i32).to_le_bytes());
                self.idle = false;
            } else {
                let n = n.min(self.packets.len() - self.at);
                reply[0] = n as u8;
                reply[16..16 + n].copy_from_slice(&self.packets[self.at..self.at + n]);
                self.at += n;
                self.idle = true;
            }
        } else {
            if self.written >= self.expected.len() - 44 {
                assert_eq!((self.at, sent), (2080, 56));
            }
            frame[16..16 + count]
                .copy_from_slice(&self.expected[self.written..self.written + count]);
            reply[0] = n as u8;
            self.written += n;
        }
        assert_eq!(&frame, raw);
        reply
    }

    pub fn finish(self) {
        assert_eq!(
            self.at,
            if cfg!(readback) {
                2080
            } else {
                self.packets.len()
            }
        );
        assert_eq!(self.written, self.expected.len());
    }
}
