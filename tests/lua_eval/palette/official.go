//go:build officiallua

// Copyright (c) 2026 FVWM-X contributors
//
// This program is free software; you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation; either version 2, or any later version.

package main

/*
#include <stdlib.h>
#include "official.h"
*/
import "C"

import (
	"errors"
	"unsafe"

	"github.com/fvwmorg/FvwmPrompt/internal/desktopsettings"
)

func newEngine() engine {
	return official
}

// Only validated source and two enum strings cross into C. The evaluator
// closes its state before returning and never retains the output buffer.
func official(source, palette, appearance string) (string, error) {
	chunk := C.CString(source)
	defer C.free(unsafe.Pointer(chunk))
	p := C.CString(palette)
	defer C.free(unsafe.Pointer(p))
	a := C.CString(appearance)
	defer C.free(unsafe.Pointer(a))
	var result [desktopsettings.PaletteMessageLimit]C.char
	n := C.palette_evaluate(chunk, C.size_t(len(source)), p, a, instructionLimit, budgetExit,
		&result[0], C.size_t(len(result)))
	if n <= 0 || int(n) > len(result) {
		return "", errors.New("invalid official Lua result")
	}
	return C.GoStringN(&result[0], n), nil
}
