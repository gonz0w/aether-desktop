// Copyright (c) 2026 FVWM-X contributors
//
// This program is free software; you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation; either version 2, or any later version.
package desktopcontroller

import (
	"context"
	"encoding/base64"
	"encoding/binary"
	"errors"
	"reflect"
	"strings"
	"testing"
	"time"

	"github.com/fvwmorg/FvwmPrompt/internal/clipboard"
	"github.com/fvwmorg/FvwmPrompt/internal/sessionservice"
)

func clipboardViewCapabilities(t *testing.T) clipboard.Capabilities {
	t.Helper()
	limits, err := clipboard.DefaultCaptureLimits(4096)
	if err != nil {
		t.Fatal(err)
	}
	return clipboard.Capabilities{Version: clipboard.MetadataVersion, State: "ready", Reason: "ready", Epoch: 19,
		Mode: clipboard.Unlocked, Limits: &limits, SupportedActions: clipboard.MetadataActions,
		ProcessPrepared: true, RequiredStorage: "native-locked-closed", Format: clipboard.CaptureFormats, XlibReplyMax: 32768}
}

func clipboardViewPage() clipboard.Page {
	return clipboard.Page{Version: clipboard.MetadataVersion, Epoch: 19, Offset: 0, Next: 16, Slots: 32, Result: clipboard.OK,
		Items: []clipboard.Descriptor{{Slot: 2, Ref: clipboard.Ref{Epoch: 19, Item: 101, Generation: 4}, Representation: 1, Length: 12, Deadline: 100},
			{Slot: 9, Ref: clipboard.Ref{Epoch: 19, Item: 102, Generation: 5}, Representation: 1, Length: 24, Deadline: 101, Pinned: true}}}
}

func clipboardViewReply() sessionservice.Reply {
	s := sessionSnapshot()
	return sessionservice.Reply{Version: sessionservice.Version, Generation: s.Generation, Operation: s.Operation, Outcome: "ready", Status: s}
}

// Model the real owner's compare-and-swap token, consumed by every admitted
// clipboard request, including capability and page observations.
func clipboardReplySequence(t *testing.T) func(sessionservice.RequestMessage) sessionservice.Reply {
	t.Helper()
	current := clipboardViewReply()
	return func(message sessionservice.RequestMessage) sessionservice.Reply {
		t.Helper()
		if message.Verb != "status" {
			if message.Generation != current.Generation || message.Operation != current.Operation {
				t.Fatalf("clipboard call reused a consumed owner token: %+v", message)
			}
			current.Operation = newID(16)
			current.Status.Operation = current.Operation
		}
		return current
	}
}

func clipboardFocusPacket(rows, focus int) string {
	data := make([]byte, 6+(rows+7)/8)
	binary.BigEndian.PutUint32(data, 1)
	binary.BigEndian.PutUint16(data[4:], uint16(focus))
	return "x" + base64.RawURLEncoding.EncodeToString(data)
}

func clipboardReadyView(t *testing.T, d *Controller) *clipboardMetadataView {
	t.Helper()
	caps, page, reply := clipboardViewCapabilities(t), clipboardViewPage(), clipboardViewReply()
	view := &clipboardMetadataView{id: "view", generation: reply.Generation, operation: reply.Operation,
		caps: &caps, page: &page, message: "Metadata snapshot"}
	d.clipboardView.view = view
	d.showClipboardView()
	return view
}

// Run one already admitted job synchronously in a policy test; production
// still executes through the bounded worker queue and event-loop completion.
func finishClipboardQueued(t *testing.T, d *Controller) {
	t.Helper()
	j := d.jobs[clipboardViewJob]
	if j == nil || !d.cancelQueued(clipboardViewJob) {
		t.Fatal("missing queued clipboard job", d.jobs)
	}
	value, err := j.run(d.ctx)
	d.finishClipboardView(job{key: clipboardViewJob, result: value, err: err})
}

func TestClipboardReadAdvancesOnlyMatchingSessionObservation(t *testing.T) {
	for _, concurrent := range []bool{false, true} {
		d, _ := observedPowerFixture(t)
		next := clipboardReplySequence(t)
		var issued string
		d.clipboardView.request = func(_ context.Context, message sessionservice.RequestMessage) (sessionservice.Reply, error) {
			r := next(message)
			if message.Verb == "clipboard-status" {
				caps := clipboard.DisabledCapabilities()
				r.ClipboardCapabilities = &caps
				issued = r.Operation
			}
			return r, nil
		}
		if err := d.openClipboardHistory(); err != nil {
			t.Fatal(err)
		}
		if concurrent {
			d.session.snapshot.Operation = newID(16)
		}
		before := d.session.snapshot.Operation
		finishClipboardQueued(t, d)
		if issued == "" || d.clipboardView.view.operation != issued {
			t.Fatal("no validated clipboard observation")
		}
		want := issued
		if concurrent {
			want = before
		}
		if d.session.snapshot.Operation != want {
			t.Fatal("metadata read left a consumed token or replaced a newer observation")
		}
	}
}

func TestClipboardMetadataReadUsesOnlyValidatedPrivateMetadata(t *testing.T) {
	caps, page := clipboardViewCapabilities(t), clipboardViewPage()
	var calls []sessionservice.RequestMessage
	next := clipboardReplySequence(t)
	request := func(ctx context.Context, message sessionservice.RequestMessage) (sessionservice.Reply, error) {
		if _, ok := ctx.Deadline(); !ok {
			t.Fatal("unbounded clipboard request")
		}
		calls = append(calls, message)
		reply := next(message)
		switch message.Verb {
		case "status":
		case "clipboard-status":
			reply.ClipboardCapabilities = &caps
		case "clipboard-list":
			reply.ClipboardPage = &page
		default:
			t.Fatal("read issued mutation", message)
		}
		return reply, nil
	}
	ctx, cancel := context.WithTimeout(context.Background(), time.Second)
	defer cancel()
	result, err := runClipboardMetadata(ctx, request, clipboardMetadataWork{})
	if err != nil || result.page == nil || !reflect.DeepEqual(result.page.Items, page.Items) || len(calls) != 3 {
		t.Fatal("metadata read failed", result, err, calls)
	}
	for _, call := range calls[1:] {
		if call.Generation != result.generation || call.Validate() != nil {
			t.Fatal("request lost current session identity", call)
		}
	}
	if calls[1].Operation != clipboardViewReply().Operation || calls[2].Operation == calls[1].Operation || result.operation == calls[2].Operation {
		t.Fatal("consumed tokens were not advanced", calls, result)
	}
	if *calls[2].ClipboardPage != (clipboard.PageRequest{Epoch: 19, Offset: 0, Limit: 16}) {
		t.Fatal("page not bounded to configured slots", calls[2])
	}
	page.Items[0].Length = 1
	if result.page.Items[0].Length != 12 {
		t.Fatal("UI borrowed caller-owned metadata slice")
	}
}

func TestClipboardMetadataMutationFencesAndNoRetry(t *testing.T) {
	caps, page, status := clipboardViewCapabilities(t), clipboardViewPage(), clipboardViewReply()
	ref := page.Items[1].Ref
	for _, mode := range []string{"success", "changed-session", "changed-operation", "changed-owner", "blocked", "uncertain", "refused"} {
		t.Run(mode, func(t *testing.T) {
			var verbs []string
			next := clipboardReplySequence(t)
			request := func(_ context.Context, message sessionservice.RequestMessage) (sessionservice.Reply, error) {
				verbs = append(verbs, message.Verb)
				reply, current := next(message), caps
				if mode == "changed-session" {
					reply.Generation, reply.Status.Generation = strings.Repeat("e", 32), strings.Repeat("e", 32)
				}
				if mode == "changed-operation" && message.Verb == "status" {
					reply.Operation = newID(16)
					reply.Status.Operation = reply.Operation
				}
				if mode == "changed-owner" {
					current.Epoch++
				}
				if mode == "blocked" {
					current.State, current.Reason, current.Mode = "blocked", "locked", clipboard.Locked
				}
				switch message.Verb {
				case "clipboard-status":
					reply.ClipboardCapabilities = &current
					reply.Outcome = current.State
				case "clipboard-list":
					reply.ClipboardPage = &page
				case "clipboard":
					if message.Clipboard == nil || message.Clipboard.Ref != ref || message.Clipboard.Value != 1 {
						t.Fatal("mutation used slot or different identity", message)
					}
					if mode == "uncertain" {
						return sessionservice.Reply{}, errors.New("private endpoint path must not reach UI")
					}
					ack := clipboard.Reply{Sequence: 7, Ref: clipboard.Ref{Epoch: 19}, Mode: clipboard.Unlocked}
					if mode == "refused" {
						ack.Result = clipboard.Stale
					}
					reply.Clipboard = &ack
					reply.Outcome = "applied"
					if ack.Result != clipboard.OK {
						reply.Outcome = "rejected"
					}
				}
				return reply, nil
			}
			work := clipboardMetadataWork{generation: status.Generation, operation: status.Operation, epoch: 19,
				action: &clipboard.Request{Verb: clipboard.Pin, Ref: ref, Value: 1}}
			result, err := runClipboardMetadata(context.Background(), request, work)
			count := 0
			for _, verb := range verbs {
				if verb == "clipboard" {
					count++
				}
			}
			if mode == "success" {
				if err != nil || result.action == nil || result.action.Result != clipboard.OK || count != 1 || result.page == nil {
					t.Fatal(result, err, verbs)
				}
			} else if mode == "refused" {
				if err != nil || result.action == nil || result.action.Result != clipboard.Stale || result.page != nil || count != 1 {
					t.Fatal("refused mutation retried/refreshed", result, err, verbs)
				}
			} else if err == nil || count > 1 || mode != "uncertain" && count != 0 {
				t.Fatal("stale/uncertain mutation crossed fence", result, err, verbs)
			}
			if err != nil && strings.Contains(err.Error(), "private endpoint") {
				t.Fatal("transport details leaked into UI", err)
			}
		})
	}
}

func TestClipboardFocusPacketRejectsStaleAndOutOfRange(t *testing.T) {
	for _, rows := range []int{1, 2, 16} {
		for focus := 0; focus < rows; focus++ {
			if got, err := clipboardViewFocus(clipboardFocusPacket(rows, focus), rows); err != nil || got != focus {
				t.Fatal(rows, focus, got, err)
			}
		}
	}
	badGeneration := []byte{0, 0, 0, 2, 0, 0, 0}
	badPadding := []byte{0, 0, 0, 1, 0, 0, 128}
	for _, value := range []string{"", "x", "x!!!!", clipboardFocusPacket(2, 2),
		"x" + base64.RawURLEncoding.EncodeToString(badGeneration), "x" + base64.RawURLEncoding.EncodeToString(badPadding), strings.Repeat("x", 33)} {
		if _, err := clipboardViewFocus(value, 2); err == nil {
			t.Fatal("invalid focus admitted", value)
		}
	}
	for _, rows := range []int{0, 17} {
		if _, err := clipboardViewFocus(clipboardFocusPacket(1, 0), rows); err == nil {
			t.Fatal("invalid row bound admitted", rows)
		}
	}
}

func TestClipboardViewRefusalLateCompletionAndClearConfirmation(t *testing.T) {
	d, commands := fixture(t)
	view := clipboardReadyView(t, d)
	initial := view.token
	if err := d.clipboardControl(initial + " clear " + clipboardFocusPacket(2, 0)); err != nil || !view.confirm || view.token == initial || d.clipboardView.work != nil {
		t.Fatal("clear did not require a fresh explicit confirmation", err)
	}
	if err := d.clipboardControl(initial + " confirm-clear"); err == nil || d.clipboardView.work != nil {
		t.Fatal("old clear callback admitted")
	}
	if err := d.clipboardControl(view.token + " cancel-clear"); err != nil || view.confirm || d.clipboardView.work != nil {
		t.Fatal("cancel clear submitted work", err)
	}
	before := len(*commands)
	if err := d.clipboardControl(view.token + " pin " + clipboardFocusPacket(2, 1)); err != nil {
		t.Fatal(err)
	}
	work := d.clipboardView.work
	if work == nil || work.action == nil || work.action.Ref.Item != 102 || view.page != nil || view.token == initial {
		t.Fatal("current focus/ref not captured or authority retained", work, view)
	}
	if strings.Contains(strings.Join((*commands)[before:], "\n"), `Button continue "Pin focused`) {
		t.Fatal("pending view still offers item actions")
	}
	if err := d.clipboardControl(initial + " remove " + clipboardFocusPacket(2, 0)); err == nil {
		t.Fatal("retired page callback admitted")
	}
	d.closeClipboardView()
	if d.clipboardView.work != nil || d.jobs[clipboardViewJob] != nil {
		t.Fatal("queued mutation survived close")
	}
	for _, queued := range d.queue {
		if queued.key == clipboardViewJob {
			t.Fatal("closed clipboard job retained in queue")
		}
	}
	if err := d.clipboardControl(view.token + " close"); err == nil {
		t.Fatal("closed view retained callback authority")
	}
	// A worker that was already running may return after a replacement view.
	cancelled := false
	d.clipboardView.work = &clipboardMetadataWork{view: view.id, cancel: func() { cancelled = true }}
	d.clipboardView.view = &clipboardMetadataView{id: "replacement", offset: 16}
	d.finishClipboardView(job{result: clipboardMetadataResult{caps: view.caps, page: &clipboard.Page{}}})
	if !cancelled || d.clipboardView.work == nil || d.clipboardView.work.view != "replacement" || d.clipboardView.view.page != nil {
		t.Fatal("late data published into replacement", d.clipboardView)
	}
}

func TestClipboardViewOnlyPresentsMetadataAndAvailability(t *testing.T) {
	d, commands := fixture(t)
	view := clipboardReadyView(t, d)
	text := strings.Join(*commands, "\n")
	for _, want := range []string{"History metadata", "List history 72 8", "ListVersioned", "Item 101, Text, 12 bytes, unpinned", "clipboard-control", "Pin focused (F3)"} {
		if !strings.Contains(text, want) {
			t.Fatal("missing usable metadata UI", want, text)
		}
	}
	for _, state := range []string{"disabled", "blocked", "unavailable"} {
		view.page = nil
		view.caps = &clipboard.Capabilities{State: state, Reason: "locked"}
		view.message = clipboardMetadataMessage(clipboardMetadataResult{caps: view.caps})
		*commands = nil
		d.showClipboardView()
		text = strings.Join(*commands, "\n")
		if !strings.Contains(text, "Refresh (F5)") || !strings.Contains(text, "Close (Esc)") || strings.Contains(text, "Pin focused") || strings.Contains(text, "Clear history (F9)") {
			t.Fatal("unavailable metadata offers a mutation or hides recovery", state, text)
		}
	}
}

func TestClipboardViewViewportHasDedicatedFormLine(t *testing.T) {
	for _, state := range []string{"ready", "empty", "pending", "disabled", "blocked", "unavailable"} {
		t.Run(state, func(t *testing.T) {
			d, commands := fixture(t)
			view := clipboardReadyView(t, d)
			switch state {
			case "empty":
				view.page.Items = nil
				view.page.Complete = true
			case "pending":
				_, cancel := context.WithCancel(d.ctx)
				t.Cleanup(cancel)
				d.clipboardView.work = &clipboardMetadataWork{cancel: cancel}
			default:
				if state != "ready" {
					view.page = nil
					view.caps.State = state
				}
			}
			*commands = nil
			d.showClipboardView()

			// Form requires the viewport's List to be the only widget on
			// its Line, both when declared and after the full form is read.
			// Inspect emitted layout groups rather than source adjacency.
			var widgets []string
			viewport, viewports := false, 0
			checkLine := func() {
				if viewport && !reflect.DeepEqual(widgets, []string{"List"}) {
					t.Fatalf("viewport shares its Form Line: %v", widgets)
				}
				widgets, viewport = nil, false
			}
			for _, command := range *commands {
				line, ok := strings.CutPrefix(command, "*"+clipboardForm+": ")
				if !ok {
					continue
				}
				fields := strings.Fields(line)
				if len(fields) == 0 {
					continue
				}
				switch fields[0] {
				case "Line":
					checkLine()
				case "Text", "TextHex", "Input", "Selection", "Choice", "Button", "List", "Separator":
					widgets = append(widgets, fields[0])
				case "ListViewport":
					viewport = true
					viewports++
					if !reflect.DeepEqual(widgets, []string{"List"}) {
						t.Fatalf("viewport declared without a dedicated List: %v", widgets)
					}
				}
			}
			checkLine()
			if viewports != 1 {
				t.Fatalf("expected one metadata viewport, got %d", viewports)
			}
		})
	}
}

func TestClipboardViewReadOnlyLifecycleAndBoundedAdmission(t *testing.T) {
	d, commands := fixture(t)
	next := clipboardReplySequence(t)
	d.clipboardView.request = func(_ context.Context, message sessionservice.RequestMessage) (sessionservice.Reply, error) {
		reply := next(message)
		if message.Verb == "clipboard-status" {
			caps := clipboard.DisabledCapabilities()
			reply.ClipboardCapabilities = &caps
			reply.Outcome = caps.State
		}
		return reply, nil
	}
	if err := d.openClipboardHistory(); err != nil {
		t.Fatal(err)
	}
	first := d.clipboardView.view.token
	finishClipboardQueued(t, d)
	view := d.clipboardView.view
	if view.caps == nil || view.caps.State != "disabled" || view.page != nil || view.token == first {
		t.Fatal("disabled owner not reported", view)
	}
	if err := d.clipboardControl(first + " refresh"); err == nil {
		t.Fatal("old pending callback still current")
	}
	if err := d.openClipboardHistory(); err != nil {
		t.Fatal(err)
	}
	finishClipboardQueued(t, d)
	policies := 0
	for _, command := range *commands {
		if command == "Style SlateClipboardForm FPGrabFocus, FPReleaseFocus" {
			policies++
		}
	}
	if policies != 1 {
		t.Fatal("owned focus policy repeatedly overrode user policy", policies)
	}
	d.closeClipboardView()
	for i := 0; i < 4; i++ {
		d.jobs[string(rune('a'+i))] = &job{}
	}
	if err := d.openClipboardHistory(); err == nil || d.clipboardView.work != nil {
		t.Fatal("full shared queue admitted unbounded clipboard work")
	}
}

func TestClipboardMetadataRejectsMalformedRepliesAndCancelledRead(t *testing.T) {
	for _, malformed := range []string{"session", "capabilities", "page-epoch", "duplicate-ref", "page-size"} {
		t.Run(malformed, func(t *testing.T) {
			calls := 0
			next := clipboardReplySequence(t)
			request := func(_ context.Context, message sessionservice.RequestMessage) (sessionservice.Reply, error) {
				calls++
				reply := next(message)
				if malformed == "session" {
					reply.Generation = "bad"
				}
				switch message.Verb {
				case "clipboard-status":
					caps := clipboardViewCapabilities(t)
					if malformed == "capabilities" {
						caps.Version++
					}
					reply.ClipboardCapabilities = &caps
				case "clipboard-list":
					page := clipboardViewPage()
					if malformed == "page-epoch" {
						page.Epoch++
					} else if malformed == "duplicate-ref" {
						page.Items[1].Ref = page.Items[0].Ref
					} else if malformed == "page-size" {
						for len(page.Items) <= clipboard.MaxPage {
							page.Items = append(page.Items, page.Items[0])
						}
					}
					reply.ClipboardPage = &page
				case "clipboard":
					t.Fatal("malformed read issued a mutation")
				}
				return reply, nil
			}
			result, err := runClipboardMetadata(context.Background(), request, clipboardMetadataWork{})
			if err == nil || result.page != nil || calls > 3 {
				t.Fatal("malformed metadata exposed", result, err, calls)
			}
		})
	}
	ctx, cancel := context.WithCancel(context.Background())
	cancel()
	if _, err := runClipboardMetadata(ctx, func(context.Context, sessionservice.RequestMessage) (sessionservice.Reply, error) {
		t.Fatal("cancelled read reached endpoint")
		return sessionservice.Reply{}, nil
	}, clipboardMetadataWork{}); err == nil {
		t.Fatal("cancelled read reported success")
	}
}

func TestClipboardClearCapturesDisplayedEpochAndRetiresConfirmation(t *testing.T) {
	d, commands := fixture(t)
	view := clipboardReadyView(t, d)
	initial, page, caps := view.token, *view.page, *view.caps
	*commands = nil
	if err := d.clipboardControl(initial + " clear " + clipboardFocusPacket(2, 0)); err != nil {
		t.Fatal(err)
	}
	confirmation := view.token
	text := strings.Join(*commands, "\n")
	if !strings.Contains(text, `Button continue "Clear history (F10)" F10`+"\n*"+clipboardForm+": Command SendToModule FvwmDesktop clipboard-control "+confirmation+" confirm-clear") {
		t.Fatal("clear confirmation requires a distinct F10 key", text)
	}
	for _, command := range *commands {
		if strings.HasPrefix(command, "*"+clipboardForm+": Button ") && strings.HasSuffix(command, " F9") {
			t.Fatal("opening key still activates a confirmation control", command)
		}
	}
	// Auto-repeat can deliver an old opening callback after replacement;
	// even a clear callback with the current token must not confirm it.
	for _, token := range []string{initial, confirmation, initial, confirmation} {
		if err := d.clipboardControl(token + " clear"); err == nil {
			t.Fatal("repeated opening callback accepted as confirmation")
		}
		if !view.confirm || view.token != confirmation || d.clipboardView.work != nil ||
			!reflect.DeepEqual(*view.page, page) || !reflect.DeepEqual(*view.caps, caps) {
			t.Fatal("repeated opening callback changed history or confirmation authority")
		}
	}
	if err := d.clipboardControl(confirmation + " confirm-clear"); err != nil {
		t.Fatal(err)
	}
	work := d.clipboardView.work
	if work == nil || work.action == nil || *work.action != (clipboard.Request{Verb: clipboard.Clear, Ref: clipboard.Ref{Epoch: 19}}) {
		t.Fatal("clear used a slot/new owner instead of displayed epoch", work)
	}
	if err := d.clipboardControl(confirmation + " confirm-clear"); err == nil {
		t.Fatal("duplicate confirmation retained authority")
	}
}

func TestClipboardMetadataFencesChangedReplyAndKeepsAppliedAction(t *testing.T) {
	for _, mode := range []string{"unchanged-token", "changed-session", "inconsistent-token", "locked-success", "refresh-failed"} {
		t.Run(mode, func(t *testing.T) {
			next := clipboardReplySequence(t)
			calls, mutations := 0, 0
			status := clipboardViewReply()
			request := func(_ context.Context, message sessionservice.RequestMessage) (sessionservice.Reply, error) {
				calls++
				reply := next(message)
				switch message.Verb {
				case "clipboard-status":
					caps := clipboardViewCapabilities(t)
					reply.ClipboardCapabilities = &caps
					if calls == 2 {
						switch mode {
						case "unchanged-token":
							reply.Operation = message.Operation
							reply.Status.Operation = message.Operation
						case "changed-session":
							reply.Generation = newID(16)
							reply.Status.Generation = reply.Generation
						case "inconsistent-token":
							reply.Operation = newID(16)
						}
					} else if mode == "refresh-failed" {
						return sessionservice.Reply{}, errors.New("lost refresh")
					}
				case "clipboard":
					mutations++
					reply.Outcome = "applied"
					reply.Clipboard = &clipboard.Reply{Sequence: 7, Ref: clipboard.Ref{Epoch: 19}, Mode: clipboard.Unlocked}
					if mode == "locked-success" {
						reply.Clipboard.Mode = clipboard.Locked
					}
				default:
					if message.Verb != "status" {
						t.Fatal("unexpected follow-up", message)
					}
				}
				return reply, nil
			}
			result, err := runClipboardMetadata(context.Background(), request, clipboardMetadataWork{
				generation: status.Generation, operation: status.Operation, epoch: 19,
				action: &clipboard.Request{Verb: clipboard.Pin, Ref: clipboardViewPage().Items[0].Ref, Value: 1}})
			if err == nil || result.page != nil {
				t.Fatal("invalid reply accepted", result, err)
			}
			if mode == "refresh-failed" {
				if mutations != 1 || calls != 4 || result.action == nil || result.action.Result != clipboard.OK {
					t.Fatal("lost applied result or replayed mutation", result, calls, mutations)
				}
			} else if mode == "locked-success" {
				if mutations != 1 || calls != 3 || result.action != nil {
					t.Fatal("locked success accepted or replayed", calls, mutations)
				}
			} else if mutations != 0 || calls != 2 {
				t.Fatal("invalid observation admitted mutation", calls, mutations)
			}
		})
	}
}

func TestClipboardHistoryFormatRows(t *testing.T) {
	d, commands := fixture(t)
	view := clipboardReadyView(t, d)
	for i, name := range []string{"Text", "PNG", "Text + PNG", "URIs", "Text + URIs", "PNG + URIs", "Text + PNG + URIs"} {
		*commands = nil
		item := &view.page.Items[0]
		item.Representation = uint64(i + 1)
		item.Ref.Item = ^uint64(0)
		item.Length = 32768
		d.showClipboardView()
		want := "Item 18446744073709551615, " + name + ", 32768 bytes, unpinned"
		text := strings.Join(*commands, "\n")
		if len(want) > 72 || !strings.Contains(text, want) || !strings.Contains(text, "Item 102, Text, 24 bytes, pinned") {
			t.Fatalf("format %d: missing or oversized row %q in %s", i+1, want, text)
		}
	}
}

func TestClipboardSingleByteLabel(t *testing.T) {
	item := clipboardViewPage().Items[0]
	item.Length = 1
	if got := clipboardItemLabel(item); got != "Item 101, Text, 1 byte, unpinned" {
		t.Fatal(got)
	}
}

func TestClipboardSlotRanges(t *testing.T) {
	caps := clipboardViewCapabilities(t)
	page := clipboardViewPage()
	check := func(want string) {
		t.Helper()
		if got := clipboardMetadataMessage(clipboardMetadataResult{caps: &caps, page: &page}); got != want {
			t.Fatalf("got %q, want %q", got, want)
		}
	}
	check("Slots 1-16 of 32. 2 items on this page.")
	page.Items = nil
	check("Slots 1-16 of 32. No items here. F2 for more slots.")
	page.Offset, page.Next, page.Complete = 16, 32, true
	check("Slots 17-32 of 32. No items here.")
	page.Slots, page.Next = 17, 17
	page.Items = []clipboard.Descriptor{{Slot: 16}}
	check("Slot 17 of 17. 1 item on this page.")
}

func TestClipboardRefreshAfterOwnerShrinksToOffset(t *testing.T) {
	caps, page := clipboardViewCapabilities(t), clipboardViewPage()
	next := clipboardReplySequence(t)
	request := func(_ context.Context, m sessionservice.RequestMessage) (sessionservice.Reply, error) {
		reply := next(m)
		switch m.Verb {
		case "clipboard-status":
			reply.ClipboardCapabilities = &caps
		case "clipboard-list":
			if m.ClipboardPage.Offset != 0 {
				t.Fatalf("requested past last slot: %d", m.ClipboardPage.Offset)
			}
			reply.ClipboardPage = &page
		}
		return reply, nil
	}
	result, err := runClipboardMetadata(context.Background(), request, clipboardMetadataWork{offset: 32})
	if err != nil || result.page == nil || result.page.Offset != 0 {
		t.Fatal(result, err)
	}
	// A valid page in isolation can still describe a different capacity.
	page.Slots = 48
	next = clipboardReplySequence(t)
	if got, err := runClipboardMetadata(context.Background(), request, clipboardMetadataWork{}); err == nil || got.page != nil {
		t.Fatal("accepted mismatched slot count", got, err)
	}

	page.Slots = 32
	caps.Limits.PerItem, caps.Limits.Total = 16, 512
	next = clipboardReplySequence(t)
	if got, err := runClipboardMetadata(context.Background(), request, clipboardMetadataWork{}); err == nil || got.page != nil {
		t.Fatal("accepted item over configured byte limit", got, err)
	}

}

func TestClipboardFilterCycle(t *testing.T) {
	d, commands := fixture(t)
	v := clipboardReadyView(t, d)
	v.page.Items[1].Representation = clipboard.FormatPNG | clipboard.FormatURI
	original := append([]clipboard.Descriptor(nil), v.page.Items...)
	d.showClipboardView()
	for _, tc := range []struct {
		name string
		want uint64
	}{
		{"Text", 101}, {"PNG", 102}, {"URIs", 102}, {"Pinned", 102}, {"All", 0},
	} {
		old := v.token
		*commands = nil
		if err := d.clipboardControl(old + " filter " + clipboardFocusPacket(len(v.rows()), 0)); err != nil {
			t.Fatal(err)
		}
		text := strings.Join(*commands, "\n")
		if old == v.token || d.clipboardView.work != nil || !reflect.DeepEqual(v.page.Items, original) || !strings.Contains(text, "Cycle filter (F6)") {
			t.Fatal("filter did not replace only the view", tc.name)
		}
		if err := d.clipboardControl(old + " remove " + clipboardFocusPacket(1, 0)); err == nil {
			t.Fatal("stale action accepted")
		}
		if tc.want == 0 {
			if len(v.rows()) != 2 || !strings.Contains(text, "Clear history (F9)") || strings.Contains(text, "Show all (F7)") {
				t.Fatal(text)
			}
			continue
		}
		if len(v.rows()) != 1 || v.rows()[0].Ref.Item != tc.want || strings.Count(text, "ListItem off") != 1 ||
			!strings.Contains(text, tc.name+" filter. 1 of 2 items shown.") ||
			!strings.Contains(text, "Show all (F7)") || strings.Contains(text, "Clear history (F9)") {
			t.Fatal(tc.name, text)
		}
		if err := d.clipboardControl(v.token + " clear"); err == nil || v.confirm {
			t.Fatal("clear admitted on filtered view")
		}
	}
}

func TestClipboardFilteredExactAction(t *testing.T) {
	for _, verb := range []string{"pin", "unpin", "remove"} {
		t.Run(verb, func(t *testing.T) {
			d, commands := fixture(t)
			v := clipboardReadyView(t, d)
			v.filter = historyPinned
			*commands = nil
			d.showClipboardView()
			if !strings.Contains(strings.Join(*commands, "\n"), " "+verb+" x$(history:Base64)") {
				t.Fatal("missing filtered action")
			}
			if err := d.clipboardControl(v.token + " " + verb + " " + clipboardFocusPacket(2, 1)); err == nil {
				t.Fatal("hidden index admitted")
			}
			want := v.page.Items[1].Ref
			if err := d.clipboardControl(v.token + " " + verb + " " + clipboardFocusPacket(1, 0)); err != nil {
				t.Fatal(err)
			}
			w := d.clipboardView.work
			if w == nil || w.action == nil || w.action.Ref != want {
				t.Fatal("action used unfiltered index", w)
			}
			d.closeClipboardView()
		})
	}
}

func TestClipboardFilterNoMatchesAndRecovery(t *testing.T) {
	d, commands := fixture(t)
	v := clipboardReadyView(t, d)
	token := v.token
	for _, bad := range []string{"filter", "filter xBAD", "show-all " + clipboardFocusPacket(2, 0)} {
		if err := d.clipboardControl(token + " " + bad); err == nil || v.token != token {
			t.Fatal("accepted", bad)
		}
	}
	for i := 0; i < 2; i++ {
		*commands = nil
		if err := d.clipboardControl(v.token + " filter " + clipboardFocusPacket(2, 1)); err != nil {
			t.Fatal(err)
		}
	}
	text := strings.Join(*commands, "\n")
	for _, label := range []string{"PNG filter. 0 of 2 items shown.", "Next page (F2)", "Show all (F7)", " show-all"} {
		if !strings.Contains(text, label) {
			t.Fatal(label, text)
		}
	}
	for _, bad := range []string{"ListItem off", " focused (", "Clear history", "$(history:Base64)"} {
		if strings.Contains(text, bad) {
			t.Fatal(bad, text)
		}
	}
	if err := d.clipboardControl(v.token + " show-all " + clipboardFocusPacket(2, 0)); err == nil {
		t.Fatal("accepted unexpected focus")
	}
	*commands = nil
	if err := d.clipboardControl(v.token + " show-all"); err != nil || !strings.Contains(strings.Join(*commands, "\n"), "ListFocus 2") {
		t.Fatal("focus lost after reset", err)
	}
}

func TestClipboardFilterSurvivesPageAndRefresh(t *testing.T) {
	d, commands := fixture(t)
	v := clipboardReadyView(t, d)
	v.filter = historyPinned
	d.showClipboardView()
	caps := clipboardViewCapabilities(t)
	next := clipboardReplySequence(t)
	d.clipboardView.request = func(_ context.Context, m sessionservice.RequestMessage) (sessionservice.Reply, error) {
		r := next(m)
		switch m.Verb {
		case "clipboard-status":
			r.ClipboardCapabilities = &caps
		case "clipboard-list":
			p := clipboardViewPage()
			if m.ClipboardPage.Offset == 16 {
				p.Offset, p.Next, p.Complete = 16, 32, true
				p.Items = nil
			}
			r.ClipboardPage = &p
		}
		return r, nil
	}
	for _, verb := range []string{"next", "refresh", "previous"} {
		if err := d.clipboardControl(v.token + " " + verb); err != nil {
			t.Fatal(err)
		}
		if err := d.clipboardControl(v.token + " filter"); err == nil {
			t.Fatal("filter while pending")
		}
		*commands = nil
		finishClipboardQueued(t, d)
		if v.filter != historyPinned || !strings.Contains(strings.Join(*commands, "\n"), "Pinned filter.") {
			t.Fatal(verb, v.message)
		}
		if (verb == "previous") != (len(v.rows()) == 1) {
			t.Fatal(verb, v.rows())
		}
	}
}

func TestClipboardHistoryLimitsReadOnly(t *testing.T) {
	d, commands := fixture(t)
	v := clipboardReadyView(t, d)
	v.filter = historyText
	v.caps.Limits.PerItem = 4096
	v.caps.Limits.Total = 8192
	v.caps.Limits.Lifetime = 1234
	d.showClipboardView()
	initial := v.token
	if !strings.Contains(strings.Join(*commands, "\n"), initial+" limits x$(history:Base64)") {
		t.Fatal("missing focused limits callback")
	}
	if err := d.clipboardControl(initial + " limits xBAD"); err == nil {
		t.Fatal("accepted bad focus")
	}
	*commands = nil
	if err := d.clipboardControl(initial + " limits " + clipboardFocusPacket(2, 1)); err != nil {
		t.Fatal(err)
	}
	text := strings.Join(*commands, "\n")
	for _, line := range []string{"History slots: 32", "Bytes per item across all formats: 4096", "Total payload bytes: 8192", "Maximum retention window: 1234 milliseconds", "Pinned items still expire.", "Back (Esc)"} {
		if !strings.Contains(text, line) {
			t.Fatal(line, text)
		}
	}
	if strings.Contains(text, "ListItem") || strings.Count(text, ": Button ") != 1 || v.token == initial {
		t.Fatal(text)
	}
	token := v.token
	for _, bad := range []string{"back extra", "refresh", "clear", "confirm-clear", "filter", "remove " + clipboardFocusPacket(2, 0)} {
		if err := d.clipboardControl(token + " " + bad); err == nil || d.clipboardView.work != nil || v.token != token {
			t.Fatal(bad)
		}
	}
	*commands = nil
	if err := d.clipboardControl(token + " back"); err != nil || v.filter != historyText || !strings.Contains(strings.Join(*commands, "\n"), "ListFocus 2") || d.clipboardView.work != nil {
		t.Fatal("lost original filtered row", err)
	}
	if err := d.clipboardControl(token + " back"); err == nil {
		t.Fatal("accepted stale back")
	}
}

func TestClipboardHistoryLimitsEmptyAndUnavailable(t *testing.T) {
	d, commands := fixture(t)
	v := clipboardReadyView(t, d)
	v.page.Items = nil
	*commands = nil
	d.showClipboardView()
	if !strings.Contains(strings.Join(*commands, "\n"), v.token+" limits\n") {
		t.Fatal("empty page needs a focus-free callback")
	}
	if err := d.clipboardControl(v.token + " limits"); err != nil {
		t.Fatal(err)
	}
	if err := d.clipboardControl(v.token + " back"); err != nil {
		t.Fatal(err)
	}
	v.caps.Limits = nil
	if err := d.clipboardControl(v.token + " limits"); err == nil {
		t.Fatal("missing limits accepted")
	}
	v.page = nil
	for _, state := range []string{"blocked", "disabled", "unavailable"} {
		v.caps.State = state
		*commands = nil
		d.showClipboardView()
		if err := d.clipboardControl(v.token + " limits"); err == nil || strings.Contains(strings.Join(*commands, "\n"), "History limits") {
			t.Fatal(state)
		}
	}
}

func TestClipboardHistoryWindowUnits(t *testing.T) {
	for ms, want := range map[uint64]string{1: "1 millisecond", 1000: "1 second", 90000: "90 seconds", 60000: "1 minute", 600000: "10 minutes", ^uint64(0): "18446744073709551615 milliseconds"} {
		if got := historyWindow(ms); got != want {
			t.Fatal(ms, got)
		}
	}
}

func TestClipboardHistoryFocusAfterRefreshOrCancel(t *testing.T) {
	for _, mode := range []string{"refresh", "filtered", "moved", "reused-slot", "cancel-clear"} {
		t.Run(mode, func(t *testing.T) {
			d, commands := fixture(t)
			v := clipboardReadyView(t, d)
			want := v.page.Items[1].Ref
			if mode == "filtered" {
				v.filter = historyPinned
				d.showClipboardView()
			}
			verb := "refresh"
			if mode == "cancel-clear" {
				verb = "clear"
			}
			initial := v.token
			for _, suffix := range []string{"", " xBAD", " " + clipboardFocusPacket(2, 2)} {
				if err := d.clipboardControl(initial + " " + verb + suffix); err == nil || v.token != initial || v.confirm || d.clipboardView.work != nil {
					t.Fatal("invalid focus admitted", suffix)
				}
			}
			if !strings.Contains(strings.Join(*commands, "\n"), initial+" "+verb+" x$(history:Base64)") {
				t.Fatal("callback lost the list focus")
			}
			next := clipboardReplySequence(t)
			d.clipboardView.request = func(_ context.Context, m sessionservice.RequestMessage) (sessionservice.Reply, error) {
				r := next(m)
				switch m.Verb {
				case "status":
				case "clipboard-status":
					caps := clipboardViewCapabilities(t)
					r.ClipboardCapabilities = &caps
				case "clipboard-list":
					p := clipboardViewPage()
					if mode == "moved" {
						first := p.Items[0]
						first.Slot = 1
						first.Ref.Item = 103
						p.Items = append([]clipboard.Descriptor{first}, p.Items...)
					}
					if mode == "reused-slot" {
						p.Items[1].Ref.Generation++
					}
					r.ClipboardPage = &p
				default:
					t.Fatal("unexpected mutation", m.Verb)
				}
				return r, nil
			}
			rows := len(v.rows())
			if err := d.clipboardControl(initial + " " + verb + " " + clipboardFocusPacket(rows, rows-1)); err != nil {
				t.Fatal(err)
			}
			*commands = nil
			if mode == "cancel-clear" {
				if !v.confirm || d.clipboardView.work != nil {
					t.Fatal("clear bypassed confirmation")
				}
				if err := d.clipboardControl(v.token + " cancel-clear"); err != nil {
					t.Fatal(err)
				}
			} else {
				if d.clipboardView.work.focus != want {
					t.Fatal("queued wrong item")
				}
				finishClipboardQueued(t, d)
			}
			focus := "ListFocus 2"
			if mode == "moved" {
				focus = "ListFocus 3"
			}
			if mode == "filtered" || mode == "reused-slot" {
				focus = "ListFocus 1"
			}
			if !strings.Contains(strings.Join(*commands, "\n"), focus) || v.confirm || d.clipboardView.work != nil {
				t.Fatal("incorrect restored focus", focus, v.message)
			}
			if err := d.clipboardControl(initial + " " + verb + " " + clipboardFocusPacket(rows, 0)); err == nil {
				t.Fatal("old callback reused")
			}
		})
	}
}

func TestClipboardRefreshWithoutRows(t *testing.T) {
	for _, mode := range []string{"empty", "blocked", "unavailable"} {
		t.Run(mode, func(t *testing.T) {
			d, commands := fixture(t)
			v := clipboardReadyView(t, d)
			v.page.Items = nil
			switch mode {
			case "blocked":
				v.page.Result = clipboard.Blocked
				v.page.Next = v.page.Offset
			case "unavailable":
				v.page = nil
				v.caps = nil
			}
			*commands = nil
			d.showClipboardView()
			text := strings.Join(*commands, "\n")
			if !strings.Contains(text, v.token+" refresh\n") || strings.Contains(text, "$(history:Base64)") {
				t.Fatal("refresh requires a nonexistent row")
			}
			if err := d.clipboardControl(v.token + " refresh " + clipboardFocusPacket(1, 0)); err == nil {
				t.Fatal("unexpected focus accepted")
			}
			if mode == "empty" {
				if err := d.clipboardControl(v.token + " clear"); err != nil || !v.confirm {
					t.Fatal("empty page cannot open clear", err)
				}
				if err := d.clipboardControl(v.token + " cancel-clear"); err != nil {
					t.Fatal(err)
				}
			}
			if err := d.clipboardControl(v.token + " refresh"); err != nil || d.clipboardView.work == nil || d.clipboardView.work.action != nil {
				t.Fatal("no read queued", err)
			}
		})
	}
}

func TestClipboardLateSessionToken(t *testing.T) {
	for _, mode := range []string{"close", "reopen", "refresh", "new-operation", "new-owner", "failed"} {
		t.Run(mode, func(t *testing.T) {
			d, _ := observedPowerFixture(t)
			next := clipboardReplySequence(t)
			d.clipboardView.request = func(_ context.Context, m sessionservice.RequestMessage) (sessionservice.Reply, error) {
				reply := next(m)
				if m.Verb == "clipboard-status" {
					caps := clipboard.DisabledCapabilities()
					reply.ClipboardCapabilities, reply.Outcome = &caps, caps.State
				}
				return reply, nil
			}
			if err := d.openClipboardHistory(); err != nil {
				t.Fatal(err)
			}
			// Finish the worker before the close or refresh callback, leaving
			// its result waiting for the controller's completion handler.
			j := d.jobs[clipboardViewJob]
			d.queue = nil
			value, err := j.run(d.ctx)
			if err != nil {
				t.Fatal(err)
			}
			want := value.(clipboardMetadataResult).operation
			switch mode {
			case "refresh":
				if err := d.clipboardControl(d.clipboardView.view.token + " refresh"); err != nil {
					t.Fatal(err)
				}
			case "reopen":
				if err := d.openClipboardHistory(); err != nil {
					t.Fatal(err)
				}
			default:
				d.closeClipboardView()
			}
			s := d.session.snapshot
			switch mode {
			case "new-operation":
				s.Operation = newID(16)
				want = s.Operation
			case "new-owner":
				s.Generation = newID(16)
				want = s.Operation
			case "failed":
				err = errors.New("incomplete reply")
				want = s.Operation
			}
			keepConfirmation := want == s.Operation
			if e := d.confirmSessionAction("poweroff"); e != nil {
				t.Fatal(e)
			}
			delete(d.jobs, clipboardViewJob)
			d.finishClipboardView(job{result: value, err: err})
			if d.session.snapshot.Operation != want || (d.session.confirmation != nil) != keepConfirmation {
				t.Error("late result left the wrong session token or confirmation")
			}
			if mode == "refresh" || mode == "reopen" {
				if d.clipboardView.view.caps != nil || d.clipboardView.work == nil || len(d.queue) != 1 {
					t.Fatal("late metadata published or replacement read missing")
				}
				finishClipboardQueued(t, d)
				if d.session.snapshot.Operation != d.clipboardView.view.operation || d.session.snapshot.Operation == want {
					t.Fatal("replacement read did not advance the session again")
				}
			} else if d.clipboardView.view != nil || len(d.queue) != 0 {
				t.Fatal("closed view revived")
			}
		})
	}
}

func TestClipboardPendingActionOutcome(t *testing.T) {
	for _, verb := range []string{"pin", "unpin", "remove", "clear"} {
		t.Run(verb, func(t *testing.T) {
			d, commands := fixture(t)
			v := clipboardReadyView(t, d)
			*commands = nil
			if err := d.clipboardControl(v.token + " " + verb + " " + clipboardFocusPacket(2, 1)); err != nil {
				t.Fatal(err)
			}
			if verb == "clear" {
				*commands = nil
				if err := d.clipboardControl(v.token + " confirm-clear"); err != nil {
					t.Fatal(err)
				}
			}
			pending := v.token
			text := strings.Join(*commands, "\n")
			if strings.Contains(text, "F5") || strings.Contains(text, pending+" refresh") ||
				!strings.Contains(text, "Close (Esc)") || !strings.Contains(text, pending+" close") {
				t.Error("pending action offered Refresh or lost Close")
			}
			if err := d.clipboardControl(pending + " refresh"); err == nil || v.wantRefresh || v.token != pending {
				t.Error("refresh superseded a pending action")
			}
			if !d.cancelQueued(clipboardViewJob) {
				t.Fatal("missing action")
			}
			*commands = nil
			result := clipboardMetadataResult{}
			var err error
			want := "refused or stale"
			switch verb {
			case "pin", "clear":
				err = errors.New("Clipboard action outcome unconfirmed; Refresh before another action")
				want = "outcome unconfirmed"
			case "remove":
				result.action = &clipboard.Reply{Result: clipboard.OK}
				err = errors.New("failed metadata read")
				want = "action completed"
			default:
				result.action = &clipboard.Reply{Result: clipboard.Stale}
			}
			d.finishClipboardView(job{result: result, err: err})
			if d.clipboardView.work != nil || len(d.queue) != 0 || !strings.Contains(v.message, want) || v.page != nil {
				t.Fatal("lost action result or queued extra work", v.message)
			}
			if !strings.Contains(strings.Join(*commands, "\n"), v.token+" refresh") || d.clipboardControl(v.token+" refresh") != nil || d.clipboardView.work == nil || d.clipboardView.work.action != nil {
				t.Fatal("explicit recovery did not start a read")
			}
		})
	}
}

func TestClipboardPendingActionReplacement(t *testing.T) {
	d, _ := fixture(t)
	v := clipboardReadyView(t, d)
	if err := d.clipboardControl(v.token + " remove " + clipboardFocusPacket(2, 1)); err != nil {
		t.Fatal(err)
	}
	// A submitted action can finish after Close. Reopening waits for it
	// before reading current metadata, without displaying its outcome.
	d.queue = nil
	if err := d.clipboardControl(v.token + " close"); err != nil {
		t.Fatal(err)
	}
	if err := d.openClipboardHistory(); err != nil {
		t.Fatal(err)
	}
	next := d.clipboardView.view
	if err := d.clipboardControl(next.token + " refresh"); err != nil {
		t.Fatal(err)
	}
	delete(d.jobs, clipboardViewJob)
	d.finishClipboardView(job{result: clipboardMetadataResult{}, err: errors.New("old action")})
	if len(d.queue) != 1 || d.clipboardView.work == nil || d.clipboardView.work.action != nil || d.clipboardView.work.view != next.id || strings.Contains(next.message, "old action") {
		t.Fatal("replacement did not start one fresh read")
	}
}
