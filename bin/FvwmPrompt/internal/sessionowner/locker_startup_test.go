// Copyright (c) 2026 FVWM-X contributors
//
// This program is free software; you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation; either version 2, or any later version.
package sessionowner

import (
	"context"
	"encoding/json"
	"errors"
	"os"
	"os/exec"
	"path/filepath"
	"reflect"
	"runtime"
	"strings"
	"testing"
	"time"
)

func TestLockerStartupProcess(t *testing.T) {
	for i, arg := range os.Args {
		if arg != "--locker-startup-fixture" {
			continue
		}
		if os.Args[i+1] == "callback" {
			if err := NotifyLockerStartup(); err != nil {
				os.Exit(17)
			}
			os.Exit(0)
		}
		if os.Args[i+1] == "retained" {
			child := exec.Command(os.Args[0], "-test.run=^TestLockerStartupProcess$", "--", "--locker-startup-fixture", "descendant")
			child.Stdout, child.Stderr = os.Stdout, os.Stderr
			if child.Start() != nil {
				os.Exit(18)
			}
			os.Exit(0)
		}
		if os.Args[i+1] == "descendant" {
			release := os.Getenv("FVWM_LOCKER_DESC_RELEASE")
			if release == "" || os.WriteFile(release+".ready", []byte("retaining output"), 0600) != nil {
				os.Exit(20)
			}
			deadline := time.Now().Add(15 * time.Second)
			for time.Now().Before(deadline) {
				if _, err := os.Stat(release); err == nil {
					os.WriteFile(release+".exited", []byte("released"), 0600)
					os.Exit(0)
				}
				time.Sleep(5 * time.Millisecond)
			}
			os.Exit(0)
		}
		os.Exit(19)
	}
}

func startupProcess(mode string) *exec.Cmd {
	return exec.Command(os.Args[0], "-test.run=^TestLockerStartupProcess$", "--", "--locker-startup-fixture", mode)
}

func TestLockerStartupDatagramBoundsAndLateCallback(t *testing.T) {
	for _, value := range []string{lockerStartupMessage, "", "wrong", lockerStartupMessage + "extra", strings.Repeat("x", 64)} {
		t.Run(strings.ReplaceAll(value[:min(len(value), 25)], "\n", "_"), func(t *testing.T) {
			startup, err := newLockerStartup()
			if err != nil {
				t.Fatal(err)
			}
			defer startup.child.Close()
			if _, err := startup.child.Write([]byte(value)); err != nil {
				t.Fatal(err)
			}
			if got := startup.observe(time.Second); got != (value == lockerStartupMessage) {
				t.Fatalf("accepted=%t value=%q", got, value)
			}
		})
	}
	startup, err := newLockerStartup()
	if err != nil {
		t.Fatal(err)
	}
	defer startup.child.Close()
	if startup.observe(20 * time.Millisecond) {
		t.Fatal("timeout acknowledged startup")
	}
	if _, err := startup.child.Write([]byte(lockerStartupMessage)); err == nil {
		t.Fatal("late callback retained an observation endpoint")
	}
}

func TestLockerStartupHelperRequiresPrivateDatagram(t *testing.T) {
	startup, err := newLockerStartup()
	if err != nil {
		t.Fatal(err)
	}
	defer startup.child.Close()
	command := startupProcess("callback")
	command.ExtraFiles = []*os.File{startup.child}
	if err := command.Run(); err != nil || !startup.observe(time.Second) {
		t.Fatalf("callback %v", err)
	}
	file, err := os.CreateTemp(t.TempDir(), "ordinary-file")
	if err != nil {
		t.Fatal(err)
	}
	defer file.Close()
	read, write, err := os.Pipe()
	if err != nil {
		t.Fatal(err)
	}
	defer read.Close()
	defer write.Close()
	for _, files := range [][]*os.File{nil, {file}, {write}} {
		command = startupProcess("callback")
		command.ExtraFiles = files
		if err := command.Run(); err == nil {
			t.Fatal("callback accepted absent, regular or pipe descriptor")
		}
	}
	if info, _ := file.Stat(); info.Size() != 0 {
		t.Fatal("callback wrote to regular file")
	}
}

func TestLockerStartupCannotReviveExitOrSecureSuspend(t *testing.T) {
	for _, acknowledged := range []bool{false, true} {
		state := providerState(t)
		done := make(chan error, 1)
		state.locker = &ownedLocker{done: done, startup: make(chan bool)}
		state.snapshot.Locker.State = "running"
		state.observeLockerStartup(acknowledged)
		if state.locker.startup != nil || state.snapshot.Locker.StartupAcknowledged != acknowledged || state.snapshot.Locker.SecureReady {
			t.Fatal(state.snapshot.Locker)
		}
		if err := state.snapshot.Locker.Validate(); err != nil {
			t.Fatal(err)
		}
		request := providerRequest(state, "suspend")
		if start, reply := state.admit(request, Config{}, false); start || reply.Outcome != "unavailable" {
			t.Fatal(reply)
		}
		done <- errors.New("provider died")
		state.observeLockerStartup(true)
		if state.locker != nil || state.snapshot.Locker.State != "exited" || state.snapshot.Locker.StartupAcknowledged {
			t.Fatal(state.snapshot.Locker)
		}
		if start, reply := state.admit(providerRequest(state, "lock"), Config{}, false); !start {
			t.Fatal(reply)
		}
	}
}

func TestLockerStartupFieldOmitsUnobserved(t *testing.T) {
	state := providerState(t)
	data, err := json.Marshal(state.snapshot.Locker)
	if err != nil || strings.Contains(string(data), "startup_acknowledged") {
		t.Fatalf("%s %v", data, err)
	}
}

func TestLockerStartReplyPrecedesAlreadyQueuedExit(t *testing.T) {
	state := providerState(t)
	request := providerRequest(state, "lock")
	if start, reply := state.admit(request, Config{}, false); !start {
		t.Fatal(reply)
	}
	done := make(chan error, 1)
	done <- nil
	initial := state.complete(serviceJob{request: request, outcome: "started", locker: &ownedLocker{done: done}})
	if initial.Outcome != "started" || initial.Status.Locker.State != "running" || initial.Status.Locker.StartupAcknowledged || initial.Status.Validate() != nil {
		t.Fatal(initial)
	}
	status := state.reply("ready", "", 0)
	if status.Status.Locker.State != "exited" || status.Status.Locker.StartupAcknowledged || status.Status.Validate() != nil || state.locker != nil {
		t.Fatal(status)
	}
}

func TestDirectLockerWaitIgnoresInheritedOutput(t *testing.T) {
	release := filepath.Join(t.TempDir(), "release-descendant")
	t.Cleanup(func() {
		os.WriteFile(release, []byte("release"), 0600)
		deadline := time.Now().Add(2 * time.Second)
		for time.Now().Before(deadline) {
			if _, err := os.Stat(release + ".exited"); err == nil {
				return
			}
			time.Sleep(5 * time.Millisecond)
		}
		t.Error("descendant release was not observed")
	})
	cfg := defaults(Config{Environment: append(os.Environ(), "FVWM_LOCKER_DESC_RELEASE="+release), Command: func(string, ...string) *exec.Cmd { return startupProcess("retained") }})
	locker, err := startLocker(context.Background(), cfg, []string{"/fixture/xlock"})
	if err != nil {
		t.Fatal(err)
	}
	if locker.command.Stdout != nil || locker.command.Stderr != nil {
		t.Fatal("locker outputs require copier goroutines")
	}
	select {
	case err := <-locker.done:
		if err != nil {
			t.Fatal(err)
		}
	case <-time.After(5 * time.Second):
		t.Fatal("direct locker Wait delayed by descendant output")
	}
	deadline := time.Now().Add(3 * time.Second)
	for time.Now().Before(deadline) {
		if _, err := os.Stat(release + ".ready"); err == nil {
			if _, err := os.Stat(release); !os.IsNotExist(err) {
				t.Fatal("descendant was already released")
			}
			return
		}
		time.Sleep(5 * time.Millisecond)
	}
	t.Fatal("descendant did not retain output before release")
}

func TestXSecureLockLiteralCallbackAndCancellation(t *testing.T) {
	if runtime.GOOS != "linux" {
		t.Skip("Linux-owned-session fallback")
	}
	ctx, cancel := context.WithCancel(context.Background())
	var argv []string
	var command *exec.Cmd
	cfg := defaults(Config{SelfPath: "/private/fvwm-session", Environment: []string{"XSS_SLEEP_LOCK_FD=3", "DISPLAY=:42", "XSS_SLEEP_LOCK_FD=7"}, Command: func(path string, args ...string) *exec.Cmd {
		argv = append([]string{path}, args...)
		command = providerCommand("wait")
		cancel()
		return command
	}})
	locker, err := startLocker(ctx, cfg, []string{"/usr/bin/xsecurelock"})
	if !errors.Is(err, context.Canceled) || locker != nil || command.Process != nil {
		t.Fatalf("%#v %v", locker, err)
	}
	wantArgs := []string{"/usr/bin/xsecurelock", "--", cfg.SelfPath, LockerStartupArgument}
	wantEnv := Environment([]string{"DISPLAY=:42"})
	if !reflect.DeepEqual(argv, wantArgs) || !reflect.DeepEqual(command.Env, wantEnv) || len(command.ExtraFiles) != 1 {
		t.Fatalf("%q %q", argv, command.Env)
	}
	if _, err := command.ExtraFiles[0].Stat(); err == nil {
		t.Fatal("cancelled callback descriptor remains open")
	}
	cfg.SelfPath = ""
	command = nil
	if locker, err := startLocker(context.Background(), cfg, []string{"/usr/bin/xsecurelock"}); err == nil || locker != nil || command != nil {
		t.Fatal("missing absolute self path accepted")
	}
}
