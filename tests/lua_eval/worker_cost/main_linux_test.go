// This program is free software under the GNU General Public License,
// version 2 or (at your option) any later version.

package main

import (
	"bytes"
	"encoding/binary"
	"os"
	"testing"
)

func TestFrame(t *testing.T) {
	for _, n := range []int{0, 1, 4096, 4097} {
		src := bytes.Repeat([]byte("x"), n)
		modes, err := requests(src)
		if n == 0 || n > 4096 {
			if err == nil {
				t.Fatal("invalid input accepted", n)
			}
			continue
		}
		if err != nil || len(modes) != 3 {
			t.Fatal("missing workloads", err)
		}
		frame := modes[2].input
		if len(frame) != 2+n+len(event) || int(binary.BigEndian.Uint16(frame)) != n ||
			!bytes.Equal(frame[2:2+n], src) || !bytes.Equal(frame[2+n:], modes[0].input) ||
			!bytes.Equal(modes[1].input, src) {
			t.Fatal("mismatched frames", n)
		}
	}
}

func TestCaptureBound(t *testing.T) {
	var c capture
	for _, n := range []int{1, 255} {
		if count, err := c.Write(make([]byte, n)); count != n || err != nil {
			t.Fatal(count, err)
		}
	}
	if n, err := c.Write([]byte("x")); n != 0 || err == nil || len(c.data) != 256 {
		t.Fatal("accepted overflow")
	}
}

func TestIdleAccounting(t *testing.T) {
	root := t.TempDir()
	put := func(name, content string) {
		t.Helper()
		if err := os.WriteFile(root+"/"+name, []byte(content), 0600); err != nil {
			t.Fatal(err)
		}
	}
	const prefix = "42 (name ) with spaces) "
	const fields = " 1 2 3 4 5 6 7 8 9 10 "
	put("stat", prefix+"S"+fields+"17 23 100 500")
	if ticks, err := idleTicks(root); err != nil || ticks != 40 {
		t.Fatal(ticks, err)
	}
	for _, bad := range []string{"", prefix + "Z" + fields + "1 1", prefix + "S" + fields + "-1 2", prefix + "S" + fields + "9223372036854775807 1"} {
		put("stat", bad)
		if _, err := idleTicks(root); err == nil {
			t.Fatal("accepted invalid process state")
		}
	}
	put("smaps_rollup", "Pss: 23 kB\nRss: 5432 kB\n")
	if rss, err := idleRSS(root); err != nil || rss != 5432 {
		t.Fatal(rss, err)
	}
	put("smaps_rollup", "Rss: 123 B\n")
	if _, err := idleRSS(root); err == nil {
		t.Fatal("wrong RSS unit accepted")
	}
}
