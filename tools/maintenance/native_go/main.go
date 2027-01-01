// SPDX-License-Identifier: GPL-2.0-or-later

// The ordinary Aether profile provides retained stdout and exit only.
// Keep the request buffer local to this single-threaded startup exercise.
package main

import (
	"aether/desktopstart"
	"aether/runtime"
)

var packet [64]byte
var output [16]byte

//go:nosplit
func exchange(operation, system string) bool {
	wire := desktopstart.Request(operation, system)
	if len(wire) == 0 || len(wire) > len(packet) {
		return false
	}
	for i := 0; i < len(wire); i++ {
		packet[i] = wire[i]
	}
	// A short read or damaged frame must not dispatch either operation.
	if truncated, _ := desktopstart.Recognize(packet[:len(wire)-1]); truncated != "" {
		return false
	}
	got, platform := desktopstart.Recognize(packet[:len(wire)])
	packet[0] = 0
	damaged, _ := desktopstart.Recognize(packet[:len(wire)])
	return got == operation && platform == system && damaged == ""
}

//go:nosplit
func main() {
	if !exchange("apps", "") || !exchange("status", "Aether") {
		runtime.Exit(65)
		return
	}
	const message = "Slate Go codec\n"
	for i := 0; i < len(message); i++ {
		output[i] = message[i]
	}
	if runtime.Write(&output, int32(len(message))) != int32(len(message)) {
		runtime.Exit(74)
		return
	}
	runtime.Exit(0)
}
