// Copyright (c) 2026 FVWM-X contributors
//
// This program is free software; you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation; either version 2, or any later version.
package main

import (
	"bytes"
	"context"
	"encoding/json"
	"errors"
	"strings"
	"testing"

	"github.com/fvwmorg/FvwmPrompt/internal/clipboard"
	"github.com/fvwmorg/FvwmPrompt/internal/sessionservice"
)

func identityReply() sessionservice.Reply {
	return sessionservice.Reply{Generation: strings.Repeat("a", 32), Operation: strings.Repeat("b", 32)}
}
func metadataReply(request sessionservice.RequestMessage) sessionservice.Reply {
	r := identityReply()
	r.Operation = strings.Repeat("c", 32)
	if request.Operation == r.Operation {
		r.Operation = strings.Repeat("d", 32)
	}
	return r
}
func readyCapabilities() clipboard.Capabilities {
	limits, _ := clipboard.DefaultCaptureLimits(4096)
	return clipboard.Capabilities{Version: 1, State: "ready", Reason: "ready", Epoch: 19, Mode: clipboard.Unlocked, Limits: &limits, SupportedActions: clipboard.MetadataActions, ProcessPrepared: true, RequiredStorage: "native-locked-closed", Format: clipboard.CaptureFormats, XlibReplyMax: 32768}
}

func TestMetadataSyntaxRejectsUnboundedOrAmbiguousActions(t *testing.T) {
	cases := [][]string{{"copy"}, {"search", "text"}, {"state"}, {"quit"}, {"list", "--limit", "17"}, {"list", "--limit", "0"}, {"list", "--offset", "4097"}, {"clear"}, {"clear", "--epoch", "+19"}, {"clear", "--epoch", "019"}, {"clear", "--epoch", "0x13"}, {"clear", "--epoch", "18446744073709551616"}, {"clear", "--epoch", "19", "--epoch", "20"}, {"pin", "--epoch", "19", "--item", "7"}, {"status", "--epoch", "19"}, {"clear", "--epoch", "19", "extra"}}
	for _, args := range cases {
		var out, diag bytes.Buffer
		called := false
		code := run(args, &out, &diag, func(context.Context, sessionservice.RequestMessage) (sessionservice.Reply, error) {
			called = true
			return sessionservice.Reply{}, nil
		})
		if code != 2 || called || out.Len() != 0 {
			t.Fatalf("%v: code%d called%t out%q", args, code, called, out.String())
		}
	}
}

func TestDisabledStatusIsAnObservationWithoutStartingAnything(t *testing.T) {
	var out, diag bytes.Buffer
	requests := 0
	code := run(nil, &out, &diag, func(_ context.Context, request sessionservice.RequestMessage) (sessionservice.Reply, error) {
		requests++
		if request.Verb == "status" {
			return identityReply(), nil
		}
		if request.Verb != "clipboard-status" || request.Validate() != nil {
			t.Fatalf("unexpected %+v", request)
		}
		caps := clipboard.DisabledCapabilities()
		r := metadataReply(request)
		r.ClipboardCapabilities = &caps
		return r, nil
	})
	var caps clipboard.Capabilities
	if code != 0 || requests != 2 || diag.Len() != 0 || json.Unmarshal(out.Bytes(), &caps) != nil || caps.State != "disabled" {
		t.Fatalf("code%d requests%d output%q errors%q", code, requests, out.String(), diag.String())
	}
}

func TestListUsesCurrentEpochAndOneBoundedPage(t *testing.T) {
	var out, diag bytes.Buffer
	requests := 0
	code := run([]string{"list", "--offset", "1", "--limit", "16"}, &out, &diag, func(_ context.Context, request sessionservice.RequestMessage) (sessionservice.Reply, error) {
		requests++
		switch request.Verb {
		case "status":
			return identityReply(), nil
		case "clipboard-status":
			caps := readyCapabilities()
			r := metadataReply(request)
			r.ClipboardCapabilities = &caps
			return r, nil
		case "clipboard-list":
			if request.Generation != strings.Repeat("a", 32) || request.Operation != strings.Repeat("c", 32) {
				t.Fatal("page rebound instead of following capability observation", request)
			}
			if request.Validate() != nil || request.ClipboardPage == nil || request.ClipboardPage.Epoch != 19 || request.ClipboardPage.Offset != 1 || request.ClipboardPage.Limit != 16 {
				t.Fatalf("bad page %+v", request)
			}
			page := clipboard.Page{Version: 1, Epoch: 19, Offset: 1, Next: 17, Slots: 32, Items: []clipboard.Descriptor{{Slot: 1, Ref: clipboard.Ref{Epoch: 19, Item: 7, Generation: 2}, Representation: 1, Length: 5, Deadline: 10000}}}
			r := metadataReply(request)
			r.ClipboardPage = &page
			return r, nil
		default:
			t.Fatalf("unexpected %s", request.Verb)
			return sessionservice.Reply{}, nil
		}
	})
	var page clipboard.Page
	if code != 0 || requests != 3 || diag.Len() != 0 || json.Unmarshal(out.Bytes(), &page) != nil || len(page.Items) != 1 || page.Next != 17 {
		t.Fatalf("code%d requests%d out%q err%q", code, requests, out.String(), diag.String())
	}
	if strings.Contains(out.String(), "capability") || strings.Contains(out.String(), "operation") {
		t.Fatal("session transport identity leaked into public output")
	}
}

func TestStaleActionIsNotRetriedOrReplaced(t *testing.T) {
	var out, diag bytes.Buffer
	requests := 0
	code := run([]string{"unpin", "--epoch", "19", "--item", "7", "--generation", "2"}, &out, &diag, func(_ context.Context, request sessionservice.RequestMessage) (sessionservice.Reply, error) {
		requests++
		if request.Verb == "status" {
			return identityReply(), nil
		}
		want := clipboard.Ref{Epoch: 19, Item: 7, Generation: 2}
		if request.Clipboard == nil || request.Clipboard.Ref != want || request.Clipboard.Verb != clipboard.Pin || request.Clipboard.Value != 0 {
			t.Fatalf("changed action %+v", request)
		}
		result := clipboard.Reply{Sequence: 1, Result: clipboard.Stale, Ref: clipboard.Ref{Epoch: 19}, Mode: clipboard.Unlocked}
		r := metadataReply(request)
		r.Clipboard = &result
		return r, nil
	})
	if code != 1 || requests != 2 || diag.Len() != 0 || !strings.Contains(out.String(), `"result":3`) {
		t.Fatalf("code%d requests%d out%q err%q", code, requests, out.String(), diag.String())
	}
}

func TestTransportFailurePrintsNoPartialMetadata(t *testing.T) {
	var out, diag bytes.Buffer
	code := run([]string{"status"}, &out, &diag, func(context.Context, sessionservice.RequestMessage) (sessionservice.Reply, error) {
		return sessionservice.Reply{}, errors.New("owner unavailable")
	})
	if code != 1 || out.Len() != 0 || !strings.Contains(diag.String(), "session control request failed") {
		t.Fatalf("code%d %q %q", code, out.String(), diag.String())
	}
}

func TestMetadataContinuationStopsWithoutReplayOrPartialOutput(t *testing.T) {
	for _, failure := range []string{"capability-token", "capability-owner", "page-loss", "page-token", "page-owner", "page-capacity", "page-item-limit", "duplicate-ref"} {
		t.Run(failure, func(t *testing.T) {
			var out, diag bytes.Buffer
			var verbs []string
			code := run([]string{"list"}, &out, &diag, func(_ context.Context, request sessionservice.RequestMessage) (sessionservice.Reply, error) {
				verbs = append(verbs, request.Verb)
				if request.Verb == "status" {
					return identityReply(), nil
				}
				r := metadataReply(request)
				if request.Verb == "clipboard-status" {
					caps := readyCapabilities()
					if failure == "page-item-limit" {
						caps.Limits.PerItem = 8
						caps.Limits.Total = 256
					}
					r.ClipboardCapabilities = &caps
					if failure == "capability-token" {
						r.Operation = request.Operation
					}
					if failure == "capability-owner" {
						r.Generation = strings.Repeat("e", 32)
					}
					return r, nil
				}
				if request.Verb != "clipboard-list" || request.Generation != strings.Repeat("a", 32) || request.Operation != strings.Repeat("c", 32) {
					t.Fatal("unexpected continuation", request)
				}
				page := clipboard.Page{Version: 1, Epoch: 19, Next: 16, Slots: 32}
				r.ClipboardPage = &page
				switch failure {
				case "page-capacity":
					page.Slots = 24
				case "page-item-limit", "duplicate-ref":
					page.Items = []clipboard.Descriptor{
						{Slot: 1, Ref: clipboard.Ref{Epoch: 19, Item: 1, Generation: 1}, Representation: 1, Length: 8, Deadline: 100},
						{Slot: 2, Ref: clipboard.Ref{Epoch: 19, Item: 2, Generation: 1}, Representation: 7, Length: 9, Deadline: 101},
					}
					if failure == "duplicate-ref" {
						page.Items[1].Ref = page.Items[0].Ref
					}
				case "page-loss":
					return r, errors.New("private endpoint lost")
				case "page-token":
					r.Operation = request.Operation
				case "page-owner":
					r.Generation = strings.Repeat("e", 32)
				}
				return r, nil
			})
			want := "status,clipboard-status,clipboard-list"
			if strings.HasPrefix(failure, "capability-") {
				want = "status,clipboard-status"
			}
			if code != 1 || out.Len() != 0 || diag.Len() == 0 || strings.Contains(diag.String(), "private endpoint") || strings.Join(verbs, ",") != want {
				t.Fatalf("code%d verbs%v out%q err%q", code, verbs, out.String(), diag.String())
			}
		})
	}
}

func TestUncertainMutationKeepsExactReferenceAndNeverReplays(t *testing.T) {
	var out, diag bytes.Buffer
	var verbs []string
	code := run([]string{"remove", "--epoch", "19", "--item", "7", "--generation", "2"}, &out, &diag, func(_ context.Context, request sessionservice.RequestMessage) (sessionservice.Reply, error) {
		verbs = append(verbs, request.Verb)
		if request.Verb == "status" {
			return identityReply(), nil
		}
		want := clipboard.Ref{Epoch: 19, Item: 7, Generation: 2}
		if request.Verb != "clipboard" || request.Clipboard == nil || request.Clipboard.Ref != want || request.Clipboard.Verb != clipboard.Remove {
			t.Fatal("mutation reference changed", request)
		}
		result := clipboard.Reply{Sequence: 1, Result: clipboard.OK, Ref: want, Mode: clipboard.Unlocked}
		r := metadataReply(request)
		r.Clipboard = &result
		return r, errors.New("private endpoint lost after mutation")
	})
	if code != 1 || out.Len() != 0 || strings.Join(verbs, ",") != "status,clipboard" || !strings.Contains(diag.String(), "outcome unconfirmed") || !strings.Contains(diag.String(), "fvwm-clipboard list") || strings.Contains(diag.String(), "private endpoint") {
		t.Fatalf("code%d verbs%v out%q err%q", code, verbs, out.String(), diag.String())
	}
}

func TestListEndAndPastEnd(t *testing.T) {
	for _, offset := range []string{"32", "33"} {
		var out, diag bytes.Buffer
		pages := 0
		code := run([]string{"list", "--offset", offset}, &out, &diag, func(_ context.Context, m sessionservice.RequestMessage) (sessionservice.Reply, error) {
			r := metadataReply(m)
			switch m.Verb {
			case "status":
				return identityReply(), nil
			case "clipboard-status":
				caps := readyCapabilities()
				r.ClipboardCapabilities = &caps
			case "clipboard-list":
				pages++
				r.ClipboardPage = &clipboard.Page{Version: 1, Epoch: 19, Offset: 32, Next: 32, Slots: 32, Complete: true}
			default:
				t.Fatal("unexpected request", m)
			}
			return r, nil
		})
		if offset == "32" {
			var p clipboard.Page
			if code != 0 || pages != 1 || json.Unmarshal(out.Bytes(), &p) != nil || !p.Complete || p.Next != 32 || len(p.Items) != 0 {
				t.Fatal(code, pages, out.String(), diag.String())
			}
		} else if code != 1 || pages != 0 || out.Len() != 0 || diag.Len() == 0 {
			t.Fatal(code, pages, out.String(), diag.String())
		}
	}
}

func TestRejectedArgumentsRemainPrivate(t *testing.T) {
	const marker = "private-test-value"
	for _, tc := range []struct {
		name string
		args []string
	}{
		{"unknown-option", []string{"status", "--" + marker}},
		{"malformed-option", []string{"list", "---" + marker}},
		{"separate", []string{"pin", "--item", marker}},
		{"inline", []string{"clear", "--epoch=" + marker}},
		{"duplicate", []string{"list", "--limit", "1", "--limit", marker}},
		{"control", []string{"remove", "--" + marker + "\n\x1b[2J"}},
		{"oversize", []string{"list", "--offset", strings.Repeat(marker, 4096)}},
		{"trailing", []string{"unpin", "--epoch", "19", "--item", "42", "--generation", "3", "--", marker}},
	} {
		t.Run(tc.name, func(t *testing.T) {
			var out, diag bytes.Buffer
			code := run(tc.args, &out, &diag, func(context.Context, sessionservice.RequestMessage) (sessionservice.Reply, error) {
				t.Fatal("invalid input reached the owner")
				return sessionservice.Reply{}, nil
			})
			if code != 2 || out.Len() != 0 || !strings.HasSuffix(diag.String(), usage) {
				t.Fatal("expected syntax refusal and usage")
			}
			if diag.Len() > len(usage)+128 || strings.Contains(diag.String(), marker) || strings.ContainsRune(diag.String(), '\x1b') || strings.Count(diag.String(), "\n") != 2 {
				t.Fatal("unbounded or reflected argument in diagnostic")
			}
		})
	}
}

func TestClipboardMaximumDecimalArguments(t *testing.T) {
	const max = "18446744073709551615"
	for _, args := range [][]string{
		{"pin", "--epoch", max, "--item", max, "--generation", max, "--"},
		{"remove", "--item=" + max, "--generation=" + max, "--epoch=" + max},
	} {
		opt, err := parse(args)
		if err != nil || opt.item.value != ^uint64(0) || opt.generation.value != ^uint64(0) || opt.epoch.value != ^uint64(0) {
			t.Fatal("valid full-width reference refused", err)
		}
	}
}

func TestLockedItemSuccessIsUnconfirmed(t *testing.T) {
	for _, verb := range []string{"pin", "unpin", "remove"} {
		t.Run(verb, func(t *testing.T) {
			var out, diag bytes.Buffer
			var verbs []string
			code := run([]string{verb, "--epoch", "19", "--item", "7", "--generation", "2"}, &out, &diag, func(_ context.Context, request sessionservice.RequestMessage) (sessionservice.Reply, error) {
				verbs = append(verbs, request.Verb)
				if request.Verb == "status" {
					return identityReply(), nil
				}
				r := metadataReply(request)
				r.Clipboard = &clipboard.Reply{Sequence: 1, Ref: clipboard.Ref{Epoch: 19}, Mode: clipboard.Locked, Result: clipboard.OK}
				return r, nil
			})
			if code != 1 || out.Len() != 0 || !strings.Contains(diag.String(), "outcome unconfirmed") || strings.Join(verbs, ",") != "status,clipboard" {
				t.Fatalf("contradictory action printed or replayed: code %d calls %v", code, verbs)
			}
		})
	}
}

type failedOutput struct{}

func (failedOutput) Write([]byte) (int, error) { return 0, errors.New("private output path") }

func TestActionOutputFailure(t *testing.T) {
	for _, tc := range []struct {
		result uint64
		want   string
	}{{clipboard.OK, "action applied"}, {clipboard.Stale, "action refused"}} {
		var diag bytes.Buffer
		var verbs []string
		code := run([]string{"clear", "--epoch", "19"}, failedOutput{}, &diag, func(_ context.Context, m sessionservice.RequestMessage) (sessionservice.Reply, error) {
			verbs = append(verbs, m.Verb)
			if m.Verb == "status" {
				return identityReply(), nil
			}
			r := metadataReply(m)
			r.Clipboard = &clipboard.Reply{Sequence: 1, Ref: clipboard.Ref{Epoch: 19}, Result: tc.result, Mode: clipboard.Unlocked}
			return r, nil
		})
		if code != 1 || strings.Join(verbs, ",") != "status,clipboard" || !strings.Contains(diag.String(), tc.want) || !strings.Contains(diag.String(), "output failed") || strings.Contains(diag.String(), "private") {
			t.Errorf("result %d code %d calls %v diagnostic %q", tc.result, code, verbs, diag.String())
		}
	}
}

func TestClearOutcomeNeedsReply(t *testing.T) {
	for _, mode := range []string{"before", "lost", "missing", "stale-token"} {
		t.Run(mode, func(t *testing.T) {
			var out, diag bytes.Buffer
			var verbs []string
			code := run([]string{"clear", "--epoch", "19"}, &out, &diag, func(_ context.Context, m sessionservice.RequestMessage) (sessionservice.Reply, error) {
				verbs = append(verbs, m.Verb)
				if m.Verb == "status" {
					if mode == "before" {
						return sessionservice.Reply{}, errors.New("private endpoint")
					}
					return identityReply(), nil
				}
				r := metadataReply(m)
				switch mode {
				case "lost":
					return r, errors.New("private endpoint")
				case "stale-token":
					r.Operation = m.Operation
					r.Clipboard = &clipboard.Reply{Sequence: 1, Ref: clipboard.Ref{Epoch: 19}, Mode: clipboard.Unlocked}
				}
				return r, nil
			})
			want := "status,clipboard"
			if mode == "before" {
				want = "status"
			}
			if code != 1 || out.Len() != 0 || strings.Join(verbs, ",") != want || strings.Contains(diag.String(), "private") || strings.Contains(diag.String(), "outcome unconfirmed") != (mode != "before") {
				t.Fatal(code, verbs, diag.String())
			}
		})
	}
}
