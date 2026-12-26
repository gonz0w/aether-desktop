// Copyright (c) 2026 FVWM-X contributors
//
// This program is free software; you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation; either version 2, or any later version.

package archiveeval

import (
	"archive/tar"
	"bytes"
	"context"
	"fmt"
	"testing"
)

func fixChecksum(block []byte) {
	copy(block[148:156], "        ")
	sum := 0
	for _, b := range block[:512] {
		sum += int(b)
	}
	copy(block[148:156], fmt.Sprintf("%06o\x00 ", sum))
}

func TestUSTARHeaders(t *testing.T) {
	ctx := context.Background()
	a := adapter{"ustar", writeUSTAR, openUSTAR}
	data, err := a.create(ctx, []Entry{manifestFile("a", 1)})
	if err != nil {
		t.Fatal(err)
	}
	for _, tc := range []struct {
		name   string
		offset int
		value  byte
	}{
		{"symlink", 156, tar.TypeSymlink}, {"hardlink", 156, tar.TypeLink},
		{"pax", 156, tar.TypeXHeader}, {"gnu-long", 156, tar.TypeGNULongName},
		{"hidden-suffix", 2, 'b'}, {"prefix", 345, 'p'}, {"link-name", 157, 'b'},
		{"magic", 257, 'x'}, {"oversized", 124, '7'}, {"padding", 513, 1},
		{"bad-end", len(data) - 1, 1}, {"absolute", 0, '/'},
	} {
		t.Run(tc.name, func(t *testing.T) {
			bad := bytes.Clone(data)
			bad[tc.offset] = tc.value
			fixChecksum(bad)
			if got, err := a.inspect(ctx, bad, false); err == nil || got != nil {
				t.Fatal("invalid header accepted")
			}
		})
	}
	bad := bytes.Clone(data)
	bad[0] = 'b'
	if _, err := a.inspect(ctx, bad, true); err == nil {
		t.Fatal("bad header checksum accepted")
	}
	// USTAR lacks a payload checksum. Only comparison with the expected
	// manifest detects a same-length change to regular-file data.
	original, err := a.inspect(ctx, data, true)
	if err != nil {
		t.Fatal(err)
	}
	data[512] ^= 1
	changed, err := a.inspect(ctx, data, true)
	if err != nil || original[0].SHA256 == changed[0].SHA256 {
		t.Fatal("payload change missed", err)
	}
}

func TestUSTARMemberLimits(t *testing.T) {
	a := adapter{"ustar", writeUSTAR, openUSTAR}
	for _, entries := range [][]Entry{
		{manifestFile("a", 0), manifestFile("a/b", 0)},
		{manifestFile("a", 0), manifestFile("a", 0)},
		{manifestFile("../x", 0)},
		append(workload("count"), manifestFile("extra", 0)),
		append(workload("bytes"), manifestFile("extra", 1)),
	} {
		var out bytes.Buffer
		if err := writeUSTAR(context.Background(), &out, entries); err != nil {
			t.Fatal(err)
		}
		if rec, err := a.inspect(context.Background(), out.Bytes(), true); err == nil || rec != nil {
			t.Fatal("unexpected manifest", rec)
		}
	}
}
