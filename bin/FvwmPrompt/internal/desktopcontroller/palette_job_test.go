// Copyright (c) 2026 FVWM-X contributors
//
// This program is free software; you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation; either version 2, or any later version.
package desktopcontroller

import (
	"context"
	"errors"
	"os"
	"path/filepath"
	"strconv"
	"strings"
	"syscall"
	"testing"
	"time"

	"github.com/fvwmorg/FvwmPrompt/internal/desktopsettings"
)

func waitPalette(t *testing.T, job *paletteJob) {
	t.Helper()
	select {
	case <-job.done:
	case <-time.After(4 * time.Second):
		job.stop()
		t.Fatal("palette worker did not finish")
	}
}

func palettePeer(t *testing.T, body string) string {
	t.Helper()
	path := filepath.Join(t.TempDir(), "peer")
	if err := os.WriteFile(path, []byte("#!/bin/sh\n/bin/cat >/dev/null || exit 2\n"+body+"\n"), 0700); err != nil {
		t.Fatal(err)
	}
	return path
}

const peerReply = `printf '%s' '{"version":1,"script":"1","id":"1","action":"validate","palette":"ink"}'`

func TestPaletteJobFraming(t *testing.T) {
	d, _ := fixture(t)
	t.Setenv("FVWM_PALETTE_PRIVATE", "must stay in parent")
	for _, tc := range []struct {
		name, body string
		valid      bool
	}{
		{"isolated", `test -z "$FVWM_PALETTE_PRIVATE" && test "$#" = 0 || exit 1
` + peerReply, true},
		{"empty", "exit 0", false},
		{"truncated", `printf '{'`, false},
		{"duplicate", peerReply + "; " + peerReply, false},
		{"failed", peerReply + "; exit 1", false},
		{"overflow", `printf '%257s' ' '; exec /bin/sleep 10`, false},
	} {
		t.Run(tc.name, func(t *testing.T) {
			var host paletteHost
			if err := host.publish(); err != nil {
				t.Fatal(err)
			}
			job, err := host.start(context.Background(), palettePeer(t, tc.body), d.snapshot(nil, nil))
			if err != nil {
				t.Fatal(err)
			}
			waitPalette(t, job)
			request, err := host.collect(job)
			if tc.valid {
				if err != nil || request["operation"] != "validate" {
					t.Fatal(request, err)
				}
			} else if err == nil || request != nil || errors.Is(err, context.DeadlineExceeded) {
				t.Fatal("invalid worker result or missed overflow", request, err)
			}
			if tc.name == "overflow" && (err == nil || !strings.Contains(err.Error(), "exceeds limit")) {
				t.Fatal(err)
			}
			if host.active != nil || host.policy.Cancel(job.ticket) {
				t.Fatal("job still active")
			}
			if _, err := host.collect(job); err != desktopsettings.ErrPaletteRetired {
				t.Fatal("duplicate completion")
			}
		})
	}
}

func TestPaletteJobCancellation(t *testing.T) {
	d, _ := fixture(t)
	snapshot := d.snapshot(nil, nil)
	for _, mode := range []string{"cancel", "publish", "deadline"} {
		t.Run(mode, func(t *testing.T) {
			var host paletteHost
			if err := host.publish(); err != nil {
				t.Fatal(err)
			}
			path := palettePeer(t, `echo $$ > "$0.pid"
exec /bin/sleep 10`)
			job, err := host.start(context.Background(), path, snapshot)
			if err != nil {
				t.Fatal(err)
			}
			defer job.stop()
			var pid int
			until := time.Now().Add(time.Second)
			for time.Now().Before(until) {
				data, _ := os.ReadFile(path + ".pid")
				if strings.HasSuffix(string(data), "\n") {
					pid, err = strconv.Atoi(strings.TrimSpace(string(data)))
					if err != nil {
						t.Fatal(err)
					}
					break
				}
				time.Sleep(5 * time.Millisecond)
			}
			if pid <= 0 {
				t.Fatal("peer did not start")
			}
			if _, err := host.collect(job); err != desktopsettings.ErrPaletteBusy {
				t.Fatal(err)
			}
			if mode == "cancel" && (!host.cancel(job) || host.cancel(job)) {
				t.Fatal("cancel must retire exactly once")
			}
			if mode == "publish" {
				if err := host.publish(); err != nil {
					t.Fatal(err)
				}
			}
			if _, err := host.start(context.Background(), path, snapshot); err != desktopsettings.ErrPaletteBusy {
				t.Fatal("overlapping job")
			}
			waitPalette(t, job)
			request, err := host.collect(job)
			if request != nil || err == nil {
				t.Fatal("retired job delivered", request)
			}
			if mode != "deadline" && !errors.Is(err, context.Canceled) {
				t.Fatal(err)
			}
			if mode == "deadline" && !errors.Is(err, context.DeadlineExceeded) && !strings.Contains(err.Error(), "deadline exceeded") {
				t.Fatal(err)
			}
			if err := syscall.Kill(pid, 0); err != syscall.ESRCH {
				t.Fatal("leader not reaped", err)
			}
			next, err := host.start(context.Background(), palettePeer(t, "exit 1"), snapshot)
			if err != nil {
				t.Fatal(err)
			}
			if host.cancel(job) {
				t.Fatal("stale cancellation")
			}
			waitPalette(t, next)
			if _, err := host.collect(next); err == nil {
				t.Fatal("failed successor accepted")
			}
		})
	}
}

func TestPaletteJobCancelAfterExit(t *testing.T) {
	d, _ := fixture(t)
	var host paletteHost
	if err := host.publish(); err != nil {
		t.Fatal(err)
	}
	if _, err := host.start(context.Background(), "relative", d.snapshot(nil, nil)); err == nil {
		t.Fatal("relative path")
	}
	job, err := host.start(context.Background(), palettePeer(t, peerReply), d.snapshot(nil, nil))
	if err != nil {
		t.Fatal(err)
	}
	waitPalette(t, job)
	if job.result.err != nil || len(job.result.data) == 0 || !host.cancel(job) {
		t.Fatal("expected queued reply")
	}
	if request, err := host.collect(job); request != nil || !errors.Is(err, context.Canceled) {
		t.Fatal(request, err)
	}
}

// The standalone probe is built in a scratch module, never by the desktop.
func TestPaletteJobLua(t *testing.T) {
	executable := os.Getenv("FVWM_TEST_PALETTE_WORKER")
	if executable == "" {
		t.Skip("requires the disposable Lua probe")
	}
	d, commands := fixture(t)
	d.ready = true
	var host paletteHost
	if err := host.publish(); err != nil {
		t.Fatal(err)
	}
	for _, tc := range []struct{ appearance, want string }{{"dark", "ink"}, {"light", "dune"}, {"auto", "grove"}} {
		t.Run(tc.appearance, func(t *testing.T) {
			snapshot := d.snapshot(nil, nil)
			snapshot.Effective = values{"palette": "grove", "appearance": tc.appearance}
			job, err := host.start(context.Background(), executable, snapshot)
			if err != nil {
				t.Fatal(err)
			}
			waitPalette(t, job)
			request, err := host.collect(job)
			if err != nil {
				t.Fatal(err)
			}
			response := paletteWorkerIPC(t, d, commands, request)
			result, _ := response["result"].(values)
			rows, _ := result["settings"].(values)
			row, _ := rows["palette"].(values)
			if result["state"] != "validated" || result["persistence"] != "not-attempted" ||
				row == nil || reconstructedPublicSetting(result, row)["saved"] != tc.want ||
				d.generation != snapshot.Generation {
				t.Fatal("wrong palette validation", tc.want, code(response))
			}
		})
	}
	event := `{"version":1,"event":"appearance","id":"1","script":"1","palette":"ink","appearance":"dark"}`
	for _, bad := range []string{event + event, strings.Replace(event, `"1"`, `"01"`, 1),
		strings.Replace(event, `"1"`, `1`, 1), strings.Replace(event, "dark", "other", 1),
		strings.Replace(event, `"script"`, `"id"`, 1), event + strings.Repeat(" ", 257-len(event))} {
		if data, err := childWithEnv(context.Background(), []string{executable}, []byte(bad),
			desktopsettings.PaletteMessageLimit, 2*time.Second, []string{}); err == nil || data != nil {
			t.Fatalf("accepted bad event %q", bad)
		}
	}
}
