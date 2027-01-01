// Copyright (c) 2026 FVWM-X contributors
//
// This program is free software; you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation; either version 2, or any later version.

// Package desktopstart shares the fixed panel startup requests with the
// worker. Keep this file import-free for Aether's freestanding Go build.
package desktopstart

const (
	apps   = `{"operation":"apps","version":1}`
	aether = `{"operation":"status","system":"Aether","version":1}`
	linux  = `{"operation":"status","system":"Linux","version":1}`
)

// Request returns an empty string for operations requiring the full codec.
func Request(operation, system string) string {
	if operation == "apps" && system == "" {
		return apps
	}
	if operation == "status" {
		switch system {
		case "Aether":
			return aether
		case "Linux":
			return linux
		}
	}
	return ""
}

// Recognize matches complete records only. Other input still needs the
// general decoder. The worker validates both paths before dispatch.
// Aether supplies memequal but no stack growth in the startup profile.
//
//go:nosplit
func Recognize(data []byte) (operation, system string) {
	switch string(data) {
	case apps:
		return "apps", ""
	case aether:
		return "status", "Aether"
	case linux:
		return "status", "Linux"
	}
	return "", ""
}

// AetherStatusReply is the stock worker's one-shot unavailable status,
// including the record terminator. Keep in sync with the JSON encoder.
const AetherStatusReply = `{"version":1,"result":{"cpu":null,"memory":null,"network":"Unavailable","battery":null}}` + "\n"

// AetherStatusRequest is a newline-delimited record on the full-duplex socket.
const AetherStatusRequest = aether + "\n"
