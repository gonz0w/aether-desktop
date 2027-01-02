// SPDX-License-Identifier: GPL-2.0-or-later

// Core X11 for the separate little-endian development session. All X and
// module I/O shares one request channel and runs on the panel event loop.
package main

import "aether/runtime"

var display int32
var window, gc, rootVisual uint32
var xbuf [64]byte

//go:nosplit
func xword(i int) uint32 {
	return uint32(xbuf[i]) | uint32(xbuf[i+1])<<8 | uint32(xbuf[i+2])<<16 | uint32(xbuf[i+3])<<24
}

//go:nosplit
func xput(i int, v uint32) {
	for j := 0; j < 4; j++ {
		xbuf[i+j] = byte(v >> (8 * j))
	}
}

//go:nosplit
func xio(size int, writing bool) bool {
	if size < 1 || size > len(xbuf) {
		return false
	}
	for at := 0; at < size; {
		count := size - at
		if count > 16 {
			count = 16
		}
		for i := range request {
			request[i] = 0
		}
		op := receive
		if writing {
			op = send
		}
		put(0, 0x534b)
		put(4, uint32(op))
		put(8, uint32(display))
		put(12, uint32(count))
		if writing {
			for i := 0; i < count; i++ {
				request[16+i] = xbuf[at+i]
			}
		}
		var n int32
		for tries := 0; tries < 4096; tries++ {
			if !move(request[:], true) || !move(reply[:], false) {
				return false
			}
			n = result(op, count)
			if n != -11 {
				break
			}
			runtime.Yield()
		}
		if n <= 0 {
			return false
		}
		if !writing {
			for i := 0; i < int(n); i++ {
				xbuf[at+i] = reply[16+i]
			}
		}
		at += int(n)
	}
	return true
}

//go:nosplit
func skipSetup(n int) bool {
	for n > 0 {
		part := n
		if part > len(xbuf) {
			part = len(xbuf)
		}
		if !xio(part, false) {
			return false
		}
		n -= part
	}
	return n == 0
}

//go:nosplit
func xheader(op, words byte) {
	for i := range xbuf {
		xbuf[i] = 0
	}
	xbuf[0], xbuf[2] = op, words
	xput(4, window)
}

//go:nosplit
func openDisplay() bool {
	display = rpc(openSocket, 16, 1, "")
	if display <= 0 || rpc(connect, display, 7, "/tmp/X0") != 0 {
		return false
	}
	// No credentials are sent on the supervisor's private session stream.
	xheader('l', 11)
	xput(4, 0)
	if !xio(12, true) || !xio(8, false) || xword(0)&0xffff00ff != 0x000b0001 || xword(4)&65535 != 0 {
		return false
	}
	left := int(xword(4)>>16) * 4
	if left < 72 || !xio(32, false) {
		return false
	}
	base, mask := xword(4), xword(8)
	skip := (int(xword(16)&65535)+3)&^3 + int(xbuf[21])*8
	if xbuf[20] != 1 || base == 0 || base&mask != 0 || mask&3 != 3 ||
		xword(16)>>16 < 16 || skip > left-72 || !skipSetup(skip) || !xio(40, false) {
		return false
	}
	xwordRoot := xword(32)
	root, fg, bg := xword(0), xword(8), xword(12)
	if root == 0 || fg == bg || xword(20)&65535 < 32 || xword(20)>>16 < 24 ||
		!skipSetup(left-72-skip) {
		return false
	}
	if readback {
		rootVisual = xwordRoot
		if rootVisual == 0 || fg != 0xffffff || bg != 0 {
			return false
		}
	}
	window, gc = base|1, base|2
	// A small override-redirect control. Inherit the root visual and depth.
	xheader(1, 11)
	xput(8, root)
	xput(16, 32|24<<16)
	xput(20, 1<<16)
	xput(28, 2|512|2048)
	xput(32, bg)
	xput(36, 1)
	xput(40, 1<<15|1<<2) // ExposureMask | ButtonPressMask
	if !xio(44, true) {
		return false
	}
	xheader(55, 5) // CreateGC
	xput(4, gc)
	xput(8, window)
	xput(12, 4)
	xput(16, fg)
	if !xio(20, true) {
		return false
	}
	xheader(8, 2) // MapWindow
	return xio(8, true)
}

//go:nosplit
func drawRefresh() bool {
	// PolyLine in CoordModeOrigin. Keep the refresh arrow inside the hit area.
	xheader(65, 14)
	xput(8, gc)
	xput(12, 22|15<<16)
	xput(16, 19|18<<16)
	xput(20, 12|18<<16)
	xput(24, 9|15<<16)
	xput(28, 9|9<<16)
	xput(32, 12|6<<16)
	xput(36, 19|6<<16)
	xput(40, 23|10<<16)
	xput(44, 17|10<<16)
	xput(48, 23|10<<16)
	xput(52, 23|4<<16)
	return xio(56, true)
}

//go:nosplit
func displayEvent(peer int32) bool {
	// At most one core event per module read, even during an exposure storm.
	state := rpc(9, display, 0, "")
	if state < 0 || state & ^int32(5) != 0 {
		return false
	}
	if state&1 == 0 {
		return true
	}
	if !xio(32, false) {
		return false
	}
	switch xbuf[0] {
	case 12:
		return xword(4) != window || xword(16)&65535 != 0 || drawRefresh()
	case 4:
		if xbuf[1] == 1 && xword(12) == window && xword(24)&65535 < 32 && xword(24)>>16 < 24 {
			return refresh(peer) && drawRefresh()
		}
		return true
	case 0, 1, 35:
		return false // error, unexpected reply or variable-size GenericEvent
	}
	return xbuf[0]&127 != 35
}

// The offline observation has no seat. Check two opposite pixels in
// request order, then allow the final worker exchange and shutdown.
//
//go:nosplit
func samplePixel(y, sequence, expected uint32) bool {
	xheader(73, 5) // GetImage, one ZPixmap pixel in the 24-bit Xvfb window
	xbuf[1] = 2
	xput(8, 15|y<<16)
	xput(12, 1|1<<16)
	xput(16, 0xffffff)
	return xio(20, true) && xio(32, false) && xword(0) == 1|24<<8|sequence<<16 &&
		xword(4) == 1 && xword(8) == rootVisual && xio(4, false) && xword(0)&0xffffff == expected
}

//go:nosplit
func observeWindow(peer int32) bool {
	if !xio(32, false) || xbuf[0] != 12 || xword(4) != window || xword(16)&65535 != 0 ||
		!drawRefresh() || !samplePixel(6, 5, 0xffffff) || !samplePixel(12, 6, 0) {
		return false
	}
	return refresh(peer) && rpc(closeSocket, display, 0, "") == 0
}
