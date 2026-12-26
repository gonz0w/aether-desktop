//go:build !officiallua

// Copyright (c) 2026 FVWM-X contributors
//
// This program is free software; you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation; either version 2, or any later version.

package main

import (
	"errors"
	"os"

	lua "github.com/Shopify/go-lua"
)

func newEngine() engine {
	state := lua.NewState()
	return func(source, palette, appearance string) (string, error) {
		return evaluate(state, source, palette, appearance)
	}
}

// compile leaves exactly one unexecuted chunk on a fresh worker state.
// The source byte bound is separate from VM allocation enforcement.
func compile(state *lua.State, source string) error {
	if !validSource(source) {
		return errSource
	}
	if err := lua.LoadBuffer(state, source, "palette", "t"); err != nil ||
		state.Top() != 1 || !state.IsFunction(1) {
		return errSource
	}
	return nil
}

func evaluate(state *lua.State, source, palette, appearance string) (string, error) {
	if err := compile(state, source); err != nil {
		return "", err
	}
	// Disposable callbacks receive only enum strings and no opened libraries.
	state.PushString(palette)
	state.PushString(appearance)
	// A Lua error can be caught by a protected call. Stop the process
	// before any reply on exhaustion so nested recovery cannot turn
	// the budget stop into a successful proposal.
	lua.SetDebugHook(state, func(*lua.State, lua.Debug) {
		os.Exit(budgetExit)
	}, lua.MaskCount, instructionLimit)
	err := state.ProtectedCall(2, 1, 0)
	lua.SetDebugHook(state, nil, 0, 0)
	if err != nil || state.Top() != 1 || state.TypeOf(1) != lua.TypeString {
		return "", errors.New("invalid worker result")
	}
	proposal, ok := state.ToString(1)
	if !ok {
		return "", errors.New("invalid worker result")
	}
	return proposal, nil
}
