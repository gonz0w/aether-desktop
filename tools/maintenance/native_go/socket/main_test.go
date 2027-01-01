// SPDX-License-Identifier: GPL-2.0-or-later

package main

import (
	"aether/runtime"
	"os"
	"testing"
)

func stack() [80]uintptr {
	var words [80]uintptr
	argc, m, r := 1, uintptr(0x40000105), uintptr(0x200000005)
	if panel {
		argc = 6
		m -= 2
		r = 0x100000003
	}
	words[0] = uintptr(argc)
	copy(words[argc+3:], []uintptr{0xa000, m, 0xa001, r, 0xa002, r + 1})
	return words
}

func TestClient(t *testing.T) {
	if os.Getenv("SOCKET_CHILD") != "1" {
		t.Skip("requires owner")
	}
	runtime.Panel = panel
	words := stack()
	runtime.Exit(start(words[:]))
}

func TestRefusal(t *testing.T) {
	words := stack()
	at := int(words[0]) + 3
	words[at+6] = 0xa001
	if start(words[:]) != 70 {
		t.Fatal("duplicate channel")
	}
	words[at+4] = 0
	if start(words[:]) != 70 {
		t.Fatal("missing channel")
	}
	if run(0, 1, 2) != 71 || run(0x40000103, 1, 1) != 71 {
		t.Fatal("identity")
	}
	for _, op := range []int{send, receive, accept, openSocket, closeSocket, bind, connect, listen} {
		reply = [32]byte{1}
		for i := 4; i < 32; i++ {
			reply[i] = 1
			if result(op, 1) != -5 && !(op == receive && i == 16) {
				t.Fatal(op, i)
			}
			reply[i] = 0
		}
	}
	reply = [32]byte{17}
	if result(receive, 16) != -5 || result(send, 16) != -5 {
		t.Fatal("oversize")
	}
	reply = [32]byte{245, 255, 255, 255}
	if result(receive, 16) != -11 {
		t.Fatal("backpressure")
	}
	reply[31] = 1
	if result(receive, 16) != -5 {
		t.Fatal("damaged retry")
	}
}
