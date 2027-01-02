// SPDX-License-Identifier: GPL-2.0-or-later

package main

import (
	"aether/desktopstart"
	"aether/runtime"
	"encoding/binary"
	"os"
	"testing"
)

// Replay complete supervisor responses and check that the client stops at
// the offending frame, before another request can be issued.
func refuse(t *testing.T, frames []desktopstart.Frame) {
	t.Helper()
	dir := t.TempDir()
	in, err := os.CreateTemp(dir, "responses")
	if err != nil {
		t.Fatal(err)
	}
	defer in.Close()
	out, err := os.CreateTemp(dir, "requests")
	if err != nil {
		t.Fatal(err)
	}
	defer out.Close()
	for _, f := range frames {
		if _, err := in.Write(f[:]); err != nil {
			t.Fatal(err)
		}
	}
	if _, err := in.Seek(0, 0); err != nil {
		t.Fatal(err)
	}
	stdin, stdout, ready := os.Stdin, os.Stdout, runtime.Ready
	defer func() { os.Stdin, os.Stdout, runtime.Ready = stdin, stdout, ready }()
	os.Stdin, os.Stdout, runtime.Ready = in, out, true
	if panel {
		input, _ = desktopstart.BindPipe(0x79000101, 3, 1, 16)
		output, _ = desktopstart.BindPipe(0x79010102, 6, 2, 16)
		if events(9) {
			t.Fatal("accepted malformed module stream")
		}
	} else if workerLoop(9) {
		t.Fatal("accepted malformed query")
	}
	info, err := out.Stat()
	if err != nil {
		t.Fatal(err)
	}
	if info.Size() != int64(len(frames)*32) {
		t.Fatalf("sent %d bytes for %d frames", info.Size(), len(frames))
	}
}

func TestLive(t *testing.T) {
	type frame = desktopstart.Frame
	idle := frame{245, 255, 255, 255}
	if !panel {
		refuse(t, []frame{{}})
		refuse(t, []frame{{1, 16: '!'}})
		refuse(t, []frame{{1, 16: desktopstart.AetherStatusRequest[0]}, {}})
		var wait []frame
		for i := 0; i < 4100; i++ {
			wait = append(wait, idle)
		}
		refuse(t, append(wait, frame{}))
		return
	}
	var setup []frame
	for _, s := range []string{"SET_MASK 4980736", "Send_ConfigInfo *FvwmDesktop"} {
		for n := len(s) + 24; n > 0; n -= 16 {
			setup = append(setup, frame{byte(min(n, 16))})
		}
	}
	refuse(t, append(setup, frame{}))
	refuse(t, append(setup, frame{7}, frame{}))
	for _, c := range []struct {
		flag, kind, words uint64
		partial           bool
	}{
		{0, endConfig, 4, false}, {0xffffffff, endConfig, 5, false},
		{0xffffffff, configInfo, 257, false}, {0xffffffff, 0, 3, false},
		{0xffffffff, message, 7, false}, {0xffffffff, message, 8, true},
	} {
		a, b := frame{16}, frame{16}
		binary.LittleEndian.PutUint64(a[16:], c.flag)
		binary.LittleEndian.PutUint64(a[24:], c.kind)
		binary.LittleEndian.PutUint64(b[16:], c.words)
		frames := append(setup, idle, a, b)
		if c.partial {
			frames = append(frames, frame{5}, frame{})
		}
		refuse(t, frames)
	}
}
