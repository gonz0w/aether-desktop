// Copyright (c) 2026 FVWM-X contributors
//
// This program is free software; you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation; either version 2, or any later version.
package desktopcontroller

import (
	"context"
	"encoding/json"
	"errors"
	"os"
	"path/filepath"
	"strings"
	"testing"

	"github.com/fvwmorg/FvwmPrompt/internal/desktopsettings"
)

// The wrapper runs this test alone in a child. A partial or even complete
// reply followed by a Go panic must never authorize publication.
func TestPalettePanicPeer(t *testing.T) {
	if filepath.Base(os.Args[0]) != "palette-panic.test" {
		t.Skip("child only")
	}
	if _, err := os.Stdout.WriteString("ready"); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(os.Args[0]+".entered", []byte("ready"), 0600); err != nil {
		t.Fatal(err)
	}
	panic("private fixture failure")
}

func TestPaletteReplacementRefusals(t *testing.T) {
	self, err := os.Executable()
	if err != nil {
		t.Fatal(err)
	}
	peer := palettePeer(t, `exec "$(dirname "$0")/palette-panic.test" -test.run=^TestPalettePanicPeer$`)
	if err := os.Symlink(self, filepath.Join(filepath.Dir(peer), "palette-panic.test")); err != nil {
		t.Fatal(err)
	}
	var h paletteHost
	if err := h.publish(); err != nil {
		t.Fatal(err)
	}
	ctx := context.Background()
	for _, source := range []string{"", strings.Repeat("x", desktopsettings.PaletteSourceLimit+1)} {
		if job, err := h.check(ctx, peer, []byte(source)); err == nil || job != nil {
			t.Fatal("invalid source admitted")
		}
	}
	for _, tc := range []struct{ name, path string }{
		{"panic", peer},
		{"missing", filepath.Join(t.TempDir(), "missing")},
		{"wrong", palettePeer(t, "printf READY")},
		{"extra", palettePeer(t, "printf readyx")},
		{"late-failure", palettePeer(t, "printf ready; exit 1")},
		{"cancelled", palettePeer(t, "printf ready")},
		{"deadline", palettePeer(t, "exec /bin/sleep 10")},
	} {
		t.Run(tc.name, func(t *testing.T) {
			parent, cancel := context.WithCancel(ctx)
			defer cancel()
			job, err := h.check(parent, tc.path, []byte("return 'ink'"))
			if err != nil {
				t.Fatal(err)
			}
			if _, err := h.check(ctx, peer, []byte("return 'ink'")); err != desktopsettings.ErrPaletteBusy {
				t.Fatal("overlapping check")
			}
			if err := h.publish(); err != desktopsettings.ErrPaletteBusy {
				t.Fatal("overtook check")
			}
			waitPalette(t, job)
			if tc.name == "panic" {
				marker, readErr := os.ReadFile(filepath.Join(filepath.Dir(peer), "palette-panic.test.entered"))
				if readErr != nil || string(marker) != "ready" || job.result.err == nil || job.result.data != nil {
					t.Fatal("panic peer did not reach failure boundary", readErr, job.result.err)
				}
			}
			if tc.name == "cancelled" {
				if string(job.result.data) != "ready" {
					t.Fatal("missing ready reply")
				}
				cancel()
			}
			err = h.finishCheck(job)
			if err == nil || strings.Contains(err.Error(), "private fixture failure") || h.current.source != "" || h.checking != nil {
				t.Fatal("failed check changed state or leaked details", err)
			}
			if tc.name == "deadline" && !strings.Contains(err.Error(), "deadline exceeded") {
				t.Fatal(err)
			}
			if err := h.finishCheck(job); err != desktopsettings.ErrPaletteRetired {
				t.Fatal("check collected twice")
			}
		})
	}
}

func TestPaletteReplacementLua(t *testing.T) {
	worker := os.Getenv("FVWM_TEST_PALETTE_WORKER")
	if worker == "" {
		t.Skip("requires the disposable Lua probe")
	}
	d, _ := fixture(t)
	snapshot := d.snapshot(nil, nil)
	snapshot.Effective = values{"appearance": "dark", "palette": "slate"}
	ctx := context.Background()
	var h paletteHost
	replace := func(source string) error {
		t.Helper()
		input := []byte(source)
		job, err := h.check(ctx, worker, input)
		if err != nil {
			t.Fatal(err)
		}
		clear(input) // the host must have taken ownership before returning
		waitPalette(t, job)
		return h.finishCheck(job)
	}
	start := func() *paletteJob {
		t.Helper()
		job, err := h.start(ctx, worker, snapshot)
		if err != nil {
			t.Fatal(err)
		}
		waitPalette(t, job)
		return job
	}
	expect := func(job *paletteJob, want, script string) {
		t.Helper()
		request, err := h.collect(job)
		changes, _ := request["values"].(values)
		var result struct{ Script string }
		if err != nil || request["operation"] != "validate" || changes["palette"] != want ||
			json.Unmarshal(job.result.data, &result) != nil || result.Script != script {
			t.Fatal("wrong proposal after replacement", err, request, result)
		}
	}
	if err := replace("return 'grove'"); err != nil {
		t.Fatal(err)
	}
	for _, bad := range []string{
		"return (",
		"return 1",
		"local p,a=...; if a=='light' and p=='ink' then return 'absent' end; return p",
		"local p,a=...; if a=='auto' then local f=nil; f() end; return p",
		"local x=0; for i=1,10000 do x=x+i end; return 'ink'",
	} {
		pending := start()
		if err := replace(bad); err == nil {
			t.Fatal("accepted bad rule")
		}
		expect(pending, "grove", "1")
	}
	prior := start()
	if err := replace("local p,a=...; if a=='dark' then return 'dune' end; return p"); err != nil {
		t.Fatal(err)
	}
	if req, err := h.collect(prior); req != nil || !errors.Is(err, context.Canceled) {
		t.Fatal("delivered old callback", req, err)
	}
	if _, err := h.start(ctx, worker+".other", snapshot); err == nil {
		t.Fatal("redirected callback")
	}
	expect(start(), "dune", "2")
}
