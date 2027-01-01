// SPDX-License-Identifier: GPL-2.0-or-later

package main

import (
	"aether/desktopstart"
	"aether/runtime"
	"strings"
	"testing"
)

func TestExchange(t *testing.T) {
	request := desktopstart.Request("status", "Aether")
	for _, tc := range []struct {
		wire   string
		waits  int
		failed bool
		code   int32
	}{
		{request, 3, false, 0},
		{"", 0, false, 65},
		{request[:len(request)-1], 0, false, 65},
		{request + "x", 0, false, 65},
		{desktopstart.Request("apps", ""), 0, false, 65},
		{desktopstart.Request("status", "Linux"), 0, false, 65},
		{strings.Repeat("x", 65), 0, false, 74},
		{request, 256, false, 74},
		{request, 0, true, 74},
	} {
		runtime.CommandInput, runtime.CommandOutput = tc.wire, ""
		runtime.CommandWaits, runtime.CommandYields = tc.waits, 0
		runtime.CommandFailed, runtime.Exits = tc.failed, 0
		main()
		want := ""
		if tc.code == 0 {
			want = desktopstart.AetherStatusReply
		}
		if runtime.Exits != 1 || runtime.Status != tc.code ||
			runtime.CommandOutput != want || runtime.CommandYields != tc.waits {
			t.Fatalf("%+v: status %d, output %q, yields %d", tc, runtime.Status,
				runtime.CommandOutput, runtime.CommandYields)
		}
	}
}

func TestRefusedReply(t *testing.T) {
	runtime.CommandOutput = ""
	runtime.CommandFailed = true
	if reply() != 74 || runtime.CommandOutput != "" {
		t.Fatal("refused output must fail")
	}
}
