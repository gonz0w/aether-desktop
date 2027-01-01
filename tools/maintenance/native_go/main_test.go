// SPDX-License-Identifier: GPL-2.0-or-later

package main

import (
	"aether/runtime"
	"testing"
)

func TestExchange(t *testing.T) {
	if !exchange("apps", "") || !exchange("status", "Aether") ||
		exchange("power", "Aether") || exchange("status", "unknown") {
		t.Fatal("unexpected operation dispatch")
	}
	for _, n := range []int32{15, 14, 0, -11} {
		runtime.Result = n
		runtime.Exits, runtime.Writes = 0, 0
		main()
		want := int32(74)
		if n == 15 {
			want = 0
		}
		if runtime.Status != want || runtime.Exits != 1 || runtime.Writes != 1 ||
			runtime.Payload != "Slate Go codec\n" {
			t.Fatalf("write %d: unexpected result", n)
		}
	}
}
