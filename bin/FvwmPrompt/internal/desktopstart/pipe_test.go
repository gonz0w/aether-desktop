// SPDX-License-Identifier: GPL-2.0-or-later

package desktopstart

import (
	"encoding/binary"
	"testing"
)

func TestPipeSource(t *testing.T) {
	for _, fields := range [][4]uint32{
		{0x79000101, 1, 1, 16}, {0x79020101, 7, 1, 16}, {0x79000101, 5, 1, 16},
		{0x79000001, 3, 1, 16}, {0x79000a01, 3, 1, 16}, {0x79000102, 3, 1, 16},
		{0x79000101, 3, 2, 16}, {0x79000101, 3, 1, 17}, {0x78000101, 3, 1, 16},
	} {
		if _, ok := BindPipe(fields[0], fields[1], fields[2], fields[3]); ok {
			t.Fatalf("accepted %#v", fields)
		}
	}
}

func TestPipeTransfer(t *testing.T) {
	w, ok := BindPipe(0x79010902, 6, 2, 16)
	if !ok {
		t.Fatal("last generation refused")
	}
	if _, ok := w.Read(1); ok {
		t.Fatal("read from writer")
	}
	if _, ok := w.Write(make([]byte, 17)); ok {
		t.Fatal("oversized write")
	}
	f, ok := w.Write([]byte("abc"))
	if !ok || f != (Frame{0: 2, 4: 2, 5: 9, 6: 1, 7: 0x79, 8: 6, 12: 3, 16: 'a', 17: 'b', 18: 'c'}) {
		t.Fatal(f)
	}
	if _, ok := w.Close(); ok {
		t.Fatal("close before reply")
	}
	if _, ok := w.Write([]byte("abc")); ok {
		t.Fatal("replayed write")
	}
	if n, ok := w.Complete(&Frame{2}, nil); !ok || n != 2 {
		t.Fatal("short write")
	}
	if _, ok := w.Close(); !ok {
		t.Fatal("close")
	}
	if n, ok := w.Complete(&Frame{}, nil); !ok || n != 0 {
		t.Fatal("close reply")
	}
	if _, ok := w.Close(); ok {
		t.Fatal("duplicate close")
	}

	r, _ := BindPipe(0x79000101, 3, 1, 16)
	if _, ok := r.Write([]byte("a")); ok {
		t.Fatal("write to reader")
	}
	if _, ok := r.Read(0); ok {
		t.Fatal("zero read")
	}
	r.Read(3)
	dst := []byte("xyz")
	if n, ok := r.Complete(&Frame{0: 2, 16: 'a', 17: 'b'}, dst); !ok || n != 2 || string(dst) != "abz" {
		t.Fatal("short read")
	}
	r.Read(3)
	if n, ok := r.Complete(&Frame{}, dst); !ok || n != 0 {
		t.Fatal("EOF")
	}
	if _, ok := r.Complete(&Frame{}, dst); ok {
		t.Fatal("replayed reply")
	}
}

func TestMalformedPipeReplies(t *testing.T) {
	var badErrno Frame
	binary.LittleEndian.PutUint32(badErrno[:], 0xfffff000)
	for _, f := range []Frame{{3}, {0: 2, 16: 1, 17: 2}, {0: 1, 4: 1}, {0: 1, 15: 1}, {0: 1, 17: 2}, {31: 3}, badErrno} {
		r, _ := BindPipe(0x79000101, 3, 1, 16)
		r.Read(2)
		dst := []byte{42}
		if _, ok := r.Complete(&f, dst); ok || dst[0] != 42 {
			t.Fatal("bad read published", f)
		}
		if _, ok := r.Read(1); ok {
			t.Fatal("reused after uncertain result")
		}
	}
	for _, f := range []Frame{{}, {2}, {0: 1, 16: 1}} {
		w, _ := BindPipe(0x79000102, 4, 2, 16)
		w.Write([]byte("a"))
		if _, ok := w.Complete(&f, nil); ok {
			t.Fatal("accepted bad progress", f)
		}
	}
}
