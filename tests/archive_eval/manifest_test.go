// Copyright (c) 2026 FVWM-X contributors
//
// This program is free software; you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation; either version 2, or any later version.
package archiveeval

import (
	"context"
	"errors"
	"fmt"
	"io"
	"reflect"
	"strings"
	"testing"
)

type manifestReader func([]byte) (int, error)

func (r manifestReader) Read(p []byte) (int, error) { return r(p) }

type manifestZeros struct{}

func (manifestZeros) Read(p []byte) (int, error) {
	for i := range p {
		p[i] = 0
	}
	return len(p), nil
}

func manifestFile(name string, size int64) Entry {
	return Entry{Kind: KindFile, Name: name, Size: size, Reader: io.LimitReader(manifestZeros{}, size)}
}

func TestManifestOrderedHashes(t *testing.T) {
	entries := []Entry{{Kind: KindFile, Name: "z/read me.txt", Size: 3, Reader: strings.NewReader("abc")}, manifestFile("a", 0)}
	got, err := BuildManifest(context.Background(), entries)
	want := []Record{
		{Name: "z/read me.txt", Size: 3, SHA256: "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"},
		{Name: "a", Size: 0, SHA256: "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"},
	}
	if err != nil || !reflect.DeepEqual(got, want) {
		t.Fatal(got, err)
	}
	if got, err := BuildManifest(context.Background(), nil); err != nil || len(got) != 0 {
		t.Fatal(got, err)
	}
}

func TestManifestLimits(t *testing.T) {
	const maximum = int64(^uint64(0) >> 1)
	for _, tc := range []struct {
		name    string
		entries []Entry
		valid   bool
	}{
		{"file-boundary", []Entry{manifestFile("a", MaxFileBytes)}, true},
		{"file-overflow", []Entry{manifestFile("a", MaxFileBytes+1)}, false},
		{"negative", []Entry{manifestFile("a", -1)}, false},
		{"integer-maximum", []Entry{manifestFile("a", maximum)}, false},
		{"integer-minimum", []Entry{manifestFile("a", -maximum-1)}, false},
	} {
		t.Run(tc.name, func(t *testing.T) {
			got, err := BuildManifest(context.Background(), tc.entries)
			if (err == nil) != tc.valid || !tc.valid && got != nil {
				t.Fatal(got, err)
			}
		})
	}
	for _, count := range []int{MaxFiles, MaxFiles + 1} {
		entries := make([]Entry, count)
		for i := range entries {
			entries[i] = manifestFile(fmt.Sprintf("f%03d", i), 0)
		}
		got, err := BuildManifest(context.Background(), entries)
		if (err == nil) != (count == MaxFiles) || err != nil && got != nil {
			t.Fatal(count, len(got), err)
		}
	}
	for _, extra := range []int64{0, 1, maximum} {
		entries := []Entry{manifestFile("a", MaxFileBytes), manifestFile("b", MaxFileBytes), manifestFile("c", MaxFileBytes), manifestFile("d", MaxFileBytes), manifestFile("e", extra)}
		got, err := BuildManifest(context.Background(), entries)
		if (err == nil) != (extra == 0) || err != nil && got != nil {
			t.Fatal(extra, len(got), err)
		}
	}
}

func TestManifestPathsAndKinds(t *testing.T) {
	for _, tc := range []struct {
		name  string
		valid bool
	}{
		{"read me.txt", true}, {"A-9_b.c/d  e", true}, {".hidden", true},
		{strings.Repeat("a", MaxPathBytes), true}, {strings.Repeat("a", MaxPathBytes+1), false},
		{"a/b/c/d/e/f/g/h", true}, {"a/b/c/d/e/f/g/h/i", false},
		{"", false}, {".", false}, {"..", false}, {"a/../b", false}, {"a/./b", false},
		{"/a", false}, {"a/", false}, {"a//b", false}, {" a", false}, {"a ", false},
		{"a/ b", false}, {"a /b", false}, {"a\\b", false}, {"C:a", false},
		{"a\x00b", false}, {"a\nb", false}, {"a\tb", false}, {"café", false}, {"a*b", false},
	} {
		t.Run(fmt.Sprintf("%q", tc.name), func(t *testing.T) {
			got, err := BuildManifest(context.Background(), []Entry{manifestFile(tc.name, 0)})
			if (err == nil) != tc.valid || !tc.valid && got != nil {
				t.Fatal(got, err)
			}
		})
	}
	for _, kind := range []string{"", "directory", "symlink", "hardlink", "device", "fifo", "socket", "file "} {
		entry := manifestFile("a", 0)
		entry.Kind = kind
		if got, err := BuildManifest(context.Background(), []Entry{entry}); err == nil || got != nil {
			t.Fatal(kind, got, err)
		}
	}
	if got, err := BuildManifest(context.Background(), []Entry{{Kind: KindFile, Name: "a"}}); err == nil || got != nil {
		t.Fatal("nil reader", got, err)
	}
}

func TestManifestPathConflicts(t *testing.T) {
	for _, names := range [][]string{{"a", "a"}, {"a", "a/b"}, {"a/b", "a"}, {"a/b/c", "a"}, {"a", "ab"}, {"a/b", "a/c"}} {
		entries := []Entry{manifestFile(names[0], 0), manifestFile(names[1], 0)}
		got, err := BuildManifest(context.Background(), entries)
		valid := names[1] == "ab" || names[1] == "a/c"
		if (err == nil) != valid || !valid && got != nil {
			t.Fatal(names, got, err)
		}
	}
}

func TestManifestReadFailuresLeaveNoRecords(t *testing.T) {
	failure := errors.New("synthetic read failure")
	for _, tc := range []struct {
		name   string
		size   int64
		reader io.Reader
	}{
		{"short", 2, strings.NewReader("a")}, {"long", 1, strings.NewReader("ab")},
		{"unexpected-empty-body", 0, strings.NewReader("a")},
		{"error", 1, manifestReader(func([]byte) (int, error) { return 0, failure })},
		{"bytes-and-error", 1, manifestReader(func(p []byte) (int, error) { p[0] = 'a'; return 1, failure })},
		{"negative-read", 1, manifestReader(func([]byte) (int, error) { return -1, nil })},
		{"invalid-count", 0, manifestReader(func(p []byte) (int, error) { return len(p) + 1, nil })},
	} {
		t.Run(tc.name, func(t *testing.T) {
			entries := []Entry{manifestFile("first", 0), {Kind: KindFile, Name: "second", Size: tc.size, Reader: tc.reader}}
			got, err := BuildManifest(context.Background(), entries)
			if err == nil || got != nil {
				t.Fatal(got, err)
			}
			if strings.Contains(tc.name, "error") && !errors.Is(err, failure) {
				t.Fatal("lost reader error", err)
			}
		})
	}
	calls := 0
	reader := manifestReader(func([]byte) (int, error) {
		calls++
		if calls > 100 {
			return 0, io.EOF
		}
		return 0, nil
	})
	if got, err := BuildManifest(context.Background(), []Entry{{Kind: KindFile, Name: "a", Reader: reader}}); !errors.Is(err, io.ErrNoProgress) || got != nil || calls != 100 {
		t.Fatal(calls, got, err)
	}
	last := manifestReader(func(p []byte) (int, error) { p[0] = 'a'; return 1, io.EOF })
	if got, err := BuildManifest(context.Background(), []Entry{{Kind: KindFile, Name: "a", Size: 1, Reader: last}}); err != nil || len(got) != 1 {
		t.Fatal(got, err)
	}
}

func TestManifestCancellationAndAdmission(t *testing.T) {
	ctx, cancel := context.WithCancel(context.Background())
	cancel()
	if got, err := BuildManifest(ctx, nil); !errors.Is(err, context.Canceled) || got != nil {
		t.Fatal(got, err)
	}
	ctx, cancel = context.WithCancel(context.Background())
	defer cancel()
	reader := manifestReader(func(p []byte) (int, error) { p[0] = 'a'; cancel(); return 1, io.EOF })
	entries := []Entry{manifestFile("first", 0), {Kind: KindFile, Name: "second", Size: 1, Reader: reader}}
	if got, err := BuildManifest(ctx, entries); !errors.Is(err, context.Canceled) || got != nil {
		t.Fatal(got, err)
	}
	calls := 0
	never := manifestReader(func([]byte) (int, error) { calls++; return 0, io.EOF })
	entries = []Entry{{Kind: KindFile, Name: "a", Reader: never}, manifestFile("a/b", 0)}
	if got, err := BuildManifest(context.Background(), entries); err == nil || got != nil || calls != 0 {
		t.Fatal("metadata refusal read a body", got, err, calls)
	}
}
