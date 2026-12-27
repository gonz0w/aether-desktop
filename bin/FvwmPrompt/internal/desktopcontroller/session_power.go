// Copyright (c) 2026 FVWM-X contributors
//
// This program is free software; you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation; either version 2, or any later version.
package desktopcontroller

import (
	"errors"
	"fmt"
	"os"
	"os/exec"
	"time"

	"github.com/fvwmorg/FvwmPrompt/internal/desktopsettings"
	"github.com/fvwmorg/FvwmPrompt/internal/sessionprovider"
	"github.com/fvwmorg/FvwmPrompt/internal/sessionservice"
)

type sessionConfirmation struct {
	token, action, generation, owner, operation, provider string
	config                                                sessionservice.Config
	deadline                                              time.Time
}

type sessionActionView struct {
	allowed bool
	detail  string
}

func (d *Controller) directLockerPlan() ([]string, error) {
	return sessionprovider.LockerPlan(d.system, exec.LookPath)
}

func (d *Controller) directSessionAction(action string) sessionActionView {
	if action == "lock" {
		if _, err := d.directLockerPlan(); err != nil {
			return sessionActionView{detail: "unavailable: no platform provider"}
		}
		if d.closed || d.lockerPending {
			return sessionActionView{detail: "unavailable; protection unconfirmed"}
		}
		return sessionActionView{allowed: true, detail: "request-capable; protection unconfirmed"}
	}
	if !sessionprovider.NativePowerSupported(d.system, action) {
		return sessionActionView{detail: "unavailable: no platform provider"}
	}
	return sessionActionView{allowed: d.workerAvailable(), detail: "native request; permission unknown"}
}

// A configured endpoint is an intended owner even before the first handshake
// and after loss. Failed/ambiguous parent work must never select a native retry.
func (d *Controller) sessionOwnerExpected() bool {
	return d.session.ownerSeen || d.session.snapshot != nil || os.Getenv(sessionservice.SocketEnvironment) != ""
}

func sessionOperationTargets() []string {
	return []string{"session-status", "session-reprobe", "notification-test", "notification-close", "logout", "power-status", "power-reprobe", "poweroff", "reboot", "suspend", "lock"}
}
func sessionPowerWork(verb string) bool {
	switch verb {
	case "poweroff", "reboot", "suspend", "lock", "power-probe":
		return true
	}
	return false
}
func sessionRefusedOutcome(outcome string) bool {
	switch outcome {
	case "unavailable", "denied", "authentication-required", "inhibited", "stale", "failed", "outcome-unconfirmed", "duplicate", "secure-readiness-unconfirmed":
		return true
	}
	return false
}
func sessionOutcomeMessage(verb, outcome string) string {
	if verb == "lock" {
		return "Locker: " + shortSessionText(outcome, 32) + "; protection unconfirmed."
	}
	if verb == "suspend" {
		return "Suspend unavailable: secure readiness unconfirmed."
	}
	if verb == "power-probe" {
		return "Power probe complete. Check each action."
	}
	if verb == "poweroff" || verb == "reboot" {
		switch outcome {
		case "denied":
			return title(verb) + " denied."
		case "authentication-required":
			return title(verb) + " requires authentication."
		case "outcome-unconfirmed":
			return title(verb) + " outcome unknown. No retry."
		case "requested":
			return title(verb) + " requested. Completion unconfirmed."
		}
	}
	return title(verb) + ": " + shortSessionText(outcome, 32) + "; completion unconfirmed."
}

// All native consumers share this policy projection. Installed portable tools
// can receive a request, but executable presence says nothing about permission.
// login1's explicit yes is the sole authorization for its power mutation.
func (d *Controller) sessionAction(action string) sessionActionView {
	if action == "suspend" {
		return sessionActionView{detail: "blocked, secure readiness unconfirmed"}
	}
	s := d.session.snapshot
	if s == nil {
		return sessionActionView{detail: "unavailable: session owner unobserved"}
	}
	if action == "lock" {
		if d.session.lockUnconfirmed {
			return sessionActionView{detail: "Refresh before retry; protection unconfirmed"}
		}
		if s.Locker.RetryUnavailable {
			return sessionActionView{detail: "Probe power; protection unconfirmed"}
		}
		switch s.Locker.State {
		case "starting", "running":
			return sessionActionView{detail: s.Locker.State + "; protection unconfirmed"}
		case "installed", "exited":
			return sessionActionView{allowed: true, detail: "request-capable; protection unconfirmed"}
		default:
			return sessionActionView{detail: s.Locker.State + "; protection unconfirmed"}
		}
	}
	if s.Config.Power != d.requestedSessionConfig().Power || d.session.configure {
		return sessionActionView{detail: "unavailable: policy handshake pending"}
	}
	if s.Power.State != "ready" {
		// The last request outcome is shared across actions. Only a
		// fresh probe can speak for each action independently.
		switch s.Power.State {
		case "unavailable", "failed":
			return sessionActionView{detail: s.Power.State + ". Probe power again."}
		default:
			return sessionActionView{detail: "probe power to check permission"}
		}
	}
	permission, allowed := s.Power.RequestPermission(action)
	if allowed {
		if permission == "unknown" {
			return sessionActionView{allowed: true, detail: "authorization unknown, can request"}
		}
		return sessionActionView{allowed: true, detail: "available"}
	}
	switch permission {
	case "no":
		return sessionActionView{detail: "denied"}
	case "challenge":
		return sessionActionView{detail: "authentication required"}
	case "inhibited", "inhibitor-blocked", "challenge-inhibitor-blocked":
		return sessionActionView{detail: "inhibited (" + permission + ")"}
	case "na":
		return sessionActionView{detail: "unavailable"}
	default:
		return sessionActionView{detail: "unknown; request refused"}
	}
}

func (d *Controller) sessionProviderRows() []string {
	provider := "unavailable"
	if s := d.session.snapshot; s != nil {
		provider = s.Power.Provider
	}
	rows := []string{fmt.Sprintf("Power: saved %v; live %s", d.saved["session_power"], provider)}
	for _, action := range []string{"poweroff", "reboot", "suspend", "lock"} {
		rows = append(rows, title(action)+": "+sessionPanelActionDetail(d.sessionAction(action).detail))
	}
	return rows
}

// Preserve full provider reasons outside the fixed-width UI projection.
func sessionPanelActionDetail(detail string) string {
	switch detail {
	case "unavailable: session owner unobserved":
		return "session owner unavailable"
	case "unavailable: policy handshake pending":
		return "waiting for settings confirmation"
	case "Refresh before retry; protection unconfirmed":
		return "Refresh first, protection unconfirmed"
	case "inhibited (challenge-inhibitor-blocked)":
		return "inhibited, authentication required"
	default:
		return detail
	}
}

func (d *Controller) sessionControlsIdentity() string {
	text := ""
	for _, action := range []string{"lock", "poweroff", "reboot"} {
		text += fmt.Sprintf("%s:%t;", action, d.sessionAction(action).allowed)
	}
	return text
}
func (d *Controller) sessionMenu() desktopsettings.Menu {
	menu := desktopsettings.NewLocalizedMenu("SlateSession", desktopsettings.MenuMessage("Session"))
	menu.AddMessage(desktopsettings.MenuMessage("Session and services..."), "SendToModule FvwmDesktop session-panel")
	menu.AddMessage(desktopsettings.MenuMessage("Session settings..."), "SendToModule FvwmDesktop edit-settings group:session")
	for _, action := range []string{"lock", "poweroff", "reboot", "suspend"} {
		view := d.sessionAction(action)
		if !d.sessionOwnerExpected() && action != "suspend" {
			view = d.directSessionAction(action)
		}
		command := "Greyed"
		if view.allowed {
			command = "SendToModule FvwmDesktop confirm " + action
			if action == "lock" {
				command = "SendToModule FvwmDesktop lock"
			}
		}
		menu.Rows = append(menu.Rows, desktopsettings.Row{sessionPanelText(title(action) + ": " + sessionPanelActionDetail(view.detail)), command})
	}
	probe := "Greyed"
	if d.session.snapshot != nil {
		probe = "SendToModule FvwmDesktop session-power-probe"
	}
	menu.AddMessage(desktopsettings.MenuMessage("Probe power provider"), probe)
	menu.AddMessage(desktopsettings.MenuMessage("Log out..."), "SendToModule FvwmDesktop confirm logout")
	menu.AddMessage(desktopsettings.MenuMessage("Restart FVWM"), "Restart")
	return menu
}

func publicSessionProviders(s sessionservice.Snapshot) (sessionservice.PowerObservation, sessionservice.LockerObservation) {
	p, l := s.Power, s.Locker
	p.Capabilities = append([]sessionservice.PowerCapability(nil), p.Capabilities...)
	// Omit transport identities and bound text before JSON's worst-case escaping.
	// The provider generation still binds the observed source without exposing
	// another public mutation token or growing the unchanged 8 KiB reply cap.
	p.BusID, p.ServerOwner = "", ""
	p.Detail, l.Detail = shortSessionText(p.Detail, 48), shortSessionText(l.Detail, 48)
	for i := range p.Capabilities {
		p.Capabilities[i].Detail = shortSessionText(p.Capabilities[i].Detail, 48)
	}
	return p, l
}

func (d *Controller) dismissSessionConfirmation() {
	if d.session.confirmation != nil {
		d.session.confirmation = nil
		d.emit("KillModule FvwmForm SlateSessionForm")
	}
}
func (d *Controller) confirmSessionAction(action string) error {
	if action == "logout" {
		d.dismissSessionConfirmation()
		d.form("SlateSessionForm", []string{`Title "Session"`, "Line left", `Text "Confirm logout? Save your work first."`, "Line expand", `Button quit "Cancel" ^[`, "Command Nop", `Button quit "Logout"`, "Command SendToModule FvwmDesktop session logout"}, false)
		return d.fatal
	}
	if action != "poweroff" && action != "reboot" {
		return errors.New("Unknown session confirmation")
	}
	view := d.sessionAction(action)
	if !d.sessionOwnerExpected() {
		view = d.directSessionAction(action)
	}
	if !view.allowed {
		return errors.New("Power capability unavailable; refresh Session and services")
	}
	d.dismissSessionConfirmation()
	c := &sessionConfirmation{token: newID(16), action: action, generation: d.generation, config: d.requestedSessionConfig(), deadline: time.Now().Add(time.Minute)}
	if s := d.session.snapshot; s != nil {
		c.owner, c.operation, c.provider = s.Generation, s.Operation, s.Power.Generation
	}
	d.session.confirmation = c
	detail := d.sessionAction(action).detail
	if !d.sessionOwnerExpected() {
		detail = "Native fallback; authorization and completion unknown."
	}
	prefix := "SendToModule FvwmDesktop session-confirm " + d.instance + " " + c.token + " "
	d.form("SlateSessionForm", []string{`Title "Session"`, "Line left", "Text " + quote("Confirm "+action+"? Save your work first."), "Line left", "Text " + quote(detail), "Line expand", `Button quit "Cancel" ^[`, "Command " + prefix + "cancel", "Button quit " + quote(title(action)), "Command " + prefix + "submit", `Timeout 600 Nop ""`}, false)
	return d.fatal
}
func (d *Controller) sessionConfirmationControl(argument string) error {
	words, err := wordCount(argument, 3)
	if err != nil {
		return err
	}
	if words[0] != d.instance {
		return nil
	}
	c := d.session.confirmation
	if c == nil || c.token != words[1] {
		return errors.New("Session confirmation is stale; reopen it")
	}
	d.dismissSessionConfirmation()
	if words[2] == "cancel" {
		return d.fatal
	}
	if words[2] != "submit" {
		return errors.New("Unknown confirmation action")
	}
	stale := c.generation != d.generation || c.config != d.requestedSessionConfig() || !time.Now().Before(c.deadline)
	if s := d.session.snapshot; s != nil {
		stale = stale || c.owner != s.Generation || c.operation != s.Operation || c.provider != s.Power.Generation || !d.sessionAction(c.action).allowed
	} else {
		stale = stale || c.owner != "" || d.sessionOwnerExpected() || !d.directSessionAction(c.action).allowed
	}
	if stale {
		return errors.New("Session confirmation is stale; refresh the provider")
	}
	d.power(c.action)
	return d.fatal
}
