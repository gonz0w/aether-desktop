// Copyright (c) 2026 FVWM-X contributors
//
// This program is free software; you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation; either version 2, or any later version.
package sessionowner

import (
	"io"
	"reflect"
	"strings"
	"testing"

	"github.com/fvwmorg/FvwmPrompt/internal/sessionservice"
)

func initialObservation(t *testing.T) *serviceState {
	t.Helper()
	cfg := defaults(Config{Environment: serviceEnvironment(t, sessionservice.Defaults())})
	s, err := newServices(&cfg, &reporter{output: io.Discard})
	if err != nil {
		t.Fatal(err)
	}
	return s
}

func TestFailedReadinessRetiresOnlyInitialDiscovery(t *testing.T) {
	for _, mode := range []string{"initial", "probe", "locker", "policy"} {
		t.Run(mode, func(t *testing.T) {
			s := initialObservation(t)
			if mode == "probe" {
				if start, reply := s.admit(providerRequest(s, "power-probe"), Config{}, false); !start {
					t.Fatal(reply)
				}
			}
			if mode == "locker" {
				s.snapshot.Locker.State = "running"
				s.snapshot.Locker.Detail = "observed locker; protection unconfirmed"
			}
			if mode == "policy" {
				cfg := s.snapshot.Config
				cfg.Power = "login1"
				r := providerRequest(s, "configure")
				r.message.Config = &cfg
				if start, reply := s.admit(r, Config{}, false); start || reply.Outcome != "applied" {
					t.Fatal(reply)
				}
			}
			before := s.snapshot
			before.Items = append([]sessionservice.Item(nil), before.Items...)
			before.Power.Capabilities = append([]sessionservice.PowerCapability(nil), before.Power.Capabilities...)
			s.startupUnavailable()
			if err := s.snapshot.Validate(); err != nil {
				t.Fatal(err)
			}
			if s.snapshot.Operation != before.Operation || s.snapshot.Generation != before.Generation ||
				!reflect.DeepEqual(s.snapshot.Items, before.Items) {
				t.Fatal("readiness failure changed independent inventory or tokens")
			}
			if mode == "probe" {
				if !reflect.DeepEqual(s.snapshot.Power, before.Power) || s.snapshot.Locker != before.Locker {
					t.Fatal("readiness failure replaced an explicit discovery")
				}
				return
			}
			if mode == "policy" {
				if !reflect.DeepEqual(s.snapshot.Power, before.Power) {
					t.Fatal("readiness failure replaced changed provider policy")
				}
			} else if strings.Contains(s.snapshot.Power.Detail, "pending") || s.snapshot.Power.State != "unavailable" {
				t.Fatal("failed readiness left power discovery pending", s.snapshot.Power)
			}
			if mode == "locker" {
				if s.snapshot.Locker != before.Locker {
					t.Fatal("readiness failure replaced observed locker")
				}
			} else if strings.Contains(s.snapshot.Locker.Detail, "pending") || s.snapshot.Locker.State != "unavailable" || s.snapshot.Locker.SecureReady {
				t.Fatal("failed readiness left locker discovery pending", s.snapshot.Locker)
			}
		})
	}
}

func TestApplicationInventoryRetainsFailuresAfterExit(t *testing.T) {
	for _, tc := range []struct {
		name                    string
		started, exited, failed int
		state, detail           string
	}{
		{"empty", 0, 0, 0, "stopped", "no autostart applications selected"},
		{"failed-starts", 0, 0, 2, "failed", "autostart failure, no observed apps running"},
		{"running", 2, 0, 0, "enabled", "independent apps running, readiness unconfirmed"},
		{"partial", 1, 0, 1, "enabled", "some autostart attempts failed, others running"},
		{"partial-exited", 1, 1, 1, "failed", "autostart failure, no observed apps running"},
		{"success-exited", 2, 2, 0, "stopped", "all observed application children exited"},
	} {
		t.Run(tc.name, func(t *testing.T) {
			s := initialObservation(t)
			app := &s.snapshot.Items[4]
			app.Started, app.Exited, app.Failed = tc.started, tc.exited, tc.failed
			s.applicationObservation()
			if len(app.Detail) > 48 || app.State != tc.state || app.Detail != tc.detail || app.Started != tc.started || app.Exited != tc.exited || app.Failed != tc.failed || app.Ownership != "independent" {
				t.Fatal("application outcome lost", *app)
			}
			if err := s.snapshot.Validate(); err != nil {
				t.Fatal(err)
			}
		})
	}
}
