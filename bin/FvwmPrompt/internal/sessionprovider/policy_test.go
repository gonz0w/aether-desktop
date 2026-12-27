// Copyright (c) 2026 FVWM-X contributors
//
// This program is free software; you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation; either version 2, or any later version.
package sessionprovider

import (
	"errors"
	"reflect"
	"testing"
)

func tools(paths map[string]string) func(string) (string, error) {
	return func(name string) (string, error) {
		if path, ok := paths[name]; ok {
			return path, nil
		}
		return "", errors.New("not installed")
	}
}

func TestNativeFixedPlans(t *testing.T) {
	for _, action := range []string{"poweroff", "reboot"} {
		for _, systemctl := range []bool{false, true} {
			paths := map[string]string{"shutdown": "/sbin/shutdown"}
			if systemctl {
				paths["systemctl"] = "/usr/bin/systemctl"
			}
			flag := "-r"
			if action == "poweroff" {
				flag = "-p"
			}
			want := []string{"/sbin/shutdown", flag, "now"}
			if systemctl {
				want = []string{"/usr/bin/systemctl", action}
			}
			got, err := NativePlan("Linux", action, tools(paths))
			if err != nil || !reflect.DeepEqual(got, want) {
				t.Fatalf("%s: %q %v", action, got, err)
			}
		}
	}
}

func TestUnsafeAndMissingPlansRefuse(t *testing.T) {
	for _, path := range []string{"", "shutdown", "./shutdown", "/sbin/../sbin/shutdown", "/sbin/shutdown\x00", "/sbin/shutdown\n"} {
		if _, err := NativePlan("Linux", "poweroff", tools(map[string]string{"shutdown": path})); err == nil {
			t.Fatalf("accepted path %q", path)
		}
	}
	for _, pair := range [][2]string{{"Other", "poweroff"}, {"FreeBSD", "poweroff"}, {"OpenBSD", "reboot"}, {"Aether", "poweroff"}, {"Linux", "suspend"}, {"Linux", "poweroff; id"}} {
		if _, err := NativePlan(pair[0], pair[1], func(string) (string, error) {
			t.Fatal("unsupported request reached discovery")
			return "", nil
		}); err == nil {
			t.Fatal("unsupported request accepted")
		}
	}
	if _, err := NativePlan("Linux", "reboot", tools(nil)); err == nil {
		t.Fatal("missing tools accepted")
	}
	if _, err := NativePlan("Linux", "reboot", nil); err == nil {
		t.Fatal("missing discovery accepted")
	}
}

func TestLockerDiscoveryIsLiteralAndSafe(t *testing.T) {
	for _, item := range []struct {
		paths map[string]string
		want  []string
	}{
		{map[string]string{"xlock": "/usr/bin/xlock", "slock": "/usr/bin/slock"}, []string{"/usr/bin/xlock"}},
		{map[string]string{"slock": "/usr/local/bin/slock"}, []string{"/usr/local/bin/slock"}},
		{map[string]string{"xlock": "./xlock", "slock": "/usr/bin/slock"}, []string{"/usr/bin/slock"}},
	} {
		got, err := LockerPlan("Linux", tools(item.paths))
		if err != nil || !reflect.DeepEqual(got, item.want) {
			t.Fatalf("%q %v", got, err)
		}
	}
	if _, err := LockerPlan("Linux", tools(map[string]string{"xlock": "./xlock"})); err == nil {
		t.Fatal("unsafe locker accepted")
	}
}

func TestOwnedLockerCallbackProviderIsLinuxFallback(t *testing.T) {
	for _, system := range []string{"Linux"} {
		paths := map[string]string{"xsecurelock": "/usr/bin/xsecurelock"}
		plan, err := OwnedLockerPlan(system, tools(paths))
		if system == "Linux" {
			if err != nil || !reflect.DeepEqual(plan, []string{"/usr/bin/xsecurelock"}) {
				t.Fatalf("%q %v", plan, err)
			}
		} else if err == nil {
			t.Fatalf("%s selected Linux callback provider", system)
		}
		paths["slock"] = "/usr/bin/slock"
		plan, err = OwnedLockerPlan(system, tools(paths))
		if err != nil || !reflect.DeepEqual(plan, []string{"/usr/bin/slock"}) {
			t.Fatalf("%s %q %v", system, plan, err)
		}
		paths["xlock"] = "/usr/bin/xlock"
		plan, err = OwnedLockerPlan(system, tools(paths))
		if err != nil || !reflect.DeepEqual(plan, []string{"/usr/bin/xlock"}) {
			t.Fatalf("%s %q %v", system, plan, err)
		}
	}
	for _, path := range []string{"xsecurelock", "./xsecurelock", "/usr/bin/../xsecurelock", "/usr/bin/xsecurelock\n"} {
		if _, err := OwnedLockerPlan("Linux", tools(map[string]string{"xsecurelock": path})); err == nil {
			t.Fatalf("accepted %q", path)
		}
	}
	if _, err := LockerPlan("Linux", tools(map[string]string{"xsecurelock": "/usr/bin/xsecurelock"})); err == nil {
		t.Fatal("direct provider unexpectedly selected callback locker")
	}
}

func TestUnsupportedLockerPlatformNeverDiscoversExecutables(t *testing.T) {
	for _, system := range []string{"", "Aether", "aether", "Other", "FreeBSD", "OpenBSD"} {
		for _, plan := range []func(string, func(string) (string, error)) ([]string, error){LockerPlan, OwnedLockerPlan} {
			got, err := plan(system, func(name string) (string, error) {
				t.Fatalf("%q attempted discovery of %q", system, name)
				return "/usr/bin/" + name, nil
			})
			if err == nil || got != nil {
				t.Fatalf("%q admitted an unsupported locker: %q, %v", system, got, err)
			}
		}
	}
}

func TestNativePowerAdmissionDoesNotNeedDiscovery(t *testing.T) {
	for _, system := range []string{"", "Aether", "Linux", "Other", "FreeBSD", "OpenBSD"} {
		for _, action := range []string{"poweroff", "reboot", "suspend", "lock", "poweroff; id"} {
			want := system == "Linux" && (action == "poweroff" || action == "reboot")
			if NativePowerSupported(system, action) != want {
				t.Fatalf("unexpected admission for %q %q", system, action)
			}
		}
	}
}
