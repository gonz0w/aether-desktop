// SPDX-License-Identifier: GPL-2.0-or-later
// One panel reply before the worker relay. The host fixes both routes.
// The queued manager-to-panel marker stays unread until both workers exit.
fn panel_reply(manager: &mut State, panel: &Start) {
    let mut output = std::io::stdout().lock();
    output.write_all(&panel.startup).unwrap();
    output.flush().unwrap();
    let mut message = [0; 32];
    std::io::stdin().read_exact(&mut message).unwrap();
    let result = send(manager, panel.child, &message);
    assert_eq!(field(&result, 0), 1);
    let mut read = [0; 32];
    read[0] = 1;
    read[4..12].copy_from_slice(&panel.inherited[32..40]);
    read[12] = 1;
    let response = send(manager, Caller::Parent, &read);
    assert_eq!((field(&response, 0), response[16]), (1, b'P'));
    output.write_all(&result).unwrap();
    output.flush().unwrap();
}
