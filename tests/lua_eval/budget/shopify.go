// This program is free software under the GNU General Public License,
// version 2 or (at your option) any later version.

// Probe only the embedded, finite workload in a disposable Linux process.
package main

import (
	_ "embed"
	"fmt"
	"os"

	lua "github.com/Shopify/go-lua"
)

//go:embed budget.lua
var workload string

func pause(phase string) {
	fmt.Println(phase)
	var ack [1]byte
	if n, err := os.Stdin.Read(ack[:]); n != 1 || err != nil || ack[0] != '\n' {
		panic("missing supervisor")
	}
}

func call(l *lua.State, mode string) error {
	l.SetTop(1)
	l.PushValue(1)
	l.PushString(mode)
	return l.ProtectedCall(1, 1, 0)
}

func checkRecovery(l *lua.State) {
	if call(l, "recover") != nil || l.Top() != 2 || l.TypeOf(2) != lua.TypeString {
		panic("recovery failed")
	}
	if value, ok := l.ToString(2); !ok || value != "9007199254740993" {
		panic("wrong identity")
	}
}

func main() {
	l := lua.NewState()
	if err := lua.LoadBuffer(l, workload, "budget", "t"); err != nil {
		panic(err)
	}
	pause("ready")
	const stop = "instruction budget"
	hits := 0
	lua.SetDebugHook(l, func(s *lua.State, _ lua.Debug) {
		hits++
		s.PushString(stop)
		s.Error()
	}, lua.MaskCount, 1000)
	err := call(l, "cpu")
	lua.SetDebugHook(l, nil, 0, 0)
	if hits != 1 || err != lua.RuntimeError(stop) {
		panic("wrong instruction stop")
	}
	checkRecovery(l)
	// There is no per-state allocator here. Keep the result rooted until
	// the supervisor samples the process, then drop it on the next call.
	if call(l, "memory") != nil || !l.IsTable(2) || l.RawLength(2) != 131072 {
		panic("wrong allocation result")
	}
	pause("allocated")
	checkRecovery(l)
	fmt.Println("ok:cpu:allocated:recovered")
}
