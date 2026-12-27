// This program is free software under the GNU General Public License,
// version 2 or (at your option) any later version.

package archiveeval

import (
	"bytes"
	"context"
	"crypto/sha256"
	"errors"
	"fmt"
	"io"
	"os"
	"os/exec"
	"path/filepath"
	"reflect"
	"syscall"
	"testing"
	"time"
)

const tarPath = "/usr/bin/tar"

type cappedPipe struct {
	data  bytes.Buffer
	limit int
}

func (p *cappedPipe) Write(b []byte) (int, error) {
	if len(b) > p.limit-p.data.Len() {
		return 0, errors.New("utility output exceeded limit")
	}
	return p.data.Write(b)
}

// Only fixed, single-process commands are used. No shell, inherited
// TAR_OPTIONS, external filters, archive filenames or user arguments.
func supervise(ctx context.Context, cmd *exec.Cmd, input io.Reader, limit int) ([]byte, error) {
	out, diag := cappedPipe{limit: limit}, cappedPipe{limit: 4096}
	cmd.Env = []string{"LC_ALL=C"}
	cmd.Stdin = input
	cmd.Stdout, cmd.Stderr = &out, &diag
	cmd.WaitDelay = 250 * time.Millisecond
	err := cmd.Run()
	if ctx.Err() != nil {
		return nil, ctx.Err()
	}
	if err != nil || diag.data.Len() != 0 {
		return nil, fmt.Errorf("utility failed (%v), diagnostic bytes %d", err, diag.data.Len())
	}
	return out.data.Bytes(), nil
}

type usage struct{ wall, cpu, rss int64 }

func runTar(parent context.Context, dir string, args []string, input []byte, limit int, measure *usage) ([]byte, error) {
	if len(input) > maxEncoded || limit < 0 || limit > maxEncoded {
		return nil, errors.New("invalid utility bounds")
	}
	ctx, cancel := context.WithTimeout(parent, 4*time.Second)
	defer cancel()
	cmd := exec.CommandContext(ctx, tarPath, args...)
	cmd.Dir = dir
	start := time.Now()
	data, err := supervise(ctx, cmd, bytes.NewReader(input), limit)
	elapsed := time.Since(start)
	if measure != nil && err == nil {
		state := cmd.ProcessState
		*measure = usage{elapsed.Nanoseconds(), (state.UserTime() + state.SystemTime()).Nanoseconds(), state.SysUsage().(*syscall.Rusage).Maxrss}
	}
	return data, err
}

// Use only a fresh test-owned directory. The fixture bytes are prepared
// once, outside timed launches. There is no destination tree for extraction.
func prepareTar(t *testing.T, entries []Entry) (string, []byte) {
	t.Helper()
	ctx := context.Background()
	if err := admit(ctx, entries); err != nil {
		t.Fatal(err)
	}
	dir := t.TempDir()
	var names bytes.Buffer
	var buf [32768]byte
	for _, e := range entries {
		path := filepath.Join(dir, e.Name)
		if err := os.MkdirAll(filepath.Dir(path), 0700); err != nil {
			t.Fatal(err)
		}
		f, err := os.OpenFile(path, os.O_WRONLY|os.O_CREATE|os.O_EXCL, 0600)
		if err != nil {
			t.Fatal(err)
		}
		err = copyEntry(ctx, f, e, buf[:])
		closeErr := f.Close()
		if err != nil || closeErr != nil {
			t.Fatal(err, closeErr)
		}
		names.WriteString(e.Name)
		names.WriteByte(0)
	}
	return dir, names.Bytes()
}

func createTar(ctx context.Context, dir string, names []byte, measure *usage) ([]byte, error) {
	return runTar(ctx, dir, []string{"--create", "--format=ustar", "--blocking-factor=1", "--file=-",
		"--numeric-owner", "--owner=0", "--group=0", "--mtime=@0", "--mode=0600",
		"--no-recursion", "--null", "--verbatim-files-from", "--files-from=-"}, names, maxEncoded, measure)
}

// GNU tar -O concatenates members. Obtain boundaries from the strict
// parser before launch. Printed labels are never used as identities.
func inspectTar(ctx context.Context, data []byte, extract bool, measure *usage) ([]Record, error) {
	a := adapter{"ustar", writeUSTAR, openUSTAR}
	list, err := a.inspect(ctx, data, false)
	if err != nil {
		return nil, err
	}
	if !extract {
		_, err = runTar(ctx, "", []string{"--list", "--file=-"}, data, MaxFiles*(MaxPathBytes+1), measure)
		if err != nil {
			return nil, err
		}
		return list, nil
	}
	total := 0
	for _, e := range list {
		total += int(e.Size)
	}
	body, err := runTar(ctx, "", []string{"--extract", "--to-stdout", "--file=-"}, data, total, measure)
	if err != nil {
		return nil, err
	}
	if len(body) != total {
		return nil, io.ErrUnexpectedEOF
	}
	entries := make([]Entry, 0, len(list))
	for _, e := range list {
		entries = append(entries, Entry{Kind: KindFile, Name: e.Name, Size: e.Size, Reader: bytes.NewReader(body[:e.Size])})
		body = body[e.Size:]
	}
	return BuildManifest(ctx, entries)
}

func requireTar(t *testing.T) {
	t.Helper()
	if os.Getenv("ARCHIVE_GNU") != "1" {
		t.Skip("requires pinned offline GNU tar lab")
	}
	data, err := os.ReadFile(tarPath)
	if err != nil || fmt.Sprintf("%x", sha256.Sum256(data)) != "241a4105e9efc361cbb54aa314b7449540f85bd1d97637b4db2dae6191033dc5" {
		t.Fatal("unexpected GNU tar binary", err)
	}
}

func TestGNUTar(t *testing.T) {
	requireTar(t)
	ctx := context.Background()
	for _, set := range sets {
		t.Run(set, func(t *testing.T) {
			want, err := BuildManifest(ctx, workload(set))
			if err != nil {
				t.Fatal(err)
			}
			labels := make([]Record, len(want))
			for i, e := range want {
				labels[i] = Record{Name: e.Name, Size: e.Size}
			}
			dir, names := prepareTar(t, workload(set))
			data, err := createTar(ctx, dir, names, nil)
			if err != nil {
				t.Fatal(err)
			}
			crossCheck(t, "ustar", data, want)
			control, err := (adapter{"ustar", writeUSTAR, openUSTAR}).create(ctx, workload(set))
			if err != nil {
				t.Fatal(err)
			}
			got, err := inspectTar(ctx, control, true, nil)
			if err != nil || !reflect.DeepEqual(got, want) {
				t.Fatal("Go input", err)
			}
			t.Logf("encoded bytes %d", len(data))
			for i := 0; i < 5; i++ {
				for _, op := range []string{"startup", "create", "list", "extract"} {
					var u usage
					start := time.Now()
					switch op {
					case "startup":
						if _, err := runTar(ctx, "", []string{"--version"}, nil, 4096, &u); err != nil {
							t.Fatal(err)
						}
					case "create":
						again, err := createTar(ctx, dir, names, &u)
						if err != nil || !bytes.Equal(again, data) {
							t.Fatal("nonrepeatable archive", err)
						}
					case "list":
						list, err := inspectTar(ctx, data, false, &u)
						if err != nil || !reflect.DeepEqual(list, labels) {
							t.Fatal("list", err)
						}
					case "extract":
						got, err := inspectTar(ctx, data, true, &u)
						if err != nil || !reflect.DeepEqual(got, want) {
							t.Fatal("extract", err)
						}
					}
					fmt.Printf("sample %s %s %d %d %d %d %d\n", set, op, i+1, time.Since(start).Nanoseconds(), u.wall, u.cpu, u.rss)
				}
			}
		})
	}
}

func TestGNURefusals(t *testing.T) {
	requireTar(t)
	ctx := context.Background()
	dir, names := prepareTar(t, workload("mixed"))
	data, err := createTar(ctx, dir, names, nil)
	if err != nil {
		t.Fatal(err)
	}
	link := bytes.Clone(data)
	link[156] = '2'
	fixChecksum(link)
	badSize := bytes.Clone(data)
	badSize[124] = '7'
	fixChecksum(badSize)
	badHeader := bytes.Clone(data)
	badHeader[0] ^= 1
	for _, bad := range [][]byte{link, badSize, badHeader, data[:len(data)-1], {31, 139, 8}, make([]byte, maxEncoded+1)} {
		for _, extract := range []bool{false, true} {
			if result, err := inspectTar(ctx, bad, extract, nil); err == nil || result != nil {
				t.Fatal("invalid input accepted")
			}
		}
	}
	if out, err := createTar(ctx, dir, append(bytes.Clone(names), []byte("missing\x00")...), nil); err == nil || out != nil {
		t.Fatal("partial creation")
	}
	if out, err := runTar(ctx, "", []string{"--extract", "--to-stdout", "--file=-"}, data, 12, nil); err == nil || out != nil {
		t.Fatal("output overflow")
	}
	cancelCtx, cancel := context.WithCancel(ctx)
	cancel()
	if out, err := createTar(cancelCtx, dir, names, nil); !errors.Is(err, context.Canceled) || out != nil {
		t.Fatal("cancellation", err)
	}
	// Keep a pipe open without supplying any input. Wait must reclaim tar.
	r, w, err := os.Pipe()
	if err != nil {
		t.Fatal(err)
	}
	defer r.Close()
	defer w.Close()
	deadline, stop := context.WithTimeout(ctx, 500*time.Millisecond)
	defer stop()
	cmd := exec.CommandContext(deadline, tarPath, "--list", "--file=-")
	out, err := supervise(deadline, cmd, r, 1024)
	if out != nil || !errors.Is(err, context.DeadlineExceeded) || cmd.ProcessState == nil || cmd.ProcessState.ExitCode() != -1 {
		t.Fatal("deadline or reap", err)
	}
}
