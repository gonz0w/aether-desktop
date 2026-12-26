// This program is free software under the GNU General Public License,
// version 2 or (at your option) any later version.

package archiveeval

import (
	"bytes"
	"context"
	"fmt"
	"testing"
)

// Return fresh readers for every contender. Keep the mixed set in a
// deliberately non-sorted order to detect an adapter reordering entries.
func workload(name string) []Entry {
	file := func(name string, data []byte) Entry {
		return Entry{Kind: "file", Name: name, Size: int64(len(data)), Reader: bytes.NewReader(data)}
	}
	switch name {
	case "empty":
		return nil
	case "mixed":
		return []Entry{
			file("notes/read me.txt", []byte("one\ntwo\n")),
			file(".empty", nil),
			file("data/bytes.bin", []byte{0, 1, 127, 128, 255}),
		}
	case "count":
		entries := make([]Entry, 256)
		for i := range entries {
			entries[i] = file(fmt.Sprintf("many/item-%03d", i), []byte{byte(i)})
		}
		return entries
	case "bytes":
		entries := make([]Entry, 4)
		for i := range entries {
			entries[i] = file(fmt.Sprintf("large/%d", i), bytes.Repeat([]byte{byte(i)}, 1<<20))
		}
		return entries
	default:
		panic("unknown comparison fixture")
	}
}

func TestWorkload(t *testing.T) {
	for _, tc := range []struct {
		name  string
		files int
		size  int64
	}{{"empty", 0, 0}, {"mixed", 3, 13}, {"count", 256, 256}, {"bytes", 4, 4 << 20}} {
		t.Run(tc.name, func(t *testing.T) {
			entries := workload(tc.name)
			got, err := BuildManifest(context.Background(), entries)
			if err != nil || len(got) != tc.files {
				t.Fatal(len(got), err)
			}
			var total int64
			for i, record := range got {
				if record.Name != entries[i].Name || record.Size != entries[i].Size {
					t.Fatal("entry changed", i)
				}
				total += record.Size
			}
			if total != tc.size {
				t.Fatal(total)
			}
		})
	}
}
