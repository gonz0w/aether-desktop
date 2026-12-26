// Copyright (c) 2026 FVWM-X contributors
//
// This program is free software; you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation; either version 2, or any later version.
package desktopcontroller

import (
	"context"
	"errors"
	"path/filepath"
	"time"

	"github.com/fvwmorg/FvwmPrompt/internal/desktopsettings"
)

// paletteHost is confined to the serial owner. A cancelled worker still
// occupies the slot until collect observes the supervisor's completion.
type paletteHost struct {
	policy desktopsettings.PaletteWorker
	active *paletteJob
}

type paletteJob struct {
	ticket *desktopsettings.PaletteTicket
	ctx    context.Context
	stop   context.CancelFunc
	done   chan struct{}
	result ioResult // published by closing done
}

// publish is called only after a replacement has passed validation.
func (h *paletteHost) publish() error {
	if err := h.policy.Publish(); err != nil {
		return err
	}
	if h.active != nil {
		h.active.stop()
	}
	return nil
}

// start accepts a trusted host-selected executable, never a script path.
// No arguments or environment are supplied by the event or the session.
func (h *paletteHost) start(parent context.Context, executable string, snapshot desktopsettings.Snapshot) (*paletteJob, error) {
	if h.active != nil {
		return nil, desktopsettings.ErrPaletteBusy
	}
	if err := parent.Err(); err != nil {
		return nil, err
	}
	if !filepath.IsAbs(executable) {
		return nil, errors.New("palette worker requires an absolute path")
	}
	ticket, event, err := h.policy.Begin(snapshot)
	if err != nil {
		return nil, err
	}
	const limit = 2 * time.Second
	ctx, stop := context.WithTimeout(parent, limit)
	job := &paletteJob{ticket: ticket, ctx: ctx, stop: stop, done: make(chan struct{})}
	h.active = job
	go func() {
		defer close(job.done)
		job.result.data, job.result.err = childWithEnv(ctx, []string{executable}, event,
			desktopsettings.PaletteMessageLimit, limit, []string{})
	}()
	return job, nil
}

func (h *paletteHost) cancel(job *paletteJob) bool {
	if job == nil || h.active != job || !h.policy.Cancel(job.ticket) {
		return false
	}
	job.stop()
	return true
}

// collect never waits on a pipe or a process. The caller selects on done
// and drains cancelled jobs too, including on shutdown. Check cancellation
// again even if the worker managed to return a valid reply first.
func (h *paletteHost) collect(job *paletteJob) (values, error) {
	if job == nil || h.active != job {
		return nil, desktopsettings.ErrPaletteRetired
	}
	select {
	case <-job.done:
	default:
		return nil, desktopsettings.ErrPaletteBusy
	}
	h.active = nil
	defer job.stop()
	if err := job.ctx.Err(); err != nil {
		h.policy.Cancel(job.ticket)
		return nil, err
	}
	if job.result.err != nil {
		h.policy.Cancel(job.ticket)
		return nil, job.result.err
	}
	return h.policy.Finish(job.ticket, job.result.data)
}
