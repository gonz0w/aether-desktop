// Copyright (c) 2026 FVWM-X contributors
//
// This program is free software; you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation; either version 2, or any later version.
package sessionowner

import (
	"context"
	"errors"
	"os/exec"
	"strings"
	"testing"
)

func TestLockerDiscoveryReportsOnlyFixedBasenames(t *testing.T) {
	for _, provider := range []string{"xlock", "slock", "xsecurelock", "unknown", ""} {
		t.Run(provider, func(t *testing.T) {
			state := providerState(t)
			plans := state.plans
			plans.Locker = nil
			if provider != "" {
				plans.Locker = []string{"/private/provider/" + provider}
			}
			request := providerRequest(state, "power-probe")
			if start, reply := state.admit(request, Config{}, false); !start {
				t.Fatal(reply)
			}
			reply := state.complete(serviceJob{request: request, power: state.snapshot.Power, plans: plans, outcome: "ready"})
			want := provider
			if provider == "unknown" {
				want = ""
			}
			locker := reply.Status.Locker
			if locker.Provider != want || locker.Generation != reply.Operation || strings.Contains(locker.Detail, "/private/") || locker.Validate() != nil {
				t.Fatal(locker)
			}
			if (locker.State == "installed") != (provider != "") {
				t.Fatal(locker)
			}
		})
	}
}

func TestLockerProviderSurvivesRediscoveryExitAndRetry(t *testing.T) {
	state := providerState(t)
	state.plans.Locker = []string{"/private/first/xsecurelock"}
	request := providerRequest(state, "lock")
	if start, reply := state.admit(request, Config{}, false); !start {
		t.Fatal(reply)
	}
	attempt := state.snapshot.Locker.Generation
	if pending := state.snapshot.Locker; pending.Provider != "xsecurelock" || pending.Generation != state.snapshot.Operation || pending.State != "starting" || pending.StartupAcknowledged {
		t.Fatal(pending)
	}
	done := make(chan error, 1)
	state.complete(serviceJob{request: request, outcome: "started", locker: &ownedLocker{done: done}})
	state.observeLockerStartup(true)
	before := state.snapshot.Locker
	probe := providerRequest(state, "power-probe")
	if start, reply := state.admit(probe, Config{}, false); !start {
		t.Fatal(reply)
	}
	plans := state.plans
	plans.Locker = []string{"/private/second/slock"}
	state.complete(serviceJob{request: probe, power: state.snapshot.Power, plans: plans, outcome: "ready"})
	if state.snapshot.Locker != before || state.plans.Locker[0] != plans.Locker[0] {
		t.Fatal("rediscovery replaced the active provider observation", state.snapshot.Locker)
	}
	done <- errors.New("provider failure")
	exited := state.reply("ready", "", 0).Status.Locker
	if exited.Provider != "xsecurelock" || exited.Generation != attempt || exited.State != "exited" || exited.StartupAcknowledged || exited.Validate() != nil {
		t.Fatal(exited)
	}
	retry := providerRequest(state, "lock")
	if start, reply := state.admit(retry, Config{}, false); !start {
		t.Fatal(reply)
	}
	if pending := state.snapshot.Locker; pending.Provider != "slock" || pending.Generation == attempt || pending.Generation != state.snapshot.Operation || pending.State != "starting" {
		t.Fatal("retry did not bind the new plan", pending)
	}
	cfg := defaults(Config{Command: func(string, ...string) *exec.Cmd {
		return exec.Command("/private/missing/locker-observation-test")
	}})
	failed := state.complete(runProviderJob(retry, cfg, state.snapshot.Power, state.plans))
	if locker := failed.Status.Locker; locker.State != "failed" || locker.Provider != "slock" || locker.Generation != failed.Operation || locker.Validate() != nil || !strings.HasSuffix(locker.Detail, "Protection unconfirmed.") || len(locker.Detail) > 48 {
		t.Fatal(locker)
	}
	if strings.Contains(failed.Error, "/private/") || strings.Contains(failed.Status.Locker.Detail, "/private/") {
		t.Fatal("launch error exposed the executable path", failed)
	}
	if failed.Status.Locker.SecureReady || failed.Status.Locker.StartupAcknowledged {
		t.Fatal("failed attempt retained readiness", failed)
	}
}

func TestLockerRetryWithoutProvider(t *testing.T) {
	state := providerState(t)
	state.plans.Locker = []string{"/fixture/xlock"}
	request := providerRequest(state, "lock")
	if start, reply := state.admit(request, Config{}, false); !start {
		t.Fatal(reply)
	}
	done := make(chan error, 1)
	running := state.complete(serviceJob{request: request, outcome: "started", locker: &ownedLocker{done: done}}).Status.Locker
	probe := func(plan []string) {
		t.Helper()
		request := providerRequest(state, "power-probe")
		if start, reply := state.admit(request, Config{}, false); !start {
			t.Fatal(reply)
		}
		plans := state.plans
		plans.Locker = plan
		state.complete(serviceJob{request: request, power: state.snapshot.Power, plans: plans, outcome: "ready"})
	}
	probe(nil)
	if start, reply := state.admit(providerRequest(state, "lock"), Config{}, false); start || reply.Outcome != "busy" || reply.Status.Locker != running {
		t.Fatal("empty probe displaced the running locker", reply)
	}
	done <- nil
	token := state.snapshot.Operation
	start, reply := state.admit(providerRequest(state, "lock"), Config{}, false)
	if start || reply.Outcome != "unavailable" || state.snapshot.Operation != token {
		t.Fatalf("no plan: admitted=%t outcome=%q token changed=%t", start, reply.Outcome, state.snapshot.Operation != token)
	}
	exited := reply.Status.Locker
	if exited.State != "exited" || exited.Provider != "xlock" || exited.Generation != running.Generation || !exited.RetryUnavailable || exited.SecureReady || exited.Validate() != nil {
		t.Fatal("refusal lost the exited attempt", exited)
	}
	probe(nil)
	if got := state.snapshot.Locker; got.State != "unavailable" || got.RetryUnavailable || got.Validate() != nil {
		t.Fatal("new discovery retained an old exit", got)
	}
	if start, reply := state.admit(providerRequest(state, "lock"), Config{}, false); start || reply.Outcome != "unavailable" {
		t.Fatal("unavailable locker admitted", reply)
	}
	probe([]string{"/fixture/slock"})
	if start, reply := state.admit(providerRequest(state, "lock"), Config{}, false); !start || state.snapshot.Locker.Provider != "slock" || state.snapshot.Locker.Validate() != nil {
		t.Fatal("explicit retry after rediscovery failed", reply)
	}
}

func TestLockerFailureReasonsRemainDistinct(t *testing.T) {
	for _, failure := range []struct {
		name   string
		err    error
		detail string
	}{
		{"pause", errClipboardPause, "Clipboard pause failed. Protection unconfirmed."},
		{"cancel", context.Canceled, "Lock cancelled. Protection unconfirmed."},
		{"deadline", context.DeadlineExceeded, "Lock timed out. Protection unconfirmed."},
	} {
		t.Run(failure.name, func(t *testing.T) {
			state := providerState(t)
			state.plans.Locker = []string{"/private/xlock"}
			request := providerRequest(state, "lock")
			if start, reply := state.admit(request, Config{}, false); !start {
				t.Fatal(reply)
			}
			reply := state.complete(serviceJob{request: request, outcome: "failed", err: failure.err})
			if reply.Error != failure.err.Error() || reply.Status.Locker.Detail != failure.detail || len(reply.Status.Locker.Detail) > 48 || reply.Status.Locker.Validate() != nil {
				t.Fatal(reply)
			}
		})
	}
}
