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

// Only the parent sees its child exit. Read status while it runs, without
// taking the single interactive request slot or resubmitting a mutation.
func (d *Controller) checkLockerStatus(now time.Time) {
	s := d.session.snapshot
	if s == nil || !d.ready || d.session.work != nil || now.Before(d.session.nextLockerCheck) ||
		(s.Locker.State != "running" && s.Locker.State != "starting") {
		return
	}
	d.session.nextLockerCheck = now.Add(2 * time.Second)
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
		s == nil || s != status.observed || s.Generation != status.current.Generation ||
		s.Locker.Generation != status.current.Locker.Generation {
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
