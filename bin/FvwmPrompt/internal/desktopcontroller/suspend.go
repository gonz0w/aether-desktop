// Copyright (c) 2026 FVWM-X contributors
//
// This program is free software; you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation; either version 2, or any later version.
package desktopcontroller

import (
	"context"
	"errors"
	"time"

	"github.com/fvwmorg/FvwmPrompt/internal/sessionservice"
)

type sessionCall func(context.Context, sessionservice.RequestMessage) (sessionservice.Reply, error)

func lockerStarted(l sessionservice.LockerObservation) bool {
	return l.Provider == "xsecurelock" && l.State == "running" && l.StartupAcknowledged
}

// A confirmed Suspend is one transaction from the desktop's perspective.
// Never adopt a newer operation or silently retarget the confirmation.
func lockThenSuspend(ctx context.Context, power sessionservice.RequestMessage, call sessionCall) (sessionservice.Reply, error) {
	lock := sessionservice.RequestMessage{Version: power.Version, Verb: "lock", LockProvider: "xsecurelock", Generation: power.Generation, Operation: power.Operation}
	reply, err := call(ctx, lock)
	if err != nil {
		return reply, err
	}
	power.Operation = reply.Operation
	timeout, cancel := context.WithTimeout(ctx, 5*time.Second)
	defer cancel()
	ticker := time.NewTicker(100 * time.Millisecond)
	defer ticker.Stop()
	for {
		s := reply.Status
		if s.Generation != power.Generation || s.Operation != power.Operation || s.Power.Generation != power.ProviderGeneration || s.Locker.Generation != power.Operation || s.Locker.Provider != "xsecurelock" || s.Locker.State != "running" || timeout.Err() != nil {
			break
		}
		if lockerStarted(s.Locker) {
			return call(ctx, power)
		}
		select {
		case <-timeout.Done():
		case <-ticker.C:
			next, readErr := call(timeout, sessionservice.RequestMessage{Version: power.Version, Verb: "status"})
			if readErr != nil {
				cancel()
			} else {
				reply = next
			}
		}
	}
	// Retain the latest observed locker even when its startup report is missing.
	reply.Outcome = "unavailable"
	reply.Error = "suspend cancelled before submission"
	return reply, errors.New(reply.Error)
}
