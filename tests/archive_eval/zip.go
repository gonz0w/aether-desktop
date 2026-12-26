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
	"hash"
	"hash/crc32"
	"io"
)

var errZIPProfile = errors.New("outside stored ZIP comparison profile")

func writeZIP(ctx context.Context, w io.Writer, entries []Entry) error {
	if err := ctx.Err(); err != nil {
		return err
	}
	writer := zip.NewWriter(w)
	var buffer [32768]byte
	for _, entry := range entries {
		if err := ctx.Err(); err != nil {
			return err
		}
		if entry.Kind != KindFile || !validName(entry.Name) {
			return errZIPProfile
		}
		body, err := readBody(ctx, entry, buffer[:])
		if err != nil {
			return err
		}
		header := zip.FileHeader{Name: entry.Name, Method: zip.Store, ReaderVersion: 20,
			CreatorVersion: 20, ModifiedDate: 33, CRC32: crc32.ChecksumIEEE(body),
			CompressedSize64: uint64(len(body)), UncompressedSize64: uint64(len(body))}
		header.SetMode(0600)
		if err := ctx.Err(); err != nil {
			return err
		}
		target, err := writer.CreateRaw(&header)
		if err != nil {
			return err
		}
		n, err := target.Write(body)
		if err != nil {
			return err
		}
		if n != len(body) {
			return io.ErrShortWrite
		}
	}
	return writer.Close()
}

func zip16(data []byte, at int) uint16 { return binary.LittleEndian.Uint16(data[at : at+2]) }
func zip32(data []byte, at int) uint32 { return binary.LittleEndian.Uint32(data[at : at+4]) }

func zipRegular(creator uint16, attrs uint32) bool {
	if attrs&0xffff&^uint32(0x27) != 0 {
		return false
	}
	switch creator >> 8 {
	case 0: // FAT attributes cannot assert Unix entry types.
		return attrs>>16 == 0
	case 3:
		return attrs>>16&0xf000 == 0x8000
	}
	return false
}

// Check the bounded central count before archive/zip allocates its file table.
// This profile has no prefix, gaps, descriptors, comments, extras or ZIP64.
func checkZIP(ctx context.Context, data []byte) (int, error) {
	if err := ctx.Err(); err != nil {
		return 0, err
	}
	if len(data) < 22 || len(data) > maxEncoded {
		return 0, errZIPProfile
	}
	end := len(data) - 22
	if zip32(data, end) != 0x06054b50 || zip16(data, end+4) != 0 || zip16(data, end+6) != 0 ||
		zip16(data, end+8) != zip16(data, end+10) || zip16(data, end+20) != 0 {
		return 0, errZIPProfile
	}
	count := int(zip16(data, end+10))
	directory, size := uint64(zip32(data, end+16)), uint64(zip32(data, end+12))
	if count > MaxFiles || directory > uint64(end) || size != uint64(end)-directory {
		return 0, errZIPProfile
	}
	position, local := int(directory), 0
	for i := 0; i < count; i++ {
		if err := ctx.Err(); err != nil {
			return 0, err
		}
		if position+46 > end || zip32(data, position) != 0x02014b50 {
			return 0, errZIPProfile
		}
		version, flags, method := zip16(data, position+6), zip16(data, position+8), zip16(data, position+10)
		nameLength := int(zip16(data, position+28))
		compressed, uncompressed := zip32(data, position+20), zip32(data, position+24)
		if (version != 10 && version != 20) || flags != 0 || method != zip.Store ||
			compressed != uncompressed || uncompressed > uint32(MaxFileBytes) ||
			nameLength == 0 || nameLength > MaxPathBytes || position+46+nameLength > end ||
			zip16(data, position+30) != 0 || zip16(data, position+32) != 0 || zip16(data, position+34) != 0 ||
			!zipRegular(zip16(data, position+4), zip32(data, position+38)) ||
			uint64(zip32(data, position+42)) != uint64(local) {
			return 0, errZIPProfile
		}
		name := data[position+46 : position+46+nameLength]
		if !validName(string(name)) || local+30 > int(directory) || zip32(data, local) != 0x04034b50 ||
			!bytes.Equal(data[local+4:local+26], data[position+6:position+28]) ||
			int(zip16(data, local+26)) != nameLength || zip16(data, local+28) != 0 {
			return 0, errZIPProfile
		}
		body := local + 30 + nameLength
		next := body + int(compressed)
		if next > int(directory) || !bytes.Equal(data[local+30:body], name) {
			return 0, errZIPProfile
		}
		local, position = next, position+46+nameLength
	}
	if local != int(directory) || position != end {
		return 0, errZIPProfile
	}
	return count, nil
}

func openZIP(ctx context.Context, data []byte) ([]Entry, error) {
	count, err := checkZIP(ctx, data)
	if err != nil {
		return nil, err
	}
	reader, err := zip.NewReader(bytes.NewReader(data), int64(len(data)))
	if err != nil {
		return nil, err
	}
	if len(reader.File) != count {
		return nil, errZIPProfile
	}
	entries := make([]Entry, 0, count)
	for _, file := range reader.File {
		if err := ctx.Err(); err != nil {
			return nil, err
		}
		if !file.Mode().IsRegular() {
			return nil, errZIPProfile
		}
		entries = append(entries, Entry{Kind: KindFile, Name: file.Name, Size: int64(file.UncompressedSize64), Reader: &zipBody{ctx: ctx, file: file}})
	}
	return entries, nil
}

// Each entry opens its own section lazily. Always check CRC, including zero:
// archive/zip's descriptor-free checksum reader may treat zero as unspecified.
type zipBody struct {
	ctx   context.Context
	file  *zip.File
	body  io.Reader
	sum   hash.Hash32
	count uint64
	err   error
}

func (r *zipBody) Read(p []byte) (int, error) {
	if err := r.ctx.Err(); err != nil {
		return 0, err
	}
	if r.err != nil {
		return 0, r.err
	}
	if r.body == nil {
		body, err := r.file.OpenRaw()
		if err != nil {
			r.err = err
			return 0, err
		}
		r.body, r.sum = body, crc32.NewIEEE()
	}
	n, err := r.body.Read(p)
	if cancelled := r.ctx.Err(); cancelled != nil {
		return 0, cancelled
	}
	_, _ = r.sum.Write(p[:n])
	r.count += uint64(n)
	if err == io.EOF {
		if r.count != r.file.UncompressedSize64 {
			err = io.ErrUnexpectedEOF
		} else if r.sum.Sum32() != r.file.CRC32 {
			err = zip.ErrChecksum
		}
	}
	if err != nil {
		r.err = err
	}
	return n, err
}
