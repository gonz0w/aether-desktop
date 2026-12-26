// Copyright (c) 2026 FVWM-X contributors
//
// This program is free software; you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation; either version 2, or any later version.
package desktopcontroller

import (
	"context"

	"github.com/fvwmorg/FvwmPrompt/internal/desktopsettings"
)

// paletteEvents belongs to one serial owner. It starts unsubscribed from
// any installed provider. The caller supplies trusted executable and rule
// inputs separately from observed settings and selects on both jobs' done
// channels, passing the corresponding job back for collection.
type paletteEvents struct {
	host       paletteHost
	executable string
	latest     desktopsettings.PaletteObservation
	queued     bool
	drained    chan struct{}
}

func (e *paletteEvents) replace(source []byte) (*paletteJob, error) {
	if e.drained != nil {
		return nil, desktopsettings.ErrPaletteRetired
	}
	return e.host.check(context.Background(), e.executable, source)
}

func (e *paletteEvents) publish(job *paletteJob) error {
	if err := e.host.finishCheck(job); err != nil {
		return err
	}
	e.queued = e.latest.Instance != ""
	return e.dispatch()
}

// The first successful publication also samples events received before
// the rule was ready. Invalid input invalidates any earlier observation.
func (e *paletteEvents) observe(s desktopsettings.Snapshot) error {
	if e.drained != nil {
		return desktopsettings.ErrPaletteRetired
	}
	next, err := desktopsettings.ObservePalette(s)
	if next == e.latest {
		return err
	}
	e.host.cancel(e.host.active)
	e.latest, e.queued = next, err == nil
	if err != nil {
		return err
	}
	return e.dispatch()
}

func (e *paletteEvents) dispatch() error {
	if !e.queued || e.host.active != nil || e.host.current.source == "" {
		return nil
	}
	s := e.latest
	_, err := e.host.start(context.Background(), e.executable, desktopsettings.Snapshot{
		Instance: s.Instance, Generation: s.Generation,
		Effective: values{"palette": s.Palette, "appearance": s.Appearance},
	})
	e.queued = false
	return err
}

func (e *paletteEvents) collect(job *paletteJob) (values, error) {
	request, err := e.host.collect(job)
	if e.queued && e.host.active == nil && (err == context.Canceled || err == context.DeadlineExceeded) {
		// A superseded job held the slot until the supervisor reaped it.
		return nil, e.dispatch()
	}
	return request, err
}

// shutdown detaches both slots immediately. Only completion signals cross
// to the waiter, which never touches the owner or forwards a late result.
func (e *paletteEvents) shutdown() <-chan struct{} {
	if e.drained != nil {
		return e.drained
	}
	done := make(chan struct{})
	var waits []<-chan struct{}
	for _, job := range []*paletteJob{e.host.active, e.host.checking} {
		if job != nil {
			job.stop()
			waits = append(waits, job.done)
		}
	}
	*e = paletteEvents{drained: done}
	go func() {
		for _, wait := range waits {
			<-wait
		}
		close(done)
	}()
	return done
}
