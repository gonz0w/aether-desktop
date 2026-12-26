// This program is free software under the GNU General Public License,
// version 2 or (at your option) any later version.

// Standalone evaluation only. Build in a scratch module with the fixed input.
package main

import (
	_ "embed"
	"fmt"

	lua "github.com/Shopify/go-lua"
)

//go:embed workload.lua
var workload string

type probe struct {
	attempts, accepted int
}

func exact(l *lua.State, index int, want string) bool {
	if l.TypeOf(index) != lua.TypeString {
		return false
	}
	got, ok := l.ToString(index)
	return ok && got == want
}

func (p *probe) offer(l *lua.State) int {
	p.attempts++
	ok := p.attempts <= 3 && l.Top() == 3 &&
		exact(l, 1, "18446744073709551615") &&
		exact(l, 2, "9007199254740993") && exact(l, 3, "dark")
	if ok {
		p.accepted++
	}
	l.PushBoolean(ok)
	return 1
}

func main() {
	var p probe
	l := lua.NewState()
	lua.Require(l, "string", lua.StringOpen, true)
	l.Pop(1)
	lua.Require(l, "table", lua.TableOpen, true)
	l.Pop(1)
	l.PushGoFunction(p.offer)
	l.SetGlobal("offer")
	if lua.LoadBuffer(l, "return (", "broken", "t") == nil {
		panic("invalid source accepted")
	}
	l.SetTop(0)
	if err := lua.LoadBuffer(l, workload, "settings", "t"); err != nil {
		panic(err)
	}
	if l.Top() != 1 || !l.IsFunction(1) || p.attempts != 0 {
		panic("unexpected compile result")
	}
	l.Global("initialized")
	if !l.IsNil(-1) {
		panic("source executed during load")
	}
	l.Pop(1)
	if err := l.ProtectedCall(0, 1, 0); err != nil || !l.IsFunction(1) {
		panic("missing settings callback")
	}
	l.Global("initialized")
	if !l.IsBoolean(-1) || !l.ToBoolean(-1) {
		panic("chunk did not initialize")
	}
	l.Pop(1)
	l.PushValue(1)
	l.PushBoolean(true)
	if err := l.ProtectedCall(1, 1, 0); err == nil || p.attempts != 0 {
		panic("failed callback was not isolated")
	}
	l.SetTop(1)
	l.PushBoolean(false)
	if err := l.ProtectedCall(1, 1, 0); err != nil {
		panic(err)
	}
	const want = "ok:no-coroutine"
	if l.Top() != 1 || !exact(l, 1, want) || p.attempts != 4 || p.accepted != 1 {
		panic("unexpected settings result")
	}
	fmt.Println(want)
}
