// SPDX-License-Identifier: GPL-2.0-or-later
// Host fixture only. The test driver selects the caller on behalf of
// two processes. No caller tags are part of the target descriptor ABI.
use abi29_dispatch_core::startup::Identity;
use fd_startup::{Binding, ForkStreams, Plan, Source};
use fork_streams::{Caller, Outcome, SessionPipe, State};
use std::io::{self, Read, Write};

fn request(state: &mut State, caller: Caller, frame: &[u8; 32]) -> [u8; 32] {
    match state.request(caller, frame, |_, _| unreachable!()) {
        Outcome::Reply(reply) => reply,
        Outcome::Pending => panic!("unexpected blocking operation"),
    }
}

fn word(frame: &[u8; 32], offset: usize) -> u32 {
    u32::from_le_bytes(frame[offset..offset + 4].try_into().unwrap())
}

fn main() {
    let mut input = io::stdin().lock();
    let mut output = io::stdout().lock();
    let mut state = State::new([None; 3], [SessionPipe::new(), SessionPipe::new()]).unwrap();
    let mut create = [0u8; 32];
    create[0] = 82;
    create[4..8].copy_from_slice(&0x76050001u32.to_le_bytes());
    create[8] = 1;
    for epoch in 1..=2 {
        let child = Caller::Child(epoch);
        let pid = 7 * epoch + 3;
        let mut plan = Plan {
            identity: Identity::admitted(1, 1, 0xb0000102).unwrap(),
            shell: 1,
            parent: 7,
            generation: 1,
            bindings: [Binding::default(); 16],
            sources: [Source::default(); 7],
            history: [epoch; 2],
        };
        for object in 0..2 {
            let reply = request(&mut state, Caller::Parent, &create);
            assert_eq!(
                (word(&reply, 0), word(&reply, 4), word(&reply, 24)),
                (0, epoch, 256)
            );
            for end in 0..2 {
                let selector = 3 + object * 2 + end;
                assert_eq!(word(&reply, 16 + end * 4), selector as u32);
                plan.sources[selector] = Source {
                    reference: word(&reply, 8 + end * 4),
                    selector: selector as u32,
                    rights: 1 + end as u32,
                    bound: word(&reply, 28),
                };
            }
        }
        // Both pipes must be live together. A third allocation must fail.
        assert_eq!(
            word(&request(&mut state, Caller::Parent, &create), 0) as i32,
            -23
        );
        for (fd, selector) in [3, 6, 4, 5].into_iter().enumerate() {
            plan.bindings[fd] = Binding {
                kind: 2,
                selector,
                cloexec: u8::from(fd >= 2),
            };
        }
        let mut startup = [0; fd_startup::BYTES];
        fd_startup::encode(&plan, &mut startup).unwrap();
        state.stage_child(pid, &plan).unwrap();
        state.child_ready(pid).unwrap();
        // Exercise the existing module shape without executing or substituting
        // its selected binary. Only the host test starts a Go worker.
        plan.identity = Identity::admitted(2, epoch, 0xb0000003 | u64::from(epoch) << 8).unwrap();
        plan.parent = 9;
        let mut child_start = [0; fd_startup::BYTES];
        let mut args = [0; desktop_exec::ARGUMENT_BYTES];
        assert_eq!(
            desktop_exec::prepare(&state, &plan, 0, 1, &mut args, &mut child_start),
            Err(-13)
        );
        desktop_exec::prepare(&state, &plan, 1, 0, &mut args, &mut child_start).unwrap();
        assert!(
            args.windows(desktop_exec::MODULE_PATH.len())
                .any(|w| w == desktop_exec::MODULE_PATH)
        );
        assert!(desktop_exec::MODULE_PATH.ends_with(b"/FvwmMFL"));
        assert_eq!(&child_start[240..272], &[0; 32]);
        assert_eq!(&child_start[224..240], &startup[224..240]);
        assert_eq!(&child_start[272..288], &startup[272..288]);
        state.commit_exec(child, &mut plan).unwrap();
        state.retire_factory(child).unwrap();
        state.validate_context(child, &plan).unwrap();
        // Installed module exec retires the child's pipe factory.
        assert_eq!(word(&request(&mut state, child, &create), 0) as i32, -13);
        // CLOEXEC must also remove the child's copy of the parent writer.
        let mut denied = [0u8; 32];
        denied[0] = 2;
        denied[4..8].copy_from_slice(&startup[240..244]);
        denied[8] = 4;
        denied[12] = 1;
        assert_eq!(word(&request(&mut state, child, &denied), 0) as i32, -13);
        // Child stdin, parent writer, parent reader, child stdout.
        output.write_all(&child_start[224..240]).unwrap();
        output.write_all(&startup[240..272]).unwrap();
        output.write_all(&child_start[272..288]).unwrap();
        output.flush().unwrap();
        let mut message = [0u8; 33];
        for _ in 0..128 {
            input.read_exact(&mut message).unwrap();
            let caller = match message[0] {
                0 => Caller::Parent,
                1 => child,
                2 => break,
                _ => panic!("unknown fixture peer"),
            };
            let reply = request(&mut state, caller, message[1..].try_into().unwrap());
            output.write_all(&reply).unwrap();
            output.flush().unwrap();
        }
        assert_eq!(message, [2; 33]);
        state.confirmed_terminal(child).unwrap();
        state.release_reclaimed(pid).unwrap();
        state.retire_idle([false; 4]);
    }
    state.confirmed_terminal(Caller::Parent).unwrap();
}
