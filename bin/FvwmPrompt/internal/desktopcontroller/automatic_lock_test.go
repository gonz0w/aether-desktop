// Copyright (c) 2026 FVWM-X contributors
//
// This program is free software; you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation; either version 2, or any later version.
package desktopcontroller

import (
	"context"
	"errors"
	"reflect"
	"testing"
	"time"

	"github.com/fvwmorg/FvwmPrompt/internal/sessionservice"
)

func TestAutomaticLockEvents(t *testing.T) {
	for raw, want := range map[string]int{"": 600, "0": 0, "1": 1, "86400": 86400, "-2": 600, "9s": 600, "86401": 600} {
		if idleSeconds(raw) != want {
			t.Fatal(raw)
		}
	}
	var a automaticLock
	now := time.Now()
	a.event("I", now)
	if a.pending {
		t.Fatal("idle disabled")
	}
	a.event("A", now)
	a.event("I", now)
	if !a.pending {
		t.Fatal("idle missed")
	}
	a.event("B", now)
	a.event("S5", now)
	a.event("Sbad", now)
	if !a.pending || a.sequence != "S5" {
		t.Fatal("invalid sleep sequence")
	}
	a.event("R", now)
	if a.pending || a.sequence != "" || a.sleep {
		t.Fatal("resume retained an old sleep request")
	}
}

func TestSuspendLockSequence(t *testing.T) {
	for _, mode := range []string{"ack", "no-ack", "changed", "exit", "launch-failed"} {
		t.Run(mode, func(t *testing.T) {
			s := sessionSnapshot()
			power := sessionservice.RequestMessage{Version: sessionservice.Version, Verb: "suspend", Generation: s.Generation, Operation: s.Operation, ProviderGeneration: s.Power.Generation}
			calls := []string{}
			call := func(ctx context.Context, r sessionservice.RequestMessage) (sessionservice.Reply, error) {
				calls = append(calls, r.Verb)
				if len(calls) > 3 {
					t.Fatal("unexpected retry", calls)
				}
				switch r.Verb {
				case "lock":
					if r.LockProvider != "xsecurelock" || r.Operation != s.Operation {
						t.Fatal(r)
					}
					if mode == "launch-failed" {
						return sessionservice.Reply{}, errors.New("no child")
					}
					s.Operation = s.Locker.Generation
					s.Locker.Provider, s.Locker.State = "xsecurelock", "running"
				case "status":
					s.Locker.StartupAcknowledged = true
					switch mode {
					case "changed":
						s.Power.Generation = newID(16)
					case "exit":
						s.Locker.State = "exited"
					case "no-ack":
						return sessionservice.Reply{}, context.DeadlineExceeded
					}
				case "suspend":
					if r.Operation != s.Locker.Generation || r.ProviderGeneration != power.ProviderGeneration || r.Generation != power.Generation || mode != "ack" {
						t.Fatal("unsafe submission", r)
					}
					return sessionservice.Reply{Outcome: "requested"}, nil
				}
				return sessionservice.Reply{Operation: s.Operation, Status: s}, nil
			}
			reply, err := lockThenSuspend(context.Background(), power, call)
			if mode == "ack" {
				if err != nil || reply.Outcome != "requested" || !reflect.DeepEqual(calls, []string{"lock", "status", "suspend"}) {
					t.Fatal(calls, err)
				}
			} else if err == nil {
				t.Fatal("unsafe completion", calls)
			}
		})
	}
}

func TestSuspendRequiresOwnedLinuxLogin1AndXSecureLock(t *testing.T) {
	d, _ := observedPowerFixture(t)
	d.system = "Linux"
	d.saved["session_power"] = "login1"
	s := sessionSnapshot()
	s.Power.Provider, s.Config.Power = "login1", "login1"
	s.Power.Capabilities[2].Permission = "yes"
	s.Locker.Provider = "xsecurelock"
	d.adoptSession(s)
	if d.sessionMenu().Rows[5][1] != "SendToModule FvwmDesktop confirm suspend" {
		t.Fatal(d.sessionMenu())
	}
	for _, change := range []func(*sessionservice.Snapshot){
		func(s *sessionservice.Snapshot) { s.Locker.Provider = "xlock" },
		func(s *sessionservice.Snapshot) { s.Locker.State = "running" },
		func(s *sessionservice.Snapshot) { s.Power.Capabilities[2].Permission = "challenge" },
		func(s *sessionservice.Snapshot) { s.Power.Provider = "portable" },
		func(s *sessionservice.Snapshot) { d.system = "OpenBSD" },
	} {
		d.adoptSession(s)
		change(d.session.snapshot)
		if d.sessionAction("suspend").allowed || d.confirmSessionAction("suspend") == nil {
			t.Fatal("Suspend offered without provider and permission")
		}
	}
}

func TestAutomaticLockObservesDeferredDiscovery(t *testing.T) {
	d, _ := observedPowerFixture(t)
	d.system = "Linux"
	pending := sessionSnapshot()
	pending.Locker.Generation = pending.Generation
	pending.Locker.State = "unavailable"
	d.adoptSession(pending)
	d.checkLockerStatus(time.Now())
	if !d.cancelQueued("locker-status") || d.session.work != nil {
		t.Fatal("no deferred observation")
	}
	found := sessionSnapshot()
	found.Locker.Provider = "xsecurelock"
	d.finishLockerStatus(job{result: lockerStatus{d.session.snapshot, found}})
	if d.session.snapshot.Locker != found.Locker {
		t.Fatal("initial provider missed")
	}
	d.checkLockerStatus(time.Now().Add(time.Minute))
	if len(d.jobs) != 0 {
		t.Fatal("idle polling after discovery")
	}
}
