// Copyright (c) 2026 FVWM-X contributors
//
// This program is free software; you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation; either version 2, or any later version.

package archiveeval

import (
	"bytes"
	"context"
	"encoding/json"
	"errors"
	"io"
	"os"
	"os/exec"
	"reflect"
	"strings"
	"testing"
	"time"
)

var adapters = []adapter{{"ustar", writeUSTAR, openUSTAR}, {"zip", writeZIP, openZIP}}
var sets = []string{"empty", "mixed", "count", "bytes"}

// The independent reader sees only the generated positive fixtures.
// It never receives negative cases and never extracts to a filesystem.
func crossCheck(t *testing.T, format string, data []byte, want []Record) {
	t.Helper()
	ctx, cancel := context.WithTimeout(context.Background(), 4*time.Second)
	defer cancel()
	cmd := exec.CommandContext(ctx, "python3", "-I", "-B", "readback.py", format)
	cmd.Stdin = bytes.NewReader(data)
	cmd.Stderr = os.Stderr
	out, err := cmd.Output()
	if err != nil {
		t.Fatal(err)
	}
	var got []Record
	if err = json.Unmarshal(out, &got); err != nil || !reflect.DeepEqual(got, want) {
		t.Fatal("independent digest or order mismatch", err)
	}
}

func TestRoundTrip(t *testing.T) {
	ctx := context.Background()
	for _, a := range adapters {
		for _, set := range sets {
			t.Run(a.name+"/"+set, func(t *testing.T) {
				want, err := BuildManifest(ctx, workload(set))
				if err != nil {
					t.Fatal(err)
				}
				data, err := a.create(ctx, workload(set))
				if err != nil {
					t.Fatal(err)
				}
				t.Logf("encoded bytes %d", len(data))
				again, err := a.create(ctx, workload(set))
				if err != nil || !bytes.Equal(again, data) {
					t.Fatal("non-repeatable creation", err)
				}
				if os.Getenv("ARCHIVE_CROSSCHECK") == "1" {
					crossCheck(t, a.name, data, want)
				}
				got, err := a.inspect(ctx, data, true)
				if err != nil || !reflect.DeepEqual(got, want) {
					t.Fatal("content mismatch", err)
				}
				for i := range want {
					want[i].SHA256 = ""
				}
				list, err := a.inspect(ctx, data, false)
				if err != nil || !reflect.DeepEqual(list, want) {
					t.Fatal("listing mismatch", err)
				}
			})
		}
	}
}

type failedSink struct{}

func (failedSink) Write([]byte) (int, error) { return 0, io.ErrClosedPipe }

func TestAdapterLimits(t *testing.T) {
	ctx := context.Background()
	for _, a := range adapters {
		t.Run(a.name, func(t *testing.T) {
			for _, entries := range [][]Entry{
				{manifestFile("../other", 1)}, {manifestFile("/absolute", 0)},
				{manifestFile("a", 1), manifestFile("a/b", 0)},
				{manifestFile("a", 1), manifestFile("a", 1)},
				{manifestFile("x", MaxFileBytes+1)},
				append(workload("count"), manifestFile("extra", 0)),
				append(workload("bytes"), manifestFile("extra", 1)),
				{{Kind: "symlink", Name: "a", Reader: strings.NewReader("")}},
				{{Kind: KindFile, Name: "a", Size: 1, Reader: strings.NewReader("xy")}},
				{{Kind: KindFile, Name: "a", Size: 2, Reader: strings.NewReader("x")}},
			} {
				if data, err := a.create(ctx, entries); err == nil || data != nil {
					t.Fatal("returned invalid archive")
				}
			}
			if err := a.write(ctx, failedSink{}, workload("mixed")); err == nil {
				t.Fatal("lost output error")
			}
			data, err := a.create(ctx, workload("mixed"))
			if err != nil {
				t.Fatal(err)
			}
			for _, bad := range [][]byte{nil, data[:len(data)-1], data[:len(data)/2], append(bytes.Clone(data), 1), make([]byte, maxEncoded+1)} {
				for _, extract := range []bool{false, true} {
					if result, err := a.inspect(ctx, bad, extract); err == nil || result != nil {
						t.Fatal("accepted invalid input", len(bad))
					}
				}
			}
			cancelled, stop := context.WithCancel(ctx)
			stop()
			if result, err := a.inspect(cancelled, data, true); !errors.Is(err, context.Canceled) || result != nil {
				t.Fatal("missed cancellation", err)
			}
			during, cancel := context.WithCancel(ctx)
			defer cancel()
			entries := workload("mixed")
			entries[1].Reader = manifestReader(func([]byte) (int, error) { cancel(); return 0, io.EOF })
			if got, err := a.create(during, entries); !errors.Is(err, context.Canceled) || got != nil {
				t.Fatal("partial archive", err)
			}
		})
	}
	w := boundedOutput{ctx: ctx}
	if n, err := w.Write(make([]byte, maxEncoded)); n != maxEncoded || err != nil {
		t.Fatal(n, err)
	}
	if n, err := w.Write([]byte{0}); n != 0 || err == nil {
		t.Fatal("accepted excess output")
	}
}

func TestPathBoundaries(t *testing.T) {
	ctx := context.Background()
	for _, a := range adapters {
		for _, path := range []string{strings.Repeat("a", 100), "a/b/c/d/e/f/g/h"} {
			data, err := a.create(ctx, []Entry{manifestFile(path, 0)})
			if err != nil {
				t.Fatal(a.name, err)
			}
			got, err := a.inspect(ctx, data, true)
			if err != nil || len(got) != 1 || got[0].Name != path {
				t.Fatal(a.name, err)
			}
		}
		for _, path := range []string{strings.Repeat("a", 101), "a/b/c/d/e/f/g/h/i"} {
			if data, err := a.create(ctx, []Entry{manifestFile(path, 0)}); err == nil || data != nil {
				t.Fatal(a.name, "accepted path beyond limit")
			}
		}
	}
}

func BenchmarkArchive(b *testing.B) {
	ctx := context.Background()
	for _, a := range adapters {
		for _, set := range sets {
			data, err := a.create(ctx, workload(set))
			if err != nil {
				b.Fatal(err)
			}
			for _, op := range []string{"create", "list", "extract"} {
				b.Run(a.name+"/"+set+"/"+op, func(b *testing.B) {
					for i := 0; i < b.N; i++ {
						if op == "create" {
							b.StopTimer()
							entries := workload(set)
							b.StartTimer()
							if _, err := a.create(ctx, entries); err != nil {
								b.Fatal(err)
							}
						} else if _, err := a.inspect(ctx, data, op == "extract"); err != nil {
							b.Fatal(err)
						}
					}
				})
			}
		}
	}
}

// A context check alone cannot reclaim a worker stuck in a source read.
func TestBlockedSource(t *testing.T) {
	for _, a := range adapters {
		if os.Getenv("ARCHIVE_BLOCKED_CHILD") == a.name {
			e := manifestFile("blocked", 1)
			e.Reader = manifestReader(func([]byte) (int, error) {
				os.Stdout.WriteString("reading\n")
				time.Sleep(time.Minute)
				return 0, io.EOF
			})
			a.create(context.Background(), []Entry{e})
			t.Fatal("unexpected return")
		}
	}
	for _, a := range adapters {
		t.Run(a.name, func(t *testing.T) {
			ctx, cancel := context.WithTimeout(context.Background(), time.Second)
			defer cancel()
			cmd := exec.CommandContext(ctx, os.Args[0], "-test.run=^TestBlockedSource$")
			cmd.Env = append(os.Environ(), "ARCHIVE_BLOCKED_CHILD="+a.name)
			out, err := cmd.CombinedOutput()
			if err == nil || ctx.Err() != context.DeadlineExceeded || string(out) != "reading\n" || cmd.ProcessState == nil || cmd.ProcessState.ExitCode() != -1 {
				t.Fatalf("worker deadline or reap failed %q %v", out, err)
			}
		})
	}
}
