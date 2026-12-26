// Copyright (c) 2026 FVWM-X contributors
//
// This program is free software; you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation; either version 2, or any later version.

// Try a trusted local rule with synthetic settings, without a session.
package main

import (
	"bytes"
	"context"
	"encoding/binary"
	"errors"
	"fmt"
	"io"
	"os"
	"os/exec"
	"path/filepath"
	"syscall"
	"time"

	"github.com/fvwmorg/FvwmPrompt/internal/desktopsettings"
)

type output struct{ data []byte }

func (o *output) Write(p []byte) (int, error) {
	if len(p) > desktopsettings.PaletteMessageLimit-len(o.data) {
		return 0, errors.New("oversized response")
	}
	o.data = append(o.data, p...)
	return len(p), nil
}

// Use only the known one-shot worker. No inherited environment, shell,
// worker diagnostics or unvalidated text reaches the caller.
func invoke(worker, mode string, input []byte) ([]byte, error) {
	ctx, cancel := context.WithTimeout(context.Background(), 2*time.Second)
	defer cancel()
	cmd := exec.CommandContext(ctx, worker, mode)
	cmd.Env = []string{}
	cmd.Stdin = bytes.NewReader(input)
	var reply, diag output
	cmd.Stdout, cmd.Stderr = &reply, &diag
	cmd.WaitDelay = 100 * time.Millisecond
	if err := cmd.Run(); err != nil || ctx.Err() != nil || len(diag.data) != 0 {
		return nil, errors.New("worker failed or timed out")
	}
	return reply.data, nil
}

func readRule(path string) ([]byte, error) {
	f, err := os.OpenFile(path, os.O_RDONLY|syscall.O_NONBLOCK|syscall.O_NOFOLLOW, 0)
	if err != nil {
		return nil, errors.New("cannot open rule")
	}
	defer f.Close()
	info, err := f.Stat()
	if err != nil || !info.Mode().IsRegular() {
		return nil, errors.New("use a regular rule file")
	}
	source, err := io.ReadAll(io.LimitReader(f, desktopsettings.PaletteSourceLimit+1))
	if err != nil || len(source) == 0 || len(source) > desktopsettings.PaletteSourceLimit {
		return nil, errors.New("use a readable rule of 1 to 4096 bytes")
	}
	return source, nil
}

func suggest(worker, path, palette, appearance string) (string, error) {
	if !filepath.IsAbs(worker) || !filepath.IsAbs(path) {
		return "", errors.New("use absolute paths for the worker and rule")
	}
	s := desktopsettings.Snapshot{
		Instance:   "00000000000000000000000000000001",
		Generation: "00000000000000000000000000000002",
		Effective:  desktopsettings.Values{"palette": palette, "appearance": appearance},
	}
	if _, err := desktopsettings.ObservePalette(s); err != nil {
		return "", err
	}
	source, err := readRule(path)
	if err != nil {
		return "", err
	}
	ready, err := invoke(worker, "--preflight-v1", source)
	if err != nil || string(ready) != "ready" {
		return "", errors.New("rule preflight failed")
	}
	var policy desktopsettings.PaletteWorker
	if err := policy.Publish(); err != nil {
		return "", err
	}
	ticket, event, err := policy.Begin(s)
	if err != nil {
		return "", err
	}
	frame := binary.BigEndian.AppendUint16(nil, uint16(len(source)))
	frame = append(frame, source...)
	frame = append(frame, event...)
	data, err := invoke(worker, "--callback-v1", frame)
	if err != nil {
		policy.Cancel(ticket)
		return "", err
	}
	req, err := policy.Finish(ticket, data)
	if err != nil {
		return "", err
	}
	return req["values"].(desktopsettings.Values)["palette"].(string), nil
}

func main() {
	if len(os.Args) != 5 {
		fmt.Fprintln(os.Stderr, "usage: try_palette WORKER RULE PALETTE APPEARANCE")
		os.Exit(2)
	}
	name, err := suggest(os.Args[1], os.Args[2], os.Args[3], os.Args[4])
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
	fmt.Println(name)
}
