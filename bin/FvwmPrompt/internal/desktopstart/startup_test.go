// SPDX-License-Identifier: GPL-2.0-or-later

package desktopstart

import (
	"encoding/binary"
	"testing"
)

func TestStartup(t *testing.T) {
	for _, tc := range []struct {
		role      Role
		epoch, fd int
	}{{Panel, 1, 3}, {Worker, 1, 0}, {Worker, 2, 0}, {SocketPanel, 1, 3}, {SocketWorker, 1, 0}} {
		var record Startup
		copy(record[:], "AEFDB001")
		copy(record[16:], "AEFSH001")
		copy(record[48:], "AEFDT001")
		put := func(at, n int) { binary.LittleEndian.PutUint32(record[at:], uint32(n)) }
		put(8, 1)
		put(12, len(record))
		for j, n := range []int{29, 7, 2, tc.epoch, 9, 1} {
			put(24+4*j, n)
		}
		if tc.role == SocketWorker {
			put(32, 4)
		}
		put(56, 1)
		put(64, 16)
		for j, selector := range []int{3, 6} {
			if tc.role == SocketWorker {
				break
			}
			at := 112 + 4*(tc.fd+j)
			if tc.role == SocketPanel && j == 1 {
				at = 112 + 4*6
			}
			record[at], record[at+1] = 2, byte(selector)
			ref := 0x79000000 + j*65536 + tc.epoch*256 + j + 1
			for k, n := range []int{ref, selector, j + 1, 16} {
				put(176+16*selector+4*k, n)
			}
			put(288+4*j, tc.epoch)
		}
		epoch := uint32(tc.epoch)
		in, out, ok := record.Decode(tc.role, epoch, 1)
		if !ok || (tc.role == SocketWorker && (in != (Endpoint{}) || out != (Endpoint{}))) ||
			(tc.role != SocketWorker && (in.selector != 3 || out.selector != 6)) {
			t.Fatal(tc)
		}
		reject := func(role Role, g uint32, at int) {
			a, b, ok := record.Decode(role, g, 1)
			if ok || a != (Endpoint{}) || b != (Endpoint{}) {
				t.Fatalf("%v accepted role %d epoch %d at %d", tc, role, g, at)
			}
		}
		for role := Panel; role <= SocketWorker; role++ {
			if role != tc.role {
				reject(role, epoch, -1)
			}
		}
		reject(0, epoch, -1)
		reject(tc.role, 3-epoch, -1)
		for i := range record {
			for bit := byte(1); bit != 0; bit <<= 1 {
				record[i] ^= bit
				reject(tc.role, epoch, i)
				record[i] ^= bit
			}
		}
		const advanced = uint64(1)<<32 | 1
		binary.LittleEndian.PutUint64(record[56:], advanced)
		reject(tc.role, epoch, 56)
		if _, _, ok := record.Decode(tc.role, epoch, advanced); !ok {
			t.Fatal("advanced descriptor generation")
		}
		binary.LittleEndian.PutUint64(record[56:], 0)
		if _, _, ok := record.Decode(tc.role, epoch, 0); ok {
			t.Fatal("zero descriptor generation")
		}
	}
}
