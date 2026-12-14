// Copyright (c) 2026 FVWM-X contributors
//
// This program is free software; you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation; either version 2, or any later version.
package desktopcontroller

import (
	"encoding/json"
	"reflect"
	"strings"
	"testing"

	"github.com/fvwmorg/FvwmPrompt/internal/desktopsettings"
)

func checkSettingsEcho(t *testing.T, d *Controller, commands *[]string, scope string) {
	t.Helper()
	token := strings.Repeat("a-0_", 16)
	prefix := "-Echo desktop-settings-" + token + " "
	keys, err := desktopsettings.Scope(scope)
	if err != nil {
		t.Fatal(err)
	}
	want, err := d.query(scope, nil, nil)
	if err != nil {
		t.Fatal(err)
	}
	*commands = nil
	if err := d.handle("query-settings", token+" "+scope); err != nil {
		t.Fatal(err)
	}
	if len(*commands) != len(keys)+1 || (*commands)[len(keys)] != prefix+"done" {
		t.Fatal("missing or extra settings records", scope, len(*commands))
	}
	for i, key := range keys {
		cmd := (*commands)[i]
		data, ok := strings.CutPrefix(cmd, prefix+key+" ")
		if !ok || len(cmd) > 1000 || strings.ContainsAny(cmd, "\x00\r\n") {
			t.Fatal("invalid settings command or order", key, len(cmd))
		}
		var got, full values
		raw, err := json.Marshal(want[key])
		if err != nil || json.Unmarshal(raw, &full) != nil || json.Unmarshal([]byte(data), &got) != nil {
			t.Fatal("invalid setting JSON", key)
		}
		if got["brief"] != true {
			if !reflect.DeepEqual(got, full) {
				t.Fatal("unmarked metadata loss", key)
			}
			continue
		}
		for _, name := range []string{"type", "default", "choices", "minimum", "maximum",
			"description", "group", "owner", "preview", "native_preview", "saved", "effective",
			"source", "application", "generation", "persistence_error"} {
			a, exists := full[name]
			b, present := got[name]
			if exists != present || !reflect.DeepEqual(a, b) {
				t.Fatal("standalone field changed", key, name)
			}
		}
		for name, value := range got {
			if name != "brief" && !reflect.DeepEqual(value, full[name]) {
				t.Fatal("unexpected metadata", key, name)
			}
		}
	}
}

func TestSettingsEchoScopesAndLiteralValues(t *testing.T) {
	d, commands := fixture(t)
	d.effective["application_font"] = "$[desk] <&> " + strings.Repeat("é", 40)
	d.overrides["application_font"] = d.effective["application_font"]
	for _, scope := range []string{"all", "group:desktop", "application_font", "group:tray"} {
		checkSettingsEcho(t, d, commands, scope)
	}
	*commands = nil
	if d.handle("query-settings", strings.Repeat("x", 65)+" all") == nil || len(*commands) != 0 {
		t.Fatal("invalid token admitted")
	}
}

func TestSettingsEchoFailsBeforePublishingAnyRows(t *testing.T) {
	d, commands := fixture(t)
	// A future, unexpectedly large diagnostic must not strand a partial
	// reply. The first palette row fits, later rows exceed the budget.
	d.persistenceError = strings.Repeat("e", 505)
	d.saved["application_font"] = strings.Repeat(`"`, 128)
	d.effective["application_font"] = d.saved["application_font"]
	*commands = nil
	if err := d.handle("query-settings", "jobs palette"); err != nil || len(*commands) != 2 {
		t.Fatal("expected a valid first row", err)
	}
	*commands = nil
	if d.handle("query-settings", "jobs all") == nil || len(*commands) != 0 {
		t.Fatal("partial or oversized reply", len(*commands))
	}
}
