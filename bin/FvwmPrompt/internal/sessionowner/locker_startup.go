// Copyright (c) 2026 FVWM-X contributors
//
// This program is free software; you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation; either version 2, or any later version.
package sessionowner

import (
	"errors"
	"net"
	"os"
	"strings"
	"syscall"
	"time"

	"github.com/fvwmorg/FvwmPrompt/internal/sessionservice"
	"golang.org/x/sys/unix"
)

const LockerStartupArgument = "--_session-locker-startup"
const lockerStartupMessage = "FVWM-X locker startup\n"

type lockerStartup struct {
	parent *net.UnixConn
	child  *os.File
}

func newLockerStartup() (*lockerStartup, error) {
	// ExtraFiles installs only the child endpoint at FD3. Keep both original
	// descriptors close-on-exec in the parent while other service workers fork.
	syscall.ForkLock.RLock()
	pair, err := unix.Socketpair(unix.AF_UNIX, unix.SOCK_DGRAM, 0)
	if err == nil {
		unix.CloseOnExec(pair[0])
		unix.CloseOnExec(pair[1])
	}
	syscall.ForkLock.RUnlock()
	if err != nil {
		return nil, err
	}
	parent := os.NewFile(uintptr(pair[0]), "locker-startup-parent")
	child := os.NewFile(uintptr(pair[1]), "locker-startup-child")
	connection, err := net.FileConn(parent)
	parent.Close()
	if err != nil {
		child.Close()
		return nil, err
	}
	local, ok := connection.(*net.UnixConn)
	if !ok {
		connection.Close()
		child.Close()
		return nil, errors.New("locker callback transport is unavailable")
	}
	return &lockerStartup{parent: local, child: child}, nil
}

func (s *lockerStartup) observe(timeout time.Duration) bool {
	defer s.parent.Close()
	if err := s.parent.SetReadDeadline(time.Now().Add(timeout)); err != nil {
		return false
	}
	var data [len(lockerStartupMessage) + 1]byte
	n, _, flags, _, err := s.parent.ReadMsgUnix(data[:], nil)
	return err == nil && flags&unix.MSG_TRUNC == 0 && string(data[:n]) == lockerStartupMessage
}

// NotifyLockerStartup runs only as the provider's literal post-lock command.
// Validate the dedicated connected Unix datagram descriptor before sending.
// No path, inherited environment setting or arbitrary output FD is accepted.
func NotifyLockerStartup() error {
	const fd = 3
	kind, err := unix.GetsockoptInt(fd, unix.SOL_SOCKET, unix.SO_TYPE)
	if err != nil || kind != unix.SOCK_DGRAM {
		return errors.New("locker callback descriptor is unavailable")
	}
	address, err := unix.Getsockname(fd)
	if _, ok := address.(*unix.SockaddrUnix); err != nil || !ok {
		return errors.New("locker callback descriptor is not local")
	}
	peer, err := unix.Getpeername(fd)
	if _, ok := peer.(*unix.SockaddrUnix); err != nil || !ok {
		return errors.New("locker callback descriptor is not connected")
	}
	return unix.Sendto(fd, []byte(lockerStartupMessage), unix.MSG_DONTWAIT, nil)
}

func withoutSleepLock(environment []string) []string {
	result := make([]string, 0, len(environment))
	for _, entry := range environment {
		if !strings.HasPrefix(entry, "XSS_SLEEP_LOCK_FD=") {
			result = append(result, entry)
		}
	}
	return result
}

func (state *serviceState) observeLockerExit(err error) {
	if state.locker != nil {
		state.locker.closeGate()
	}
	state.locker = nil
	state.snapshot.Locker.State = "exited"
	state.snapshot.Locker.RetryUnavailable = len(state.plans.Locker) == 0
	state.snapshot.Locker.StartupAcknowledged = false
	state.snapshot.Locker.Detail = sessionservice.LockerExitDetail(exitCode(err))
}

func (state *serviceState) fenceLockerExit() {
	if state.locker != nil {
		select {
		case err := <-state.locker.done:
			state.observeLockerExit(err)
		default:
		}
	}
}

func (state *serviceState) observeLockerStartup(acknowledged bool) {
	// A queued callback cannot revive an already reaped child. An expired or
	// invalid datagram consumes this observation just like the valid callback.
	state.fenceLockerExit()
	if state.locker == nil {
		return
	}
	state.locker.startup = nil
	state.snapshot.Locker.StartupAcknowledged = acknowledged
	state.snapshot.Locker.Detail = "No startup report. Protection unconfirmed."
	if acknowledged {
		state.snapshot.Locker.Detail = "Startup reported. Protection unconfirmed."
	}
}
