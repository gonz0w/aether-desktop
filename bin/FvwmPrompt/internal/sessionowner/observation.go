// Copyright (c) 2026 FVWM-X contributors
//
// This program is free software; you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation; either version 2, or any later version.
package sessionowner

// Startup failure retires only the initial deferred discovery. An explicit
// probe, changed power policy or observed locker retains its own result.
func (state *serviceState) startupUnavailable() {
	if state == nil || state.providerDiscoveryStarted {
		return
	}
	if p := &state.snapshot.Power; p.Generation == state.snapshot.Generation && p.State == "unavailable" {
		p.Detail = "provider discovery unavailable until reprobe"
	}
	if l := &state.snapshot.Locker; l.Generation == state.snapshot.Generation && l.State == "unavailable" {
		l.Detail = "locker discovery unavailable, safety unconfirmed"
	}
}

// Applications remain independent. Counters describe this parent's finite
// launch batch and observed child exits, never readiness or termination rights.
func (state *serviceState) applicationObservation() {
	app := &state.snapshot.Items[4]
	switch {
	case app.Started > app.Exited:
		app.State = "enabled"
		app.Detail = "independent apps running, readiness unconfirmed"
		if app.Failed != 0 {
			app.Detail = "some autostart attempts failed, others running"
		}
	case app.Failed != 0:
		app.State = "failed"
		app.Detail = "autostart failure, no observed apps running"
	case app.Started != 0:
		app.State = "stopped"
		app.Detail = "all observed application children exited"
	default:
		app.State = "stopped"
		app.Detail = "no autostart applications selected"
	}
}
