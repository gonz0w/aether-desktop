// Copyright (c) 2026 FVWM-X contributors
//
// This program is free software; you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation; either version 2, or any later version.
package desktopcontroller

import (
	"encoding/json"
	"os"
	"reflect"
	"strings"
	"testing"
	"time"
)

func preferenceRequest(d *Controller, changes values) values {
	return values{"operation": "preview", "provider": d.instance, "generation": d.generation, "values": changes}
}
func beginPreference(t *testing.T, d *Controller, changes values) *operation {
	t.Helper()
	reply := d.settingsRequest(preferenceRequest(d, changes))
	if code(reply) != "" || len(d.operations) == 0 {
		t.Fatal(reply)
	}
	r := d.operations[len(d.operations)-1]
	snapshot := reply["result"].(values)["operation"].(values)
	if snapshot["state"] != "accepted" || snapshot["id"] != r.id || r.target != preferenceTarget ||
		r.application != "not-submitted" || d.preview.control.record != r {
		t.Fatal(reply)
	}
	return r
}
func cancelPreference(d *Controller, r *operation, generation string) values {
	return d.operationRequest(values{"resource": "operations", "operation": "cancel", "target": r.id, "provider": d.instance, "generation": generation})
}
func TestPreferenceAdmissionAndRetention(t *testing.T) {
	d, commands := colorFixture(t, "normal")
	provider := d.settingsRequest(values{"operation": "provider"})["result"].(values)
	if len(provider["saved_preference_preview"].(values)["keys"].([]string)) != 8 {
		t.Fatal(provider)
	}
	for _, changes := range []values{nil, {"motion": true}, {"palette": "../../x.png"}, {"palette": "ink", "contrast": "high"}, {"launcher_opacity": "41"}} {
		if got := d.settingsRequest(preferenceRequest(d, changes)); code(got) != "invalid_value" {
			t.Fatal(got)
		}
	}
	req := preferenceRequest(d, values{"palette": "ink"})
	req["generation"] = newID(16)
	if got := d.settingsRequest(req); code(got) != "stale_generation" {
		t.Fatal(got)
	}
	req["provider"] = newID(16)
	if got := d.settingsRequest(req); got != nil {
		t.Fatal(got)
	}
	for i := 0; i < 16; i++ {
		d.operations = append(d.operations, &operation{id: newID(16), generation: newID(16), state: "running"})
	}
	if got := d.settingsRequest(preferenceRequest(d, values{"palette": "ink"})); code(got) != "operation_limit" || len(*commands) != 0 {
		t.Fatal(got, *commands)
	}
	old := d.operations[0]
	old.finished = time.Now()
	if got := d.settingsRequest(preferenceRequest(d, values{"palette": "slate"})); code(got) != "operation_unavailable" || d.operations[0] != old {
		t.Fatal(got)
	}
	r := beginPreference(t, d, values{"palette": "ink"})
	if len(d.operations) != 16 || d.operations[0] == old || code(cancelPreference(d, r, r.generation)) != "cancellation_unavailable" {
		t.Fatal("admission or early cancel")
	}
	if got := d.settingsRequest(preferenceRequest(d, values{"palette": "dune"})); code(got) != "operation_busy" {
		t.Fatal(got)
	}
	contrastReply(&d.preview, contrastAppearance(false))
	if r.state != "failed" || r.finished.IsZero() {
		t.Fatal(r)
	}
	r.finished = time.Now().Add(-301 * time.Second)
	if code(cancelPreference(d, r, r.generation)) != "operation_unavailable" {
		t.Fatal("expired operation retained")
	}
}

func TestPreferenceCancelAcrossPoll(t *testing.T) {
	d, _ := colorFixture(t, "normal")
	r := beginPreference(t, d, values{"palette": "ink"})
	first := r.generation
	activateContrastReplies(t, d)
	p := &d.preview
	if r.state != "running" || !p.decisionOpen() || code(cancelPreference(d, r, first)) != "stale_generation" {
		t.Fatal(r)
	}
	if err := p.request("query"); err != nil {
		t.Fatal(err)
	}
	if got := cancelPreference(d, r, r.generation); code(got) != "" || !r.cancelRequested || p.queued != "revert" {
		t.Fatal(got)
	}
	if p.action(p.control.view, "save") == nil || code(cancelPreference(d, r, r.generation)) != "cancellation_unavailable" {
		t.Fatal("decision replaced")
	}
	contrastReply(p, contrastResult("active", "", "pending"))
	if p.pending.phase != "revert" || !r.finished.IsZero() {
		t.Fatal("premature cancellation")
	}
	contrastReply(p, contrastResult("terminal", "reverted", "restored"))
	if r.state != "cancelled" || r.application != "restored" || r.result.(values)["persistence"] != "not-attempted" ||
		code(cancelPreference(d, r, r.generation)) != "operation_finished" {
		t.Fatal(r)
	}
	if _, err := os.Stat(d.statePath); !os.IsNotExist(err) {
		t.Fatal(err)
	}
}

func TestPreferenceConfirmation(t *testing.T) {
	for _, mode := range []string{"saved", "file-race", "lost", "conflict", "wrong-generation"} {
		t.Run(mode, func(t *testing.T) {
			d, _ := colorFixture(t, "normal")
			before := merged(d.saved, nil)
			r := beginPreference(t, d, values{"palette": "ink"})
			activateContrastReplies(t, d)
			p := &d.preview
			if err := p.action(p.control.view, "save"); err != nil {
				t.Fatal(err)
			}
			if _, err := os.Stat(d.statePath); !os.IsNotExist(err) || code(cancelPreference(d, r, r.generation)) != "cancellation_unavailable" {
				t.Fatal("premature write or cancel")
			}
			result := contrastResult("terminal", "confirmed", "kept")
			switch mode {
			case "file-race":
				if err := os.WriteFile(d.statePath, []byte("{}"), 0600); err != nil {
					t.Fatal(err)
				}
			case "lost":
				p.pending.deadline = time.Time{}
				p.tick()
				if !p.recovering || !r.finished.IsZero() {
					t.Fatal("recovery not pending")
				}
				p.pending.deadline = time.Time{}
				p.tick()
			case "conflict":
				result = contrastResult("terminal", "conflicted", "refused-conflict")
			case "wrong-generation":
				result["result"].(values)["generation"] = newID(24)
			}
			if mode != "lost" {
				contrastReply(p, result)
			}
			if mode == "wrong-generation" {
				if !p.recovering {
					t.Fatal("wrong confirmation accepted")
				}
				contrastReply(p, contrastResult("terminal", "abandoned", "restored"))
			}
			if r.finished.IsZero() || r.result.(values)["decision"] != "closed" {
				t.Fatal(r)
			}
			switch mode {
			case "saved":
				before["palette"] = "ink"
				actual, _, err := loadSettings(d.statePath)
				if err != nil || !reflect.DeepEqual(before, actual) || r.state != "completed" || r.result.(values)["persistence"] != "committed" {
					t.Fatal(actual, r, err)
				}
			case "file-race":
				actual, err := os.ReadFile(d.statePath)
				if err != nil || string(actual) != "{}" || r.state != "failed" || r.application != "kept" || r.result.(values)["persistence"] != "failed" || !d.runtimeUnsaved("palette") {
					t.Fatal(r, err)
				}
			default:
				if _, err := os.Stat(d.statePath); !os.IsNotExist(err) || r.state != "failed" || !reflect.DeepEqual(before, d.saved) {
					t.Fatal(r, err)
				}
				if mode == "lost" && (!p.blocked || r.result.(values)["recovery"] != "unknown") {
					t.Fatal(r)
				}
			}
		})
	}
}

func TestPreferenceOpacityRequiresMatchingDecision(t *testing.T) {
	for _, match := range []bool{true, false} {
		d, commands := fixture(t)
		if err := d.changeSettings(values{"transparency": true}); err != nil {
			t.Fatal(err)
		}
		r := beginPreference(t, d, values{"launcher_opacity": json.Number("41")})
		p := &d.preview
		contrastReply(p, contrastAppearance(true))
		v := values{"scope": "menu-opacity", "state": "active", "target": "SlateLauncherStyle", "preview_opacity": 41, "generation": newID(24), "lease": newID(24), "recovery": "pending"}
		contrastReply(p, success(v))
		if !p.decisionOpen() || strings.Contains(strings.Join(*commands, "\n"), "Keep current value") || p.action(p.control.view, "confirm") == nil {
			t.Fatal("wrong native controls")
		}
		if err := p.action(p.control.view, "save"); err != nil {
			t.Fatal(err)
		}
		v["state"], v["recovery"] = "confirmed", "kept"
		if !match {
			v["lease"] = newID(24)
		}
		contrastReply(p, success(v))
		if (r.state == "completed") != match || (d.saved["launcher_opacity"] == 41) != match || r.finished.IsZero() {
			t.Fatal(r)
		}
	}
}
