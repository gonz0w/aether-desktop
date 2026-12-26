// Copyright (c) 2026 FVWM-X contributors
//
// This program is free software; you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation; either version 2, or any later version.
package desktopsettings

import (
	"encoding/json"
	"reflect"
	"strings"
	"testing"
)

func paletteSnapshot() Snapshot {
	return Snapshot{Instance: strings.Repeat("a", 32), Generation: strings.Repeat("b", 32),
		Effective: Values{"palette": "slate", "appearance": "dark", "private": "hidden"}}
}

const validProposal = `{"version":1,"id":"1","script":"1","action":"validate","palette":"ink"}`

func TestPaletteWorkerProjection(t *testing.T) {
	var p PaletteWorker
	s := paletteSnapshot()
	if ticket, data, err := p.Begin(s); err == nil || ticket != nil || data != nil {
		t.Fatal("unpublished script")
	}
	if err := p.Publish(); err != nil {
		t.Fatal(err)
	}
	for _, bad := range []Snapshot{
		{Instance: "bad", Generation: s.Generation, Effective: s.Effective},
		{Instance: s.Instance, Generation: strings.ToUpper(s.Generation), Effective: s.Effective},
		{Instance: s.Instance, Generation: s.Generation},
		{Instance: s.Instance, Generation: s.Generation, Effective: Values{"palette": "ink", "appearance": "invalid"}},
	} {
		if token, data, err := p.Begin(bad); err == nil || token != nil || data != nil {
			t.Fatal("accepted invalid snapshot")
		}
	}
	token, data, err := p.Begin(s)
	if err != nil {
		t.Fatal(err)
	}
	got, err := DecodeJSON(data)
	want := Values{"version": json.Number("1"), "event": "appearance", "id": "1", "script": "1",
		"palette": "slate", "appearance": "dark"}
	if err != nil || !reflect.DeepEqual(got, want) || len(data) > PaletteMessageLimit {
		t.Fatal(string(data), err)
	}
	s.Effective["palette"] = "grove"
	if _, _, err := p.Begin(s); err != ErrPaletteBusy {
		t.Fatal(err)
	}
	if p.Cancel(nil) || p.Cancel(&PaletteTicket{}) {
		t.Fatal("foreign cancellation")
	}
	request, err := p.Finish(token, []byte(validProposal))
	want = Values{"operation": "validate", "provider": s.Instance, "generation": s.Generation, "values": Values{"palette": "ink"}}
	if err != nil || !reflect.DeepEqual(request, want) {
		t.Fatal(request, err)
	}
	if _, err := p.Finish(token, []byte(validProposal)); err != ErrPaletteRetired {
		t.Fatal("duplicate delivery")
	}
}

func TestPaletteWorkerStrictTerminalReply(t *testing.T) {
	replace := func(old, new string) string { return strings.Replace(validProposal, old, new, 1) }
	for _, bad := range []string{
		"", "null", "[]", validProposal + "{}", validProposal + "\xff",
		replace(`"id":"1"`, `"id":1`), replace(`"id":"1"`, `"id":"2"`),
		replace(`"script":"1"`, `"script":"2"`), replace(`"version":1`, `"version":1.0`),
		replace(`"action"`, `"Action"`), replace("validate", "set"),
		replace(`"ink"`, `["ink"]`), replace("ink", "unknown"), replace("ink", `ink\u0000`),
		replace(`"palette"`, `"other"`), replace(`"palette"`, `"p\u0061lette":"dune","palette"`),
		replace("}", `,"provider":"override"}`), replace("}", `,"command":"Quit"}`),
		validProposal + strings.Repeat(" ", PaletteMessageLimit-len(validProposal)+1),
	} {
		var p PaletteWorker
		if err := p.Publish(); err != nil {
			t.Fatal(err)
		}
		token, _, err := p.Begin(paletteSnapshot())
		if err != nil {
			t.Fatal(err)
		}
		if request, err := p.Finish(token, []byte(bad)); request != nil || err != ErrPaletteReply {
			t.Fatalf("accepted %q: %v %v", bad, request, err)
		}
		if p.Cancel(token) {
			t.Fatal("malformed reply left pending work")
		}
	}
}

func TestPaletteWorkerRetirement(t *testing.T) {
	var p PaletteWorker
	if err := p.Publish(); err != nil {
		t.Fatal(err)
	}
	begin := func() *PaletteTicket {
		token, _, err := p.Begin(paletteSnapshot())
		if err != nil {
			t.Fatal(err)
		}
		return token
	}
	first := begin()
	if !p.Cancel(first) || p.Cancel(first) {
		t.Fatal("cancel must retire once")
	}
	second := begin()
	if second.id == first.id {
		t.Fatal("reused cancelled ID")
	}
	if err := p.Publish(); err != nil {
		t.Fatal(err)
	}
	third := begin()
	valid := strings.Replace(validProposal, `"script":"1"`, `"script":"2"`, 1)
	for _, old := range []*PaletteTicket{nil, first, second} {
		if p.Cancel(old) {
			t.Fatal("cancelled newer callback")
		}
		if _, err := p.Finish(old, []byte(valid)); err != ErrPaletteRetired {
			t.Fatal("misrouted late delivery")
		}
	}
	if _, err := p.Finish(third, []byte(valid+strings.Repeat(" ", PaletteMessageLimit-len(valid)))); err != nil {
		t.Fatal(err)
	}
}

func TestPaletteWorkerNoWrap(t *testing.T) {
	p := PaletteWorker{script: ^uint64(0), sequence: ^uint64(0) - 1}
	ticket, data, err := p.Begin(paletteSnapshot())
	if err != nil || strings.Count(string(data), `"18446744073709551615"`) != 2 {
		t.Fatal(string(data), err)
	}
	if p.Publish() == nil || !p.Cancel(ticket) {
		t.Fatal("failed replacement lost current callback")
	}
	if _, _, err := p.Begin(paletteSnapshot()); err == nil {
		t.Fatal("request ID wrapped")
	}
}
