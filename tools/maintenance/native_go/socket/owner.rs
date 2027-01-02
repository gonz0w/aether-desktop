// SPDX-License-Identifier: GPL-2.0-or-later
// Host-only transport. Each child gets its own stdin/stdout and fixed role.
mod desktop_socket;
#[cfg(live_panel)]
mod display;
#[cfg(live_panel)]
mod module;
use abi29_dispatch_core::startup::Identity;
use desktop_socket::{GO_CLIENT, Socket};
use fd_startup::{Binding, Plan, Source};
use std::io::{Read, Write};
use std::process::{Command, Stdio};
use std::sync::{Arc, Mutex, mpsc};
use std::time::Duration;

fn frame(panel: bool) -> [u8; 304] {
    let slot = if panel { 2 } else { 4 };
    let mut plan = Plan {
        identity: Identity::admitted(slot, 1, 0xb0000101 + u64::from(slot)).unwrap(),
        shell: 1,
        parent: 9,
        generation: if panel { 0x100000004 } else { 0x200000005 },
        bindings: [Binding::default(); 16],
        sources: [Source::default(); 7],
        history: [0; 2],
    };
    if panel {
        for (i, fd) in [3, 6].into_iter().enumerate() {
            plan.bindings[fd] = Binding {
                kind: 2,
                selector: fd as u8,
                cloexec: 0,
            };
            plan.sources[fd] = Source {
                reference: 0x79000101 + 0x10001 * i as u32,
                selector: fd as u32,
                rights: i as u32 + 1,
                bound: 16,
            };
        }
        plan.history = [1; 2];
    }
    let mut bytes = [0; 304];
    fd_startup::encode(&plan, &mut bytes).unwrap();
    bytes
}

fn serve(owner: Arc<Mutex<Socket>>, role: usize, started: Option<mpsc::Sender<()>>) {
    let panel = role == 1;
    let mut child = Command::new(if panel {
        "./panel.test"
    } else {
        "./worker.test"
    })
    .env("SOCKET_CHILD", "1")
    .arg("-test.run=^TestClient$")
    .stdin(Stdio::piped())
    .stdout(Stdio::piped())
    .spawn()
    .unwrap();
    let mut tx = child.stdin.take().unwrap();
    let mut rx = child.stdout.take().unwrap();
    tx.write_all(&frame(panel)).unwrap();
    let mut started = started;
    let short = std::env::args().nth(1).as_deref() == Some("--short");
    let mut count = 0;
    #[cfg(live_panel)]
    let mut manager = module::Manager::new();
    #[cfg(live_panel)]
    let mut x = display::Display::default();
    let mut sent = 0;
    let mut raw = [0; 32];
    while rx.read(&mut raw[..1]).unwrap() != 0 {
        count += 1;
        assert!(count <= 8192);
        rx.read_exact(&mut raw[1..]).unwrap();
        #[cfg(live_panel)]
        if raw[0] == 1 || raw[0] == 2 {
            assert!(panel);
            tx.write_all(&manager.request(&raw, short, sent)).unwrap();
            continue;
        }
        let mut socket = owner.lock().unwrap();
        let mut request = raw;
        // Force short transfers in addition to the single-byte host transport.
        if short && matches!(raw[4], 6 | 7) && raw[12] > 5 {
            request[12] = 5;
            request[21..].fill(0);
        }
        let reply = socket.request(role, &request);
        let n = i32::from_le_bytes(reply[..4].try_into().unwrap());
        #[cfg(live_panel)]
        let is_x = {
            let handle = u32::from_le_bytes(raw[8..12].try_into().unwrap());
            if panel && raw[4] == 4 && &raw[16..23] == b"/tmp/X0" {
                assert_eq!(n, 0);
                x.accept(&mut socket, handle);
            }
            let active = panel && x.client != 0 && handle == x.client;
            if active && raw[4] != 8 {
                x.pump(&mut socket);
            }
            active
        };
        #[cfg(not(live_panel))]
        let is_x = false;
        if raw[4] == 6 && n > 0 && !is_x {
            sent += n;
        }
        if socket.listening(1) {
            if let Some(signal) = started.take() {
                signal.send(()).unwrap();
            }
        }
        drop(socket);
        tx.write_all(&reply).unwrap();
    }
    assert!(child.wait().unwrap().success());
    #[cfg(live_panel)]
    if panel {
        manager.finish();
        x.finish(&mut owner.lock().unwrap());
    }
    let sessions = if cfg!(readback) {
        2
    } else if cfg!(live_panel) {
        4
    } else {
        1
    };
    assert_eq!(sent, sessions * if panel { 56 } else { 89 });
    owner.lock().unwrap().retire(role);
    println!("role {role} sent {} bytes", sent);
}

fn main() {
    let owner = Arc::new(Mutex::new(Socket::default()));
    #[cfg(live_panel)]
    assert_eq!(display::setup(&mut owner.lock().unwrap()), 1);
    owner.lock().unwrap().inherit();
    owner.lock().unwrap().exec();
    let (tx, rx) = mpsc::channel();
    let first = owner.clone();
    let panel = std::thread::spawn(move || serve(first, 1, Some(tx)));
    rx.recv_timeout(Duration::from_secs(5)).unwrap();
    owner.lock().unwrap().admit(GO_CLIENT, 0x200000005).unwrap();
    serve(owner, GO_CLIENT, None);
    panel.join().unwrap();
}
