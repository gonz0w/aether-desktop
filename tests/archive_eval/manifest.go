// Copyright (c) 2026 FVWM-X contributors
//
// This program is free software; you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation; either version 2, or any later version.

// Package archiveeval holds the fixed, format-neutral comparison policy.
package archiveeval

import (
	"context"
	"crypto/sha256"
	"encoding/hex"
	"errors"
	"io"
	"strings"
)

const (
	KindFile            = "file"
	MaxFiles            = 256
	MaxPathBytes        = 100
	MaxComponents       = 8
	MaxFileBytes  int64 = 1 << 20
	MaxTotalBytes int64 = 4 << 20
)

// Entry describes one decoded entry. Reader must contain only its body.
// Cancellation is checked between reads and cannot preempt a blocking Reader.
type Entry struct {
	Kind, Name string
	Size       int64
	Reader     io.Reader
}

type Record struct {
	Name   string `json:"name"`
	Size   int64  `json:"size"`
	SHA256 string `json:"sha256"`
}

func validName(name string) bool {
	if len(name) == 0 || len(name) > MaxPathBytes {
		return false
	}
	parts := strings.Split(name, "/")
	if len(parts) > MaxComponents {
		return false
	}
	for _, part := range parts {
		if part == "" || part == "." || part == ".." || part[0] == ' ' || part[len(part)-1] == ' ' {
			return false
		}
		for _, c := range []byte(part) {
			if !(c >= 'a' && c <= 'z' || c >= 'A' && c <= 'Z' || c >= '0' && c <= '9' || c == '.' || c == '-' || c == '_' || c == ' ') {
				return false
			}
		}
	}
	return true
}

func admit(ctx context.Context, entries []Entry) error {
	if err := ctx.Err(); err != nil {
		return err
	}
	if len(entries) > MaxFiles {
		return errors.New("archive file count exceeds comparison limit")
	}
	// At most MaxComponents-1 directory prefixes per admitted file.
	files := make(map[string]bool, len(entries))
	dirs := make(map[string]bool)
	var total int64
	for _, entry := range entries {
		if err := ctx.Err(); err != nil {
			return err
		}
		if entry.Kind != KindFile || !validName(entry.Name) || entry.Reader == nil || entry.Size < 0 || entry.Size > MaxFileBytes || entry.Size > MaxTotalBytes-total {
			return errors.New("invalid archive entry or declared size")
		}
		if files[entry.Name] || dirs[entry.Name] {
			return errors.New("duplicate or conflicting archive path")
		}
		for i := 0; i < len(entry.Name); i++ {
			if entry.Name[i] != '/' {
				continue
			}
			parent := entry.Name[:i]
			if files[parent] {
				return errors.New("archive parent is a file")
			}
			dirs[parent] = true
		}
		files[entry.Name] = true
		total += entry.Size
	}
	return nil
}

// BuildManifest preserves input order and returns no records on any failure.
// All declared sizes and names are checked before any entry body is read.
func BuildManifest(ctx context.Context, entries []Entry) ([]Record, error) {
	if err := admit(ctx, entries); err != nil {
		return nil, err
	}
	result := make([]Record, 0, len(entries))
	var buffer [32768]byte
	for _, entry := range entries {
		hash := sha256.New()
		err := copyEntry(ctx, hash, entry, buffer[:])
		if err != nil {
			return nil, err
		}
		result = append(result, Record{Name: entry.Name, Size: entry.Size, SHA256: hex.EncodeToString(hash.Sum(nil))})
	}
	if err := ctx.Err(); err != nil {
		return nil, err
	}
	return result, nil
}

func copyEntry(ctx context.Context, dst io.Writer, entry Entry, buffer []byte) error {
	var count int64
	emptyReads := 0
	for {
		if err := ctx.Err(); err != nil {
			return err
		}
		// Probe at most one extra byte to detect an understated declaration.
		length := len(buffer)
		if remaining := entry.Size - count + 1; remaining < int64(length) {
			length = int(remaining)
		}
		n, err := entry.Reader.Read(buffer[:length])
		if cancelled := ctx.Err(); cancelled != nil {
			return cancelled
		}
		if n < 0 || n > length || int64(n) > entry.Size-count {
			return errors.New("archive entry exceeds declared length")
		}
		if n > 0 {
			emptyReads = 0
			written, writeErr := dst.Write(buffer[:n])
			if writeErr != nil {
				return writeErr
			}
			if written != n {
				return io.ErrShortWrite
			}
			count += int64(n)
		} else if err == nil {
			emptyReads++
			if emptyReads == 100 {
				return io.ErrNoProgress
			}
		}
		if err == io.EOF {
			if count != entry.Size {
				return errors.New("archive entry is shorter than declared")
			}
			return nil
		}
		if err != nil {
			return err
		}
	}
}
