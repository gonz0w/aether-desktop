// Copyright (c) 2026 FVWM-X contributors
//
// This program is free software; you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation; either version 2, or any later version.

package main

import (
	"bytes"
	"context"
	"encoding/binary"
	"errors"
	"os"
	"os/exec"
	"strings"
	"testing"
	"time"

	lua "github.com/Shopify/go-lua"
	"github.com/fvwmorg/FvwmPrompt/internal/desktopsettings"
)

func TestCompileOnly(t *testing.T) {
	const marker = "ran = true; return 'ink' --"
	exact := marker + strings.Repeat("a", sourceLimit-len(marker))
	for _, tc := range []struct {
		name, source string
		accept       bool
	}{
		{"boundary", exact, true},
		{"oversize", exact + "a", false},
		{"empty", "", false},
		{"binary", "\x1bLua", false},
		{"nul", marker + "\x00", false},
		{"encoding", marker + "\xff", false},
		{"unfinished", "return (", false},
		{"nested", "return " + strings.Repeat("(", 256) + "1" + strings.Repeat(")", 256), false},
		{"locals", strings.Repeat("local v=1; ", 220), false},
		{"literal", "return '" + strings.Repeat("a", sourceLimit-9) + "'", true},
	} {
		t.Run(tc.name, func(t *testing.T) {
			s := lua.NewState()
			err := compile(s, tc.source)
			if !tc.accept {
				if !errors.Is(err, errSource) {
					t.Fatal("source was not refused", err)
				}
				return
			}
			if err != nil || s.Top() != 1 || !s.IsFunction(1) {
				t.Fatal("expected an unexecuted chunk", err)
			}
			s.Global("ran")
			if !s.IsNil(-1) {
				t.Fatal("compiling ran the chunk")
			}
		})
	}
}

const loop = "local function work() local n=0; for i=1,10000 do n=n+i end end; "

// Only the test binary opens base, to exercise nested error handling.
// Environment selects a fixed case, never Lua source.
func TestBudgetPeer(t *testing.T) {
	mode := os.Getenv("PALETTE_BUDGET_CASE")
	if mode == "" {
		return
	}
	state := lua.NewState()
	var source string
	switch mode {
	case "normal":
		source = workload
	case "direct":
		source = loop + "work(); return 'ink'"
	case "ordinary-error":
		source = "local f=nil; f()"
	default:
		lua.Require(state, "_G", lua.BaseOpen, true)
		state.Pop(1)
		switch mode {
		case "recover":
			source = `local ok = pcall(function() error("ordinary") end)
                if not ok then return "ink" end`
		case "pcall":
			source = loop + "pcall(work); return 'ink'"
		case "handler":
			source = loop + "xpcall(work, function() return 'handled' end); return 'ink'"
		case "repeat":
			source = loop + "for i=1,4 do pcall(work) end; return 'ink'"
		case "cumulative":
			source = `local function step() local n=0; for i=1,50 do n=n+i end end
                for i=1,50 do pcall(step) end; return "ink"`
		default:
			t.Fatal("unknown fixture")
		}
	}
	if run(state, source) != nil {
		os.Exit(1)
	}
	os.Exit(0)
}

func TestDisposableBudget(t *testing.T) {
	exe, err := os.Executable()
	if err != nil {
		t.Fatal(err)
	}
	const event = `{"version":1,"event":"appearance","script":"2","id":"9007199254740993","palette":"slate","appearance":"dark"}`
	const reply = `{"action":"validate","id":"9007199254740993","palette":"ink","script":"2","version":1}`
	for _, tc := range []struct {
		name   string
		status int
	}{
		{"ordinary-error", 1}, {"recover", 0}, {"direct", budgetExit},
		{"pcall", budgetExit}, {"handler", budgetExit}, {"repeat", budgetExit},
		{"cumulative", budgetExit}, {"normal", 0},
	} {
		t.Run(tc.name, func(t *testing.T) {
			ctx, cancel := context.WithTimeout(context.Background(), 3*time.Second)
			defer cancel()
			cmd := exec.CommandContext(ctx, exe, "-test.run=^TestBudgetPeer$")
			cmd.Env = []string{"PALETTE_BUDGET_CASE=" + tc.name}
			cmd.Stdin = strings.NewReader(event)
			var stdout, stderr bytes.Buffer
			cmd.Stdout, cmd.Stderr = &stdout, &stderr
			err := cmd.Run()
			if ctx.Err() != nil || cmd.ProcessState == nil || cmd.ProcessState.ExitCode() != tc.status || stderr.Len() != 0 {
				t.Fatalf("want status %d, got %v: %s", tc.status, err, stderr.String())
			}
			if tc.status == 0 && stdout.String() != reply || tc.status != 0 && stdout.Len() != 0 {
				t.Fatalf("unexpected worker output %q", stdout.String())
			}
		})
	}
}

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
