// Copyright (c) 2026 FVWM-X contributors
//
// This program is free software; you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation; either version 2, or any later version.

package main

import (
	"bytes"
	"os"
	"path/filepath"
	"syscall"
	"testing"

	"github.com/fvwmorg/FvwmPrompt/internal/desktopsettings"
)

func TestRuleFile(t *testing.T) {
	dir := t.TempDir()
	path := filepath.Join(dir, "rule")
	for _, size := range []int{0, 1, desktopsettings.PaletteSourceLimit, desktopsettings.PaletteSourceLimit + 1} {
		data := bytes.Repeat([]byte("a"), size)
		if err := os.WriteFile(path, data, 0600); err != nil {
			t.Fatal(err)
		}
		got, err := readRule(path)
		if size == 0 || size > desktopsettings.PaletteSourceLimit {
			if err == nil || got != nil {
				t.Fatal("invalid length accepted", size)
			}
		} else if err != nil || !bytes.Equal(got, data) {
			t.Fatal(size, err)
		}
	}
	if err := os.WriteFile(path, []byte("return 'ink'"), 0600); err != nil {
		t.Fatal(err)
	}
	if err := os.Symlink(path, path+".link"); err != nil {
		t.Fatal(err)
	}
	if err := syscall.Mkfifo(path+".pipe", 0600); err != nil {
		t.Fatal(err)
	}
	for _, bad := range []string{dir, path + ".link", path + ".pipe"} {
		if data, err := readRule(bad); err == nil || data != nil {
			t.Fatal("expected a regular file", bad)
		}
	}
}

func TestOutputLimit(t *testing.T) {
	var dst output
	if n, err := dst.Write(make([]byte, desktopsettings.PaletteMessageLimit)); err != nil || n != desktopsettings.PaletteMessageLimit {
		t.Fatal(n, err)
	}
	if n, err := dst.Write([]byte("x")); err == nil || n != 0 {
		t.Fatal("excess bytes accepted")
	}
}
