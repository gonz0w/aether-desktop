// This program is free software under the GNU General Public License,
// version 2 or (at your option) any later version.

// Standalone Linux comparison. Build beside a copy of ../palette/palette.lua.
package main

import (
	_ "embed"
	"os"
	"runtime"

	lua "github.com/Shopify/go-lua"
)

//go:embed palette.lua
var workload string

func checkpoint(message string) {
	var ack [1]byte
	if n, err := os.Stdout.WriteString(message); err != nil || n != len(message) {
		os.Exit(1)
	}
	if n, err := os.Stdin.Read(ack[:]); err != nil || n != 1 || ack[0] != '\n' {
		os.Exit(1)
	}
}

func check(state *lua.State, mode, want string) {
	state.PushValue(1)
	state.PushString("grove")
	state.PushString(mode)
	if state.ProtectedCall(2, 1, 0) != nil || state.Top() != 2 || state.TypeOf(2) != lua.TypeString {
		os.Exit(1)
	}
	if value, ok := state.ToString(2); !ok || value != want {
		os.Exit(1)
	}
	state.Pop(1)
}

func main() {
	state := lua.NewState()
	if lua.LoadBuffer(state, workload, "palette", "t") != nil || state.Top() != 1 || !state.IsFunction(1) {
		os.Exit(1)
	}
	cases := [...]struct{ mode, want string }{{"dark", "ink"}, {"light", "dune"}, {"auto", "grove"}}
	check(state, "dark", "ink")
	checkpoint("ready\n")
	for i := 0; i < 10000; i++ {
		c := cases[i%len(cases)]
		check(state, c.mode, c.want)
	}
	checkpoint("done\n")
	runtime.KeepAlive(state)
}
