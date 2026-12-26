# Short screens and localized application names, December 26

[Desktop #75](https://github.com/gonz0w/aether-desktop/issues/75)
extends the [large-display launcher check](THEME-POPULATED-2026-12-26.md).
On a 1600 × 600 Xvfb screen, all 64 short-screen cases passed. The
existing menus exposed the later entries through **More...**. No
production code or package change was needed.

## Keyboard walkthrough

With 20 applications, Super+Space and Home selected the first entry.
End and Right opened the next section. At 1× one continuation reached
the section containing Session. The other three scales needed two.
End then Right opened Session from that section. The test pressed Home,
captured the first item and dismissed the menu with Escape. A fixture-only
F8 binding opened the same menu directly. Dimensions and every pixel
of the highlighted row matched for all 32 pairs. Reopening the launcher
and pressing Home then Return activated application 01.

[First section](../../doc/screenshots/theme-short/ink-dark-q8-flat-flat.png) ·
[Second section](../../doc/screenshots/theme-short/ink-dark-q8-flat-more.png) ·
[Final section](../../doc/screenshots/theme-short/ink-dark-q8-flat-more2.png) ·
[Session via More](../../doc/screenshots/theme-short/ink-dark-q8-flat-session.png) ·
[Direct Session](../../doc/screenshots/theme-short/ink-dark-q8-flat-direct.png)

One viewer inconsistently showed a blank row in alternating 2× Ink
dark captures. Direct inspection of the files showed the label in
both. Independently decoding the stored PNGs confirmed identical
scanlines 57 through 105, including filter bytes, with SHA-256
`fd360b2aa11f43567d70b88f9372ca1e799cab72bc352a41fb33d4f7a83c6622`.
The translucent area outside the selection differs as expected.

At 21 applications the launcher instead offered two page links. The
first page itself needed a continuation. Each route started with
Super+Space and Home.

| Keys after Home | Expected private target |
| --- | --- |
| Right, Home, Down nine times, Return | 10, the untranslated fallback |
| Right, End, Right, End, Return | 20, the final entry after More |
| Down, Right, End, Return | 21, the second page's only entry |

![French labels, fallback and More at 1×](../../doc/screenshots/theme-short/slate-light-q4-paged-first.png)
![Spanish second page at 1.25×](../../doc/screenshots/theme-short/dune-light-q5-paged-last.png)

Each test application invoked only `/usr/bin/touch` in its own private
fixture directory. The 128 selections produced the expected marker sets.
The checks also covered dismissal, pointer grab release, reopening,
unchanged appearance settings, no saved state and no unexpected observer
X errors. No Session command was activated. The [manual](../../doc/FvwmDesktop.adoc)
describes the shipped keys and paging behavior. Its man page rendered
with Asciidoctor in the test lab.

## Scope and observations

Each row below used both list sizes and all four monitor scales. The
language was set for Desktop discovery and its worker. Numbered
`Name[language]` strings included longer phrases and non-ASCII text.
Default names would sort in the opposite order. Entry 10 supplied only
`Name`. The relay checked all emitted labels, page links and action
indices before keyboard use.

| Palette | Light application names | Dark application names |
| --- | --- | --- |
| Slate | French | German |
| Dune | Spanish | Danish |
| Grove | Russian | Ukrainian |
| Ink | Swedish | Georgian |

The observed selection bands were 32, 37, 40 and 49 pixels at 1×,
1.25×, 1.5× and 2×. Captured menus stayed within the display. The
widest measured 853 pixels. Some reached the full 600-pixel height.
Minimum sampled contrast was 10.808 for ordinary text, 5.892 for
selected text and 5.517 for selection fill. The single-entry second
page has no ordinary application row, so only selected text contrast
is reported there. Ratios compare solid colors with the predominant
background. Underlying text can show faintly through translucent
menus. Representative labels remained readable, including near the
right edge. This is a keyboard check, without pointer hit-area claims.

## Verification

Use the [offline Linux arm64 lab](THEME-SAVED-2026-12-26.md#reproduction-and-earlier-failures)
with the product build from `56d8bcd5e`. Representative endpoint and
Session probes preceded the combined run.

```sh
meson test -C out75 -j 1 --print-errorlogs theme-short-xvfb \
    theme-populated-xvfb theme-startup-xvfb
```

All three passed in 47.26, 18.47 and 1.77 seconds respectively. Existing
compiler and X server keysym warnings remained. The [manifest](../../doc/screenshots/theme-short/manifest.json)
records source and binary hashes, language, actions and the measured
geometry, ratios and PNG hashes for 248 frames. The screenshot directory
retains 36 representative images. The profile key uses scale quarters.
The launcher root on paged routes was traversed by keyboard.
Geometry claims apply to the captured windows.

These are synthetic application names in eight languages. Full catalog
coverage, right-to-left and Chinese rendering, arbitrary label widths,
narrow screens, physical and assistive input and installed Aether remain
separate work.
