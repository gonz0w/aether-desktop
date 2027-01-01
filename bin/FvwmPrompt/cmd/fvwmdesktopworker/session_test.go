// SPDX-License-Identifier: GPL-2.0-or-later

//go:build aether_session_test

package main

import (
	"io"
	"os"
	"testing"

	"github.com/fvwmorg/FvwmPrompt/internal/desktopstart"
	"github.com/fvwmorg/FvwmPrompt/internal/desktopstart/sessiontest"
)

func TestSessionWorker(t *testing.T) {
	if os.Getenv("FVWM_SESSION_PEER") != "worker" {
		t.Skip("requires panel driver")
	}
	r, w := os.NewFile(3, "replies"), os.NewFile(4, "requests")
	defer r.Close()
	defer w.Close()
	exchange := func(f desktopstart.Frame) (desktopstart.Frame, error) {
		var reply desktopstart.Frame
		if _, err := w.Write(f[:]); err != nil {
			return reply, err
		}
		_, err := io.ReadFull(r, reply[:])
		return reply, err
	}
	var in, out *sessiontest.Stream
	var err error
	if os.Getenv("FVWM_SESSION_STOCK") == "1" {
		var generation [1]byte
		var record desktopstart.Startup
		if _, err = io.ReadFull(r, generation[:]); err != nil {
			t.Fatal(err)
		}
		if _, err = io.ReadFull(r, record[:]); err != nil {
			t.Fatal(err)
		}
		in, out, err = sessiontest.Worker(&record, uint32(generation[0]), exchange)
	} else {
		var sources [32]byte
		if _, err = io.ReadFull(r, sources[:]); err != nil {
			t.Fatal(err)
		}
		in, err = sessiontest.Bind(sources[:16], 3, exchange)
		if err == nil {
			out, err = sessiontest.Bind(sources[16:], 6, exchange)
		}
	}
	if err != nil {
		t.Fatal(err)
	}
	if err = run(in, out); err != nil {
		t.Fatal(err)
	}
	if in.Close() != nil || out.Close() != nil {
		t.Fatal("worker close")
	}
}
