// Copyright (c) 2026 FVWM-X contributors
//
// This program is free software; you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation; either version 2, or any later version.

// Disposable evaluation worker for explicitly selected palette callbacks.
package main

import (
	_ "embed"
	"encoding/binary"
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
	sourceLimit      = desktopsettings.PaletteSourceLimit
	instructionLimit = 1000
	budgetExit       = 70
)

var errSource = errors.New("invalid worker source")

// compile leaves exactly one unexecuted chunk on a fresh worker state.
// The source byte bound is separate from VM allocation enforcement.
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
	if _, err := desktopsettings.Value("palette", proposal, false); err != nil {
		return "", errors.New("invalid worker result")
	}
	return proposal, nil
}

func writeReply(output io.Writer, data []byte) error {
	written, err := output.Write(data)
	if err != nil || written != len(data) {
		return errors.New("worker output failed")
	}
	return nil
}

func callback(input io.Reader, output io.Writer, state *lua.State, source string) error {
	data, err := io.ReadAll(io.LimitReader(input, desktopsettings.PaletteMessageLimit+1))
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
	proposal, err := evaluate(state, source, palette.(string), appearance.(string))
	if err != nil {
		return err
	}
	reply, err := json.Marshal(desktopsettings.Values{"version": 1, "id": id,
		"script": script, "action": "validate", "palette": proposal})
	if err != nil || len(reply) > desktopsettings.PaletteMessageLimit {
		return errors.New("invalid worker reply")
	}
	return writeReply(output, reply)
}

func run(state *lua.State, source string) error {
	return callback(os.Stdin, os.Stdout, state, source)
}

func preflight(source string) error {
	registry := desktopsettings.Registry()
	palettes := registry["palette"].Choices
	appearances := registry["appearance"].Choices
	if len(palettes) == 0 || len(appearances) == 0 || len(appearances) > 12 ||
		len(palettes) > 12/len(appearances) {
		return errors.New("invalid palette workload")
	}
	for _, palette := range palettes {
		for _, appearance := range appearances {
			if _, err := evaluate(lua.NewState(), source, palette, appearance); err != nil {
				return err
			}
		}
	}
	return nil
}

func dispatch(args []string, input io.Reader, output io.Writer) error {
	if len(args) == 0 {
		return callback(input, output, lua.NewState(), workload)
	}
	if len(args) != 1 {
		return errors.New("invalid worker protocol")
	}
	switch args[0] {
	case "--preflight-v1":
		data, err := io.ReadAll(io.LimitReader(input, sourceLimit+1))
		if err != nil || len(data) > sourceLimit {
			return errSource
		}
		if err := preflight(string(data)); err != nil {
			return err
		}
		return writeReply(output, []byte("ready"))
	case "--callback-v1":
		var header [2]byte
		if _, err := io.ReadFull(input, header[:]); err != nil {
			return errors.New("invalid callback frame")
		}
		length := int(binary.BigEndian.Uint16(header[:]))
		if length == 0 || length > sourceLimit {
			return errors.New("invalid callback frame")
		}
		source := make([]byte, length)
		if _, err := io.ReadFull(input, source); err != nil {
			return errors.New("invalid callback frame")
		}
		return callback(input, output, lua.NewState(), string(source))
	default:
		return errors.New("invalid worker protocol")
	}
}

func main() {
	if dispatch(os.Args[1:], os.Stdin, os.Stdout) != nil {
		fmt.Fprintln(os.Stderr, "palette worker failed")
		os.Exit(1)
	}
}
