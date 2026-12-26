// Copyright (c) 2026 FVWM-X contributors
//
// This program is free software; you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation; either version 2, or any later version.

package archiveeval

import (
	"bytes"
	"context"
	"errors"
	"io"
)

const maxEncoded = 8 << 20

type adapter struct {
	name  string
	write func(context.Context, io.Writer, []Entry) error
	open  func(context.Context, []byte) ([]Entry, error)
}

type boundedOutput struct {
	ctx  context.Context
	data bytes.Buffer
}

func (w *boundedOutput) Write(p []byte) (int, error) {
	if err := w.ctx.Err(); err != nil {
		return 0, err
	}
	if len(p) > maxEncoded-w.data.Len() {
		return 0, errors.New("encoded output exceeds limit")
	}
	return w.data.Write(p)
}

func (a adapter) create(ctx context.Context, entries []Entry) ([]byte, error) {
	if err := admit(ctx, entries); err != nil {
		return nil, err
	}
	out := boundedOutput{ctx: ctx}
	if err := a.write(ctx, &out, entries); err != nil {
		return nil, err
	}
	if err := ctx.Err(); err != nil {
		return nil, err
	}
	return out.data.Bytes(), nil
}

// Only the in-memory comparison owns these bytes. Readers are consumed
// synchronously before the caller may change or release the encoded input.
func (a adapter) inspect(ctx context.Context, data []byte, extract bool) ([]Record, error) {
	if err := ctx.Err(); err != nil {
		return nil, err
	}
	if len(data) > maxEncoded {
		return nil, errors.New("encoded input exceeds limit")
	}
	entries, err := a.open(ctx, data)
	if err != nil {
		return nil, err
	}
	if extract {
		return BuildManifest(ctx, entries)
	}
	if err := admit(ctx, entries); err != nil {
		return nil, err
	}
	list := make([]Record, len(entries))
	for i, e := range entries {
		list[i] = Record{Name: e.Name, Size: e.Size}
	}
	return list, nil
}

// ZIP Store needs the CRC before writing its local header.
func readBody(ctx context.Context, e Entry, buf []byte) ([]byte, error) {
	if e.Size < 0 || e.Size > MaxFileBytes {
		return nil, errors.New("invalid entry size")
	}
	var data bytes.Buffer
	data.Grow(int(e.Size))
	if err := copyEntry(ctx, &data, e, buf); err != nil {
		return nil, err
	}
	return data.Bytes(), nil
}
