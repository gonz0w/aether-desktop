// Copyright (c) 2026 FVWM-X contributors
//
// This program is free software; you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation; either version 2, or any later version.
package desktopcontroller

import (
	"fmt"
	"maps"

	"github.com/fvwmorg/FvwmPrompt/internal/desktopsettings"
)

// MAX_MODULE_INPUT_TEXT_LEN in libs/defaults.h includes the command prefix.
// A single oversized command disconnects the producer and loses later replies.
const settingsEchoLimit = 1000

func settingsEchoRow(prefix, key string, row values) (string, error) {
	header := prefix + key + " "
	encode := func(v values) (string, error) {
		data, err := encodeProviderReply(v)
		return header + string(data), err
	}
	command, err := encode(row)
	if err != nil || len(command) <= settingsEchoLimit {
		return command, err
	}

	// Component roles repeat the entire desktop's resolved fonts and
	// metrics. Prefer keeping the individual setting's own resolution.
	if _, ok := row["component_roles"]; ok {
		local := maps.Clone(row)
		delete(local, "component_roles")
		local["brief"] = true
		command, err = encode(local)
		if err != nil || len(command) <= settingsEchoLimit {
			return command, err
		}
	}

	// Worst-case escaped font values can leave no space for ancillary
	// diagnostics. Keep the documented standalone fields without eliding
	// any value. The typed settings query carries the full observation.
	basic := values{"brief": true}
	for _, field := range []string{
		"type", "default", "choices", "minimum", "maximum", "description",
		"group", "owner", "preview", "native_preview", "saved", "effective",
		"source", "application", "generation", "persistence_error",
	} {
		if value, ok := row[field]; ok {
			basic[field] = value
		}
	}
	command, err = encode(basic)
	if err != nil {
		return "", err
	}
	if len(command) > settingsEchoLimit {
		return "", fmt.Errorf("Settings reply for %s exceeds the module command limit", key)
	}
	return command, nil
}

func (d *Controller) echoSettings(token, scope string) error {
	rows, err := d.query(scope, nil, nil)
	if err != nil {
		return err
	}
	keys, err := desktopsettings.Scope(scope)
	if err != nil {
		return err
	}
	// '-' disables FVWM variable expansion in literal JSON values.
	prefix := "-Echo desktop-settings-" + token + " "
	commands := make([]string, 0, len(keys))
	for _, key := range keys {
		command, err := settingsEchoRow(prefix, key, rows[key].(values))
		if err != nil {
			return err
		}
		commands = append(commands, command)
	}
	for _, command := range commands {
		d.emit(command)
	}
	d.emit(prefix + "done")
	return d.fatal
}
