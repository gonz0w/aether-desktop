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

func TestLockProviderConstraintValidationAndResult(t *testing.T) {
	identity := strings.Repeat("c", 32)
	request := RequestMessage{Version: Version, Verb: "lock", Generation: identity, Operation: identity, LockProvider: "xsecurelock"}
	if err := request.Validate(); err != nil {
		t.Fatal(err)
	}
	reply := Reply{Outcome: "started", Status: Snapshot{Locker: LockerObservation{State: "running", Provider: "xsecurelock"}}}
	if !reply.matchesResult(request) {
		t.Fatal("constrained lock result refused")
	}
	reply.Status.Locker.Provider = "slock"
	if reply.matchesResult(request) {
		t.Fatal("different locker accepted")
	}
	request.LockProvider = "slock"
	if request.Validate() == nil {
		t.Fatal("unsupported constraint accepted")
	}
	request.LockProvider = "xsecurelock"
	for _, verb := range []string{"status", "power-probe", "suspend"} {
		request.Verb = verb
		if verb == "suspend" {
			request.ProviderGeneration = identity
		}
		if request.Validate() == nil {
			t.Fatalf("constraint accepted on %s", verb)
		}
	}
}

func TestSuspendReplyMatchesPinnedPowerResult(t *testing.T) {
	identity := strings.Repeat("c", 32)
	request := RequestMessage{Verb: "suspend", ProviderGeneration: identity}
	for _, outcome := range []string{"requested", "denied", "authentication-required", "inhibited", "unavailable", "stale", "failed", "outcome-unconfirmed"} {
		reply := Reply{Outcome: outcome, Status: Snapshot{Power: PowerObservation{State: outcome, Generation: identity}}}
		if !reply.matchesResult(request) {
			t.Fatal("valid suspend result refused", outcome)
		}
		reply.Status.Power.Generation = strings.Repeat("d", 32)
		if reply.matchesResult(request) {
			t.Fatal("changed power generation accepted", outcome)
		}
	}
}
