// Copyright (c) 2026 FVWM-X contributors
//
// This program is free software; you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation; either version 2, or any later version.
package main

import (
	"bytes"
	"context"
	"errors"
	"fmt"
	"io"
	"os"
	"os/exec"
	"strconv"
	"strings"
	"time"
)

type idleSample struct {
	RSSKiB     int64
	Ticks      int64
	IntervalNS int64
	ResumeNS   int64
}

func idleProc(path string) ([]byte, error) {
	file, err := os.Open(path)
	if err != nil {
		return nil, err
	}
	defer file.Close()
	const limit = 16384
	data, err := io.ReadAll(io.LimitReader(file, limit+1))
	if err != nil || len(data) > limit {
		return nil, errors.New("invalid worker proc observation")
	}
	return data, nil
}

func idleRSS(root string) (int64, error) {
	data, err := idleProc(root + "/smaps_rollup")
	if err != nil {
		return 0, err
	}
	for _, line := range strings.Split(string(data), "\n") {
		fields := strings.Fields(line)
		if len(fields) == 3 && fields[0] == "Rss:" && fields[2] == "kB" {
			rss, err := strconv.ParseInt(fields[1], 10, 64)
			if err == nil && rss > 0 {
				return rss, nil
			}
		}
	}
	return 0, errors.New("missing worker resident memory")
}

func idleTicks(root string) (int64, error) {
	data, err := idleProc(root + "/stat")
	if err != nil {
		return 0, err
	}
	// The parenthesized comm field may itself contain spaces or ')'.
	end := strings.LastIndexByte(string(data), ')')
	if end < 0 {
		return 0, errors.New("invalid worker process status")
	}
	fields := strings.Fields(string(data[end+1:]))
	if len(fields) < 13 || fields[0] == "Z" || fields[0] == "X" {
		return 0, errors.New("worker exited during idle observation")
	}
	user, userErr := strconv.ParseInt(fields[11], 10, 64)
	system, systemErr := strconv.ParseInt(fields[12], 10, 64)
	const maximum = int64(^uint64(0) >> 1)
	if userErr != nil || systemErr != nil || user < 0 || system < 0 || user > maximum-system {
		return 0, errors.New("invalid worker CPU ticks")
	}
	return user + system, nil
}

func idlePause(ctx context.Context, duration time.Duration) error {
	timer := time.NewTimer(duration)
	defer timer.Stop()
	select {
	case <-ctx.Done():
		return ctx.Err()
	case <-timer.C:
		return nil
	}
}

func heldSample(path string, frame, want []byte) (idleSample, error) {
	var sample idleSample
	ctx, cancel := context.WithTimeout(context.Background(), 2*time.Second)
	defer cancel()
	cmd := exec.CommandContext(ctx, path, "--callback-v1")
	cmd.Env = []string{}
	cmd.WaitDelay = 50 * time.Millisecond
	var stdout, stderr capture
	cmd.Stdout, cmd.Stderr = &stdout, &stderr
	input, err := cmd.StdinPipe()
	if err != nil {
		return sample, err
	}
	defer input.Close()
	if err := cmd.Start(); err != nil {
		return sample, err
	}
	reaped := false
	defer func() {
		if !reaped {
			_ = cmd.Process.Kill()
			_ = cmd.Wait()
		}
	}()
	if n, err := input.Write(frame); err != nil || n != len(frame) {
		return sample, errors.New("worker frame write failed")
	}
	if err := idlePause(ctx, 50*time.Millisecond); err != nil {
		return sample, err
	}
	root := fmt.Sprintf("/proc/%d", cmd.Process.Pid)
	sample.RSSKiB, err = idleRSS(root)
	if err != nil {
		return idleSample{}, err
	}
	begin := time.Now()
	before, err := idleTicks(root)
	if err != nil {
		return idleSample{}, err
	}
	if err := idlePause(ctx, 250*time.Millisecond); err != nil {
		return idleSample{}, err
	}
	after, err := idleTicks(root)
	sample.IntervalNS = time.Since(begin).Nanoseconds()
	if err != nil || after < before {
		return idleSample{}, errors.New("invalid worker idle interval")
	}
	sample.Ticks = after - before
	resume := time.Now()
	if err := input.Close(); err != nil {
		return idleSample{}, err
	}
	err = cmd.Wait()
	reaped = true
	sample.ResumeNS = time.Since(resume).Nanoseconds()
	if err != nil || ctx.Err() != nil || len(stderr.data) != 0 || !bytes.Equal(stdout.data, want) {
		return idleSample{}, errors.New("worker did not return the exact callback reply")
	}
	return sample, nil
}
