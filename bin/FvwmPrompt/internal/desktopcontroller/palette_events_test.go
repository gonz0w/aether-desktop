// Copyright (c) 2026 FVWM-X contributors
//
// This program is free software; you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation; either version 2, or any later version.
package desktopcontroller

import (
	"context"
	"os"
	"testing"
	"time"

	"github.com/fvwmorg/FvwmPrompt/internal/desktopsettings"
)

func TestPaletteEventsLua(t *testing.T) {
	e := paletteEvents{executable: os.Getenv("FVWM_TEST_PALETTE_WORKER")}
	if e.executable == "" {
		t.Skip("requires the disposable Lua probe")
	}
	defer e.shutdown()
	d, commands := fixture(t)
	d.ready = true
	s := d.snapshot(nil, nil)
	s.Effective = values{"appearance": "dark", "palette": "slate"}
	observe := func() {
		t.Helper()
		if err := e.observe(s); err != nil {
			t.Fatal(err)
		}
	}
	publish := func(source string) error {
		t.Helper()
		check, err := e.replace([]byte(source))
		if err != nil {
			t.Fatal(err)
		}
		waitPalette(t, check)
		return e.publish(check)
	}
	expect := func(want string) {
		t.Helper()
		job := e.host.active
		if job == nil {
			t.Fatal("missing event")
		}
		waitPalette(t, job)
		request, err := e.collect(job)
		v, _ := request["values"].(values)
		if err != nil || v["palette"] != want || request["provider"] != s.Instance ||
			request["generation"] != s.Generation || e.host.active != nil || e.queued {
			t.Fatal("wrong delivery", request, err)
		}
	}
	observe()
	if e.host.active != nil || publish("local p=...; return p") != nil {
		t.Fatal("initial publication")
	}
	first := e.host.active
	waitPalette(t, first)
	for i := 0; i < 1000; i++ {
		s.Effective["palette"] = []string{"ink", "slate"}[i%2]
		observe()
	}
	if e.host.active != first || !e.queued || first.ctx.Err() != context.Canceled {
		t.Fatal("event burst bypassed occupied slot")
	}
	// Returning to the initial value must not revive the cancelled reply.
	s.Effective["palette"] = "grove"
	if req, err := e.collect(first); req != nil || err != nil {
		t.Fatal("revived obsolete delivery", req, err)
	}
	expect("slate")
	observe()
	current := e.host.active
	waitPalette(t, current)
	observe()
	if publish("return false") == nil || e.host.active != current || e.queued {
		t.Fatal("failed replacement or duplicate affected pending callback")
	}
	expect("grove")
	observe()
	if e.host.active != nil {
		t.Fatal("redelivered unchanged event")
	}
	s.Effective["appearance"] = "light"
	observe()
	old := e.host.active
	waitPalette(t, old)
	if err := publish("return 'dune'"); err != nil {
		t.Fatal(err)
	}
	if req, err := e.collect(old); req != nil || err != nil {
		t.Fatal("retired reply escaped", req, err)
	}
	expect("dune")
	if err := publish("return 'ink'"); err != nil {
		t.Fatal(err)
	}
	job := e.host.active
	waitPalette(t, job)
	req, err := e.collect(job)
	if err != nil {
		t.Fatal(err)
	}
	response := paletteWorkerIPC(t, d, commands, req)
	result, _ := response["result"].(values)
	if result["state"] != "validated" || result["persistence"] != "not-attempted" || result["application"] != "not-submitted" {
		t.Fatal("unexpected provider result", response)
	}
	s.Generation = "1234567890abcdef1234567890abcdef"
	observe()
	bad := e.host.active
	s.Effective["appearance"] = false
	if e.observe(s) == nil || e.latest.Instance != "" || e.queued {
		t.Fatal("invalid observation retained")
	}
	waitPalette(t, bad)
	if req, err := e.collect(bad); req != nil || err != context.Canceled || e.host.active != nil {
		t.Fatal("invalid observation delivered", req, err)
	}
}

func TestPaletteEventsShutdown(t *testing.T) {
	d, _ := fixture(t)
	s := d.snapshot(nil, nil)
	e := paletteEvents{executable: palettePeer(t, "exec /bin/sleep 10")}
	if err := e.host.activate(paletteRule{executable: e.executable, source: "return 'ink'"}); err != nil {
		t.Fatal(err)
	}
	if err := e.observe(s); err != nil {
		t.Fatal(err)
	}
	active := e.host.active
	check, err := e.replace([]byte("return 'grove'"))
	if err != nil {
		t.Fatal(err)
	}
	s.Instance = "1234567890abcdef1234567890abcdef"
	if err := e.observe(s); err != nil || !e.queued {
		t.Fatal("provider switch lost", err)
	}
	done := e.shutdown()
	if done != e.shutdown() || e.host.current.source != "" || e.latest.Instance != "" || e.queued {
		t.Fatal("shutdown retained state")
	}
	select {
	case <-done:
	case <-time.After(4 * time.Second):
		t.Fatal("shutdown stalled")
	}
	for _, job := range []*paletteJob{active, check} {
		select {
		case <-job.done:
			if job.ctx.Err() != context.Canceled {
				t.Fatal("job not cancelled")
			}
		default:
			t.Fatal("shutdown preceded supervisor")
		}
	}
	retired := desktopsettings.ErrPaletteRetired
	if e.observe(s) != retired || e.publish(check) != retired {
		t.Fatal("closed session accepted work")
	}
	if job, err := e.replace([]byte("return 'ink'")); job != nil || err != retired {
		t.Fatal("reopened closed session")
	}
	if req, err := e.collect(active); req != nil || err != retired {
		t.Fatal("late delivery", req, err)
	}
}
