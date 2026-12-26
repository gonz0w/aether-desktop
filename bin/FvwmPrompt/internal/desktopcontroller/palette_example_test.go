// Copyright (c) 2026 FVWM-X contributors
//
// This program is free software; you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation; either version 2, or any later version.
package desktopcontroller

import (
	"bytes"
	"encoding/json"
	"os"
	"strings"
	"testing"
	"time"

	"github.com/fvwmorg/FvwmPrompt/internal/desktopsettings"
)

func TestPaletteExampleLua(t *testing.T) {
	events := paletteEvents{executable: os.Getenv("FVWM_TEST_PALETTE_WORKER")}
	if events.executable == "" {
		t.Skip("requires the disposable Lua probe")
	}
	t.Cleanup(func() {
		select {
		case <-events.shutdown():
		case <-time.After(4 * time.Second):
			t.Error("palette example supervisors did not drain")
		}
	})
	source, err := os.ReadFile("../../../../doc/examples/lua/appearance.lua")
	if err != nil {
		t.Fatal(err)
	}
	d, commands := fixture(t)
	d.ready = true
	before, err := json.Marshal(d.snapshot(nil, nil))
	if err != nil {
		t.Fatal(err)
	}
	stored, readErr := os.ReadFile(d.statePath)
	if readErr != nil && !os.IsNotExist(readErr) {
		t.Fatal(readErr)
	}
	publish := func(rule []byte) error {
		t.Helper()
		job, err := events.replace(rule)
		if err != nil {
			return err
		}
		waitPalette(t, job)
		return events.publish(job)
	}
	observe := func(palette, appearance string) {
		t.Helper()
		snapshot := d.snapshot(nil, nil)
		snapshot.Effective = values{"palette": palette, "appearance": appearance}
		if err := events.observe(snapshot); err != nil {
			t.Fatal(err)
		}
	}
	expect := func(want string) {
		t.Helper()
		job := events.host.active
		if job == nil {
			t.Fatal("missing example callback")
		}
		waitPalette(t, job)
		request, err := events.collect(job)
		changes, ok := request["values"].(values)
		if err != nil || request["operation"] != "validate" ||
			request["provider"] != d.instance || request["generation"] != d.generation ||
			!ok || len(changes) != 1 || changes["palette"] != want ||
			events.host.active != nil || events.queued {
			t.Fatal("incorrect example proposal", request, err)
		}
		response := paletteWorkerIPC(t, d, commands, request)
		result, _ := response["result"].(values)
		rows, _ := result["settings"].(values)
		row, _ := rows["palette"].(values)
		if result["state"] != "validated" || result["persistence"] != "not-attempted" ||
			result["application"] != "not-submitted" || row == nil ||
			reconstructedPublicSetting(result, row)["saved"] != want {
			t.Fatal("example did not use read-only provider validation", response)
		}
		after, err := json.Marshal(d.snapshot(nil, nil))
		if err != nil || !bytes.Equal(before, after) || len(d.queue) != 0 ||
			len(d.jobs) != 0 || len(d.operations) != 0 || d.preview.control != nil {
			t.Fatal("example changed Desktop state or submitted work", err)
		}
		current, err := os.ReadFile(d.statePath)
		if !bytes.Equal(stored, current) || os.IsNotExist(err) != os.IsNotExist(readErr) ||
			err != nil && !os.IsNotExist(err) {
			t.Fatal("example changed saved settings", err)
		}
	}
	if err := publish(source); err != nil {
		t.Fatal(err)
	}
	registry := desktopsettings.Registry()
	pairs := 0
	for _, palette := range registry["palette"].Choices {
		for _, appearance := range registry["appearance"].Choices {
			want := palette
			if appearance == "dark" {
				want = "ink"
			} else if appearance == "light" {
				want = "dune"
			}
			observe(palette, appearance)
			expect(want)
			pairs++
		}
	}
	if pairs != 12 {
		t.Fatal("example coverage no longer matches the accepted workload", pairs)
	}
	observe("slate", "dark")
	expect("ink")
	const original = `dark = "ink"`
	if strings.Count(string(source), original) != 1 {
		t.Fatal("documented dark mapping is missing or ambiguous")
	}
	edited := []byte(strings.Replace(string(source), original, `dark = "grove"`, 1))
	if err := publish(edited); err != nil {
		t.Fatal(err)
	}
	expect("grove")
	if err := publish([]byte("return false")); err == nil || events.host.active != nil || events.queued {
		t.Fatal("invalid example replacement was published", err)
	}
	observe("slate", "light")
	expect("dune")
	observe("slate", "dark")
	expect("grove")
	if err := publish(source); err != nil {
		t.Fatal(err)
	}
	expect("ink")
}
