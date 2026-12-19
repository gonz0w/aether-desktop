// Copyright (c) 2026 FVWM-X contributors
//
// This program is free software; you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation; either version 2, or any later version.
package sessionowner

import (
	"encoding/json"
	"os"
	"os/exec"
	"reflect"
	"runtime"
	"strings"
	"testing"

	"github.com/fvwmorg/FvwmPrompt/internal/sessionservice"
	"golang.org/x/sys/unix"
)

func suspendState(t *testing.T) (*serviceState, *os.File, chan error) {
	t.Helper()
	if runtime.GOOS != "linux" {
		t.Skip("Linux login1 suspend policy")
	}
	state := providerState(t)
	reader, writer, err := os.Pipe()
	if err != nil {
		t.Fatal(err)
	}
	done := make(chan error, 1)
	state.locker = &ownedLocker{done: done, gate: reader}
	t.Cleanup(func() { reader.Close(); writer.Close() })
	state.snapshot.Locker = sessionservice.LockerObservation{Generation: state.snapshot.Operation, Provider: "xsecurelock", State: "running", StartupAcknowledged: true}
	state.snapshot.Power.Provider = "login1"
	state.snapshot.Power.BusID, state.snapshot.Power.ServerOwner = "fixture-system", ":1.72"
	state.snapshot.Power.Capabilities[2].Permission = "yes"
	return state, writer, done
}

func TestSuspendAdmissionRequiresExactOwnedAcknowledgedAttempt(t *testing.T) {
	for _, test := range []struct {
		name, outcome string
		change        func(*serviceState, *controlRequest, chan error)
		busy          bool
	}{
		{name: "accepted", outcome: "", change: func(*serviceState, *controlRequest, chan error) {}},
		{name: "missing acknowledgment", outcome: "unavailable", change: func(s *serviceState, _ *controlRequest, _ chan error) { s.snapshot.Locker.StartupAcknowledged = false }},
		{name: "other provider", outcome: "unavailable", change: func(s *serviceState, _ *controlRequest, _ chan error) {
			s.snapshot.Locker.Provider = "slock"
			s.snapshot.Locker.StartupAcknowledged = false
		}},
		{name: "unowned", outcome: "unavailable", change: func(s *serviceState, _ *controlRequest, _ chan error) { s.locker = nil }},
		{name: "old lock", outcome: "unavailable", change: func(s *serviceState, _ *controlRequest, _ chan error) {
			s.snapshot.Locker.Generation = strings.Repeat("f", 32)
		}},
		{name: "exited", outcome: "unavailable", change: func(_ *serviceState, _ *controlRequest, d chan error) { d <- nil }},
		{name: "portable", outcome: "unavailable", change: func(s *serviceState, _ *controlRequest, _ chan error) { s.snapshot.Power.Provider = "portable" }},
		{name: "permission denied", outcome: "denied", change: func(s *serviceState, _ *controlRequest, _ chan error) {
			s.snapshot.Power.Capabilities[2].Permission = "no"
		}},
		{name: "authentication", outcome: "authentication-required", change: func(s *serviceState, _ *controlRequest, _ chan error) {
			s.snapshot.Power.Capabilities[2].Permission = "challenge"
		}},
		{name: "inhibited", outcome: "inhibited", change: func(s *serviceState, _ *controlRequest, _ chan error) {
			s.snapshot.Power.Capabilities[2].Permission = "inhibitor-blocked"
		}},
		{name: "stale provider", outcome: "stale", change: func(_ *serviceState, r *controlRequest, _ chan error) {
			r.message.ProviderGeneration = strings.Repeat("f", 32)
		}},
		{name: "stale operation", outcome: "stale", change: func(_ *serviceState, r *controlRequest, _ chan error) { r.message.Operation = strings.Repeat("f", 32) }},
		{name: "busy", outcome: "busy", busy: true, change: func(*serviceState, *controlRequest, chan error) {}},
	} {
		t.Run(test.name, func(t *testing.T) {
			state, _, done := suspendState(t)
			request := providerRequest(state, "suspend")
			test.change(state, &request, done)
			before := state.snapshot.Operation
			started, reply := state.admit(request, Config{}, test.busy)
			if started != (test.outcome == "") || reply.Outcome != test.outcome {
				t.Fatalf("start=%v reply=%+v", started, reply)
			}
			if state.snapshot.Locker.SecureReady || (state.snapshot.Operation != before) != started {
				t.Fatal("readiness or CAS mismatch", state.snapshot)
			}
		})
	}
}

// This child models the C helper's final gate check without calling D-Bus or
// power APIs. Native fixture coverage of permission/loss ordering is separate.
func TestSuspendHelperProcess(t *testing.T) {
	if os.Getenv("FVWM_SUSPEND_GATE_FIXTURE") != "1" {
		return
	}
	polls := []unix.PollFd{{Fd: 3, Events: unix.POLLIN}}
	state := "requested"
	if n, err := unix.Poll(polls, 0); err != nil || n != 0 {
		state = "unavailable"
	}
	json.NewEncoder(os.Stdout).Encode(powerHelperReply{Version: 1, Kind: "power", Available: true, State: state, BusID: "fixture-system", ServerOwner: ":1.72", Capabilities: []sessionservice.PowerCapability{{Action: "poweroff", Permission: "yes"}, {Action: "reboot", Permission: "yes"}, {Action: "suspend", Permission: "yes"}}})
	os.Exit(0)
}

func TestSuspendLifetimeSubmissionAndNoReplay(t *testing.T) {
	for _, loss := range []bool{false, true} {
		t.Run(map[bool]string{false: "live", true: "lost after admission"}[loss], func(t *testing.T) {
			state, writer, _ := suspendState(t)
			request := providerRequest(state, "suspend")
			if started, reply := state.admit(request, Config{}, false); !started {
				t.Fatal(reply)
			}
			if loss {
				writer.Close()
			}
			calls := 0
			cfg := defaults(Config{BusHelperPath: "/fixture/helper", Environment: append(os.Environ(), "FVWM_SUSPEND_GATE_FIXTURE=1"), Command: func(path string, args ...string) *exec.Cmd {
				calls++
				if path != "/fixture/helper" || !reflect.DeepEqual(args, []string{"power-request", "suspend", ":1.72", "fixture-system"}) {
					t.Errorf("unexpected helper %s %v", path, args)
				}
				return exec.Command(os.Args[0], "-test.run=^TestSuspendHelperProcess$")
			}})
			job := runProviderJob(request, cfg, state.snapshot.Power, state.plans, state.locker)
			expected := "requested"
			if loss {
				expected = "unavailable"
			}
			if job.err != nil || job.outcome != expected || calls != 1 {
				t.Fatalf("outcome=%s err=%v calls=%d", job.outcome, job.err, calls)
			}
			state.complete(job)
			if started, reply := state.admit(request, cfg, false); started || reply.Outcome != "stale" || calls != 1 {
				t.Fatal("request replayed", reply)
			}
			if started, reply := state.admit(providerRequest(state, "suspend"), cfg, false); started || reply.Outcome != "unavailable" {
				t.Fatal("lock attempt reused", reply)
			}
		})
	}
}

func TestSuspendWorkerWithoutOwnedGateNeverStarts(t *testing.T) {
	state, _, _ := suspendState(t)
	state.locker.closeGate()
	calls := 0
	cfg := defaults(Config{Command: func(string, ...string) *exec.Cmd { calls++; return providerCommand("ok") }})
	job := runProviderJob(providerRequest(state, "suspend"), cfg, state.snapshot.Power, state.plans, state.locker)
	if job.outcome != "unavailable" || job.err == nil || calls != 0 {
		t.Fatalf("%+v calls=%d", job, calls)
	}
}

func TestLockProviderConstraintRefusesChangedDiscovery(t *testing.T) {
	state := providerState(t)
	request := providerRequest(state, "lock")
	request.message.LockProvider = "xsecurelock"
	before := state.snapshot.Operation
	if started, reply := state.admit(request, Config{}, false); started || reply.Outcome != "unavailable" || state.snapshot.Operation != before {
		t.Fatal(reply)
	}
	state.plans.Locker = []string{"/fixture/xsecurelock"}
	if started, reply := state.admit(request, Config{}, false); !started {
		t.Fatal(reply)
	}
}
