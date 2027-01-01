// SPDX-License-Identifier: GPL-2.0-or-later

// One supervised byte-stream v1 worker. Only the stock Aether status
// operation can finish without file, clock or process services.
package main

import (
	"aether/desktopstart"
	"aether/runtime"
)

var input [64]byte
var output [len(desktopstart.AetherStatusReply)]byte

//go:nosplit
func exchange() int32 {
	used := 0
	// A short read is not EOF. Require a sealed producer even after an
	// exact match, so a delayed suffix cannot be silently discarded.
	for tries := 0; tries < 256 && used < len(input); tries++ {
		n := runtime.Receive(&input[used], int32(len(input)-used))
		if n == -11 {
			runtime.Yield()
			continue
		}
		if n < 0 || n > 4 || int(n) > len(input)-used {
			return 74
		}
		if n != 0 {
			used += int(n)
			continue
		}
		op, system := desktopstart.Recognize(input[:used])
		if op != "status" || system != "Aether" {
			return 65
		}
		return reply()
	}
	return 74
}

//go:nosplit
func reply() int32 {
	for i := 0; i < len(output); i++ {
		output[i] = desktopstart.AetherStatusReply[i]
	}
	// Retained output cannot be drained to restore capacity.
	for at := 0; at < len(output); {
		count := runtime.Send(&output[at], int32(len(output)-at))
		if count <= 0 || count > 16 || int(count) > len(output)-at {
			return 74
		}
		at += int(count)
	}
	return 0
}

//go:nosplit
func main() {
	runtime.Exit(exchange())
}
