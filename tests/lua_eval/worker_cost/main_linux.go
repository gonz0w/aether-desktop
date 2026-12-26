// This program is free software under the GNU General Public License,
// version 2 or (at your option) any later version.

// Standalone Linux comparison of the two trusted, disposable test workers.
package main

import (
	"bytes"
	"context"
	"crypto/sha256"
	"encoding/binary"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"os"
	"os/exec"
	"syscall"
	"time"
)

const event = `{"version":1,"event":"appearance","script":"9007199254740993","id":"18446744073709551615","palette":"grove","appearance":"dark"}`
const reply = `{"action":"validate","id":"18446744073709551615","palette":"ink","script":"9007199254740993","version":1}`

type capture struct{ data []byte }

func (c *capture) Write(p []byte) (int, error) {
	if len(p) > 256-len(c.data) {
		return 0, errors.New("excess worker output")
	}
	c.data = append(c.data, p...)
	return len(p), nil
}

type request struct {
	mode        string
	input, want []byte
}

func requests(source []byte) ([]request, error) {
	if len(source) == 0 || len(source) > 4096 {
		return nil, errors.New("invalid source size")
	}
	frame := binary.BigEndian.AppendUint16(nil, uint16(len(source)))
	frame = append(frame, source...)
	frame = append(frame, event...)
	return []request{
		{"", []byte(event), []byte(reply)},
		{"--preflight-v1", source, []byte("ready")},
		{"--callback-v1", frame, []byte(reply)},
	}, nil
}

type sample struct{ WallNS, CPUNS, MaxRSSKiB int64 }

func measure(path string, r request) (sample, error) {
	ctx, cancel := context.WithTimeout(context.Background(), 2*time.Second)
	defer cancel()
	cmd := exec.CommandContext(ctx, path)
	if r.mode != "" {
		cmd.Args = append(cmd.Args, r.mode)
	}
	cmd.Env = []string{}
	var out, diag capture
	cmd.Stdin, cmd.Stdout, cmd.Stderr = bytes.NewReader(r.input), &out, &diag
	start := time.Now()
	err := cmd.Run()
	elapsed := time.Since(start)
	if err != nil {
		return sample{}, err
	}
	if !bytes.Equal(out.data, r.want) || len(diag.data) != 0 {
		return sample{}, errors.New("unexpected worker reply")
	}
	cpu := cmd.ProcessState.UserTime() + cmd.ProcessState.SystemTime()
	usage := cmd.ProcessState.SysUsage().(*syscall.Rusage)
	return sample{elapsed.Nanoseconds(), cpu.Nanoseconds(), usage.Maxrss}, nil
}

type observation struct {
	Engine                     string
	Fixed, Preflight, Callback sample
	Held                       idleSample
}

func digest(path string) (string, error) {
	f, err := os.Open(path)
	if err != nil {
		return "", err
	}
	defer f.Close()
	h := sha256.New()
	if _, err := io.Copy(h, f); err != nil {
		return "", err
	}
	return fmt.Sprintf("%x", h.Sum(nil)), nil
}

func run() error {
	const sourcePath = "../palette/palette.lua"
	source, err := os.ReadFile(sourcePath)
	if err != nil {
		return err
	}
	work, err := requests(source)
	if err != nil {
		return err
	}
	paths := []string{"/tmp/official-worker", "/tmp/palette-worker"}
	hashes := map[string]string{}
	for _, path := range []string{paths[0], paths[1], sourcePath, "main_linux.go", "idle_linux.go"} {
		hashes[path], err = digest(path)
		if err != nil {
			return err
		}
	}

	// Keep the held-input samples separate. Launch wall time includes
	// request transfer, the full evaluation and reaping, with no pause.
	var rows []observation
	for pair := 0; pair < 10; pair++ {
		for j := 0; j < 2; j++ {
			path := paths[(pair+j)%2]
			row := observation{Engine: path}
			for i, dst := range []*sample{&row.Fixed, &row.Preflight, &row.Callback} {
				*dst, err = measure(path, work[i])
				if err != nil {
					return fmt.Errorf("%s %q: %w", path, work[i].mode, err)
				}
			}
			row.Held, err = heldSample(path, work[2].input, work[2].want)
			if err != nil {
				return fmt.Errorf("%s held: %w", path, err)
			}
			rows = append(rows, row)
		}
	}
	return json.NewEncoder(os.Stdout).Encode(struct {
		SHA256  map[string]string
		Samples []observation
	}{hashes, rows})
}

func main() {
	if err := run(); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}
