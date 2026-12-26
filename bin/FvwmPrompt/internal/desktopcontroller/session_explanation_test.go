// Copyright (c) 2026 FVWM-X contributors
//
// This program is free software; you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation; either version 2, or any later version.
package desktopcontroller

import (
	"encoding/json"
	"errors"
	"strings"
	"testing"
	"time"

	"github.com/fvwmorg/FvwmPrompt/internal/sessionservice"
)

func completeSessionExplanation(t *testing.T, text string) {
	t.Helper()
	if len([]rune(text)) > 46 || sessionPanelText(text) != text {
		t.Fatal("Session explanation is truncated", text)
	}
}

func TestSessionPanelUnavailableAndPendingExplanations(t *testing.T) {
	for _, expected := range []bool{false, true} {
		t.Run(map[bool]string{false: "direct", true: "expected-owner"}[expected], func(t *testing.T) {
			t.Setenv(sessionservice.SocketEnvironment, "")
			d, _ := fixture(t)
			d.session.ownerSeen = expected
			d.session.view = &sessionView{token: newID(16), deadline: time.Now().Add(time.Minute)}
			if err := d.startSessionRequest("status", nil); err != nil {
				t.Fatal(err)
			}
			const pending = "Session request pending. Please wait."
			if d.session.message != pending || !strings.Contains(d.session.view.projection, `Text "`+pending+`"`) {
				t.Fatal("pending explanation missing", d.session.message)
			}
			completeSessionExplanation(t, pending)
			delete(d.jobs, "session-services")
			d.queue = nil
			d.finishSessionRequest(job{err: errors.New("synthetic unavailable owner")})
			const unavailable = "Session request unavailable. Apps still run."
			if d.session.message != unavailable || !strings.Contains(d.session.view.projection, `Text "`+unavailable+`"`) {
				t.Fatal("continuing-app explanation missing", d.session.message)
			}
			completeSessionExplanation(t, unavailable)
			for _, row := range d.sessionProviderRows() {
				completeSessionExplanation(t, row)
			}
			for _, action := range []string{"Poweroff", "Reboot", "Lock"} {
				if !strings.Contains(d.session.view.projection, `Text "`+action+`: session owner unavailable"`) {
					t.Fatal("missing-owner action unexplained", action)
				}
			}
			if expected && !strings.Contains(d.session.view.projection, "Refresh to retry.") {
				t.Fatal("owner recovery missing")
			}
		})
	}
}

func TestSessionPanelDisplayPreservesProviderReasons(t *testing.T) {
	for _, permission := range []string{"yes", "no", "challenge", "na", "inhibited", "inhibitor-blocked", "challenge-inhibitor-blocked", "unknown"} {
		t.Run(permission, func(t *testing.T) {
			d, _ := observedPowerFixture(t)
			d.saved["session_power"] = "login1"
			s := d.session.snapshot
			s.Config.Power, s.Power.Provider = "login1", "login1"
			for i := range s.Power.Capabilities {
				s.Power.Capabilities[i].Permission = permission
			}
			before, err := json.Marshal(s)
			if err != nil {
				t.Fatal(err)
			}
			for _, row := range d.sessionProviderRows() {
				completeSessionExplanation(t, row)
			}
			if permission == "challenge-inhibitor-blocked" && (d.sessionAction("poweroff").detail != "inhibited (challenge-inhibitor-blocked)" || sessionPanelActionDetail(d.sessionAction("poweroff").detail) != "inhibited, authentication required") {
				t.Fatal("inhibitor reason lost")
			}
			for _, action := range []string{"poweroff", "reboot"} {
				if d.sessionAction(action).allowed != (permission == "yes") {
					t.Fatal("permission changed", action, permission)
				}
			}
			after, err := json.Marshal(s)
			if err != nil || string(before) != string(after) {
				t.Fatal("display changed provider facts", err)
			}
			d.session.configure = true
			if d.sessionAction("poweroff").allowed || sessionPanelActionDetail(d.sessionAction("poweroff").detail) != "waiting for settings confirmation" {
				t.Fatal("pending policy explanation missing")
			}
			for _, row := range d.sessionProviderRows() {
				completeSessionExplanation(t, row)
			}
		})
	}
	d, _ := observedPowerFixture(t)
	for _, row := range d.sessionProviderRows() {
		completeSessionExplanation(t, row)
	}
	if got := d.sessionAction("poweroff"); !got.allowed || got.detail != "authorization unknown, can request" {
		t.Fatal("portable authorization changed", got)
	}
	d.session.lockUnconfirmed = true
	if got := sessionPanelActionDetail(d.sessionAction("lock").detail); got != "Refresh first, protection unconfirmed" {
		t.Fatal("protection warning missing", got)
	}
	for _, row := range d.sessionProviderRows() {
		completeSessionExplanation(t, row)
	}
	for _, message := range []string{"Session owner unavailable. Apps keep running.", "Saved. Live changes unconfirmed. Refresh.", sessionOutcomeMessage("poweroff", "outcome-unconfirmed")} {
		completeSessionExplanation(t, message)
		if strings.Contains(message, ";") {
			t.Fatal("changed wording uses a semicolon", message)
		}
	}
}
