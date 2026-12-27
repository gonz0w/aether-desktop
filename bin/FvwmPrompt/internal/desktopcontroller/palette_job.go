// Copyright (c) 2026 FVWM-X contributors
//
// This program is free software; you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation; either version 2, or any later version.
package desktopcontroller

import (
	"context"
	"encoding/binary"
	"errors"
	"path/filepath"
	"time"

	"github.com/fvwmorg/FvwmPrompt/internal/desktopsettings"
)

// paletteHost is confined to the serial owner. A cancelled worker still
// occupies the slot until collect observes the supervisor's completion.
type paletteHost struct {
	policy   desktopsettings.PaletteWorker
	active   *paletteJob
	checking *paletteJob
	current  paletteRule
}

// A source snapshot is never reopened by name after its check.
type paletteRule struct {
	executable, source string
}

type paletteJob struct {
	candidate paletteRule // only set during a replacement check
	ticket    *desktopsettings.PaletteTicket
	ctx       context.Context
	stop      context.CancelFunc
	done      chan struct{}
	result    ioResult // published by closing done
}

// publish selects the fixed rule embedded in the test worker.
func (h *paletteHost) publish() error {
	if h.checking != nil {
		return desktopsettings.ErrPaletteBusy
	}
	return h.activate(paletteRule{})
}

func (h *paletteHost) activate(rule paletteRule) error {
	if err := h.policy.Publish(); err != nil {
		return err
	}
	h.current = rule
	if h.active != nil {
		h.active.stop()
	}
	return nil
}

// check runs a trusted, explicitly selected rule against synthetic inputs.
// It is executable configuration, never part of data-only settings validation.
// One check may run beside the previous generation's callback.
func (h *paletteHost) check(parent context.Context, executable string, source []byte) (*paletteJob, error) {
	if h.checking != nil {
		return nil, desktopsettings.ErrPaletteBusy
	}
	if err := parent.Err(); err != nil {
		return nil, err
	}
	if !filepath.IsAbs(executable) || len(source) == 0 || len(source) > desktopsettings.PaletteSourceLimit {
		return nil, errors.New("invalid palette replacement")
	}
	rule := paletteRule{executable: executable, source: string(source)}
	job := launchPalette(parent, []string{executable, "--preflight-v1"}, []byte(rule.source), len("ready"))
	job.candidate = rule
	h.checking = job
	return job, nil
}

// finishCheck publishes only a complete, successful result. Cancelling
// the check's context before collection also discards a queued success.
func (h *paletteHost) finishCheck(job *paletteJob) error {
	if job == nil || job != h.checking {
		return desktopsettings.ErrPaletteRetired
	}
	select {
	case <-job.done:
	default:
		return desktopsettings.ErrPaletteBusy
	}
	h.checking = nil
	defer job.stop()
	if err := job.ctx.Err(); err != nil {
		return err
	}
	if job.result.err != nil {
		return job.result.err
	}
	if string(job.result.data) != "ready" {
		return errors.New("invalid palette preflight reply")
	}
	return h.activate(job.candidate)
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
	if !filepath.IsAbs(executable) || (h.current.source != "" && h.current.executable != executable) {
		return nil, errors.New("invalid palette worker path")
	}
	ticket, event, err := h.policy.Begin(snapshot)
	if err != nil {
		return nil, err
	}
	argv := []string{executable}
	if source := h.current.source; source != "" {
		argv = append(argv, "--callback-v1")
		// One bounded source frame followed by the original EOF event.
		input := binary.BigEndian.AppendUint16(nil, uint16(len(source)))
		input = append(input, source...)
		event = append(input, event...)
	}
	job := launchPalette(parent, argv, event, desktopsettings.PaletteMessageLimit)
	job.ticket = ticket
	h.active = job
	return job, nil
}

func launchPalette(parent context.Context, argv []string, input []byte, replyLimit int) *paletteJob {
	const limit = 2 * time.Second
	ctx, stop := context.WithTimeout(parent, limit)
	job := &paletteJob{ctx: ctx, stop: stop, done: make(chan struct{})}
	go func() {
		defer close(job.done)
		job.result.data, job.result.err = childWithEnv(ctx, argv, input, replyLimit, limit, []string{})
	}()
	return job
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
