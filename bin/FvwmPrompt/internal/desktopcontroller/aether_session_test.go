// SPDX-License-Identifier: GPL-2.0-or-later

//go:build aether_session_test

package desktopcontroller

import (
	"bytes"
	"context"
	"encoding/binary"
	"io"
	"os"
	"os/exec"
	"syscall"
	"testing"
	"time"

	"github.com/fvwmorg/FvwmPrompt/internal/desktopstart"
	"github.com/fvwmorg/FvwmPrompt/internal/desktopstart/sessiontest"
)

// The host relays complete messages on separate parent and worker routes.
// Each direction fits the 256-byte pipe, so no pending read is required.
func TestSessionStatus(t *testing.T) {
	ownerPath, workerPath := os.Getenv("FVWM_SESSION_OWNER"), os.Getenv("FVWM_SESSION_WORKER")
	if ownerPath == "" || workerPath == "" {
		t.Fatal("missing session fixtures")
	}
	ctx, cancel := context.WithTimeout(context.Background(), 12*time.Second)
	defer cancel()
	owner := exec.CommandContext(ctx, ownerPath)
	owner.Stderr = os.Stderr
	to, err := owner.StdinPipe()
	if err != nil {
		t.Fatal(err)
	}
	from, err := owner.StdoutPipe()
	if err != nil {
		t.Fatal(err)
	}
	if err = owner.Start(); err != nil {
		t.Fatal(err)
	}
	defer func() {
		cancel()
		if owner.ProcessState == nil {
			owner.Wait()
		}
	}()
	exchange := func(route byte, f desktopstart.Frame) (desktopstart.Frame, error) {
		var reply desktopstart.Frame
		if _, err := to.Write(append([]byte{route}, f[:]...)); err != nil {
			return reply, err
		}
		_, err := io.ReadFull(from, reply[:])
		return reply, err
	}
	stock := os.Getenv("FVWM_SESSION_STOCK") == "1"
	if stock {
		var panel desktopstart.Startup
		if _, err := io.ReadFull(from, panel[:]); err != nil {
			t.Fatal(err)
		}
		_, output, ok := panel.Decode(desktopstart.Panel, 1, 1)
		if !ok {
			t.Fatal("panel startup")
		}
		f, ok := output.Write([]byte{'P'})
		if !ok {
			t.Fatal("panel output")
		}
		if _, err := to.Write(f[:]); err != nil {
			t.Fatal(err)
		}
		var ack desktopstart.Frame
		if _, err := io.ReadFull(from, ack[:]); err != nil {
			t.Fatal(err)
		}
		if n, ok := output.Complete(&ack, nil); !ok || n != 1 {
			t.Fatal("manager acknowledgement")
		}
		t.Log("panel reply received by manager")
	}
	parent := func(f desktopstart.Frame) (desktopstart.Frame, error) { return exchange(0, f) }
	var stale desktopstart.Frame
	for epoch := 1; epoch <= 2; epoch++ {
		var child desktopstart.Startup
		if stock {
			if _, err := io.ReadFull(from, child[:]); err != nil {
				t.Fatal(err)
			}
		}
		var sources [64]byte
		if _, err := io.ReadFull(from, sources[:]); err != nil {
			t.Fatal(err)
		}
		if epoch == 2 {
			reply, err := parent(stale)
			if err != nil || int32(binary.LittleEndian.Uint32(reply[:])) != -9 {
				t.Fatal("old generation accepted", reply, err)
			}
		}
		var ends [4]*sessiontest.Stream
		for i := range ends {
			ends[i], err = sessiontest.Bind(sources[i*16:(i+1)*16], uint32(i+3), parent)
			if err != nil {
				t.Fatal(err)
			}
		}
		if ends[0].Close() != nil || ends[3].Close() != nil {
			t.Fatal("parent close")
		}
		input, err := workerRequest("status", values{"system": "Aether"})
		if err != nil {
			t.Fatal(err)
		}
		if _, err = ends[1].Write(input); err != nil {
			t.Fatal(err)
		}
		if err = ends[1].Close(); err != nil {
			t.Fatal(err)
		}
		startup := append(sources[:16:16], sources[48:]...)
		if stock {
			// The expected generation belongs to the relay, outside the record.
			startup = append([]byte{byte(epoch)}, child[:]...)
		}
		relayWorker(t, ctx, workerPath, startup, func(f desktopstart.Frame) (desktopstart.Frame, error) {
			if epoch == 1 && f[0] == 1 {
				stale = f
			}
			return exchange(1, f)
		})
		data, err := io.ReadAll(io.LimitReader(ends[2], 257))
		if err != nil || string(data) != desktopstart.AetherStatusReply {
			t.Fatal(string(data), err)
		}
		if _, err = workerResult(data); err != nil {
			t.Fatal(err)
		}
		if err = ends[2].Close(); err != nil {
			t.Fatal(err)
		}
		if _, err = to.Write(bytes.Repeat([]byte{2}, 33)); err != nil {
			t.Fatal(err)
		}
		t.Logf("generation %d: request %d, response %d, worker reaped", epoch, len(input), len(data))
	}
	to.Close()
	if err = owner.Wait(); err != nil {
		t.Fatal(err)
	}
}

func relayWorker(t *testing.T, ctx context.Context, path string, startup []byte, exchange sessiontest.Exchange) {
	t.Helper()
	ctx, cancel := context.WithTimeout(ctx, 6*time.Second)
	defer cancel()
	in, to, err := os.Pipe()
	if err != nil {
		t.Fatal(err)
	}
	defer in.Close()
	defer to.Close()
	from, out, err := os.Pipe()
	if err != nil {
		t.Fatal(err)
	}
	defer from.Close()
	defer out.Close()
	cmd := exec.CommandContext(ctx, path, "-test.run=^TestSessionWorker$")
	cmd.Env = append(os.Environ(), "FVWM_SESSION_PEER=worker")
	cmd.SysProcAttr = &syscall.SysProcAttr{Setpgid: true}
	cmd.ExtraFiles = []*os.File{in, out}
	cmd.Stdout, cmd.Stderr = os.Stderr, os.Stderr
	if err = cmd.Start(); err != nil {
		t.Fatal(err)
	}
	defer func() {
		cancel()
		if cmd.ProcessState == nil {
			cmd.Wait()
		}
	}()
	in.Close()
	out.Close()
	if _, err = to.Write(startup); err != nil {
		t.Fatal(err)
	}
	for {
		var f desktopstart.Frame
		_, err = io.ReadFull(from, f[:])
		if err == io.EOF {
			break
		}
		if err != nil {
			t.Fatal(err)
		}
		reply, err := exchange(f)
		if err != nil {
			t.Fatal(err)
		}
		if _, err = to.Write(reply[:]); err != nil {
			t.Fatal(err)
		}
	}
	if err = cmd.Wait(); err != nil {
		t.Fatal(err)
	}
}
