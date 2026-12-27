// Copyright (c) 2026 Aether Desktop contributors
//
// This program is free software; you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation; either version 2, or any later version.
package desktopcontroller

import (
	"os"
	"path/filepath"
	"strings"
	"testing"

	"github.com/fvwmorg/FvwmPrompt/internal/sessionservice"
)

func directSessionFixture(t *testing.T, system string) (*Controller, *[]string, string) {
	t.Helper()
	t.Setenv(sessionservice.SocketEnvironment, "")
	d, commands := fixture(t)
	d.system = system
	d.systemBinding.known, d.systemBinding.lost = true, false
	bin := t.TempDir()
	marker := filepath.Join(bin, "unexpected-provider")
	t.Setenv("FVWM_TEST_UNEXPECTED_PROVIDER", marker)
	for _, name := range []string{"xlock", "slock", "xsecurelock", "systemctl", "shutdown"} {
		if err := os.WriteFile(filepath.Join(bin, name), []byte("#!/bin/sh\nprintf unexpected > \"$FVWM_TEST_UNEXPECTED_PROVIDER\"\n"), 0700); err != nil {
			t.Fatal(err)
		}
	}
	t.Setenv("PATH", bin)
	return d, commands, marker
}

func TestUnsupportedDirectSessionRefusesInstalledNamesAndReadyWorker(t *testing.T) {
	for _, system := range []string{"", "Aether", "Other", "FreeBSD", "OpenBSD"} {
		t.Run(system, func(t *testing.T) {
			d, commands, marker := directSessionFixture(t, system)
			if !d.workerAvailable() {
				t.Fatal("fixture worker is unavailable")
			}
			menu := d.sessionMenu()
			for index, action := range []string{"lock", "poweroff", "reboot"} {
				if view := d.directSessionAction(action); view.allowed || !strings.Contains(view.detail, "no platform provider") {
					t.Fatal(system, action, view)
				}
				if row := menu.Rows[index+2]; row[1] != "Greyed" || !strings.Contains(row[0], "no platform provider") {
					t.Fatal("unavailable action projected as usable", row)
				}
			}
			if menu.Rows[7][1] != "SendToModule FvwmDesktop confirm logout" || menu.Rows[8][1] != "Restart" {
				t.Fatal("logout or restart changed", menu)
			}
			*commands = nil
			if err := d.handle("lock", ""); err != nil {
				t.Fatal(err)
			}
			for _, action := range []string{"poweroff", "reboot"} {
				if err := d.handle("confirm", action); err == nil || d.session.confirmation != nil {
					t.Fatal("unsupported power confirmation opened", action)
				}
				if err := d.handle("session", action); err != nil {
					t.Fatal(err)
				}
			}
			if len(d.queue) != 0 || d.jobs["power"] != nil || d.lockerPending || len(d.spawnSlots) != 0 {
				t.Fatal("unsupported direct action admitted work")
			}
			if _, err := os.Stat(marker); !os.IsNotExist(err) {
				t.Fatal("misleading installed name was executed", err)
			}
			if !strings.Contains(literalCommands(t, *commands), "NOT been locked") {
				t.Fatal("lock refusal did not explain the unprotected screen")
			}
			if err := d.confirmSessionAction("logout"); err != nil {
				t.Fatal("logout confirmation refused", err)
			}
		})
	}
}

func TestDirectPowerPlatformChangeInvalidatesConfirmation(t *testing.T) {
	d, _, _ := directSessionFixture(t, "Linux")
	if err := d.confirmSessionAction("poweroff"); err != nil {
		t.Fatal(err)
	}
	c := d.session.confirmation
	d.system = "Aether"
	if err := d.sessionConfirmationControl(d.instance + " " + c.token + " submit"); err == nil || d.session.confirmation != nil || len(d.queue) != 0 || d.jobs["power"] != nil {
		t.Fatal("stale platform confirmation admitted power work", err)
	}
}

func TestLinuxDirectPowerLeavesDiscoveryWithTheWorker(t *testing.T) {
	d, _, _ := directSessionFixture(t, "Linux")
	t.Setenv("PATH", t.TempDir())
	for _, action := range []string{"poweroff", "reboot"} {
		if !d.directSessionAction(action).allowed {
			t.Fatal("controller tried power executable discovery", action)
		}
	}
	d.power("poweroff")
	if d.jobs["power"] == nil || len(d.queue) != 1 || d.queue[0].key != "power" {
		t.Fatal("supported direct request did not reach the worker")
	}
}

func TestAetherObservedSessionOwnerKeepsTypedRouting(t *testing.T) {
	for _, action := range []string{"lock", "poweroff", "reboot"} {
		t.Run(action, func(t *testing.T) {
			d, _ := observedPowerFixture(t)
			d.system = "Aether"
			if action == "lock" {
				d.lock()
			} else {
				d.power(action)
			}
			if d.session.work == nil || d.session.work.verb != action || len(d.queue) != 1 || d.queue[0].key != "session-services" || d.jobs["power"] != nil || d.lockerPending {
				t.Fatal("observed owner lost typed action routing", action)
			}
		})
	}
}
