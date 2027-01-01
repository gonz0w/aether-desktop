// Copyright (c) 2026 FVWM-X contributors
//
// This program is free software; you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation; either version 2, or any later version.

package desktopstart

import (
	"encoding/json"
	"testing"
)

func TestStartupWire(t *testing.T) {
	for _, pair := range [][2]string{{"apps", ""}, {"status", "Aether"}, {"status", "Linux"}} {
		op, system := pair[0], pair[1]
		fields := map[string]any{"version": 1, "operation": op}
		if system != "" {
			fields["system"] = system
		}
		wire, err := json.Marshal(fields)
		if err != nil || Request(op, system) != string(wire) {
			t.Fatal(pair, err)
		}
		if a, b := Recognize(wire); a != op || b != system {
			t.Fatal(a, b)
		}
		for i := range wire {
			if a, _ := Recognize(wire[:i]); a != "" {
				t.Fatal(i)
			}
			bad := append([]byte(nil), wire...)
			bad[i] ^= 1
			if a, _ := Recognize(bad); a != "" {
				t.Fatal(i)
			}
		}
		if a, _ := Recognize(append(wire, 0)); a != "" {
			t.Fatal("suffix")
		}
	}
	for _, pair := range [][2]string{{"apps", "Linux"}, {"status", ""}, {"status", "Other"}, {"power", "Aether"}} {
		if Request(pair[0], pair[1]) != "" {
			t.Fatal(pair)
		}
	}
}
