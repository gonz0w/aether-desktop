// This program is free software under the GNU General Public License,
// version 2 or (at your option) any later version.

package archiveeval

import (
	"archive/zip"
	"bytes"
	"context"
	"encoding/binary"
	"errors"
	"fmt"
	"io"
	"os"
	"os/exec"
	"reflect"
	"strings"
	"syscall"
	"testing"
	"time"
)

const worker = "./native/worker"

func nativeRun(ctx context.Context, format, op string, data []byte, limit int, u *usage) ([]byte, error) {
	if len(data) > maxEncoded || limit < 0 || limit > maxEncoded {
		return nil, errors.New("native I/O limit")
	}
	deadline, stop := context.WithTimeout(ctx, 4*time.Second)
	defer stop()
	cmd := exec.CommandContext(deadline, worker, format, op)
	start := time.Now()
	result, err := supervise(deadline, cmd, bytes.NewReader(data), limit)
	if err == nil && u != nil {
		state := cmd.ProcessState
		*u = usage{time.Since(start).Nanoseconds(), (state.UserTime() + state.SystemTime()).Nanoseconds(), state.SysUsage().(*syscall.Rusage).Maxrss}
	}
	return result, err
}

// Frame the validated source without another archive library in the
// creation path. The same header precedes each native response record.
func nativeCreate(ctx context.Context, format string, entries []Entry, u *usage) ([]byte, error) {
	if err := admit(ctx, entries); err != nil {
		return nil, err
	}
	var buf [32768]byte
	out := boundedOutput{ctx: ctx}
	for _, e := range entries {
		header := binary.LittleEndian.AppendUint32([]byte{byte(len(e.Name))}, uint32(e.Size))
		if _, err := out.Write(append(header, e.Name...)); err != nil {
			return nil, err
		}
		if err := copyEntry(ctx, &out, e, buf[:]); err != nil {
			return nil, err
		}
	}
	return nativeRun(ctx, format, "create", out.data.Bytes(), maxEncoded, u)
}

// Check each returned name and declared length against preflight before
// slicing any body. Only a complete extraction earns a content manifest.
func decodeNative(ctx context.Context, data []byte, labels []Record, extract bool) ([]Record, error) {
	entries := make([]Entry, 0, len(labels))
	for _, e := range labels {
		if err := ctx.Err(); err != nil {
			return nil, err
		}
		end := 5 + len(e.Name)
		if len(data) < end || int(data[0]) != len(e.Name) || int64(binary.LittleEndian.Uint32(data[1:5])) != e.Size || string(data[5:end]) != e.Name {
			return nil, errors.New("native metadata mismatch")
		}
		data = data[end:]
		if extract {
			if int64(len(data)) < e.Size {
				return nil, io.ErrUnexpectedEOF
			}
			entries = append(entries, Entry{Kind: KindFile, Name: e.Name, Size: e.Size, Reader: bytes.NewReader(data[:e.Size])})
			data = data[e.Size:]
		}
	}
	if len(data) != 0 {
		return nil, errors.New("trailing native output")
	}
	if extract {
		return BuildManifest(ctx, entries)
	}
	if err := ctx.Err(); err != nil {
		return nil, err
	}
	return labels, nil
}

func nativeInspect(ctx context.Context, a adapter, data []byte, extract bool, u *usage) ([]Record, error) {
	// Restrict raw layouts before libarchive can interpret extensions,
	// follow format hints or skip unsupported members.
	labels, err := a.inspect(ctx, data, false)
	if err != nil {
		return nil, err
	}
	op := "list"
	limit := 0
	for _, e := range labels {
		limit += 5 + len(e.Name)
		if extract {
			limit += int(e.Size)
		}
	}
	if extract {
		op = "extract"
	}
	response, err := nativeRun(ctx, a.name, op, data, limit, u)
	if err != nil {
		return nil, err
	}
	return decodeNative(ctx, response, labels, extract)
}

func requireNative(t *testing.T) {
	t.Helper()
	if os.Getenv("ARCHIVE_NATIVE") != "1" {
		t.Skip("requires pinned libarchive lab")
	}
}

// Isolate the terminator difference on a disposable diagnostic copy.
// Neither the measured inputs nor the independent readback use this copy.
func checkNativeUSTAR(t *testing.T, a adapter, data []byte, want []Record) {
	t.Helper()
	ctx := context.Background()
	if _, err := a.inspect(ctx, data, false); err == nil {
		t.Fatal("unexpected USTAR profile change")
	}
	diagnostic := bytes.Clone(data)
	rest := diagnostic
	for _, e := range want {
		next := 512 + (int(e.Size)+511)/512*512
		if len(rest) < next || rest[135] != ' ' || rest[147] != ' ' || string(rest[257:265]) != "ustar\x0000" {
			t.Fatal("native USTAR header changed")
		}
		rest[135], rest[147] = 0, 0
		fixChecksum(rest)
		rest = rest[next:]
	}
	if got, err := a.inspect(ctx, diagnostic, true); err != nil || !reflect.DeepEqual(got, want) {
		t.Fatal("USTAR terminator control", err)
	}
}

func TestNativeArchive(t *testing.T) {
	requireNative(t)
	ctx := context.Background()
	for _, a := range adapters {
		for _, set := range sets {
			t.Run(a.name+"/"+set, func(t *testing.T) {
				want, err := BuildManifest(ctx, workload(set))
				if err != nil {
					t.Fatal(err)
				}
				labels := make([]Record, len(want))
				for i, e := range want {
					labels[i] = Record{Name: e.Name, Size: e.Size}
				}
				input, err := a.create(ctx, workload(set))
				if err != nil {
					t.Fatal(err)
				}
				reference, err := nativeCreate(ctx, a.name, workload(set), nil)
				if err != nil {
					t.Fatal("create", err)
				}
				crossCheck(t, a.name, reference, want)
				t.Logf("native bytes %d", len(reference))
				// Record exactly which native outputs fit the strict Go reader.
				if a.name == "ustar" && len(want) > 0 {
					checkNativeUSTAR(t, a, reference, want)
				} else if a.name == "zip" && len(want) > 0 {
					zr, err := zip.NewReader(bytes.NewReader(reference), int64(len(reference)))
					if err != nil || len(zr.File) != len(want) {
						t.Fatal("native directory", err)
					}
					for _, f := range zr.File {
						if f.Flags != 8 || len(f.Extra) != 24 || f.Method != zip.Store || !f.Mode().IsRegular() {
							t.Fatal("native ZIP metadata changed", f.Flags, len(f.Extra))
						}
					}
					if _, err := a.inspect(ctx, reference, false); err == nil {
						t.Fatal("unexpected ZIP profile change")
					}
				} else if got, err := a.inspect(ctx, reference, true); err != nil || !reflect.DeepEqual(got, want) {
					t.Fatal("Go readback", err)
				}
				for sample := 1; sample <= 5; sample++ {
					for _, op := range []string{"startup", "create", "list", "extract"} {
						var u usage
						var source []Entry
						if op == "create" {
							source = workload(set)
						}
						start := time.Now()
						switch op {
						case "startup":
							if _, err := nativeRun(ctx, a.name, op, nil, 0, &u); err != nil {
								t.Fatal(op, err)
							}
						case "create":
							got, err := nativeCreate(ctx, a.name, source, &u)
							if err != nil || !bytes.Equal(got, reference) {
								t.Fatal("unstable creation", err)
							}
						default:
							expected := labels
							if op == "extract" {
								expected = want
							}
							got, err := nativeInspect(ctx, a, input, op == "extract", &u)
							if err != nil || !reflect.DeepEqual(got, expected) {
								t.Fatal(op, err)
							}
						}
						fmt.Printf("native %s %s %s %d %d %d %d %d\n", a.name, set, op, sample, time.Since(start).Nanoseconds(), u.wall, u.cpu, u.rss)
					}
				}
			})
		}
	}
}

func TestNativeLimits(t *testing.T) {
	requireNative(t)
	ctx := context.Background()
	for _, a := range adapters {
		t.Run(a.name, func(t *testing.T) {
			for _, name := range []string{strings.Repeat("x", 100), "a/b/c/d/e/f/g/h"} {
				entries := func() []Entry { return []Entry{manifestFile(name, 0)} }
				want, err := BuildManifest(ctx, entries())
				if err != nil {
					t.Fatal(err)
				}
				encoded, err := nativeCreate(ctx, a.name, entries(), nil)
				if err != nil {
					t.Fatal(err)
				}
				crossCheck(t, a.name, encoded, want)
				source, err := a.create(ctx, entries())
				if err != nil {
					t.Fatal(err)
				}
				got, err := nativeInspect(ctx, a, source, true, nil)
				if err != nil || !reflect.DeepEqual(got, want) {
					t.Fatal("boundary", err)
				}
			}
			for _, bad := range [][]Entry{
				{manifestFile(strings.Repeat("x", 101), 0)}, {manifestFile("a/b/c/d/e/f/g/h/i", 0)},
				{manifestFile("../escape", 0)}, {manifestFile("x", MaxFileBytes+1)},
				{manifestFile("x", 0), manifestFile("x", 0)}, {manifestFile("x/y", 0), manifestFile("x", 0)},
				append(workload("count"), manifestFile("extra", 0)), append(workload("bytes"), manifestFile("extra", 1)),
				{{Name: "x", Kind: "symlink", Reader: strings.NewReader("")}},
				{{Name: "x", Kind: KindFile, Size: 3, Reader: strings.NewReader("ab")}},
			} {
				if out, err := nativeCreate(ctx, a.name, bad, nil); err == nil || out != nil {
					t.Fatal("accepted invalid source")
				}
			}
			data, err := a.create(ctx, workload("mixed"))
			if err != nil {
				t.Fatal(err)
			}
			link, size, compression := bytes.Clone(data), bytes.Clone(data), bytes.Clone(data)
			if a.name == "ustar" {
				link[156] = '2'
				fixChecksum(link)
				size[124] = '7'
				fixChecksum(size)
				compression[0], compression[1] = 31, 139
			} else {
				dir := int(zip32(data, len(data)-6))
				zipSet32(link, dir+38, (0xa000|0600)<<16)
				zipSet32(size, 22, 42)
				zipSet16(compression, 8, 8)
				zipSet16(compression, dir+10, 8)
			}
			for _, bad := range [][]byte{nil, link, size, compression, data[:len(data)-1], data[:len(data)/2], make([]byte, maxEncoded+1)} {
				for _, extract := range []bool{false, true} {
					if got, err := nativeInspect(ctx, a, bad, extract, nil); err == nil || got != nil {
						t.Fatal("accepted malformed archive")
					}
				}
			}
			changed := bytes.Clone(data)
			if a.name == "zip" {
				changed[30+len("notes/read me.txt")] ^= 1
				if got, err := nativeInspect(ctx, a, changed, true, nil); err == nil || got != nil {
					t.Fatal("ZIP checksum ignored")
				}
			} else {
				changed[512] ^= 1
				got, err := nativeInspect(ctx, a, changed, true, nil)
				want, sourceErr := BuildManifest(ctx, workload("mixed"))
				if err != nil || sourceErr != nil || len(got) != len(want) || got[0].SHA256 == want[0].SHA256 {
					t.Fatal("USTAR digest change missed", err, sourceErr)
				}
			}
			// Bypass framing at the test boundary to exercise the worker's own
			// short-record, bad length, and failed output paths.
			for _, bad := range [][]byte{{1}, {0, 0, 0, 0, 0}, {1, 1, 0, 0, 0, 'x'}, {1, 255, 255, 255, 255, 'x'}, make([]byte, maxEncoded)} {
				if out, err := nativeRun(ctx, a.name, "create", bad, maxEncoded, nil); err == nil || out != nil {
					t.Fatal("accepted bad record")
				}
			}
			if out, err := nativeRun(ctx, a.name, "extract", data, 1, nil); err == nil || out != nil {
				t.Fatal("partial output")
			}
			cancelled, cancel := context.WithCancel(ctx)
			cancel()
			if out, err := nativeRun(cancelled, a.name, "list", data, maxEncoded, nil); !errors.Is(err, context.Canceled) || out != nil {
				t.Fatal("cancel", err)
			}
			r, w, err := os.Pipe()
			if err != nil {
				t.Fatal(err)
			}
			defer r.Close()
			defer w.Close()
			deadline, stop := context.WithTimeout(ctx, 500*time.Millisecond)
			defer stop()
			cmd := exec.CommandContext(deadline, worker, a.name, "extract")
			out, err := supervise(deadline, cmd, r, maxEncoded)
			if out != nil || !errors.Is(err, context.DeadlineExceeded) || cmd.ProcessState == nil || cmd.ProcessState.ExitCode() != -1 {
				t.Fatal("deadline or reap", err)
			}
		})
	}
}

func TestNativeResponse(t *testing.T) {
	labels := []Record{{Name: "x", Size: 1}}
	for _, bad := range [][]byte{nil, {1, 1, 0, 0, 0, 'x'}, {1, 1, 0, 0, 0, 'y', 1}, {1, 2, 0, 0, 0, 'x', 1}, {1, 1, 0, 0, 0, 'x', 1, 2}} {
		if got, err := decodeNative(context.Background(), bad, labels, true); err == nil || got != nil {
			t.Fatal("invalid response accepted")
		}
	}
}
