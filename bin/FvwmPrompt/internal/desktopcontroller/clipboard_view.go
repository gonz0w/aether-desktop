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
	"fmt"
	"strings"
	"time"

	"github.com/fvwmorg/FvwmPrompt/internal/clipboard"
	"github.com/fvwmorg/FvwmPrompt/internal/sessionservice"
)

const clipboardForm = "SlateClipboardForm"
const clipboardViewJob = "clipboard-view"

type clipboardMetadataRequester func(context.Context, sessionservice.RequestMessage) (sessionservice.Reply, error)

type clipboardViewControl struct {
	view            *clipboardMetadataView
	work            *clipboardMetadataWork
	focusConfigured bool
	request         clipboardMetadataRequester
}

type clipboardMetadataView struct {
	id, token, generation, operation, message string
	offset                                    uint64
	caps                                      *clipboard.Capabilities
	page                                      *clipboard.Page
	focus                                     clipboard.Ref
	filter                                    clipboardFilter
	confirm, limits                           bool
	deadline                                  time.Time
	wantRefresh                               bool
}

type clipboardFilter int

const (
	historyAll clipboardFilter = iota
	historyText
	historyPNG
	historyURIs
	historyPinned
)

var clipboardFilterNames = [...]string{"All", "Text", "PNG", "URIs", "Pinned"}

func (f clipboardFilter) next() clipboardFilter {
	return (f + 1) % clipboardFilter(len(clipboardFilterNames))
}

// Rendering and callbacks must resolve the same visible row to the same
// exact reference. Keep the original, validated page intact for Show all.
func (view *clipboardMetadataView) rows() []clipboard.Descriptor {
	if view.filter == historyAll {
		return view.page.Items
	}
	var rows []clipboard.Descriptor
	for _, item := range view.page.Items {
		if view.filter == historyPinned && item.Pinned ||
			view.filter == historyText && item.Representation&clipboard.FormatUTF8 != 0 ||
			view.filter == historyPNG && item.Representation&clipboard.FormatPNG != 0 ||
			view.filter == historyURIs && item.Representation&clipboard.FormatURI != 0 {
			rows = append(rows, item)
		}
	}
	return rows
}

// Workers retain value-only identities, never the event-loop-owned view/page.
// Closing a view cancels queued work and active reads. An already submitted
// mutation completes under its bounded context; its late UI result is discarded.
type clipboardMetadataWork struct {
	view, generation, operation string
	offset, epoch               uint64
	action                      *clipboard.Request
	focus                       clipboard.Ref
	cancel                      context.CancelFunc
}

type clipboardMetadataResult struct {
	generation, initialOperation, operation string
	caps                                    *clipboard.Capabilities
	page                                    *clipboard.Page
	action                                  *clipboard.Reply
}

func clipboardSessionReply(reply sessionservice.Reply) bool {
	return reply.Version == sessionservice.Version && reply.Error == "" &&
		reply.Status.Validate() == nil && reply.Generation == reply.Status.Generation &&
		reply.Operation == reply.Status.Operation
}

// One read or one exact-reference mutation followed by a bounded metadata read.
// No failed/uncertain mutation is retried, including against a refreshed owner.
func runClipboardMetadata(ctx context.Context, request clipboardMetadataRequester, work clipboardMetadataWork) (clipboardMetadataResult, error) {
	var result clipboardMetadataResult
	if err := ctx.Err(); err != nil {
		return result, errors.New("Clipboard request cancelled before submission")
	}
	status, err := request(ctx, sessionservice.RequestMessage{Version: sessionservice.Version, Verb: "status"})
	if err != nil || !clipboardSessionReply(status) {
		return result, errors.New("Session clipboard endpoint unavailable; Refresh to retry")
	}
	result.generation, result.initialOperation, result.operation = status.Generation, status.Operation, status.Operation
	if work.action != nil && (work.generation != status.Generation || work.operation != status.Operation) {
		return result, errors.New("Session changed; no clipboard action sent. Refresh first")
	}
	call := func(message sessionservice.RequestMessage) (sessionservice.Reply, error) {
		if err := ctx.Err(); err != nil {
			return sessionservice.Reply{}, err
		}
		message.Version = sessionservice.Version
		message.Generation, message.Operation = result.generation, result.operation
		reply, err := request(ctx, message)
		if err != nil || !clipboardSessionReply(reply) || reply.Generation != result.generation || reply.Operation == result.operation {
			return sessionservice.Reply{}, errors.New("Session clipboard reply unavailable or stale")
		}
		// Each admitted request consumes its token, including metadata reads.
		// Carry the owner's replacement into the next step and the retained view.
		result.operation = reply.Operation
		return reply, nil
	}
	capabilities := func() error {
		reply, err := call(sessionservice.RequestMessage{Verb: "clipboard-status"})
		if err != nil || reply.ClipboardCapabilities == nil || reply.ClipboardCapabilities.Validate() != nil {
			return errors.New("Clipboard capabilities unavailable; Refresh to retry")
		}
		copy := *reply.ClipboardCapabilities
		result.caps = &copy
		return nil
	}
	if err := capabilities(); err != nil {
		return result, err
	}
	if work.action != nil {
		if result.caps.State != "ready" || result.caps.Epoch != work.epoch || work.action.Validate(work.epoch) != nil {
			return result, errors.New("Clipboard owner or availability changed; no action sent")
		}
		reply, err := call(sessionservice.RequestMessage{Verb: "clipboard", Clipboard: work.action})
		if err != nil || reply.Clipboard == nil || reply.Clipboard.ValidateFor(*work.action) != nil {
			return result, errors.New("Clipboard action outcome unconfirmed; Refresh before another action")
		}
		copy := *reply.Clipboard
		result.action = &copy
		if copy.Result != clipboard.OK {
			return result, nil
		}
		if err := capabilities(); err != nil {
			return result, err
		}
	}
	if result.caps.State != "ready" {
		return result, nil
	}
	// A changed owner may have fewer configured slots. Refresh reads a valid
	// page without transferring any prior item reference to that owner.
	if work.offset >= result.caps.Limits.Items {
		work.offset = 0
	}
	pageRequest := clipboard.PageRequest{Epoch: result.caps.Epoch, Offset: work.offset, Limit: clipboard.MaxPage}
	reply, err := call(sessionservice.RequestMessage{Verb: "clipboard-list", ClipboardPage: &pageRequest})
	if err != nil || reply.ClipboardPage == nil || reply.ClipboardPage.ValidateForOwner(pageRequest, *result.caps) != nil {
		return result, errors.New("Clipboard page unavailable; Refresh to retry")
	}
	copy := *reply.ClipboardPage
	copy.Items = append([]clipboard.Descriptor(nil), copy.Items...)
	result.page = &copy
	return result, nil
}

func (d *Controller) openClipboardHistory() error {
	if d.closed || !d.ready {
		return errors.New("Desktop is not ready")
	}
	d.closeClipboardView()
	if !d.clipboardView.focusConfigured {
		d.emit("Style " + clipboardForm + " FPGrabFocus, FPReleaseFocus")
		d.clipboardView.focusConfigured = true
	}
	d.clipboardView.view = &clipboardMetadataView{id: newID(16)}
	return d.refreshClipboardView(0, nil)
}

func (d *Controller) closeClipboardView() {
	if d.clipboardView.view == nil && d.clipboardView.work == nil {
		return
	}
	d.clipboardView.view = nil
	if work := d.clipboardView.work; work != nil {
		if d.cancelQueued(clipboardViewJob) {
			work.cancel()
			d.clipboardView.work = nil
		} else if work.action == nil {
			work.cancel()
		}
	}
	d.emit("KillModule FvwmForm " + clipboardForm)
	d.emit("DestroyModuleConfig " + clipboardForm + ":*")
}

// A replacement view may wait for an older action before its first read.
// Only the submitting view needs to preserve that action's result.
func (d *Controller) clipboardActionPending() bool {
	view, work := d.clipboardView.view, d.clipboardView.work
	return view != nil && work != nil && work.view == view.id && work.action != nil
}

func (d *Controller) refreshClipboardView(offset uint64, action *clipboard.Request) error {
	view := d.clipboardView.view
	if view == nil || d.closed || !d.ready || offset > 4096 {
		return errors.New("Clipboard view is unavailable")
	}
	if d.clipboardView.work != nil {
		if action != nil || d.clipboardActionPending() {
			return errors.New("Clipboard request pending; no action sent")
		}
		view.wantRefresh = true
		view.message = "Previous request completing; no new action sent."
		view.offset = offset
		d.showClipboardView()
		return nil
	}
	work := &clipboardMetadataWork{view: view.id, generation: view.generation,
		operation: view.operation, offset: offset, focus: view.focus}
	if action != nil {
		copy := *action
		work.action, work.epoch = &copy, copy.Ref.Epoch
	}
	ctx, cancel := context.WithTimeout(d.ctx, 5*time.Second)
	work.cancel = cancel
	request := d.clipboardView.request
	if request == nil {
		request = sessionservice.Request
	}
	if !d.submit(clipboardViewJob, func(context.Context) (any, error) {
		return runClipboardMetadata(ctx, request, *work)
	}) {
		cancel()
		return errors.New("Desktop service busy; no clipboard request sent")
	}
	d.clipboardView.work = work
	view.offset, view.page, view.confirm, view.wantRefresh = offset, nil, false, false
	view.message = "Reading history metadata..."
	if action != nil {
		view.message = "Clipboard action pending; outcome unconfirmed."
	}
	d.showClipboardView()
	return nil
}

func (d *Controller) finishClipboardView(completed job) {
	work := d.clipboardView.work
	d.clipboardView.work = nil
	if work == nil {
		return
	}
	work.cancel()
	result, ok := completed.result.(clipboardMetadataResult)
	// The session token is consumed even if the view has since closed
	// or queued another read. Advance only the observation we started
	// from, never a newer or different owner. Reuse
	// normal confirmation invalidation without importing unrelated state.
	if s := d.session.snapshot; ok && completed.err == nil && s != nil &&
		s.Generation == result.generation && s.Operation == result.initialOperation {
		next := *s
		next.Operation = result.operation
		d.adoptSession(next)
	}
	view := d.clipboardView.view
	if view == nil {
		return
	}
	if work.view != view.id || view.wantRefresh {
		_ = d.refreshClipboardView(view.offset, nil)
		return
	}
	view.page, view.caps = nil, nil
	view.generation, view.operation = "", ""
	if !ok {
		view.message = "Clipboard reply unavailable; Refresh before another action."
	} else {
		view.caps = result.caps
		if completed.err != nil {
			view.message = completed.err.Error()
			if result.action != nil && result.action.Result == clipboard.OK {
				view.message = "Clipboard action completed; metadata refresh unavailable."
			}
		} else if result.action != nil && result.action.Result != clipboard.OK {
			view.message = "Clipboard action refused or stale; Refresh before another action."
		} else {
			view.generation, view.operation = result.generation, result.operation
			view.page = result.page
			view.focus = work.focus
			if result.page != nil {
				view.offset = result.page.Offset
			}
			view.message = clipboardMetadataMessage(result)
		}
	}
	d.showClipboardView()
}

func clipboardMetadataMessage(result clipboardMetadataResult) string {
	if result.caps == nil {
		return "Clipboard capabilities unavailable; Refresh to retry."
	}
	switch result.caps.State {
	case "disabled":
		return "Clipboard capture is disabled; this view does not enable it."
	case "blocked":
		return "History blocked: " + result.caps.Reason + ". No item actions available."
	case "unavailable":
		return "History owner unavailable; Refresh to retry."
	}
	if result.page == nil || result.page.Result != clipboard.OK {
		return "History page refused; Refresh before an item action."
	}
	// The protocol uses a zero-based, half-open range. Show both endpoints
	// as inclusive slot numbers, even when some slots are empty.
	p := result.page
	slots := fmt.Sprintf("Slots %d-%d of %d.", p.Offset+1, p.Next, p.Slots)
	if p.Next == p.Offset+1 {
		slots = fmt.Sprintf("Slot %d of %d.", p.Next, p.Slots)
	}
	switch len(p.Items) {
	case 0:
		if !p.Complete {
			return slots + " No items here. F2 for more slots."
		}
		return slots + " No items here."
	case 1:
		return slots + " 1 item on this page."
	default:
		return fmt.Sprintf("%s %d items on this page.", slots, len(p.Items))
	}
}

func clipboardItemLabel(item clipboard.Descriptor) string {
	var formats []string
	if item.Representation&clipboard.FormatUTF8 != 0 {
		formats = append(formats, "Text")
	}
	if item.Representation&clipboard.FormatPNG != 0 {
		formats = append(formats, "PNG")
	}
	if item.Representation&clipboard.FormatURI != 0 {
		formats = append(formats, "URIs")
	}
	unit := "bytes"
	if item.Length == 1 {
		unit = "byte"
	}
	pin := "unpinned"
	if item.Pinned {
		pin = "pinned"
	}
	return fmt.Sprintf("Item %d, %s, %d %s, %s", item.Ref.Item, strings.Join(formats, " + "), item.Length, unit, pin)
}

func clipboardViewFocus(value string, rows int) (int, error) {
	if rows < 1 || rows > clipboard.MaxPage || len(value) > 32 || !strings.HasPrefix(value, "x") {
		return 0, errors.New("Invalid clipboard focus packet")
	}
	data, err := base64.RawURLEncoding.Strict().DecodeString(value[1:])
	if err != nil || len(data) != 6+(rows+7)/8 || binary.BigEndian.Uint32(data) != 1 {
		return 0, errors.New("Invalid or stale clipboard focus packet")
	}
	focus := int(binary.BigEndian.Uint16(data[4:]))
	if focus >= rows || rows%8 != 0 && data[len(data)-1]>>uint(rows%8) != 0 {
		return 0, errors.New("Invalid clipboard focus or selection padding")
	}
	return focus, nil
}

func (d *Controller) clipboardControl(argument string) error {
	if len(argument) > 128 {
		return errors.New("Invalid clipboard view callback")
	}
	words := strings.Fields(argument)
	view := d.clipboardView.view
	if len(words) < 2 || len(words) > 3 || view == nil || words[0] != view.token {
		return errors.New("Clipboard view is stale; reopen it")
	}
	if time.Now().After(view.deadline) {
		d.closeClipboardView()
		return errors.New("Clipboard view expired; reopen it")
	}
	verb := words[1]
	if verb == "close" && len(words) == 2 {
		d.closeClipboardView()
		return nil
	}
	if view.limits {
		if verb != "back" || len(words) != 2 {
			return errors.New("Return to history before taking an action")
		}
		view.limits = false
		d.showClipboardView()
		return nil
	}
	// Pending and unavailable forms have no list focus to retain.
	if verb == "refresh" && len(words) == 2 && (view.page == nil || view.page.Result != clipboard.OK) {
		return d.refreshClipboardView(view.offset, nil)
	}
	if d.clipboardView.work != nil {
		return errors.New("Clipboard request pending; no action sent")
	}
	if view.confirm {
		if len(words) != 2 {
			return errors.New("Invalid clear confirmation")
		}
		if verb == "cancel-clear" {
			view.confirm = false
			d.showClipboardView()
			return nil
		}
		if verb == "confirm-clear" && view.caps != nil {
			return d.refreshClipboardView(0, &clipboard.Request{Verb: clipboard.Clear, Ref: clipboard.Ref{Epoch: view.caps.Epoch}})
		}
		return errors.New("Clear confirmation is stale")
	}
	if view.page == nil || view.page.Result != clipboard.OK || view.caps == nil || view.caps.State != "ready" {
		return errors.New("Clipboard metadata unavailable; Refresh before an action")
	}
	rows := view.rows()
	switch verb {
	case "refresh", "clear", "filter", "show-all", "limits":
		if verb == "clear" && view.filter != historyAll {
			return errors.New("Show all items before clearing history")
		}
		if verb == "limits" && view.caps.Validate() != nil {
			return errors.New("History limits unavailable")
		}
		if verb == "show-all" && view.filter == historyAll {
			return errors.New("All formats already shown")
		}
		if len(rows) > 0 {
			if len(words) != 3 {
				return errors.New("Missing clipboard focus")
			}
			index, err := clipboardViewFocus(words[2], len(rows))
			if err != nil {
				return err
			}
			view.focus = rows[index].Ref
		} else if len(words) != 2 {
			return errors.New("Unexpected clipboard focus")
		}
		switch verb {
		case "refresh":
			return d.refreshClipboardView(view.offset, nil)
		case "clear":
			view.confirm = true
		case "limits":
			view.limits = true
		case "show-all":
			view.filter = historyAll
		default:
			view.filter = view.filter.next()
		}
		d.showClipboardView()
		return nil
	}
	if len(words) == 2 {
		switch verb {
		case "previous":
			if view.offset == 0 {
				return errors.New("Already at the first history page")
			}
			return d.refreshClipboardView((view.offset-1)/clipboard.MaxPage*clipboard.MaxPage, nil)
		case "next":
			if view.page.Complete {
				return errors.New("Already at the final history page")
			}
			return d.refreshClipboardView(view.page.Next, nil)
		}
	}
	if len(words) != 3 || verb != "pin" && verb != "unpin" && verb != "remove" {
		return errors.New("Unknown clipboard metadata action")
	}
	index, err := clipboardViewFocus(words[2], len(rows))
	if err != nil {
		return err
	}
	ref := rows[index].Ref
	view.focus = ref
	request := clipboard.Request{Verb: clipboard.Pin, Ref: ref}
	if verb == "pin" {
		request.Value = 1
	} else if verb == "remove" {
		request.Verb = clipboard.Remove
	}
	return d.refreshClipboardView(view.offset, &request)
}

// Keep the owner's exact ceiling, including subsecond windows, without
// converting the unsigned millisecond count to a narrower time.Duration.
func historyWindow(ms uint64) string {
	for _, unit := range []struct {
		size  uint64
		label string
	}{{60000, "minute"}, {1000, "second"}, {1, "millisecond"}} {
		if ms%unit.size == 0 {
			if ms == unit.size {
				return "1 " + unit.label
			}
			return fmt.Sprintf("%d %ss", ms/unit.size, unit.label)
		}
	}
	return ""
}

func (d *Controller) showClipboardView() {
	view := d.clipboardView.view
	if view == nil {
		return
	}
	view.token, view.deadline = newID(16), time.Now().Add(300*time.Second)
	callback := "Command SendToModule FvwmDesktop clipboard-control " + view.token + " "
	closeCommand := "CloseCommand SendToModule FvwmDesktop clipboard-control " + view.token + " close"
	lines := []string{`Title "Clipboard history metadata"`, "Colorset 0", "ItemColorset 12", closeCommand,
		"Line left", `Text "Clipboard text and previews are not shown."`}
	if d.clipboardActionPending() {
		lines = append(lines, "Line left", "Text "+quote(view.message),
			"Line left", `Button continue "Close (Esc)" ^[`, callback+"close")
	} else if view.limits {
		l := view.caps.Limits
		for _, line := range []string{
			"History limits",
			fmt.Sprintf("History slots: %d", l.Items),
			fmt.Sprintf("Bytes per item across all formats: %d", l.PerItem),
			fmt.Sprintf("Total payload bytes: %d", l.Total),
			"Maximum retention window: " + historyWindow(l.Lifetime),
			"Pinned items still expire. Later items may expire sooner.",
			"History ends at logout. The current selection is separate.",
		} {
			lines = append(lines, "Line left", "Text "+quote(line))
		}
		lines = append(lines, "Line left", `Button continue "Back (Esc)" ^[`, callback+"back")
	} else if view.confirm {
		lines = append(lines, "Line left", `Text "Clear this session's history for the displayed owner?"`,
			"Line left", `Button continue "Cancel (Esc)" ^[`, callback+"cancel-clear",
			`Button continue "Clear history (F10)" F10`, callback+"confirm-clear")
	} else {
		ready := d.clipboardView.work == nil && view.page != nil && view.page.Result == clipboard.OK
		var rows []clipboard.Descriptor
		lines = append(lines, "Line left", "Text "+quote(view.message))
		if ready {
			rows = view.rows()
			if view.filter != historyAll {
				summary := fmt.Sprintf("%s filter. %d of %d items shown. F7 to show all.", clipboardFilterNames[view.filter], len(rows), len(view.page.Items))
				lines = append(lines, "Line left", "Text "+quote(summary))
			}
		}
		lines = append(lines, "Line left", `Text "History metadata"`,
			"Line left", "List history 72 8", "ListViewport 8 1", "ListVersioned")
		focus := 0
		if ready {
			for i, item := range rows {
				if item.Ref == view.focus {
					focus = i
				}
				lines = append(lines, "ListItem off "+quote(clipboardItemLabel(item)))
			}
			if len(rows) != 0 {
				lines = append(lines, fmt.Sprintf("ListFocus %d", focus+1))
			}
		}
		button := func(label, key, verb string, row bool) {
			lines = append(lines, "Button continue "+quote(label)+" "+key)
			argument := verb
			if row {
				argument += " x$(history:Base64)"
			}
			lines = append(lines, callback+argument)
		}
		lines = append(lines, "Line left")
		if ready && view.offset != 0 {
			button("Previous page (F1)", "F1", "previous", false)
		}
		if ready && !view.page.Complete {
			button("Next page (F2)", "F2", "next", false)
		}
		button("Refresh (F5)", "F5", "refresh", len(rows) > 0)
		if ready && len(rows) != 0 {
			lines = append(lines, "Line left")
			button("Pin focused (F3)", "F3", "pin", true)
			button("Unpin focused (F4)", "F4", "unpin", true)
			button("Remove focused (F8)", "F8", "remove", true)
		}
		lines = append(lines, "Line left")
		if ready {
			button("Cycle filter (F6)", "F6", "filter", len(rows) > 0)
			button("History limits (F11)", "F11", "limits", len(rows) > 0)
			if view.filter == historyAll {
				button("Clear history (F9)", "F9", "clear", len(rows) > 0)
			} else {
				button("Show all (F7)", "F7", "show-all", len(rows) > 0)
			}
		}
		button("Close (Esc)", "^[", "close", false)
		lines = append(lines, "Line left", `Text "Arrows: focus item. F1/F2: page. F5: refresh. Esc: close."`)
	}
	lines = append(lines, `Timeout 3000 "SendToModule FvwmDesktop clipboard-control `+view.token+` close" ""`)
	d.form(clipboardForm, lines, true)
}
