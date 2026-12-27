//go:build officiallua

// Copyright (c) 2026 FVWM-X contributors
//
// This program is free software; you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation; either version 2, or any later version.

package main

import (
	"bytes"
	"context"
	"os"
	"os/exec"
	"testing"
	"time"
)

func TestOfficialAllocationLimit(t *testing.T) {
	// The script would return a valid proposal after growing past the
	// per-state budget. A new invocation must still be able to run.
	const grow = "local x='a'; for i=1,20 do x=x..x end; return 'ink'"
	if _, err := proposalFor(newEngine(), grow, "slate", "dark"); err == nil {
		t.Fatal("accepted allocation pressure")
	}
	if p, err := proposalFor(newEngine(), workload, "slate", "dark"); err != nil || p != "ink" {
		t.Fatal("fresh state failed", p, err)
	}
}

func TestOfficialInstructionLimit(t *testing.T) {
	if os.Getenv("PALETTE_OFFICIAL_LOOP") == "1" {
		_ = preflight("while true do end")
		os.Exit(1)
	}
	exe, err := os.Executable()
	if err != nil {
		t.Fatal(err)
	}
	ctx, cancel := context.WithTimeout(context.Background(), 3*time.Second)
	defer cancel()
	cmd := exec.CommandContext(ctx, exe, "-test.run=^TestOfficialInstructionLimit$")
	cmd.Env = []string{"PALETTE_OFFICIAL_LOOP=1"}
	var output bytes.Buffer
	cmd.Stdout, cmd.Stderr = &output, &output
	err = cmd.Run()
	if ctx.Err() != nil || cmd.ProcessState == nil || cmd.ProcessState.ExitCode() != budgetExit || output.Len() != 0 {
		t.Fatalf("expected silent budget exit, got %v %q", err, output.String())
	}
}

// These arithmetic cases depend on the official Lua version. Keep them
// separate from the language subset shared with the Go interpreter.
func TestOfficialNumericBranches(t *testing.T) {
	for _, tc := range []struct{ name, source string }{
		{"nan-limit", "for n=2, 0/0, -2 do return 'slate' end; return 'ink'"},
		{"signed-zero", "if 1/(-0.0 - 0) < 0 then return 'ink' end; return 'slate'"},
		{"hex-float", "if 0x1.8p2 == 6 then return 'ink' end; return 'slate'"},
	} {
		t.Run(tc.name, func(t *testing.T) {
			if p, err := proposalFor(newEngine(), tc.source, "grove", "light"); err != nil || p != "ink" {
				t.Fatal("wrong numeric branch", p, err)
			}
		})
	}
}
