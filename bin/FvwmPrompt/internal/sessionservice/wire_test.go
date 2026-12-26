// Copyright (c) 2026 FVWM-X contributors
//
// This program is free software; you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation; either version 2, or any later version.
package sessionservice

import (
	"bytes"
	"encoding/binary"
	"encoding/json"
	"strings"
	"testing"
)

func TestFixedVerbsAndPayloadOwnership(t *testing.T) {
	identity := strings.Repeat("a", 32)
	for _, request := range []RequestMessage{
		{Version: Version, Verb: "status"},
		{Version: Version, Verb: "configure", Generation: identity, Operation: identity, Config: &Config{Power: "portable", Bus: "start", Notifications: "external", DND: true}},
		{Version: Version, Verb: "notify", Generation: identity, Operation: identity, Summary: "Plain <text>", Body: "Body"},
		{Version: Version, Verb: "close", Generation: identity, Operation: identity, NotificationID: 7},
	} {
		if err := request.Validate(); err != nil {
			t.Fatal(err)
		}
	}
	for _, request := range []RequestMessage{
		{Version: Version, Verb: "exec", Generation: identity, Operation: identity},
		{Version: Version, Verb: "reprobe"},
		{Version: Version, Verb: "status", Summary: "not a status field"},
		{Version: Version, Verb: "notify", Generation: identity, Operation: identity, Summary: "line\nbreak"},
		{Version: Version, Verb: "notify", Generation: identity, Operation: identity, Summary: strings.Repeat("x", 161)},
		{Version: Version, Verb: "configure", Generation: identity, Operation: identity, Config: &Config{Power: "portable", Bus: "custom", Notifications: "off"}},
	} {
		if err := request.Validate(); err == nil {
			t.Fatalf("accepted %#v", request)
		}
	}
}

func TestFramingRefusesLengthBeforePayloadAndUnknownFields(t *testing.T) {
	var header [4]byte
	binary.BigEndian.PutUint32(header[:], MaxFrame+1)
	if _, err := ReadRequest(bytes.NewReader(header[:])); err == nil {
		t.Fatal("oversized frame admitted")
	}
	for _, body := range []string{`null`, `{"capability":"x","request":{"version":2,"verb":"status","argv":["evil"]}}`, `{"request":{"version":2,"verb":"status"}} {}`} {
		binary.BigEndian.PutUint32(header[:], uint32(len(body)))
		frame := append(append([]byte(nil), header[:]...), []byte(body)...)
		if _, err := ReadRequest(bytes.NewReader(frame)); err == nil {
			t.Fatalf("accepted %s", body)
		}
	}
	var output bytes.Buffer
	envelope := Envelope{Capability: strings.Repeat("f", 64), Request: RequestMessage{Version: Version, Verb: "status"}}
	if err := writeFrame(&output, envelope); err != nil {
		t.Fatal(err)
	}
	got, err := ReadRequest(&output)
	if err != nil || got.Capability != envelope.Capability || got.Request.Verb != "status" {
		t.Fatalf("%#v %v", got, err)
	}
}

func TestProviderFieldsAndSecureReadinessAreBounded(t *testing.T) {
	identity := strings.Repeat("b", 32)
	request := RequestMessage{Version: Version, Verb: "poweroff", Generation: identity, Operation: identity, ProviderGeneration: identity}
	if err := request.Validate(); err != nil {
		t.Fatal(err)
	}
	request.ProviderGeneration = ""
	if err := request.Validate(); err == nil {
		t.Fatal("power mutation lacks provider observation")
	}
	request.Verb = "status"
	request.ProviderGeneration = identity
	if err := request.Validate(); err == nil {
		t.Fatal("status smuggles provider field")
	}
	locker := LockerObservation{Generation: identity, State: "running", SecureReady: true}
	if err := locker.Validate(); err == nil {
		t.Fatal("invented secure readiness accepted")
	}
	locker.SecureReady = false
	locker.StartupAcknowledged = true
	if err := locker.Validate(); err != nil {
		t.Fatal(err)
	}
	for _, state := range []string{"installed", "starting", "unavailable", "exited", "failed"} {
		locker.State = state
		if err := locker.Validate(); err == nil {
			t.Fatalf("startup acknowledgment accepted for %s", state)
		}
	}
	power := PowerObservation{Provider: "login1", Generation: identity, State: "ready", Capabilities: []PowerCapability{{Action: "poweroff", Permission: "yes"}, {Action: "reboot", Permission: "challenge"}, {Action: "suspend", Permission: "inhibitor-blocked"}}}
	if err := power.Validate(); err != nil {
		t.Fatal(err)
	}
	power.Capabilities[0].Permission = "future-answer"
	if err := power.Validate(); err == nil {
		t.Fatal("unknown provider permission accepted")
	}
}

func TestLockerRetryOnlyOnExit(t *testing.T) {
	locker := LockerObservation{Generation: strings.Repeat("b", 32), State: "exited"}
	data, err := json.Marshal(locker)
	if err != nil || strings.Contains(string(data), "retry_unavailable") || locker.Validate() != nil {
		t.Fatal("unexpected change to ordinary exit", string(data), err)
	}
	locker.RetryUnavailable = true
	for _, state := range []string{"installed", "starting", "running", "unavailable", "exited", "failed"} {
		locker.State = state
		if err := locker.Validate(); (err == nil) != (state == "exited") {
			t.Fatalf("retry flag on %s: %v", state, err)
		}
	}
}

func TestLockerProviderIdentityAndOlderObservations(t *testing.T) {
	identity := strings.Repeat("b", 32)
	for _, provider := range []string{"", "xlock", "slock", "xsecurelock"} {
		t.Run(provider, func(t *testing.T) {
			locker := LockerObservation{Generation: identity, Provider: provider, State: "running"}
			if err := locker.Validate(); err != nil {
				t.Fatal(err)
			}
			data, err := json.Marshal(locker)
			if err != nil || strings.Contains(string(data), `"provider"`) != (provider != "") {
				t.Fatalf("%s %v", data, err)
			}
			var decoded LockerObservation
			if err := json.Unmarshal(data, &decoded); err != nil || decoded != locker {
				t.Fatalf("%#v %v", decoded, err)
			}
			locker.StartupAcknowledged = true
			if err := locker.Validate(); (err == nil) != (provider == "" || provider == "xsecurelock") {
				t.Fatalf("provider %q startup accepted with %v", provider, err)
			}
			locker.StartupAcknowledged = false
			locker.SecureReady = true
			if err := locker.Validate(); err == nil {
				t.Fatal("provider identity invented secure readiness")
			}
		})
	}
	for _, provider := range []string{"/usr/bin/xlock", "./slock", "XSecureLock", "future-locker", "slock\n", strings.Repeat("x", 513)} {
		locker := LockerObservation{Generation: identity, Provider: provider, State: "running"}
		if err := locker.Validate(); err == nil {
			t.Fatalf("accepted provider %q", provider)
		}
	}
}

func resultSnapshot(generation, token string, quiet bool) Snapshot {
	s := Snapshot{Version: Version, Generation: generation, Operation: token, ActiveBusPolicy: "reuse",
		Config: Config{Power: "portable", Notifications: "external", Bus: "reuse", DND: quiet},
		Locker: LockerObservation{Generation: generation, State: "unavailable"},
		Power:  PowerObservation{Provider: "portable", Generation: generation, State: "unavailable"}}
	for _, action := range []string{"poweroff", "reboot", "suspend"} {
		s.Power.Capabilities = append(s.Power.Capabilities, PowerCapability{Action: action, Permission: "unknown"})
	}
	for _, name := range []string{"core", "scan", "bus", "notifications", "applications"} {
		s.Items = append(s.Items, Item{ID: name, Ownership: "borrowed", State: "ready"})
	}
	return s
}

func TestSessionLockReplyIdentity(t *testing.T) {
	generation, token := strings.Repeat("a", 32), strings.Repeat("b", 32)
	req := RequestMessage{Version: Version, Verb: "lock", Generation: generation, Operation: strings.Repeat("c", 32)}
	s := resultSnapshot(generation, token, false)
	s.Locker = LockerObservation{Generation: token, State: "running"}
	reply := Reply{Version: Version, Generation: generation, Operation: token, Status: s, Outcome: "started"}
	if _, err := checkedReply(req, reply); err != nil {
		t.Fatal(err)
	}
	reply.Status.Locker.Generation = req.Operation
	if got, err := checkedReply(req, reply); err == nil || got.Version != 0 {
		t.Error("accepted running child from an earlier attempt")
	}
	reply.Status.Locker.Generation = token
	reply.Status.Locker.Provider = "xsecurelock"
	reply.Status.Locker.StartupAcknowledged = true
	if got, err := checkedReply(req, reply); err == nil || got.Version != 0 {
		t.Error("accepted later startup callback in start reply")
	}
	reply.Operation, reply.Status.Operation, reply.Outcome = generation, generation, "ready"
	if _, err := checkedReply(RequestMessage{Version: Version, Verb: "status"}, reply); err != nil {
		t.Fatal("later observation lost running child", err)
	}
}

func TestSessionBusReplyConsistency(t *testing.T) {
	generation, token := strings.Repeat("a", 32), strings.Repeat("b", 32)
	for _, test := range []struct {
		verb, outcome, bus, server string
		quiet, valid               bool
	}{
		{"status", "ready", "failed", "unavailable", false, true},
		{"reprobe", "ready", "failed", "unavailable", false, false},
		{"reprobe", "ready", "ready", "unavailable", false, true},
		{"notify", "suppressed", "failed", "unavailable", true, true},
		{"notify", "sent", "ready", "ready", false, true},
		{"notify", "sent", "ready", "ready", true, false},
		{"notify", "sent", "failed", "ready", false, false},
		{"notify", "sent", "ready", "unavailable", false, false},
		{"close", "closed", "ready", "ready", true, true},
		{"close", "closed", "ready", "failed", false, false},
		{"close", "closed", "failed", "ready", false, false},
	} {
		req := RequestMessage{Version: Version, Verb: test.verb, Generation: generation, Operation: strings.Repeat("c", 32)}
		s := resultSnapshot(generation, token, test.quiet)
		s.Items[2].State, s.Items[3].State, s.Items[3].Operation = test.bus, test.server, token
		reply := Reply{Version: Version, Generation: generation, Operation: token, Status: s, Outcome: test.outcome}
		if test.verb == "notify" {
			req.Summary = "test"
		}
		if test.verb == "close" {
			req.NotificationID = 7
		}
		if test.outcome == "sent" || test.outcome == "closed" {
			reply.NotificationID = 7
		}
		if req.Validate() != nil || s.Validate() != nil {
			t.Fatalf("invalid fixture %+v", test)
		}
		check := func(name string, want bool) {
			t.Helper()
			got, err := checkedReply(req, reply)
			if (err == nil) != want || !want && got.Version != 0 {
				t.Errorf("%s %+v accepted=%v", name, test, err == nil)
			}
		}
		check("base", test.valid)
		if test.valid && reply.NotificationID != 0 {
			reply.Status.Items[3].Operation = ""
			check("missing server identity", false)
			reply.Status.Items[3].Operation = token
			reply.Status.Config.Notifications = "off"
			check("disabled", false)
		}
	}
}

func TestPowerResultPermission(t *testing.T) {
	generation, token := strings.Repeat("a", 32), strings.Repeat("b", 32)
	for i, action := range []string{"poweroff", "reboot"} {
		req := RequestMessage{Version: Version, Verb: action, Generation: generation, Operation: strings.Repeat("c", 32), ProviderGeneration: generation}
		for _, tc := range []struct {
			provider, permission, outcome string
			valid                         bool
		}{
			{"portable", "unknown", "requested", true},
			{"portable", "yes", "requested", false},
			{"portable", "na", "requested", false},
			{"login1", "yes", "requested", true},
			{"login1", "challenge", "requested", false},
			{"login1", "unknown", "requested", false},
			{"login1", "no", "denied", true},
			{"login1", "yes", "denied", true},
		} {
			s := resultSnapshot(generation, token, false)
			s.Config.Power, s.Power.Provider, s.Power.State = tc.provider, tc.provider, tc.outcome
			if tc.provider == "login1" {
				s.Power.BusID, s.Power.ServerOwner = "fixture-system", ":1.72"
				s.Power.Capabilities[1-i].Permission = "yes"
			}
			s.Power.Capabilities[i].Permission = tc.permission
			reply := Reply{Version: Version, Generation: generation, Operation: token, Status: s, Outcome: tc.outcome}
			got, err := checkedReply(req, reply)
			if (err == nil) != tc.valid || !tc.valid && got.Version != 0 {
				t.Errorf("%s %+v accepted=%v", action, tc, err == nil)
			}
		}
	}
}
