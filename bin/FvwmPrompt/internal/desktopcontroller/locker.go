// Copyright (c) 2026 FVWM-X contributors
//
// This program is free software; you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation; either version 2, or any later version.
package desktopcontroller

import (
	"context"
	"time"

	"github.com/fvwmorg/FvwmPrompt/internal/sessionservice"
)

func (d *Controller) missingLockerNotice() string {
	programs := "xlock or slock"
	if d.system == "Linux" {
		programs = "xlock, slock or xsecurelock"
	}
	text := "The screen has NOT been locked. Install " + programs + "."
	if d.sessionOwnerExpected() {
		text += "\nOpen Session and services and press F8 to check again."
	}
	return text
}

type lockerStatus struct {
	observed *sessionservice.Snapshot
	current  sessionservice.Snapshot
}

// At login the first status can precede the owner's asynchronous probe.
// Its placeholder uses the session generation until discovery completes.
func awaitingDiscovery(s *sessionservice.Snapshot) bool {
	return s.Locker.State == "unavailable" && s.Locker.Generation == s.Generation
}

// Read status without taking the interactive slot or replaying a mutation.
func (d *Controller) checkLockerStatus(now time.Time) {
	s := d.session.snapshot
	if s == nil || !d.ready || d.session.work != nil || now.Before(d.session.nextLockerCheck) {
		return
	}
	if awaitingDiscovery(s) && d.system == "Linux" && d.session.discoveryChecks < 25 {
		d.session.discoveryChecks++
		d.session.nextLockerCheck = now.Add(time.Second)
	} else if s.Locker.State == "running" || s.Locker.State == "starting" {
		d.session.nextLockerCheck = now.Add(2 * time.Second)
	} else {
		return
	}
	d.submit("locker-status", func(ctx context.Context) (any, error) {
		ctx, cancel := context.WithTimeout(ctx, 2*time.Second)
		defer cancel()
		reply, err := sessionservice.Request(ctx, sessionservice.RequestMessage{
			Version: sessionservice.Version, Verb: "status",
		})
		return lockerStatus{observed: s, current: reply.Status}, err
	})
}

func (d *Controller) finishLockerStatus(result job) {
	status, ok := result.result.(lockerStatus)
	s := d.session.snapshot
	// A newer interactive reply, owner or attempt supersedes this read.
	if !ok || result.err != nil || d.closed || d.session.work != nil ||
		s == nil || s != status.observed || s.Generation != status.current.Generation {
		return
	}
	if awaitingDiscovery(s) && !awaitingDiscovery(&status.current) {
		d.adoptSession(status.current)
		d.showSession()
		return
	}
	if s.Locker.Generation != status.current.Locker.Generation {
		return
	}
	l := status.current.Locker
	if l.State != "exited" && l.State != "failed" {
		return
	}
	d.adoptSession(status.current)
	d.session.message = "Locker ended. Protection unconfirmed."
	d.showSession()
	if l.State == "failed" || l.Detail != sessionservice.LockerExitDetail(0) {
		d.notice("Locker stopped unexpectedly. Check the desktop before leaving it unattended.")
	}
}
