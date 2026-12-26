// Copyright (c) 2026 FVWM-X contributors
//
// This program is free software; you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation; either version 2, or any later version.

// Disposable evaluation worker for one fixed, non-sensitive palette callback.
package main

import (
	_ "embed"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"os"
	"strconv"
	"strings"
	"unicode/utf8"

	lua "github.com/Shopify/go-lua"
	"github.com/fvwmorg/FvwmPrompt/internal/desktopsettings"
)

//go:embed palette.lua
var workload string

func counter(value any) (string, bool) {
	text, ok := value.(string)
	if !ok || len(text) == 0 || len(text) > 20 {
		return "", false
	}
	number, err := strconv.ParseUint(text, 10, 64)
	return text, err == nil && number != 0 && strconv.FormatUint(number, 10) == text
}

const (
	sourceLimit      = 4096
	instructionLimit = 1000
	budgetExit       = 70
)

var errSource = errors.New("invalid worker source")

// compile leaves exactly one unexecuted chunk on a fresh worker state.
// These are byte limits for the fixed probe, not a VM heap allowance.
func compile(state *lua.State, source string) error {
	if len(source) == 0 || len(source) > sourceLimit || !utf8.ValidString(source) ||
		strings.IndexByte(source, 0) >= 0 || source[0] == 0x1b {
		return errSource
	}
	if err := lua.LoadBuffer(state, source, "palette", "t"); err != nil ||
		state.Top() != 1 || !state.IsFunction(1) {
		return errSource
	}
	return nil
}

func run(state *lua.State, source string) error {
	data, err := io.ReadAll(io.LimitReader(os.Stdin, desktopsettings.PaletteMessageLimit+1))
	if err != nil || len(data) > desktopsettings.PaletteMessageLimit {
		return errors.New("invalid worker event")
	}
	decoded, err := desktopsettings.DecodeJSON(data)
	event, ok := decoded.(desktopsettings.Values)
	if err != nil || !ok || len(event) != 6 || event["version"] != json.Number("1") || event["event"] != "appearance" {
		return errors.New("invalid worker event")
	}
	id, validID := counter(event["id"])
	script, validScript := counter(event["script"])
	palette, paletteErr := desktopsettings.Value("palette", event["palette"], false)
	appearance, appearanceErr := desktopsettings.Value("appearance", event["appearance"], false)
	if !validID || !validScript || paletteErr != nil || appearanceErr != nil {
		return errors.New("invalid worker event")
	}
	if err := compile(state, source); err != nil {
		return err
	}
	// The fixed callback receives only enum strings and no opened libraries.
	state.PushString(palette.(string))
	state.PushString(appearance.(string))
	// A Lua error can be caught by a protected call. This process owns
	// just one callback and no persistent resources. Stop before any
	// reply can be emitted and let the supervisor reap the worker.
	lua.SetDebugHook(state, func(*lua.State, lua.Debug) {
		os.Exit(budgetExit)
	}, lua.MaskCount, instructionLimit)
	err = state.ProtectedCall(2, 1, 0)
	lua.SetDebugHook(state, nil, 0, 0)
	if err != nil || state.Top() != 1 || state.TypeOf(1) != lua.TypeString {
		return errors.New("invalid worker result")
	}
	proposal, ok := state.ToString(1)
	if !ok {
		return errors.New("invalid worker result")
	}
	if _, err := desktopsettings.Value("palette", proposal, false); err != nil {
		return errors.New("invalid worker result")
	}
	reply, err := json.Marshal(desktopsettings.Values{"version": 1, "id": id,
		"script": script, "action": "validate", "palette": proposal})
	if err != nil || len(reply) > desktopsettings.PaletteMessageLimit {
		return errors.New("invalid worker reply")
	}
	written, err := os.Stdout.Write(reply)
	if err != nil || written != len(reply) {
		return errors.New("worker output failed")
	}
	return nil
}

func main() {
	if len(os.Args) != 1 {
		fmt.Fprintln(os.Stderr, "palette worker takes no arguments")
		os.Exit(1)
	}
	if run(lua.NewState(), workload) != nil {
		fmt.Fprintln(os.Stderr, "palette worker failed")
		os.Exit(1)
	}
}
