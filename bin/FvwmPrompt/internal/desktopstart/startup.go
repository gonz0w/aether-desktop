// SPDX-License-Identifier: GPL-2.0-or-later

package desktopstart

// Startup is the fixed AEFDB001 record for the stock pair experiment.
// The supervisor supplies the expected role, epoch and channel independently.
// Matching bytes alone never authorize a route.
type Startup [304]byte

type Role byte

const (
	Panel Role = iota + 1
	Worker
)

//go:nosplit
func (s *Startup) word(i int) uint32 {
	return uint32(s[i]) | uint32(s[i+1])<<8 | uint32(s[i+2])<<16 | uint32(s[i+3])<<24
}

// Decode checks the complete closed profile, including unused slots, before
// returning either endpoint. The module uses fd 3/4, the worker fd 0/1.
//
//go:nosplit
func (s *Startup) Decode(role Role, generation uint32, channel uint64) (Endpoint, Endpoint, bool) {
	var none Endpoint
	// Exec advances the descriptor map independently of the process epoch.
	if channel == 0 {
		return none, none, false
	}
	fd := 0
	switch role {
	case Panel:
		if generation != 1 {
			return none, none, false
		}
		fd = 3
	case Worker:
		if generation != 1 && generation != 2 {
			return none, none, false
		}
	default:
		return none, none, false
	}
	if string(s[:8]) != "AEFDB001" || string(s[16:24]) != "AEFSH001" ||
		string(s[48:56]) != "AEFDT001" {
		return none, none, false
	}
	for i := 8; i < len(s); i += 4 {
		var want uint32
		switch i {
		case 16, 20, 48, 52:
			continue
		case 56:
			want = uint32(channel)
		case 60:
			want = uint32(channel >> 32)
		case 8, 44:
			want = 1
		case 12:
			want = 304
		case 24:
			want = 29
		case 28:
			want = 7
		case 32:
			want = 2
		case 36, 288, 292:
			want = generation
		case 40:
			want = 9
		case 64:
			want = 16
		case 112 + 4*fd:
			want = 2 | 3<<8
		case 116 + 4*fd:
			want = 2 | 6<<8
		case 224, 228, 232, 236, 272, 276, 280, 284:
			continue
		}
		if s.word(i) != want {
			return none, none, false
		}
	}
	if s.word(228) != 3 || s.word(276) != 6 || s.word(224)>>8&255 != generation || s.word(272)>>8&255 != generation {
		return none, none, false
	}
	in, ok := BindPipe(s.word(224), 3, s.word(232), s.word(236))
	out, valid := BindPipe(s.word(272), 6, s.word(280), s.word(284))
	if !ok || !valid {
		return none, none, false
	}
	return in, out, true
}
