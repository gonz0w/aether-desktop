// This program is free software under the GNU General Public License,
// version 2 or (at your option) any later version.
package desktopcontroller

import (
	"encoding/base64"
	"reflect"
	"strings"
	"testing"
)

func TestPaletteEmptyFilterHintAndRecovery(t *testing.T) {
	for _, overview := range []bool{false, true} {
		name := "palette"
		if overview {
			name = "overview"
		}
		t.Run(name, func(t *testing.T) {
			d, commands := fixture(t)
			if err := d.startPaletteMode(overview); err != nil {
				t.Fatal(err)
			}
			paletteCoreReply(t, d, corePage(0, 2, nil, []map[string]any{
				overviewCoreRow("window", "window-1", 0), overviewCoreRow("desktop", "desk-2", 1),
			}))
			paletteACK(t, d)
			p := d.palette
			initial := append([]string(nil), p.native.ids...)
			text := strings.Join(*commands, "\n")
			if !strings.Contains(text, `Text "Matches"`) || !strings.Contains(text, `Label results 64 "`+paletteResultsHelp+`"`) {
				t.Fatal("missing accessible results hint")
			}
			filter := func(query string) {
				t.Helper()
				if err := d.paletteControl(p.token + " filter x" + base64.RawURLEncoding.EncodeToString([]byte(query)) + " " + nativePalettePacket(p.native.generation, len(p.native.ids))); err != nil {
					t.Fatal(err)
				}
			}
			const empty = `SendToModule SlatePaletteForm SetLabel results "No matches. Clear Query and press F3."`
			const restored = `SendToModule SlatePaletteForm SetLabel results "` + paletteResultsHelp + `"`
			before := p.native.generation
			*commands = nil
			filter("zz-no-result-zz")
			if strings.Contains(strings.Join(*commands, "\n"), empty) || !reflect.DeepEqual(p.native.ids, initial) {
				t.Fatal("empty hint preceded list commit")
			}
			paletteACK(t, d)
			text = strings.Join(*commands, "\n")
			if strings.Count(text, empty) != 1 || len(p.native.ids) != 0 || len(p.native.entries) != 0 || p.native.generation != before+1 || strings.Contains(text, "ListEntry picks") {
				t.Fatal("empty publication added a row or lost its hint", text)
			}
			before = p.native.generation
			*commands = nil
			filter("another-no-result")
			if p.native.wait != "" || p.native.generation != before || len(*commands) != 0 {
				t.Fatal("identical empty results churned native state", *commands)
			}
			filter("window-1")
			if strings.Contains(strings.Join(*commands, "\n"), restored) {
				t.Fatal("recovery hint preceded list commit")
			}
			paletteACK(t, d)
			if len(p.native.ids) != 1 || strings.Count(strings.Join(*commands, "\n"), restored) != 1 {
				t.Fatal("matching result did not restore help", *commands)
			}
			*commands = nil
			filter("")
			paletteACK(t, d)
			if !reflect.DeepEqual(p.native.ids, initial) || strings.Contains(strings.Join(*commands, "\n"), empty) {
				t.Fatal("clearing query changed result identity or order")
			}
		})
	}
}
