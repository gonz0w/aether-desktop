// Copyright (c) 2026 FVWM-X contributors
//
// This program is free software; you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation; either version 2, or any later version.
package desktopcontroller

import (
	"reflect"
	"strings"
	"testing"

	"github.com/fvwmorg/FvwmPrompt/internal/desktopsettings"
)

func TestLauncherPublicationBoundaries(t *testing.T) {
	for _, tc := range []struct{ name, domain string }{
		{"SlateLauncherMenu", "apps"}, {"SlateSearchResults", "apps"},
		{"SlateApps0", "apps"}, {"SlateSystem", "system"},
		{"SlateAppearance", "settings"}, {"SlateLauncherMenuOther", "apps"},
	} {
		t.Run(tc.name, func(t *testing.T) {
			d, commands := fixture(t)
			binding := d.appBinding
			if tc.domain == "system" {
				binding = d.systemBinding
			}
			if tc.domain == "settings" {
				binding = d.settingsBinding
			}
			menu := desktopsettings.NewLocalizedMenu(tc.name, desktopsettings.MenuMessage("Applications"))
			menu.Rows = append(menu.Rows, desktopsettings.Row{"Literal app", "Exec literal-application"})
			menu.AddMessage(desktopsettings.MenuMessage("Terminal"), "SendToModule FvwmDesktop terminal")
			menu.AddMessage(desktopsettings.MenuMessage("Application discovery pending"), "Greyed")
			menu.Rows = append(menu.Rows, desktopsettings.Row{"Literal unavailable", "Greyed"})
			*commands = nil
			d.publishBoundMenu(binding, menu)
			want := []string{
				"DestroyMenu recreate " + tc.name,
				`AddToMenuLocalized ` + tc.name + ` normal "Applications" Title`,
				`AddToMenu ` + tc.name + ` "Literal app" Exec literal-application`,
				`AddToMenuLocalized ` + tc.name + ` normal "Terminal" SendToModule FvwmDesktop terminal`,
				`AddToMenuLocalized ` + tc.name + ` greyed "Application discovery pending"`,
				`AddToMenu ` + tc.name + ` Greyed "Literal unavailable"`,
				"AddToMenu " + tc.name + " DynamicPopDownAction SendToModule FvwmDesktop binding-menu-popdown " +
					d.instance + " " + tc.domain + " " + tc.name + " " + menuRevision(menu),
			}
			if tc.name == "SlateLauncherMenu" {
				want = append([]string{"Send_Launcher begin"}, want...)
				want = append(want, "Send_Launcher commit")
			}
			if !reflect.DeepEqual(*commands, want) {
				t.Fatal("publication commands changed", *commands, want)
			}
		})
	}
}

func TestLauncherPublicationPopdownReplay(t *testing.T) {
	for _, name := range []string{"SlateLauncherMenu", "SlateSearchResults"} {
		t.Run(name, func(t *testing.T) {
			d, commands := fixture(t)
			old := desktopsettings.Menu{Name: name, Title: "Old"}
			d.publishMenus(d.appBinding, []desktopsettings.Menu{old})
			current := desktopsettings.Menu{Name: name, Title: "Current", Rows: []desktopsettings.Row{{"Session", "Popup SlateSession"}}}
			*commands = nil
			d.publishMenus(d.appBinding, []desktopsettings.Menu{current})
			want := append([]string(nil), (*commands)...)
			*commands = nil
			if err := d.bindingMenuPopdown(popdownArgument(d, "apps", old)); err != nil {
				t.Fatal(err)
			}
			if !reflect.DeepEqual(*commands, want) {
				t.Fatal("replay changed publication boundaries", *commands, want)
			}
			text := strings.Join(*commands, "\n")
			count := 0
			if name == "SlateLauncherMenu" {
				count = 1
			}
			if strings.Count(text, "Send_Launcher begin") != count || strings.Count(text, "Send_Launcher commit") != count {
				t.Fatal("wrong replay boundaries", text)
			}
			*commands = nil
			if err := d.bindingMenuPopdown(popdownArgument(d, "apps", current)); err != nil || len(*commands) != 0 {
				t.Fatal("current projection replayed", err, *commands)
			}
		})
	}
}
