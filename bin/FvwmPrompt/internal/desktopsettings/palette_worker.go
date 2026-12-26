// Copyright (c) 2026 FVWM-X contributors
//
// This program is free software; you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation; either version 2, or any later version.
package desktopsettings

import (
	"encoding/json"
	"errors"
	"strconv"
)

// PaletteSourceLimit bounds the host-selected script separately from event data.
const PaletteSourceLimit = 4096

// PaletteMessageLimit bounds each event and reply, excluding script source.
const PaletteMessageLimit = 256

var (
	ErrPaletteBusy    = errors.New("palette callback already pending")
	ErrPaletteRetired = errors.New("palette callback no longer pending")
	ErrPaletteReply   = errors.New("invalid palette callback reply")
)

// PaletteWorker belongs to one serial host loop. Do not copy it after use.
// It grants validation only. It never executes a script or dispatches IPC.
type PaletteWorker struct {
	script, sequence uint64
	pending          *PaletteTicket
}

// PaletteTicket stays with the host continuation. Never find a pending
// callback by reading an ID from worker-controlled data.
type PaletteTicket struct {
	id, script           string
	provider, generation string
}

// Publish retires the old callback only after the owner has validated a
// replacement script. On failed validation the owner must leave it alone.
func (p *PaletteWorker) Publish() error {
	if p.script == ^uint64(0) {
		return errors.New("script generation exhausted")
	}
	p.script++
	p.sequence = 0
	p.pending = nil
	return nil
}

// Begin samples only the two non-sensitive enum values. Keep the target on
// the host so a reply cannot redirect a proposal to a newer settings owner.
func (p *PaletteWorker) Begin(s Snapshot) (*PaletteTicket, []byte, error) {
	if p.pending != nil {
		return nil, nil, ErrPaletteBusy
	}
	if p.script == 0 || p.sequence == ^uint64(0) {
		return nil, nil, errors.New("no available script generation")
	}
	if _, err := identity(s.Instance); err != nil {
		return nil, nil, err
	}
	if _, err := identity(s.Generation); err != nil {
		return nil, nil, err
	}
	ticket := &PaletteTicket{
		id:       strconv.FormatUint(p.sequence+1, 10),
		script:   strconv.FormatUint(p.script, 10),
		provider: s.Instance, generation: s.Generation,
	}
	event := Values{"version": 1, "event": "appearance", "id": ticket.id, "script": ticket.script}
	for _, key := range []string{"palette", "appearance"} {
		value, err := Value(key, s.Effective[key], false)
		if err != nil {
			return nil, nil, err
		}
		event[key] = value
	}
	data, err := json.Marshal(event)
	if err != nil || len(data) > PaletteMessageLimit {
		return nil, nil, errors.New("invalid palette event")
	}
	p.sequence++
	p.pending = ticket
	return ticket, data, nil
}

// Cancel retires delivery on timeout or teardown. The process owner is
// separately responsible for stopping and reaping the worker.
func (p *PaletteWorker) Cancel(ticket *PaletteTicket) bool {
	if ticket == nil || ticket != p.pending {
		return false
	}
	p.pending = nil
	return true
}

// Finish consumes one terminal reply, even on a protocol error. The caller
// bounds input before buffering and routes the returned request through the
// settings provider, which rechecks both identities at execution time.
func (p *PaletteWorker) Finish(ticket *PaletteTicket, data []byte) (Values, error) {
	if !p.Cancel(ticket) {
		return nil, ErrPaletteRetired
	}
	if len(data) > PaletteMessageLimit {
		return nil, ErrPaletteReply
	}
	decoded, err := DecodeJSON(data)
	reply, ok := decoded.(Values)
	if err != nil || !ok || len(reply) != 5 || reply["version"] != json.Number("1") ||
		reply["id"] != ticket.id || reply["script"] != ticket.script ||
		reply["action"] != "validate" {
		return nil, ErrPaletteReply
	}
	palette, err := Value("palette", reply["palette"], false)
	if err != nil {
		return nil, ErrPaletteReply
	}
	return Values{"operation": "validate", "provider": ticket.provider,
		"generation": ticket.generation, "values": Values{"palette": palette}}, nil
}
