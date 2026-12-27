// Copyright (c) 2026 FVWM-X contributors
//
// This program is free software; you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation; either version 2, or any later version.
package desktopcontroller

import (
	"sort"

	"github.com/fvwmorg/FvwmPrompt/internal/desktopsettings"
)

const preferenceTarget = "settings-preview"

func preferenceCapability() values {
	var keys []string
	for key := range desktopsettings.Registry() {
		if desktopsettings.PreviewKey(key) {
			keys = append(keys, key)
		}
	}
	sort.Strings(keys)
	return values{"schema_version": 1, "target": preferenceTarget, "decision": "native", "keys": keys}
}

// The existing native control owns both the snapshot and the decision.
// The operation retains only public observations, never a candidate or lease.
func (d *Controller) startPreference(changes values) values {
	if len(changes) != 1 {
		return failure("invalid_value")
	}
	for key, raw := range changes {
		candidate, err := desktopsettings.PreviewValueFor(key, raw)
		if err != nil {
			return failure("invalid_value")
		}
		p := &d.preview
		if p.control != nil || p.pending != nil {
			return failure("operation_busy")
		}
		d.expireOperations()
		slot := d.operationSlot()
		if slot < 0 {
			return failure("operation_limit")
		}
		if err := p.startResource(key, candidate.Value(), nil); err != nil {
			// A failed initial submission has no lease to recover.
			p.pending, p.control = nil, nil
			return failure("operation_unavailable")
		}
		r := &operation{id: newID(16), generation: newID(16), target: preferenceTarget,
			state: "accepted", application: "not-submitted",
			result: values{"key": key, "decision": "pending", "persistence": "not-attempted", "recovery": "pending"}}
		d.retainOperation(slot, r)
		p.control.record = r
		return d.operationReply(r)
	}
	return failure("invalid_value")
}

func (p *preview) decisionOpen() bool {
	return p.control != nil && p.control.record != nil && p.control.record.state == "running" &&
		p.control.record.result.(values)["decision"] == "native" && !p.recovering && !p.blocked
}

func (p *preview) observeDecision(decision string) {
	if p.control == nil || p.control.record == nil {
		return
	}
	r := p.control.record
	if r.result.(values)["decision"] == decision {
		return
	}
	r.result = merged(r.result.(values), values{"decision": decision})
	if decision == "native" {
		r.application = "applied"
	}
	p.desktop.operationChanged(r, "running")
	p.desktop.announceOperation(r)
}

func (p *preview) finishOperation(reason, recovery string, saved bool) {
	if p.control == nil || p.control.record == nil {
		return
	}
	r := p.control.record
	p.control.record = nil
	state, persistence := "failed", "not-attempted"
	r.application = "unknown"
	switch recovery {
	case "restored", "not-applied":
		r.application = "restored"
		if recovery == "not-applied" {
			r.application = "not-submitted"
		}
		if reason == "reverted" || reason == "expired" {
			state = "cancelled"
		}
	case "kept":
		r.application = "kept"
		if saved {
			state, persistence = "completed", "committed"
		} else {
			persistence = "failed"
		}
	}
	if state == "failed" {
		r.err = "preview_failed"
		if persistence == "failed" {
			r.err = "persistence_failed"
		}
	}
	r.result = merged(r.result.(values), values{"decision": "closed", "persistence": persistence, "recovery": recovery})
	p.desktop.operationChanged(r, state)
}
