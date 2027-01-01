# Long field scrolling on Linux ARM64

For #54, all eight Xvfb runs on Desktop #754 passed. The
[original PNGs and receipts](LIVE-SCROLL-2027-01-01/) cover the
Form and Script checks from #753 and #754. Each field moved from
HEAD to a view containing TAIL. The pointer and editing checks ran
unchanged. All 16 host evidence tests passed.

| Profile | Field pixels | Changed columns in sample | PNGs |
| --- | ---: | ---: | ---: |
| Form Slate | 240 × 34 | 120 of 120 | 5 |
| Form Dune | 240 × 34 | 120 of 120 | 5 |
| Form large | 408 × 48 | 197 of 204 | 5 |
| Script legacy | 320 × 29 | 160 of 160 | 3 |
| Script legacy large | 320 × 38 | 27 of 160 | 3 |
| Script shaped | 320 × 29 | 160 of 160 | 6 |
| Script shaped large | 320 × 38 | 155 of 160 | 6 |
| Script fixed fallback | 320 × 23 | 119 of 160 | 3 |

## Check the evidence

For each run, compare the recorded source hashes to #754 and the input
hashes to their final values. All matched, including a separate read of
the binaries before export. Check each PNG against its receipt. All 25
images with a counterpart in the [December run](LIVE-TEXT-2026-12-31.md)
were byte-identical. The 11 additional images complete the field pairs.

Independently decode each pair with [capture_rows](../../tests/live_x/native_capture.py).
Use field-home and field-scrolled for Form, long-home and long-scrolled
for Script. Check matching dimensions and zero row filters. Compare
the RGB bytes, excluding the first and last three rows and the outer
quarter on either side. Count distinct x coordinates of differing
channels. All eight counts matched `scroll_changed_columns`.

Separate visual review covered all 36 captures against the
[Form](../../doc/FvwmForm.adoc) and [Script](../../doc/FvwmScript.adoc)
manuals. The enlarged legacy field illustrates how repeated text can
leave most sampled columns unchanged while the visible ends differ.

![Legacy large at Home](LIVE-SCROLL-2027-01-01/script-text-legacy-large/long-home.png)
![Legacy large after End](LIVE-SCROLL-2027-01-01/script-text-legacy-large/long-scrolled.png)

All five Script selections highlighted BCD between A and E. The three
Form windows kept controls separate. Some carets were subtle. The
[fixed fallback](LIVE-SCROLL-2027-01-01/script-text-fallback/long-scrolled.png)
was small and the Hebrew segment appeared garbled or substituted, as
in December. These results do not qualify fallback glyph correctness,
physical readability, assistive technology or installed Aether.

## Repeat the runs

Use the [ARM64 image](LINUX-STAGE-2027-01-01.json) with no network,
two CPUs, 3 GiB RAM and 4 GiB private tmpfs at /tmp/work. Use UID 1000,
Ubuntu 24.04.5, GCC 13.3, Ninja 1.11.1, Python 3.12.3, Go 1.27.2,
Meson 1.9.1, PangoXft 1.52.1 and libgrapheme 3.0.0. Extract
`git archive 20ba98a964a17ba58a17a5db7d96e84bcf01d23a` into src.
The tar SHA-256 was
`eb9257e77b65d88c372975d8712b976e9da7f6b936ef6a6f4767e57dd54c1f8b`.
Use the [offline tool setup](LINUX-PACKAGE-2027-01-01.md#reproduction)
and [December options](LIVE-TEXT-2026-12-31.md#54--xvfb-and-xorg-dummy)
for off and on. From /tmp/work run

```sh
set -eu
for b in off on; do
    ninja -C "$b" -j2 fvwm3 modules/FvwmMFL/FvwmMFL \
        modules/FvwmScript/FvwmScript modules/FvwmForm/FvwmForm
done
meson test -C off --no-rebuild -j1 --print-errorlogs \
    script-text-legacy-xvfb script-text-legacy-large-xvfb
meson test -C on --no-rebuild -j1 --print-errorlogs \
    script-text-shaped-xvfb script-text-shaped-large-xvfb \
    script-text-fallback-xvfb form-bidi-slate-xvfb \
    form-bidi-dune-xvfb form-bidi-large-xvfb
```

Across both builds GCC reported 22 fallthrough, 146 missing initializer
and four unused value warnings. Docker copy could not see the private
tmpfs. Streaming the reports through tar preserved all 44 file hashes.
The idle lab had only sleep running, no external mounts, 470,660 KiB
of scratch and 73,728 writable layer bytes. After export the lab was
removed and Docker Desktop returned to its original stopped state.
Shared host free space moved from 812,085,616 to 812,003,192 KiB
during removal. No disk saving is inferred.
