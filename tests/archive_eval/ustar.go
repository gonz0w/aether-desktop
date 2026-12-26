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
	"errors"
	"io"
)

func writeUSTAR(ctx context.Context, w io.Writer, entries []Entry) error {
	tw := tar.NewWriter(w)
	var buf [32768]byte
	for _, e := range entries {
		if err := ctx.Err(); err != nil {
			return err
		}
		h := tar.Header{Name: e.Name, Typeflag: tar.TypeReg, Mode: 0600, Size: e.Size, Format: tar.FormatUSTAR}
		if err := tw.WriteHeader(&h); err != nil {
			return err
		}
		if err := copyEntry(ctx, tw, e, buf[:]); err != nil {
			return err
		}
	}
	return tw.Close()
}

// Start a separate reader at each validated block boundary so later
// headers never advance a previous entry's body. Check the raw type first:
// tar.Reader.Next can consume extension headers without reporting them.
func openUSTAR(ctx context.Context, data []byte) ([]Entry, error) {
	const block = 512
	var zero [block]byte
	var entries []Entry
	for len(data) >= block {
		if err := ctx.Err(); err != nil {
			return nil, err
		}
		if bytes.Equal(data[:block], zero[:]) {
			if len(data) != 2*block || !bytes.Equal(data[block:], zero[:]) {
				return nil, errors.New("invalid USTAR terminator")
			}
			return entries, nil
		}
		if len(entries) >= MaxFiles || data[156] != tar.TypeReg {
			return nil, errors.New("unsupported USTAR entry")
		}
		tr := tar.NewReader(bytes.NewReader(data))
		h, err := tr.Next()
		if err != nil {
			return nil, err
		}
		if h.Format != tar.FormatUSTAR || h.Size < 0 || h.Size > MaxFileBytes || h.Linkname != "" || !validName(h.Name) {
			return nil, errors.New("invalid USTAR header")
		}
		// The profile needs no prefix or link field. Do not let a
		// decoder silently discard a second name after a NUL.
		var name [MaxPathBytes]byte
		copy(name[:], h.Name)
		if !bytes.Equal(data[:100], name[:]) || !bytes.Equal(data[157:257], zero[:100]) ||
			!bytes.Equal(data[345:500], zero[:155]) {
			return nil, errors.New("noncanonical USTAR name")
		}
		end := block + int(h.Size)
		next := (end + block - 1) / block * block
		if next > len(data) || !bytes.Equal(data[end:next], zero[:next-end]) {
			return nil, errors.New("invalid USTAR body or padding")
		}
		entries = append(entries, Entry{Kind: KindFile, Name: h.Name, Size: h.Size, Reader: tr})
		data = data[next:]
	}
	return nil, io.ErrUnexpectedEOF
}
