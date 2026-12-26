// Copyright (c) 2026 FVWM-X contributors
//
// This program is free software; you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation; either version 2, or any later version.
package desktopcontroller

import (
	"bytes"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"os"
	"strings"
	"testing"

	"github.com/fvwmorg/FvwmPrompt/internal/desktopsettings"
)

func paletteWorkerIPC(t *testing.T, d *Controller, commands *[]string, request values) values {
	t.Helper()
	data, err := json.Marshal(request)
	if err != nil {
		t.Fatal(err)
	}
	*commands = nil
	d.ipc("50-1 0123456789abcdef " + hex.EncodeToString(data))
	prefix := "SendToModule FvwmMFL MFL_SETTINGS_1 50-1 0123456789abcdef"
	if len(*commands) < 2 {
		t.Fatal("missing provider reply", *commands)
	}
	var encoded []byte
	for i, command := range *commands {
		if i == len(*commands)-1 {
			if command != fmt.Sprintf("%s end %d", prefix, i) {
				t.Fatal("unexpected reply terminator", command)
			}
			continue
		}
		part := fmt.Sprintf("%s part %d ", prefix, i)
		if !strings.HasPrefix(command, part) {
			t.Fatal("unrelated command", command)
		}
		payload, err := hex.DecodeString(strings.TrimPrefix(command, part))
		if err != nil || len(payload) == 0 || len(payload) > 256 {
			t.Fatal("invalid reply part", command, err)
		}
		encoded = append(encoded, payload...)
	}
	decoded, err := desktopsettings.DecodeJSON(encoded)
	response, ok := decoded.(values)
	if err != nil || !ok {
		t.Fatal("invalid provider reply", err)
	}
	return response
}

func TestPaletteWorkerSettingsIPC(t *testing.T) {
	for _, stale := range []bool{false, true} {
		t.Run(fmt.Sprint("stale-", stale), func(t *testing.T) {
			d, commands := fixture(t)
			d.ready = true
			var worker desktopsettings.PaletteWorker
			if err := worker.Publish(); err != nil {
				t.Fatal(err)
			}
			ticket, event, err := worker.Begin(desktopsettings.Snapshot{Instance: d.instance, Generation: d.generation, Effective: d.effective})
			if err != nil {
				t.Fatal(err)
			}
			var message struct {
				ID     string `json:"id"`
				Script string `json:"script"`
			}
			if err := json.Unmarshal(event, &message); err != nil || message.ID == "" || message.Script == "" {
				t.Fatal("invalid worker event", string(event), err)
			}
			reply, err := json.Marshal(values{"version": 1, "id": message.ID, "script": message.Script, "action": "validate", "palette": "ink"})
			if err != nil {
				t.Fatal(err)
			}
			if stale {
				d.generation = newID(16)
			}
			before, err := json.Marshal(d.snapshot(nil, nil))
			if err != nil {
				t.Fatal(err)
			}
			stored, readErr := os.ReadFile(d.statePath)
			if readErr != nil && !os.IsNotExist(readErr) {
				t.Fatal(readErr)
			}
			request, err := worker.Finish(ticket, reply)
			if err != nil {
				t.Fatal(err)
			}
			response := paletteWorkerIPC(t, d, commands, request)
			if stale {
				if code(response) != "stale_generation" {
					t.Fatal("stale proposal retargeted", response)
				}
			} else {
				result, ok := response["result"].(values)
				if !ok || result["state"] != "validated" || result["operation"] != "validate" || result["persistence"] != "not-attempted" || result["application"] != "not-submitted" {
					t.Fatal("proposal bypassed validation", response)
				}
				rows, ok := result["settings"].(values)
				if !ok {
					t.Fatal("missing settings", result)
				}
				row, ok := rows["palette"].(values)
				if !ok {
					t.Fatal("missing palette", rows)
				}
				palette := reconstructedPublicSetting(result, row)
				if palette["saved"] != "ink" || palette["effective"] != "ink" {
					t.Fatal("proposal was not validated", palette)
				}
			}
			after, err := json.Marshal(d.snapshot(nil, nil))
			if err != nil || !bytes.Equal(before, after) || len(d.queue) != 0 || len(d.operations) != 0 {
				t.Fatal("validation changed state or queued work", err)
			}
			current, err := os.ReadFile(d.statePath)
			if !bytes.Equal(stored, current) || os.IsNotExist(err) != os.IsNotExist(readErr) || err != nil && !os.IsNotExist(err) {
				t.Fatal("validation changed persisted settings", err)
			}
		})
	}
}
