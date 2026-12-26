//go:build !officiallua

// Copyright (c) 2026 FVWM-X contributors
//
// This program is free software; you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation; either version 2, or any later version.

package main

import (
	"bytes"
	"context"
	"errors"
	"os"
	"os/exec"
	"strings"
	"testing"
	"time"

	lua "github.com/Shopify/go-lua"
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
	eval := func(source, palette, appearance string) (string, error) {
		return evaluate(state, source, palette, appearance)
	}
	if callback(os.Stdin, os.Stdout, eval, source) != nil {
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
