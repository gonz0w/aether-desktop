// This program is free software under the GNU General Public License,
// version 2 or (at your option) any later version.

package desktopcontroller

import (
	"fmt"
	"math"
	"os"
	"path/filepath"
	"regexp"
	"strconv"
	"strings"
	"testing"
)

// Measure the controller's emitted colors rather than reusing its palette
// transform. Interpolate sRGB channels before linearization for root tints.
func roleLuminance(t *testing.T, color string, tint int, root float64) float64 {
	t.Helper()
	value, err := strconv.ParseUint(color[1:], 16, 24)
	if err != nil {
		t.Fatal(err)
	}
	var result float64
	for i, w := range []float64{.2126, .7152, .0722} {
		channel := float64(byte(value>>uint(16-i*8))) / 255
		c := (channel*float64(tint) + root*float64(100-tint)) / 100
		if c <= .04045 {
			c /= 12.92
		} else {
			c = math.Pow((c+.055)/1.055, 2.4)
		}
		result += w * c
	}
	return result
}

type rolePair struct{ fg, bg string }

func shippedRoles(t *testing.T, lines []string, plain bool) map[int]rolePair {
	t.Helper()
	prefix := ""
	if plain {
		prefix = "Plain, "
	}
	command := regexp.MustCompile(`^Colorset ([0-9]+) ` + prefix + `fg (#[0-9a-fA-F]{6}), bg (#[0-9a-fA-F]{6}), hi (#[0-9a-fA-F]{6}), sh (#[0-9a-fA-F]{6})$`)
	roles := map[int]rolePair{}
	for _, line := range lines {
		m := command.FindStringSubmatch(line)
		if m == nil {
			continue
		}
		id, err := strconv.Atoi(m[1])
		if _, exists := roles[id]; err != nil || exists || m[3] != m[4] || m[3] != m[5] {
			t.Fatal(line)
		}
		roles[id] = rolePair{m[2], m[3]}
	}
	if len(roles) != 14 {
		t.Fatal("unexpected role count", roles)
	}
	for _, id := range []int{0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 13, 14} {
		if _, ok := roles[id]; !ok {
			t.Fatal("missing colorset", id)
		}
	}
	return roles
}

func TestShippedRoleContrast(t *testing.T) {
	for _, palette := range []string{"slate", "dune", "grove", "ink"} {
		for _, mode := range []string{"light", "dark"} {
			for _, contrast := range []string{"normal", "high"} {
				t.Run(palette+"/"+mode+"/"+contrast, func(t *testing.T) {
					checkShippedRoles(t, palette, mode, contrast)
				})
			}
		}
	}
}

func checkShippedRoles(t *testing.T, palette, mode, contrast string) {
	d, commands := fixture(t)
	if len(d.palettes) != 4 {
		t.Fatal("palette inventory changed")
	}
	if err := d.changeSettings(values{"palette": palette, "appearance": mode, "contrast": contrast}); err != nil {
		t.Fatal(err)
	}
	if d.effective["palette"] != palette || d.effective["appearance"] != mode || d.effective["contrast"] != contrast {
		t.Fatal("unexpected settings override")
	}
	*commands = nil
	if err := d.theme(true); err != nil {
		t.Fatal(err)
	}
	roles := shippedRoles(t, *commands, true)
	if palette == "slate" && mode == "dark" && contrast == "normal" {
		data, err := os.ReadFile(filepath.Join(d.root, "config"))
		if err != nil {
			t.Fatal(err)
		}
		for id, pair := range shippedRoles(t, strings.Split(string(data), "\n"), false) {
			if roles[id] != pair {
				t.Fatal("bootstrap differs", id, pair, roles[id])
			}
		}
	}
	check := func(label string, pair rolePair, tint int, floor float64) float64 {
		fg := roleLuminance(t, pair.fg, 100, 0)
		low, high := roleLuminance(t, pair.bg, tint, 0), roleLuminance(t, pair.bg, tint, 1)
		// The worst point can be inside the interval if it spans the foreground.
		bg := math.Min(high, math.Max(low, fg))
		ratio := (math.Max(fg, bg) + .05) / (math.Min(fg, bg) + .05)
		if ratio < floor {
			t.Errorf("%s %s on %s at %d%% = %.6f below %.1f", label, pair.fg, pair.bg, tint, ratio, floor)
		}
		return ratio
	}
	text, focus, menu := 22., 22., 22.
	for _, id := range []int{0, 1, 2, 5, 6, 7, 8, 10, 11, 12, 13, 14} {
		text = math.Min(text, check(fmt.Sprintf("text %d", id), roles[id], 100, 4.5))
	}
	for _, id := range []int{0, 2} {
		focus = math.Min(focus, check("focus", rolePair{roles[4].bg, roles[id].bg}, 100, 3))
	}
	emitted := "\n" + strings.Join(*commands, "\n") + "\n"
	require := func(command string) {
		if !strings.Contains(emitted, "\n"+command+"\n") {
			t.Fatal("missing", command)
		}
	}
	if contrast == "high" {
		require("MenuStyle * !Translucent")
		if strings.Contains(emitted, "RootTransparent") || strings.Contains(emitted, " Translucent ") {
			t.Fatal("high contrast leaked tint")
		}
		t.Logf("opaque %.6f focus %.6f", text, focus)
		return
	}
	require("MenuStyle * Translucent 94")
	require("MenuStyle SlateLauncherStyle Translucent 94")
	require("Colorset 10 RootTransparent buffer, Tint " + roles[10].bg + " 88")
	for _, id := range []int{5, 7, 8} {
		menu = math.Min(menu, check(fmt.Sprintf("menu %d", id), rolePair{roles[id].fg, roles[5].bg}, 94, 4.5))
	}
	bar := check("bar", roles[10], 88, 4.5)
	t.Logf("opaque %.6f focus %.6f menu %.6f bar %.6f", text, focus, menu, bar)
}
