// SPDX-License-Identifier: GPL-2.0-or-later

// One process per role. The build supplies a constant panel flag.
// Only the supervisor selects the peer and owns the descriptor channels.
package main

import (
	"aether/desktopstart"
	"aether/runtime"
	"unsafe"
)

var startup uintptr
var record desktopstart.Startup
var request, reply [32]byte

//go:nosplit
func move(p []byte, writing bool) bool {
	for tries := 0; len(p) > 0 && tries < 4096; tries++ {
		var n int32
		if writing {
			n = runtime.RawWrite(&p[0], int32(len(p)))
		} else {
			n = runtime.RawRead(&p[0], int32(len(p)))
		}
		if n == -11 {
			runtime.Yield()
			continue
		}
		if n <= 0 || int(n) > len(p) {
			return false
		}
		p = p[n:]
	}
	return len(p) == 0
}

//go:nosplit
func put(at int, value uint32) {
	for i := 0; i < 4; i++ {
		request[at+i] = byte(value >> (8 * i))
	}
}

const (
	openSocket  = 1
	bind        = 2
	listen      = 3
	connect     = 4
	accept      = 5
	send        = 6
	receive     = 7
	closeSocket = 8
	path        = "/tmp/w"
)

//go:nosplit
func result(op, count int) int32 {
	n := int32(uint32(reply[0]) | uint32(reply[1])<<8 | uint32(reply[2])<<16 | uint32(reply[3])<<24)
	for i := 4; i < len(reply); i++ {
		if op == receive && i >= 16 && i < 16+int(n) {
			continue
		}
		if reply[i] != 0 {
			return -5
		}
	}
	if n < 0 || (persistent && op == 9) {
		return n
	}
	switch op {
	case openSocket, accept:
		if n == 0 {
			return -5
		}
	case send, receive:
		if int(n) > count {
			return -5
		}
	default:
		if n != 0 {
			return -5
		}
	}
	return n
}

// A partial transport failure ends the session. Only a complete EAGAIN
// reply permits a retry, with the exact same unconsumed payload.
//
//go:nosplit
func rpc(op int, handle int32, count int, data string) int32 {
	if count < 0 || len(data) > 16 || len(data) > count {
		return -5
	}
	for i := 0; i < len(request); i++ {
		request[i] = 0
	}
	put(0, 0x534b)
	put(4, uint32(op))
	put(8, uint32(handle))
	put(12, uint32(count))
	for i := 0; i < len(data); i++ {
		request[16+i] = data[i]
	}
	for tries := 0; tries < 4096; tries++ {
		if !move(request[:], true) || !move(reply[:], false) {
			return -5
		}
		n := result(op, count)
		if n != -11 {
			return n
		}
		runtime.Yield()
	}
	return -5
}

//go:nosplit
func transfer(fd int32, text string, writing bool) bool {
	for at := 0; at < len(text); {
		size := len(text) - at
		if size > 16 {
			size = 16
		}
		var n int32
		if writing {
			n = rpc(send, fd, size, text[at:at+size])
		} else {
			// Read across the record boundary to catch a coalesced suffix.
			n = rpc(receive, fd, 16, "")
			if int(n) > size {
				return false
			}
			for i := 0; i < int(n); i++ {
				if reply[16+i] != text[at+i] {
					return false
				}
			}
		}
		if n <= 0 {
			return false
		}
		at += int(n)
	}
	return true
}

//go:nosplit
func exchange() bool {
	fd := rpc(openSocket, 16, 1, "")
	if fd <= 0 {
		return false
	}
	const query = desktopstart.AetherStatusRequest
	if panel {
		if rpc(bind, fd, len(path), path) != 0 || rpc(listen, fd, 1, "") != 0 {
			return false
		}
		peer := rpc(accept, fd, 17|32, "")
		if peer <= 0 || peer == fd || rpc(closeSocket, fd, 0, "") != 0 {
			return false
		}
		if !transfer(peer, query, true) || !transfer(peer, desktopstart.AetherStatusReply, false) {
			return false
		}
		// The Owner drains on worker exit. Confirm consumption before exit.
		return transfer(peer, "OK\n", true) && rpc(closeSocket, peer, 0, "") == 0
	}
	return rpc(connect, fd, len(path), path) == 0 && transfer(fd, query, false) &&
		transfer(fd, desktopstart.AetherStatusReply, true) && transfer(fd, "OK\n", false) &&
		rpc(receive, fd, 1, "") == 0 && rpc(closeSocket, fd, 0, "") == 0
}

//go:nosplit
func run(memory, reader, writer uintptr) int32 {
	role := desktopstart.SocketWorker
	slot := uintptr(4)
	if panel {
		role = desktopstart.SocketPanel
		slot = 2
	}
	if reader == 0 || writer == 0 || reader == writer || memory != 0x40000101+slot ||
		runtime.Call(0x10027, 0, 0, 0, 0) != int64(8+slot) || runtime.Call(0x1006e, 0, 0, 0, 0) != 9 {
		return 71
	}
	runtime.Channels(reader, writer)
	generation := uint64(reader)
	if panel {
		generation++
	}
	if !move(record[:], false) {
		return 72
	}
	if _, _, ok := record.Decode(role, 1, generation); !ok {
		return 72
	}
	if runtime.Call(0x20004, 0, 0, 0, 0) != 0 {
		return 73
	}
	if persistent && !session(generation) || !persistent && !exchange() {
		return 74
	}
	return 0
}

//go:nosplit
func start(words []uintptr) int32 {
	argc := 1
	if panel {
		argc = 6
	}
	if words[0] != uintptr(argc) || words[argc+1] != 0 {
		return 70
	}
	i := argc + 2
	for i < 32 && words[i] != 0 {
		i++
	}
	if i == 32 {
		return 70
	}
	var m, r, w uintptr
	var seen uint8
	for i++; i+1 < len(words); i += 2 {
		tag, v := words[i], words[i+1]
		if tag == 0 {
			if seen == 7 {
				return run(m, r, w)
			}
			break
		}
		if tag < 0xa000 || tag > 0xa002 {
			continue
		}
		bit := uint8(1 << (tag - 0xa000))
		if seen&bit != 0 {
			break
		}
		seen |= bit
		switch tag {
		case 0xa000:
			m = v
		case 0xa001:
			r = v
		case 0xa002:
			w = v
		}
	}
	return 70
}

//go:nosplit
func main() {
	runtime.Exit(start(unsafe.Slice((*uintptr)(unsafe.Pointer(startup)), 80)))
}
