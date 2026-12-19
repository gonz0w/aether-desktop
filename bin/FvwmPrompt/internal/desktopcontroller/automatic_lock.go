// Copyright (c) 2026 FVWM-X contributors
//
// This program is free software; you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation; either version 2, or any later version.
package desktopcontroller

import (
	"bufio"
	"context"
	"fmt"
	"os"
	"os/exec"
	"path/filepath"
	"strconv"
	"time"

	"github.com/fvwmorg/FvwmPrompt/internal/sessionservice"
	"golang.org/x/sys/unix"
)

func idleSeconds(value string) int {
	if n, err := strconv.ParseUint(value, 10, 32); err == nil && n <= 86400 {
		return int(n)
	}
	return 600
}

type automaticLock struct {
	helper                             string
	seconds                            int
	monitor                            *lockMonitor
	mode                               string
	idle, sleep, pending, refreshPower bool
	sequence                           string
	deadline, nextCheck                time.Time
}

type lockMonitor struct {
	cancel context.CancelFunc
	events chan string
	ackFD  int
	ack    *os.File
}

// Both streams are private to this helper. Only the desktop loop writes
// acknowledgments, always as one short nonblocking pipe write.
func startLockMonitor(parent context.Context, path string, seconds int, mode string) (*lockMonitor, error) {
	ctx, cancel := context.WithCancel(parent)
	input, ack, err := os.Pipe()
	if err != nil {
		cancel()
		return nil, err
	}
	defer input.Close()
	cmd := exec.CommandContext(ctx, path, strconv.Itoa(seconds), mode)
	// This observer needs X11 and the system bus, never owner controls.
	cmd.Env = []string{}
	for _, key := range []string{"DISPLAY", "XAUTHORITY", "HOME", "XDG_RUNTIME_DIR", "DBUS_SYSTEM_BUS_ADDRESS"} {
		if v, ok := os.LookupEnv(key); ok {
			cmd.Env = append(cmd.Env, key+"="+v)
		}
	}
	cmd.Stdin = input
	out, err := cmd.StdoutPipe()
	fd := int(ack.Fd())
	if err == nil {
		err = unix.SetNonblock(fd, true)
	}
	if err == nil {
		err = cmd.Start()
	}
	if err != nil {
		if out != nil {
			out.Close()
		}
		ack.Close()
		cancel()
		return nil, err
	}
	m := &lockMonitor{cancel: cancel, events: make(chan string, 8), ackFD: fd, ack: ack}
	go func() {
		defer close(m.events)
		scanner := bufio.NewScanner(out)
		scanner.Buffer(make([]byte, 64), 64)
		for scanner.Scan() {
			select {
			case m.events <- scanner.Text():
				continue
			case <-ctx.Done():
			}
			break
		}
		cancel()
		cmd.Wait()
	}()
	return m, nil
}

func (a *automaticLock) stop() {
	if a.monitor != nil {
		a.monitor.ack.Close()
		a.monitor.cancel()
		a.monitor = nil
	}
	a.idle, a.sleep, a.pending = false, false, false
	a.sequence = ""
	a.mode = ""
}

func (a *automaticLock) status() string {
	if a.mode == "" {
		return ""
	}
	idle, sleep := "unavailable", "off"
	if a.seconds == 0 {
		idle = "off"
	} else if a.idle {
		idle = fmt.Sprintf("%ds", a.seconds)
	}
	if a.mode == "login1" {
		sleep = "unavailable"
	}
	if a.sleep {
		sleep = "armed"
	}
	return "Idle lock: " + idle + " / Sleep: " + sleep
}

func (a *automaticLock) event(line string, now time.Time) {
	switch line {
	case "A":
		a.idle = true
	case "D":
		a.idle = false
	case "B":
		a.sleep = true
	case "U", "R":
		a.sleep = false
		if a.sequence != "" {
			a.pending = false
		}
		a.sequence = ""
	case "I":
		if a.idle && a.sequence == "" {
			a.pending = true
		}
	default:
		if len(line) < 2 || line[0] != 'S' {
			return
		}
		if _, err := strconv.ParseUint(line[1:], 10, 64); err != nil {
			return
		}
		a.sequence = line
		a.pending = true
		a.deadline = now.Add(5 * time.Second)
		a.nextCheck = now
	}
}

// Service the delay inhibitor even if the desktop is still waiting for
// login1's reply to its own Suspend request. Only a new owner observation
// made after this exact sleep event can release the inhibitor early.
func (d *Controller) checkSleep(now time.Time) {
	a := &d.auto
	if a.sequence == "" || now.Before(a.nextCheck) {
		return
	}
	if !now.Before(a.deadline) {
		a.sequence = ""
		a.pending = false
		d.notice("Sleep lock could not be confirmed. Check the desktop after resume.")
		return
	}
	a.nextCheck = now.Add(100 * time.Millisecond)
	m, id, owner := a.monitor, a.sequence, d.session.snapshot.Generation
	d.submit("sleep-status", func(ctx context.Context) (any, error) {
		ctx, cancel := context.WithTimeout(ctx, time.Second)
		defer cancel()
		reply, err := sessionservice.Request(ctx, sessionservice.RequestMessage{Version: sessionservice.Version, Verb: "status"})
		if err != nil || reply.Status.Generation != owner || !lockerStarted(reply.Status.Locker) {
			return nil, err
		}
		return sleepAck{m, id, owner}, nil
	})
}

type sleepAck struct {
	monitor   *lockMonitor
	id, owner string
}

func (d *Controller) finishSleepStatus(result job) {
	a, s := &d.auto, d.session.snapshot
	ack, ok := result.result.(sleepAck)
	if !ok || result.err != nil || s == nil || s.Generation != ack.owner || ack.monitor == nil || ack.monitor != a.monitor || ack.id != a.sequence || !time.Now().Before(a.deadline) {
		return
	}
	data := []byte(ack.id + "\n")
	if n, err := unix.Write(a.monitor.ackFD, data); err == nil && n == len(data) {
		a.sequence = ""
		a.pending = false
	}
}

func (d *Controller) automaticLockTick(now time.Time) {
	a, s := &d.auto, d.session.snapshot
	if d.closed || !d.ready || d.system != "Linux" || !filepath.IsAbs(a.helper) || s == nil || s.Locker.Provider != "xsecurelock" || s.Locker.RetryUnavailable {
		a.stop()
		return
	}
	mode := "off"
	if s.Config.Power == "login1" {
		mode = "login1"
	}
	if a.mode != mode {
		a.stop()
		a.mode = mode
		if a.seconds != 0 || mode == "login1" {
			m, err := startLockMonitor(d.ctx, a.helper, a.seconds, mode)
			if err != nil {
				d.notice("Automatic locking unavailable. Check fvwm-lock-events.")
				return
			}
			a.monitor = m
		}
	}
	if a.refreshPower && d.session.work == nil && s.Locker.State == "exited" {
		if d.startSessionRequest("power-probe", nil) == nil {
			a.refreshPower = false
		}
	}
	if a.monitor == nil {
		return
	}
	before := a.status()
	for i := 0; i < 8; i++ {
		select {
		case line, open := <-a.monitor.events:
			if !open {
				a.stop()
				a.mode = mode
				d.notice("Automatic locking stopped. Check Session and services.")
				d.showSession()
				return
			}
			a.event(line, now)
			if a.sequence != "" {
				d.session.nextLockerCheck = now
			}
		default:
			i = 8
		}
	}
	if before != a.status() {
		d.showSession()
	}
	d.checkSleep(now)
	if !a.pending || d.session.work != nil {
		return
	}
	if s.Locker.State == "running" || s.Locker.State == "starting" {
		// The cached manual locker may have just exited. A pending sleep
		// event must still lock if the parent no longer observes that child.
		if a.sequence != "" {
			return
		}
		a.pending = false
		return
	}
	if d.startSessionRequest("auto-lock", nil) == nil {
		a.pending = false
	}
}
