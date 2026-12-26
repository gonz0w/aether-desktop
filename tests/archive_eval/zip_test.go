// Copyright (c) 2026 FVWM-X contributors
//
// This program is free software; you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation; either version 2, or any later version.
package archiveeval

import (
	"archive/zip"
	"bytes"
	"context"
	"encoding/binary"
	"errors"
	"hash/crc32"
	"io"
	"testing"
)

// Use the standard raw writer independently of writeZIP to generate fixtures.
func zipFixture(t *testing.T, bodies ...string) []byte {
	t.Helper()
	var output bytes.Buffer
	writer := zip.NewWriter(&output)
	for i, body := range bodies {
		header := zip.FileHeader{Name: string(rune('a' + i)), Method: zip.Store,
			ReaderVersion: 20, CreatorVersion: 20, ModifiedDate: 33,
			CRC32:            crc32.ChecksumIEEE([]byte(body)),
			CompressedSize64: uint64(len(body)), UncompressedSize64: uint64(len(body))}
		header.SetMode(0600)
		target, err := writer.CreateRaw(&header)
		if err != nil {
			t.Fatal(err)
		}
		if _, err := io.WriteString(target, body); err != nil {
			t.Fatal(err)
		}
	}
	if err := writer.Close(); err != nil {
		t.Fatal(err)
	}
	return output.Bytes()
}

func zipSet16(data []byte, at int, value uint16) { binary.LittleEndian.PutUint16(data[at:at+2], value) }
func zipSet32(data []byte, at int, value uint32) { binary.LittleEndian.PutUint32(data[at:at+4], value) }

func TestZIPHeaderRefusals(t *testing.T) {
	original := zipFixture(t, "abc")
	for _, tc := range []struct {
		name   string
		change func([]byte, int, int) []byte
	}{
		{"local-signature", func(d []byte, c, e int) []byte { d[0] = 0; return d }},
		{"central-signature", func(d []byte, c, e int) []byte { d[c] = 0; return d }},
		{"end-signature", func(d []byte, c, e int) []byte { d[e] = 0; return d }},
		{"truncated", func(d []byte, c, e int) []byte { return d[:len(d)-1] }},
		{"trailer", func(d []byte, c, e int) []byte { return append(d, 0) }},
		{"archive-comment", func(d []byte, c, e int) []byte { zipSet16(d, e+20, 1); return d }},
		{"multipart", func(d []byte, c, e int) []byte { zipSet16(d, e+4, 1); return d }},
		{"central-disk", func(d []byte, c, e int) []byte { zipSet16(d, e+6, 1); return d }},
		{"count-mismatch", func(d []byte, c, e int) []byte { zipSet16(d, e+8, 2); return d }},
		{"count-limit", func(d []byte, c, e int) []byte { zipSet16(d, e+8, MaxFiles+1); zipSet16(d, e+10, MaxFiles+1); return d }},
		{"zip64-count", func(d []byte, c, e int) []byte { zipSet16(d, e+8, 0xffff); zipSet16(d, e+10, 0xffff); return d }},
		{"directory-size-overflow", func(d []byte, c, e int) []byte { zipSet32(d, e+12, ^uint32(0)); return d }},
		{"directory-offset-overflow", func(d []byte, c, e int) []byte { zipSet32(d, e+16, ^uint32(0)); return d }},
		{"zip64-version", func(d []byte, c, e int) []byte { zipSet16(d, 4, 45); zipSet16(d, c+6, 45); return d }},
		{"encryption", func(d []byte, c, e int) []byte { zipSet16(d, 6, 1); zipSet16(d, c+8, 1); return d }},
		{"descriptor", func(d []byte, c, e int) []byte { zipSet16(d, 6, 8); zipSet16(d, c+8, 8); return d }},
		{"unknown-flags", func(d []byte, c, e int) []byte { zipSet16(d, 6, 64); zipSet16(d, c+8, 64); return d }},
		{"compression", func(d []byte, c, e int) []byte { zipSet16(d, 8, 8); zipSet16(d, c+10, 8); return d }},
		{"different-size", func(d []byte, c, e int) []byte { zipSet32(d, c+20, 2); return d }},
		{"local-size", func(d []byte, c, e int) []byte { zipSet32(d, 18, 2); return d }},
		{"zip64-size", func(d []byte, c, e int) []byte {
			zipSet32(d, c+20, ^uint32(0))
			zipSet32(d, c+24, ^uint32(0))
			return d
		}},
		{"local-crc", func(d []byte, c, e int) []byte { d[14] ^= 1; return d }},
		{"local-flags", func(d []byte, c, e int) []byte { zipSet16(d, 6, 0x800); return d }},
		{"local-date", func(d []byte, c, e int) []byte { d[12] ^= 1; return d }},
		{"local-name", func(d []byte, c, e int) []byte { d[30] = 'b'; return d }},
		{"local-name-length", func(d []byte, c, e int) []byte { zipSet16(d, 26, 2); return d }},
		{"local-extra", func(d []byte, c, e int) []byte { zipSet16(d, 28, 1); return d }},
		{"central-name-length", func(d []byte, c, e int) []byte { zipSet16(d, c+28, MaxPathBytes+1); return d }},
		{"central-extra", func(d []byte, c, e int) []byte { zipSet16(d, c+30, 1); return d }},
		{"file-comment", func(d []byte, c, e int) []byte { zipSet16(d, c+32, 1); return d }},
		{"file-disk", func(d []byte, c, e int) []byte { zipSet16(d, c+34, 1); return d }},
		{"unknown-creator", func(d []byte, c, e int) []byte { zipSet16(d, c+4, 99<<8|20); return d }},
		{"symlink", func(d []byte, c, e int) []byte { zipSet32(d, c+38, (0xa000|0600)<<16); return d }},
		{"fifo", func(d []byte, c, e int) []byte { zipSet32(d, c+38, (0x1000|0600)<<16); return d }},
		{"directory", func(d []byte, c, e int) []byte { zipSet32(d, c+38, (0x4000|0600)<<16); return d }},
		{"unspecified-unix-type", func(d []byte, c, e int) []byte { zipSet32(d, c+38, 0600<<16); return d }},
		{"fat-directory", func(d []byte, c, e int) []byte { zipSet16(d, c+4, 20); zipSet32(d, c+38, 0x10); return d }},
		{"fat-volume", func(d []byte, c, e int) []byte { zipSet16(d, c+4, 20); zipSet32(d, c+38, 8); return d }},
		{"local-offset", func(d []byte, c, e int) []byte { zipSet32(d, c+42, 1); return d }},
		{"body-gap", func(d []byte, c, e int) []byte {
			d = append(append(append([]byte{}, d[:c]...), 0), d[c:]...)
			zipSet32(d, e+1+16, uint32(c+1))
			return d
		}},
		{"central-gap", func(d []byte, c, e int) []byte {
			d = append(append(append([]byte{}, d[:e]...), 0), d[e:]...)
			zipSet32(d, e+1+12, uint32(e-c+1))
			return d
		}},
		{"prefix", func(d []byte, c, e int) []byte {
			d = append([]byte("prefix"), d...)
			zipSet32(d, e+6+16, uint32(c+6))
			zipSet32(d, c+6+42, 6)
			return d
		}},
		{"truncated-body", func(d []byte, c, e int) []byte {
			d = append(append([]byte{}, d[:c-1]...), d[c:]...)
			zipSet32(d, e-1+16, uint32(c-1))
			return d
		}},
	} {
		t.Run(tc.name, func(t *testing.T) {
			data := append([]byte(nil), original...)
			end := len(data) - 22
			central := int(zip32(data, end+16))
			data = tc.change(data, central, end)
			if entries, err := openZIP(context.Background(), data); err == nil || entries != nil {
				t.Fatal("accepted malformed ZIP", err)
			}
		})
	}
}

func TestZIPOverlappingAndReorderedEntries(t *testing.T) {
	for _, reverse := range []bool{false, true} {
		data := zipFixture(t, "a", "bb")
		central := int(zip32(data, len(data)-22+16))
		second := central + 47
		if reverse {
			first := append([]byte(nil), data[central:second]...)
			copy(data[central:second], data[second:second+47])
			copy(data[second:second+47], first)
		} else {
			zipSet32(data, second+42, 0)
		}
		if entries, err := openZIP(context.Background(), data); err == nil || entries != nil {
			t.Fatal("accepted overlapping or reordered headers", reverse, err)
		}
	}
}

func TestZIPDeferredCRCAndIndependentBodies(t *testing.T) {
	for _, zero := range []bool{false, true} {
		data := zipFixture(t, "abc")
		if zero {
			central := int(zip32(data, len(data)-22+16))
			zipSet32(data, 14, 0)
			zipSet32(data, central+16, 0)
		} else {
			data[31] ^= 1
		}
		entries, err := openZIP(context.Background(), data)
		if err != nil || len(entries) != 1 {
			t.Fatal("listing checked payload", err)
		}
		if got, err := BuildManifest(context.Background(), entries); !errors.Is(err, zip.ErrChecksum) || got != nil {
			t.Fatal("payload corruption escaped", zero, got, err)
		}
	}
	entries, err := openZIP(context.Background(), zipFixture(t, "a", "bb"))
	if err != nil {
		t.Fatal(err)
	}
	second, err := io.ReadAll(entries[1].Reader)
	if err != nil || string(second) != "bb" {
		t.Fatal(string(second), err)
	}
	first, err := io.ReadAll(entries[0].Reader)
	if err != nil || string(first) != "a" {
		t.Fatal(string(first), err)
	}
	ctx, cancel := context.WithCancel(context.Background())
	entries, err = openZIP(ctx, zipFixture(t, "a"))
	if err != nil {
		t.Fatal(err)
	}
	cancel()
	var buf [1]byte
	if n, err := entries[0].Reader.Read(buf[:]); n != 0 || !errors.Is(err, context.Canceled) {
		t.Fatal(n, err)
	}
}
