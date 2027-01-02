// SPDX-License-Identifier: GPL-2.0-or-later

// The persistent development pair uses the same authenticated channel for
// module pipes and local sockets. Never interleave two unfinished requests.
package main

import (
	"aether/desktopstart"
	"aether/runtime"
)

const (
	configInfo = 1 << 18
	endConfig  = 1 << 19
	message    = 1 << 22
)

var input, output desktopstart.Endpoint
var packet [256 * 8]byte
var command [88]byte
var pipeFrame desktopstart.Frame

//go:nosplit
func pipeIO(data []byte, writing bool) int32 {
	n := len(data)
	if n > 16 {
		n = 16
	}
	var ok bool
	endpoint := &input
	if writing {
		endpoint = &output
		pipeFrame, ok = endpoint.Write(data[:n])
	} else {
		pipeFrame, ok = endpoint.Read(n)
	}
	if !ok || !move(pipeFrame[:], true) || !move(reply[:], false) {
		return -5
	}
	count, valid := endpoint.Complete((*desktopstart.Frame)(&reply), data[:n])
	if !valid {
		return -5
	}
	return count
}

//go:nosplit
func emit(text string) bool {
	if len(text) == 0 || len(text) > len(command)-24 {
		return false
	}
	for i := range command {
		command[i] = 0
	}
	// Three native unsigned longs surround the non-NUL command bytes.
	command[8] = byte(len(text))
	for i := 0; i < len(text); i++ {
		command[16+i] = text[i]
	}
	command[16+len(text)] = 1
	left := command[:24+len(text)]
	for tries := 0; len(left) > 0 && tries < 4096; tries++ {
		n := pipeIO(left, true)
		if n == -11 {
			runtime.Yield()
		} else if n <= 0 {
			return false
		} else {
			left = left[n:]
		}
	}
	return len(left) == 0
}

//go:nosplit
func word64(at int) uint64 {
	var value uint64
	for i := 0; i < 8; i++ {
		value |= uint64(packet[at+i]) << (8 * i)
	}
	return value
}

//go:nosplit
func refresh(peer int32) bool {
	return transfer(peer, desktopstart.AetherStatusRequest, true) &&
		transfer(peer, desktopstart.AetherStatusReply, false) &&
		transfer(peer, "OK\n", true)
}

//go:nosplit
func statusMessage(size int) bool {
	const status = "status\x00\x00"
	if size != 64 {
		return false
	}
	for i := 0; i < len(status); i++ {
		if packet[56+i] != status[i] {
			return false
		}
	}
	return true
}

//go:nosplit
func events(peer int32) bool {
	// Select M_CONFIG_INFO, M_END_CONFIG_INFO and M_STRING.
	if !emit("SET_MASK 4980736") || !emit("Send_ConfigInfo *FvwmDesktop") {
		return false
	}
	ready := false
	at, limit := 0, 32
	for {
		if !readback && ready && !displayEvent(peer) {
			return false
		}
		n := pipeIO(packet[at:limit], false)
		if n == -11 {
			runtime.Yield()
			continue
		}
		if n <= 0 {
			return n == 0 && ready && at == 0 && rpc(closeSocket, display, 0, "") == 0
		}
		at += int(n)
		if at < limit {
			continue
		}
		if at == 32 {
			words := word64(16)
			if word64(0) != 0xffffffff || words < 4 || words > 256 {
				return false
			}
			kind := word64(8)
			if (kind == endConfig && words != 4) ||
				((kind == message || kind == configInfo) && words < 8) {
				return false
			}
			limit = int(words) * 8
			if at < limit {
				continue
			}
		}
		switch word64(8) {
		case endConfig:
			if !ready {
				if !refresh(peer) || !openDisplay() || !emit("NOP FINISHED STARTUP") {
					return false
				}
				if readback {
					return observeWindow(peer)
				}
				ready = true
			}
		case message:
			if !readback && ready && statusMessage(limit) && !refresh(peer) {
				return false
			}
		}
		at, limit = 0, 32
	}
}

// Wait for a new record without imposing the in-flight RPC retry limit on
// an idle session. Only EOF at a record boundary can end a live connection.
//
//go:nosplit
func workerLoop(fd int32) bool {
	const query = desktopstart.AetherStatusRequest
	served := false
	servedTwice := false
	for {
		for i := range request {
			request[i] = 0
		}
		put(0, 0x534b)
		put(4, receive)
		put(8, uint32(fd))
		put(12, 1)
		if !move(request[:], true) || !move(reply[:], false) {
			return false
		}
		n := result(receive, 1)
		if n == -11 {
			runtime.Yield()
			continue
		}
		if n == 0 {
			return served && (!readback || servedTwice)
		}
		if (readback && servedTwice) || n != 1 || reply[16] != query[0] || !transfer(fd, query[1:], false) ||
			!transfer(fd, desktopstart.AetherStatusReply, true) || !transfer(fd, "OK\n", false) {
			return false
		}
		servedTwice = served
		served = true
	}
}

//go:nosplit
func session(generation uint64) bool {
	if panel {
		var valid bool
		input, output, valid = record.Decode(desktopstart.SocketPanel, 1, generation)
		if !valid {
			return false
		}
	}
	fd := rpc(openSocket, 16, 1, "")
	if fd <= 0 {
		return false
	}
	if !panel {
		return rpc(connect, fd, len(path), path) == 0 && workerLoop(fd) && rpc(closeSocket, fd, 0, "") == 0
	}
	if rpc(bind, fd, len(path), path) != 0 || rpc(listen, fd, 1, "") != 0 {
		return false
	}
	peer := rpc(accept, fd, 17|32, "")
	return peer > 0 && peer != fd && rpc(closeSocket, fd, 0, "") == 0 &&
		events(peer) && rpc(closeSocket, peer, 0, "") == 0
}
