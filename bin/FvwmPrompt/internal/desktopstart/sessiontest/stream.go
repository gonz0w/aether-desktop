// SPDX-License-Identifier: GPL-2.0-or-later

//go:build aether_session_test

// Package sessiontest adapts the freestanding frames to host test pipes.
// Only the test driver handles process identity and the startup record.
package sessiontest

import (
	"encoding/binary"
	"errors"
	"io"

	"github.com/fvwmorg/FvwmPrompt/internal/desktopstart"
)

type Exchange func(desktopstart.Frame) (desktopstart.Frame, error)

type Stream struct {
	end      desktopstart.Endpoint
	exchange Exchange
}

func Worker(record *desktopstart.Startup, epoch uint32, exchange Exchange) (*Stream, *Stream, error) {
	in, out, ok := record.Decode(desktopstart.Worker, epoch, 1)
	if !ok {
		return nil, nil, errors.New("invalid worker startup")
	}
	return &Stream{in, exchange}, &Stream{out, exchange}, nil
}

func Bind(source []byte, selector uint32, exchange Exchange) (*Stream, error) {
	if len(source) != 16 || binary.LittleEndian.Uint32(source[4:]) != selector {
		return nil, errors.New("wrong source")
	}
	word := binary.LittleEndian.Uint32
	end, ok := desktopstart.BindPipe(word(source), selector, word(source[8:]), word(source[12:]))
	if !ok {
		return nil, errors.New("invalid source")
	}
	return &Stream{end, exchange}, nil
}

func (s *Stream) transfer(frame desktopstart.Frame, ok bool, dst []byte) (int, error) {
	if !ok || s.exchange == nil {
		return 0, errors.New("invalid transfer")
	}
	reply, err := s.exchange(frame)
	if err != nil {
		s.exchange = nil
		return 0, err
	}
	n, valid := s.end.Complete(&reply, dst)
	if !valid || n < 0 {
		s.exchange = nil
		return 0, errors.New("pipe refused")
	}
	return int(n), nil
}

func (s *Stream) Read(data []byte) (int, error) {
	if len(data) == 0 {
		return 0, nil
	}
	f, ok := s.end.Read(min(16, len(data)))
	n, err := s.transfer(f, ok, data)
	if n == 0 && err == nil {
		return 0, io.EOF
	}
	return n, err
}

func (s *Stream) Write(data []byte) (int, error) {
	at := 0
	for at < len(data) {
		f, ok := s.end.Write(data[at:min(at+16, len(data))])
		n, err := s.transfer(f, ok, nil)
		if err != nil {
			return at, err
		}
		at += n
	}
	return at, nil
}

func (s *Stream) Close() error {
	f, ok := s.end.Close()
	_, err := s.transfer(f, ok, nil)
	return err
}
