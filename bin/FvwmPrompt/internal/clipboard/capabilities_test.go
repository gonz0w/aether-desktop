// Copyright (c) 2026 FVWM-X contributors
//
// This program is free software; you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation; either version 2, or any later version.
package clipboard

import (
	"context"
	"testing"
	"time"
)

func TestCaptureDefaultsAccountForNativePages(t *testing.T) {
	for _, test := range []struct{ page, mapped, locked uint64 }{{4096, 1310720, 1048576}, {16384, 2097152, 1048576}, {65536, 6291456, 2097152}} {
		limits, err := DefaultCaptureLimits(test.page)
		if err != nil || limits.Items != 32 || limits.PerItem != 32768 || limits.Total != 1048576 || limits.Lifetime != 600000 || limits.Mapped != 3*test.mapped || limits.Locked != 3*test.locked {
			t.Fatalf("page %d: %+v %v", test.page, limits, err)
		}
	}
	limits, err := DefaultCaptureLimits(4096)
	if err != nil {
		t.Fatal(err)
	}
	limits.Items++
	limits.Total++
	if limits.Validate() == nil {
		t.Fatal("accepted a history larger than the shared budget")
	}
	for _, page := range []uint64{0, 1 << 56, ^uint64(0)} {
		if limits, err := DefaultCaptureLimits(page); err == nil || limits != (Limits{}) {
			t.Fatalf("overflow accepted %+v %v", limits, err)
		}
	}
}

func TestCapabilitiesDistinguishDisabledBlockedAndUnavailable(t *testing.T) {
	if err := DisabledCapabilities().Validate(); err != nil {
		t.Fatal(err)
	}
	owner := peer(t, "echo")
	ctx, cancel := context.WithTimeout(context.Background(), 3*time.Second)
	defer cancel()
	caps := owner.Capabilities(ctx)
	if err := caps.Validate(); err != nil || caps.Format != "UTF8_STRING,image/png,text/uri-list" || caps.State != "blocked" || caps.Reason != "unknown-lock" || !caps.ProcessPrepared {
		t.Fatalf("initial %+v %v", caps, err)
	}
	if _, err := owner.Call(ctx, Request{Verb: State, Ref: Ref{Epoch: 19}, Value: Locked}); err != nil {
		t.Fatal(err)
	}
	caps = owner.Capabilities(ctx)
	if err := caps.Validate(); err != nil || caps.Reason != "locked" {
		t.Fatalf("locked %+v %v", caps, err)
	}
	owner.Close()
	if _, err := owner.Wait(ctx); err != nil {
		t.Fatal(err)
	}
	caps = owner.Capabilities(ctx)
	if err := caps.Validate(); err != nil || caps.State != "unavailable" || caps.ProcessPrepared {
		t.Fatalf("ended %+v %v", caps, err)
	}
	caps.XlibReplySwapExcluded = true
	if caps.Validate() == nil {
		t.Fatal("unsupported swap guarantee accepted")
	}
}

func TestPagesBoundWorkAndDropDescriptorsWhenLockChanges(t *testing.T) {
	for _, mode := range []string{"page", "page-lock", "page-final-lock"} {
		t.Run(mode, func(t *testing.T) {
			owner := peer(t, mode)
			ctx, cancel := context.WithTimeout(context.Background(), 3*time.Second)
			defer cancel()
			if _, err := owner.Call(ctx, Request{Verb: State, Ref: Ref{Epoch: 19}, Value: Unlocked}); err != nil {
				t.Fatal(err)
			}
			request := PageRequest{Epoch: 19, Offset: 0, Limit: 4}
			result, err := owner.Page(ctx, request)
			if err != nil || result.Validate(request) != nil {
				t.Fatalf("page %+v %v", result, err)
			}
			if mode != "page" {
				if result.Result != Blocked || len(result.Items) != 0 || result.Next != 0 {
					t.Fatalf("locked partial page leaked %+v", result)
				}
				return
			}
			if result.Result != OK || len(result.Items) != 1 || result.Items[0].Ref != (Ref{19, 7, 2}) || result.Items[0].Representation != 7 || result.Next != 4 || !result.Complete {
				t.Fatalf("page %+v", result)
			}
			request.Epoch = 20
			stale, err := owner.Page(ctx, request)
			if err != nil || stale.Result != Stale || len(stale.Items) != 0 {
				t.Fatalf("epoch %+v %v", stale, err)
			}
		})
	}
}

func TestPageValidationRefusesNoProgressAndOversizedResults(t *testing.T) {
	request := PageRequest{Epoch: 19, Limit: 4}
	page := Page{Version: 1, Epoch: 19, Slots: 4, Next: 4, Complete: true, Items: []Descriptor{{Slot: 0, Ref: Ref{19, 7, 2}, Representation: 1, Length: 5, Deadline: 10000}}}
	if page.Validate(request) != nil {
		t.Fatal("valid page refused")
	}
	for mask := uint64(0); mask <= 8; mask++ {
		page.Items[0].Representation = mask
		if (page.Validate(request) == nil) != (mask > 0 && mask <= 7) {
			t.Fatalf("incorrect validation for representation %d", mask)
		}
	}
	page.Items[0].Representation = 7
	page.Next, page.Complete = 0, false
	if page.Validate(request) == nil {
		t.Fatal("zero-progress page accepted")
	}
	page.Next, page.Complete = 4, true
	page.Items[0].Ref.Epoch = 20
	if page.Validate(request) == nil {
		t.Fatal("mixed-owner page accepted")
	}
	page.Items[0].Ref.Epoch = 19
	page.Result = Blocked
	if page.Validate(request) == nil {
		t.Fatal("blocked page retained items")
	}
	request.Limit = MaxPage + 1
	if request.Validate() == nil {
		t.Fatal("unbounded page admitted")
	}
}

func TestUnobservedStatusDoesNotClaimNativeExit(t *testing.T) {
	owner := peer(t, "echo")
	cancelled, cancel := context.WithCancel(context.Background())
	cancel()
	caps := owner.Capabilities(cancelled)
	if caps.Reason != "native-status-unconfirmed" || caps.ProcessPrepared || caps.Validate() != nil {
		t.Fatalf("cancelled %+v", caps)
	}
	live, stop := context.WithTimeout(context.Background(), 3*time.Second)
	defer stop()
	if _, err := owner.Call(live, Request{Verb: Status, Ref: Ref{Epoch: 19}}); err != nil {
		t.Fatalf("cancelled observation ended owner: %v", err)
	}
	busy := &Client{epoch: 19, config: owner.config, calls: make(chan call, 1), stop: make(chan struct{}), done: make(chan struct{})}
	busy.calls <- call{ctx: live, reply: make(chan callResult, 1)}
	caps = busy.Capabilities(live)
	if caps.Reason != "native-status-unconfirmed" || caps.ProcessPrepared || caps.Validate() != nil {
		t.Fatalf("busy %+v", caps)
	}
	select {
	case <-busy.done:
		t.Fatal("busy observation ended slot")
	default:
	}
}

func TestConfiguredPageMatchesReadyOwner(t *testing.T) {
	limits := Limits{Items: 4, PerItem: 8, Total: 8, Mapped: 65536, Locked: 32768, Lifetime: 1000}
	owner := Capabilities{Version: MetadataVersion, State: "ready", Reason: "ready", Mode: Unlocked, Epoch: 19, Limits: &limits, SupportedActions: MetadataActions, ProcessPrepared: true, RequiredStorage: "native-locked-closed", Format: CaptureFormats, XlibReplyMax: 32768}
	req := PageRequest{Epoch: 19, Limit: 4}
	p := Page{Version: MetadataVersion, Epoch: 19, Slots: 4, Next: 4, Complete: true, Items: []Descriptor{
		{Slot: 0, Ref: Ref{19, 1, 1}, Length: 8, Representation: 7, Deadline: 100},
		{Slot: 2, Ref: Ref{19, 2, 1}, Length: 8, Representation: 1, Deadline: 200},
	}}
	if err := p.ValidateForOwner(req, owner); err != nil {
		t.Fatal(err)
	}
	other := owner
	other.Epoch++
	for _, bad := range []Capabilities{other, DisabledCapabilities(), {State: "ready"}} {
		if p.ValidateForOwner(req, bad) == nil {
			t.Fatal("accepted unrelated or missing owner", bad)
		}
	}
	p.Items[1].Length++
	if p.ValidateForOwner(req, owner) == nil {
		t.Fatal("accepted oversized second item")
	}
	p.Items = nil
	p.Next, p.Result, p.Complete = 0, Blocked, false
	if err := p.ValidateForOwner(req, owner); err != nil {
		t.Fatal("lost blocked observation", err)
	}
	p.Result = OK
	if p.ValidateForOwner(req, owner) == nil {
		t.Fatal("lost page progression check")
	}
}

func TestPageReferencesAreDistinct(t *testing.T) {
	req := PageRequest{Epoch: 19, Limit: MaxPage}
	page := Page{Version: MetadataVersion, Epoch: 19, Slots: MaxPage, Next: MaxPage, Complete: true}
	for i := uint64(0); i < MaxPage; i++ {
		page.Items = append(page.Items, Descriptor{Slot: i, Ref: Ref{19, i + 1, 1}, Representation: FormatUTF8, Length: 8, Deadline: 100})
	}
	if err := page.Validate(req); err != nil {
		t.Fatal(err)
	}
	last := &page.Items[MaxPage-1]
	last.Ref = page.Items[0].Ref
	last.Pinned = true
	if page.Validate(req) == nil {
		t.Fatal("different slots reused an exact reference")
	}
	// Slots are sampled separately. A replacement can be observed later.
	last.Ref.Generation++
	if err := page.Validate(req); err != nil {
		t.Fatal("rejected a distinct replacement generation", err)
	}
}
