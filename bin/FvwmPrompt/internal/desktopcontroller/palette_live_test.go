// Copyright (c) 2026 FVWM-X contributors
//
// This program is free software; you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation; either version 2, or any later version.
package desktopcontroller

import (
	"context"
	"encoding/json"
	"io"
	"os"
	"path/filepath"
	"testing"

	"github.com/fvwmorg/FvwmPrompt/internal/desktopsettings"
)

func TestPaletteJobLive(t *testing.T) {
	root := os.Getenv("FVWM_TEST_PALETTE_LIVE")
	if root == "" {
		t.Skip("requires the private nested-X palette fixture")
	}
	info, err := os.Lstat(root)
	if err != nil || !filepath.IsAbs(root) || !info.IsDir() || info.Mode().Perm()&0077 != 0 {
		t.Fatal("palette fixture requires an absolute private directory", err)
	}
	executable := os.Getenv("FVWM_TEST_PALETTE_WORKER")
	if !filepath.IsAbs(executable) {
		t.Fatal("palette fixture requires an absolute worker path")
	}
	path := filepath.Join(root, "snapshot.json")
	info, err = os.Lstat(path)
	if err != nil || !info.Mode().IsRegular() || info.Size() > desktopsettings.PaletteMessageLimit {
		t.Fatal("invalid palette snapshot file", err)
	}
	input, err := os.Open(path)
	if err != nil {
		t.Fatal(err)
	}
	info, err = input.Stat()
	if err != nil || !info.Mode().IsRegular() || info.Size() > desktopsettings.PaletteMessageLimit {
		input.Close()
		t.Fatal("invalid palette snapshot file", err)
	}
	data, readErr := io.ReadAll(io.LimitReader(input, desktopsettings.PaletteMessageLimit+1))
	closeErr := input.Close()
	if readErr != nil || closeErr != nil || len(data) > desktopsettings.PaletteMessageLimit {
		t.Fatal("invalid palette snapshot size", readErr, closeErr)
	}
	decoded, err := desktopsettings.DecodeJSON(data)
	snapshot, ok := decoded.(values)
	if err != nil || !ok || len(snapshot) != 4 {
		t.Fatal("invalid palette snapshot", err)
	}
	provider, providerOK := snapshot["provider"].(string)
	generation, generationOK := snapshot["generation"].(string)
	palette, paletteOK := snapshot["palette"].(string)
	appearance, appearanceOK := snapshot["appearance"].(string)
	if !providerOK || !generationOK || !paletteOK || !appearanceOK ||
		!identity(provider, 32) || !identity(generation, 32) {
		t.Fatal("invalid palette snapshot fields")
	}
	if _, err := desktopsettings.Value("palette", palette, false); err != nil {
		t.Fatal(err)
	}
	if _, err := desktopsettings.Value("appearance", appearance, false); err != nil {
		t.Fatal(err)
	}
	var host paletteHost
	if err := host.publish(); err != nil {
		t.Fatal(err)
	}
	job, err := host.start(context.Background(), executable, desktopsettings.Snapshot{
		Instance: provider, Generation: generation,
		Effective: values{"palette": palette, "appearance": appearance},
	})
	if err != nil {
		t.Fatal(err)
	}
	defer job.stop()
	waitPalette(t, job)
	request, err := host.collect(job)
	if err != nil {
		t.Fatal(err)
	}
	changes, ok := request["values"].(values)
	want := palette
	if appearance == "dark" {
		want = "ink"
	} else if appearance == "light" {
		want = "dune"
	}
	if len(request) != 4 || request["operation"] != "validate" ||
		request["provider"] != provider || request["generation"] != generation ||
		!ok || len(changes) != 1 || changes["palette"] != want {
		t.Fatal("worker returned a different action or target", request)
	}
	proposal, err := json.Marshal(request)
	if err != nil || len(proposal) > desktopsettings.PaletteMessageLimit {
		t.Fatal("invalid palette proposal", err)
	}
	output, err := os.OpenFile(filepath.Join(root, "proposal.json"), os.O_WRONLY|os.O_CREATE|os.O_EXCL, 0600)
	if err != nil {
		t.Fatal(err)
	}
	written, writeErr := output.Write(proposal)
	closeErr = output.Close()
	if writeErr != nil || closeErr != nil || written != len(proposal) {
		t.Fatal("palette proposal write failed", writeErr, closeErr)
	}
}
