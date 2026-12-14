// Copyright (c) 2026 FVWM-X contributors
//
// This program is free software; you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation; either version 2, or any later version.
package sessionowner

import (
	"bytes"
	"os"
	"os/exec"
	"path/filepath"
	"strings"
	"testing"
	"time"

	"github.com/fvwmorg/FvwmPrompt/internal/sessionservice"
)

func TestLockerPolicyProcess(t *testing.T) {
	for _, arg := range os.Args {
		if arg == "--locker-policy-discovery" {
			if err := ProviderDiscovery(os.Environ(), os.Stdout); err != nil {
				os.Exit(1)
			}
			os.Exit(0)
		}
	}
}

func lockerPolicyFixture(t *testing.T) (*serviceState, Config, string, string) {
	t.Helper()
	directory := t.TempDir()
	log := filepath.Join(directory, "launches")
	for _, name := range []string{"xlock", "slock"} {
		// OpenBSD sh needs an external printf. Use its built-in echo for
		// these two fixed names and return the marker write's exit status.
		script := "#!/bin/sh\necho " + name + " >> \"$FVWM_LOCKER_POLICY_LOG\"\n"
		if err := os.WriteFile(filepath.Join(directory, name), []byte(script), 0700); err != nil {
			t.Fatal(err)
		}
	}
	cfg := defaults(Config{SelfPath: os.Args[0], Environment: append(
		serviceEnvironment(t, sessionservice.Defaults()),
		"PATH="+directory, "FVWM_LOCKER_POLICY_LOG="+log),
		Command: func(path string, args ...string) *exec.Cmd {
			if path == os.Args[0] {
				if len(args) != 1 || args[0] != ProviderWorkerArgument {
					t.Fatal("unexpected self-worker request")
				}
				return exec.Command(path, "-test.run=^TestLockerPolicyProcess$", "--", "--locker-policy-discovery")
			}
			return exec.Command(path, args...)
		}})
	state := providerState(t)
	state.plans = providerPlans{}
	state.snapshot.Locker.State = "unavailable"
	return state, cfg, directory, log
}

func lockerPolicyLog(t *testing.T, path, expected string) {
	t.Helper()
	data, err := os.ReadFile(path)
	if os.IsNotExist(err) && expected == "" {
		return
	}
	if err != nil || string(data) != expected {
		t.Fatalf("unexpected controlled locker launch record %q, %v", data, err)
	}
}

func lockerPolicyProbe(t *testing.T, state *serviceState, cfg Config, provider string) {
	t.Helper()
	request := providerRequest(state, "power-probe")
	if start, reply := state.admit(request, cfg, false); !start {
		t.Fatal("provider probe admission failed", reply)
	}
	job := runProviderJob(request, cfg, state.snapshot.Power, state.plans)
	if job.err != nil {
		t.Fatal("provider worker failed", job.err)
	}
	reply := state.complete(job)
	locker := reply.Status.Locker
	if locker.State != "installed" || locker.Provider != provider || locker.Generation != reply.Operation || locker.SecureReady || locker.StartupAcknowledged || locker.Validate() != nil {
		t.Fatal("unexpected discovered locker", locker)
	}
}

func lockerPolicyRefusals(t *testing.T, state *serviceState, cfg Config) {
	t.Helper()
	before := state.snapshot.Operation
	if start, reply := state.admit(providerRequest(state, "status"), cfg, false); start || reply.Outcome != "ready" || state.snapshot.Operation != before {
		t.Fatal("status changed the operation or admitted work", reply)
	}
	// This unsupported input checks the owner's closed request vocabulary.
	// There is no production idle-lock action or automatic launch option.
	if start, reply := state.admit(providerRequest(state, "idle-lock"), cfg, false); start || reply.Outcome != "rejected" || state.snapshot.Operation != before {
		t.Fatal("unsupported idle request admitted or consumed a token", reply)
	}
	if start, reply := state.admit(providerRequest(state, "suspend"), cfg, false); start || reply.Outcome != "unavailable" || state.snapshot.Operation != before {
		t.Fatal("unconfirmed locker authorized suspend or consumed a token", reply)
	}
}

func lockerPolicyManual(t *testing.T, state *serviceState, cfg Config, provider string) {
	t.Helper()
	request := providerRequest(state, "lock")
	if start, reply := state.admit(request, cfg, false); !start {
		t.Fatal("manual lock admission failed", reply)
	}
	job := runProviderJob(request, cfg, state.snapshot.Power, state.plans)
	if job.err != nil || job.locker == nil || job.outcome != "started" {
		t.Fatal("manual lock did not start the controlled child", job.err)
	}
	reaped := false
	t.Cleanup(func() {
		if !reaped {
			_ = job.locker.command.Process.Kill()
			_, reaped = awaitWMExit(job.locker.done, 5*time.Second)
			if !reaped {
				t.Error("controlled locker child was not reaped")
			}
		}
	})
	reply := state.complete(job)
	if locker := reply.Status.Locker; reply.Outcome != "started" || locker.State != "running" || locker.Provider != provider || locker.SecureReady || locker.StartupAcknowledged {
		t.Fatal("manual launch invented protection", reply)
	}
	// Observe the actual Wait once, then deliver that event to the owner.
	// The child has no descendants and writes its marker before exiting.
	err, received := awaitWMExit(job.locker.done, 5*time.Second)
	reaped = received
	if !received || err != nil {
		t.Fatal("controlled locker did not exit successfully", err)
	}
	state.observeLockerExit(err)
	locker := state.reply("ready", "", 0).Status.Locker
	if locker.State != "exited" || locker.Provider != provider || locker.Generation != reply.Status.Locker.Generation || locker.SecureReady || locker.StartupAcknowledged || locker.Validate() != nil {
		t.Fatal("successful exit invented protection or changed the attempt", locker)
	}
}

func TestLockerPolicyDiscoveryAndIdleRefusal(t *testing.T) {
	state, cfg, directory, log := lockerPolicyFixture(t)
	var data bytes.Buffer
	if err := ProviderDiscovery(cfg.Environment, &data); err != nil {
		t.Fatal(err)
	}
	var plans providerPlans
	if err := decodeProvider(data.Bytes(), &plans); err != nil || len(plans.Locker) != 1 || plans.Locker[0] != filepath.Join(directory, "xlock") {
		t.Fatal("fixed locker discovery failed", err)
	}
	lockerPolicyLog(t, log, "")
	lockerPolicyProbe(t, state, cfg, "xlock")
	lockerPolicyRefusals(t, state, cfg)
	lockerPolicyLog(t, log, "")
}

func TestLockerPolicyManualSelectionAndRetry(t *testing.T) {
	state, cfg, directory, log := lockerPolicyFixture(t)
	lockerPolicyProbe(t, state, cfg, "xlock")
	lockerPolicyManual(t, state, cfg, "xlock")
	lockerPolicyRefusals(t, state, cfg)
	lockerPolicyLog(t, log, "xlock\n")
	if err := os.Remove(filepath.Join(directory, "xlock")); err != nil {
		t.Fatal(err)
	}
	request := providerRequest(state, "lock")
	if start, reply := state.admit(request, cfg, false); !start {
		t.Fatal("stale plan admission failed before its launch result", reply)
	}
	job := runProviderJob(request, cfg, state.snapshot.Power, state.plans)
	if job.err == nil || job.locker != nil || job.outcome != "failed" {
		t.Fatal("missing selected program fell through to another locker")
	}
	reply := state.complete(job)
	if locker := reply.Status.Locker; locker.State != "failed" || locker.Provider != "xlock" || locker.Generation != reply.Operation || locker.SecureReady || locker.StartupAcknowledged || locker.Validate() != nil {
		t.Fatal("failed attempt lost its selected provider", locker)
	}
	if strings.Contains(reply.Error, directory) || strings.Contains(reply.Status.Locker.Detail, directory) {
		t.Fatal("launch failure exposed a private executable path")
	}
	lockerPolicyLog(t, log, "xlock\n")
	lockerPolicyProbe(t, state, cfg, "slock")
	lockerPolicyLog(t, log, "xlock\n")
	lockerPolicyManual(t, state, cfg, "slock")
	lockerPolicyRefusals(t, state, cfg)
	lockerPolicyLog(t, log, "xlock\nslock\n")
}
