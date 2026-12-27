// Copyright (c) 2026 FVWM-X contributors
//
// This program is free software; you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation; either version 2, or any later version.

package main

import (
	"bytes"
	"encoding/binary"
	"strings"
	"testing"

	"github.com/fvwmorg/FvwmPrompt/internal/desktopsettings"
)

func TestPaletteReplacementPreflight(t *testing.T) {
	const noLibraries = `if io or os or package or debug or load or collectgarbage then return "bad" end; return "ink"`
	const freshState = `seen = (seen or 0) + 1; if seen ~= 1 then return "bad" end; return "ink"`
	const prefix = "return 'grove' --"
	for _, tc := range []struct {
		name, source string
		accept       bool
	}{
		{"existing", workload, true},
		{"fresh-state", freshState, true},
		{"no-libraries", noLibraries, true},
		{"boundary", prefix + strings.Repeat("a", sourceLimit-len(prefix)), true},
		{"oversize", prefix + strings.Repeat("a", sourceLimit-len(prefix)+1), false},
		{"empty", "", false},
		{"syntax", "return (", false},
		{"binary", "\x1bLua", false},
		{"encoding", "--\xff\nreturn 'ink'", false},
		{"nul", "return 'ink' --\x00", false},
		{"embedded-nul", "return 'ink\\000bad'", false},
		{"large-result", "return '" + strings.Repeat("x", 300) + "'", false},
		{"wrong-type", "return 1", false},
		{"no-result", "local value = 1", false},
		{"invalid-palette", "return 'other'", false},
		{"runtime-error", "local f = nil; f()", false},
	} {
		t.Run(tc.name, func(t *testing.T) {
			var output bytes.Buffer
			err := dispatch([]string{"--preflight-v1"}, strings.NewReader(tc.source), &output)
			if (err == nil) != tc.accept || tc.accept && output.String() != "ready" || !tc.accept && output.Len() != 0 {
				t.Fatal("incorrect preflight result", err, output.String())
			}
		})
	}
}

func TestPalettePreflightChecksEveryChoice(t *testing.T) {
	registry := desktopsettings.Registry()
	for _, palette := range registry["palette"].Choices {
		for _, appearance := range registry["appearance"].Choices {
			t.Run(palette+"-"+appearance, func(t *testing.T) {
				source := `local palette, appearance = ...; if palette == "` + palette + `" and appearance == "` + appearance + `" then return "bad" end; return "ink"`
				var output bytes.Buffer
				if err := dispatch([]string{"--preflight-v1"}, strings.NewReader(source), &output); err == nil || output.Len() != 0 {
					t.Fatal("preflight skipped the rejected combination")
				}
			})
		}
	}
}

func replacementFrame(source, event string) []byte {
	data := make([]byte, 2+len(source)+len(event))
	binary.BigEndian.PutUint16(data[:2], uint16(len(source)))
	copy(data[2:], source)
	copy(data[2+len(source):], event)
	return data
}

func TestPaletteReplacementFrames(t *testing.T) {
	const event = `{"version":1,"event":"appearance","id":"18446744073709551615","script":"9007199254740993","palette":"grove","appearance":"dark"}`
	const reply = `{"action":"validate","id":"18446744073709551615","palette":"ink","script":"9007199254740993","version":1}`
	for _, tc := range []struct {
		name   string
		data   []byte
		accept bool
	}{
		{"valid", replacementFrame(workload, event), true},
		{"empty", nil, false},
		{"short-header", []byte{0}, false},
		{"zero-source", []byte{0, 0}, false},
		{"oversize-source", []byte{16, 1}, false},
		{"short-source", []byte{0, 4, 'x'}, false},
		{"missing-event", replacementFrame(workload, ""), false},
		{"extra-event", replacementFrame(workload, event+event), false},
		{"large-event", replacementFrame(workload, strings.Repeat(" ", desktopsettings.PaletteMessageLimit+1)), false},
		{"invalid-source", replacementFrame("return (", event), false},
		{"invalid-result", replacementFrame("return 'bad'", event), false},
		{"invalid-id", replacementFrame(workload, strings.Replace(event, "9007199254740993", "01", 1)), false},
	} {
		t.Run(tc.name, func(t *testing.T) {
			var output bytes.Buffer
			err := dispatch([]string{"--callback-v1"}, bytes.NewReader(tc.data), &output)
			if (err == nil) != tc.accept || tc.accept && output.String() != reply || !tc.accept && output.Len() != 0 {
				t.Fatal("incorrect callback result", err, output.String())
			}
		})
	}
	var output bytes.Buffer
	if err := dispatch(nil, strings.NewReader(event), &output); err != nil || output.String() != reply {
		t.Fatal("fixed mode changed", err, output.String())
	}
	for _, args := range [][]string{{"--other"}, {"--callback-v1", "extra"}} {
		output.Reset()
		if err := dispatch(args, strings.NewReader(event), &output); err == nil || output.Len() != 0 {
			t.Fatal("accepted unknown protocol", args)
		}
	}
}

func TestPaletteLanguageBranches(t *testing.T) {
	const event = `{"version":1,"event":"appearance","script":"1","id":"1","palette":"grove","appearance":"light"}`
	const reply = `{"action":"validate","id":"1","palette":"grove","script":"1","version":1}`
	for _, tc := range []struct {
		name, source string
		accept       bool
	}{
		{"table-growth", `local p=...; local t={}
			for i=1,64 do t[i]=p end
			return t[64]`, true},
		{"tail-varargs", `local function pick(n,...)
			if n==0 then return ... end
			return pick(n-1,...)
		end
		return pick(12,...)`, true},
		{"nested-error", `local function descend(n,...)
			if n==0 then local missing=nil; return missing+1 end
			local value=descend(n-1,...)
			return value
		end
		return descend(8,...)`, false},
	} {
		t.Run(tc.name, func(t *testing.T) {
			for _, src := range []string{tc.source, "local p=...; return p"} {
				var output bytes.Buffer
				err := dispatch([]string{"--callback-v1"}, bytes.NewReader(replacementFrame(src, event)), &output)
				if src == tc.source && !tc.accept {
					if err == nil || output.Len() != 0 {
						t.Fatal("failed rule produced output", err, output.String())
					}
				} else if err != nil || output.String() != reply {
					t.Fatal("unexpected callback", err, output.String())
				}
			}
		})
	}
}
