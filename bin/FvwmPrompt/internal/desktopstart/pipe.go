// Copyright (c) 2027 Aether Desktop contributors
//
// This program is free software; you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation; either version 2, or any later version.

package desktopstart

// Frame is the Aether desktop session owner's fixed pipe message.
// Caller identity belongs to the descriptor channel, never to the frame.
type Frame [32]byte

func (f *Frame) put(at int, word uint32) {
	for i := 0; i < 4; i++ {
		f[at+i] = byte(word >> (8 * i))
	}
}

func (f *Frame) word(at int) uint32 {
	return uint32(f[at]) | uint32(f[at+1])<<8 | uint32(f[at+2])<<16 | uint32(f[at+3])<<24
}

// Endpoint owns one direction. A lost reply leaves it busy forever.
// Discard the channel on transport failure, never replay a partial operation.
type Endpoint struct {
	ref, selector uint32
	op, count     byte
}

// BindPipe checks a source already admitted by the startup decoder or
// returned by the pipe factory. The desktop profile has two pipe objects.
func BindPipe(ref, selector, rights, bound uint32) (Endpoint, bool) {
	if selector < 3 || selector > 6 || bound != 16 {
		return Endpoint{}, false
	}
	object, end := (selector-3)/2, (selector-3)%2+1
	generation := (ref >> 8) & 255
	if rights != end || generation == 0 || generation > 9 ||
		ref != 0x79000000|object<<16|generation<<8|end {
		return Endpoint{}, false
	}
	return Endpoint{ref: ref, selector: selector}, true
}

// All framing must fit the fixed Aether stack without runtime growth.
//
//go:nosplit
func (e *Endpoint) begin(op byte, count int, frame *Frame) bool {
	if e.ref == 0 || e.op != 0 || count < 0 || count > 16 ||
		(op != 3 && uint32(op) != e.ref&255) {
		return false
	}
	e.op, e.count = op, byte(count)
	frame.put(0, uint32(op))
	frame.put(4, e.ref)
	frame.put(8, e.selector)
	frame.put(12, uint32(count))
	return true
}

//go:nosplit
func (e *Endpoint) Read(n int) (Frame, bool) {
	var f Frame
	if n <= 0 || !e.begin(1, n, &f) {
		return Frame{}, false
	}
	return f, true
}

//go:nosplit
func (e *Endpoint) Write(data []byte) (Frame, bool) {
	var f Frame
	if len(data) == 0 || !e.begin(2, len(data), &f) {
		return Frame{}, false
	}
	for i := 0; i < len(data); i++ {
		f[16+i] = data[i]
	}
	return f, true
}

//go:nosplit
func (e *Endpoint) Close() (Frame, bool) {
	var f Frame
	if !e.begin(3, 0, &f) {
		return Frame{}, false
	}
	return f, true
}

// Complete accepts a whole reply once. Only validated read bytes reach dst.
// A malformed or ambiguous result retires this local endpoint.
func (e *Endpoint) Complete(f *Frame, dst []byte) (int32, bool) {
	op, count := e.op, e.count
	e.op, e.count = 0, 0
	n := int32(f.word(0))
	valid := op != 0 && n >= -4095 && n <= int32(count) &&
		(op != 3 || n == 0) && (op != 2 || n != 0)
	end := 16
	if op == 1 && n > 0 {
		valid = valid && int(n) <= len(dst)
		if valid {
			end += int(n)
		}
	}
	for i := 4; i < 32; i++ {
		if (i < 16 || i >= end) && f[i] != 0 {
			valid = false
		}
	}
	if !valid || op == 3 {
		e.ref = 0
	}
	if !valid {
		return 0, false
	}
	for i := 16; i < end; i++ {
		dst[i-16] = f[i]
	}
	return n, true
}
