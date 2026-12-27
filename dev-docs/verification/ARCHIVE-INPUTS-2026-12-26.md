# libarchive input qualification, December 26

[Desktop #81](https://github.com/gonz0w/aether-desktop/issues/81)
can proceed to the [frozen comparison](../decisions/FILE-CANDIDATES-2026-12-26.md#frozen-archive-workload)
with matching arm64 Linux headers and runtime. No package was installed.
This is a one-member writer check. It does not qualify native reading,
the four workloads, hostile inputs, filesystem extraction or adoption.

## Result

The [C11 probe](../../tests/archive_eval/native/formats.c) requires header
and runtime version 3007002 and emits one regular file in a 4096-byte
memory buffer. An [independent Python reader](../../tests/archive_eval/native/formats.py)
confirmed the single name, five binary bytes and format in each output.
USTAR used 2048 bytes with two zero end blocks. Stored ZIP used 195
bytes, general purpose flags 8 and 24 extra bytes in each header.

**ZIP interoperability limit.** Bit 3 signals a data descriptor.
The [Go comparison profile](../../tests/archive_eval/zip.go) refuses
descriptors and extra fields. A direct handoff to that reader would
fail even though Python recovered the correct bytes. Keep the strict
reader unchanged. In the native comparison, verify ordered manifests
independently and record container differences. Do not infer support
for arbitrary descriptor layouts or metadata from this smoke check.

## Matched inputs

The offline lab used `fvwm-x-local/text-atspi:20261129-ready`,
Linux arm64, two CPUs, 3 GiB RAM, a 256 MiB private tmpfs, read-only
root and an unprivileged account. Its noble-updates and noble-security
package lists selected version 3.7.2-2ubuntu0.9. The existing cached
runtime matched. The live Ubuntu mirror returned HTTP 404 for the
headers. The [dated Ubuntu snapshot](https://snapshot.ubuntu.com/ubuntu/20261129T000000Z/pool/main/liba/libarchive/libarchive-dev_3.7.2-2ubuntu0.9_arm64.deb)
provided the exact indexed development package.

| Input | SHA-256 |
| --- | --- |
| libarchive-dev | `9b5ee53ae65145895532d788b593de2f0f92fcd3c7c68e26ff88a4b01500b962` |
| libarchive13t64 | `957be45cc63f6c43e83be561c42bca9d41f11301376fa7b82279eca17935cc72` |
| archive.h | `f454bbb6b3c707d617f428ca1927afac8f2c082d846bbf4d21d37467c31ba914` |
| archive_entry.h | `e0358da9fa8da5a97be41d0105a3ec2d7c39fa5aaaa3e7ab5b85d344ce31c15b` |
| libarchive.so.13.7.2 | `cec432ab47375e80d8ca6aaeaa8fbd0fdf831eb583c83cbe3814e4d1005d57d7` |

Copy the two .deb files and both probe sources to /tmp in a fresh lab.
Check the source hashes against the checkout. Check package sizes and
hashes against the pinned index before unpacking. Confirm the table
above and resolved dependencies before compiling. The empty generated
config.h is local to this standalone probe. GCC 13.3.0 compiled with
warnings as errors. The loader resolved libarchive.so.13 to the private
tree. Python 3.12.3 read both outputs within the deadlines.

```sh
set -eu
cd /tmp
for pkg in libarchive-dev libarchive13t64; do
 file=${pkg}_3.7.2-2ubuntu0.9_arm64.deb
 meta=$(apt-cache show "$pkg=3.7.2-2ubuntu0.9")
 digest=$(printf '%s\n' "$meta" | awk '/^SHA256: /{print $2;exit}')
 echo "$digest  $file" | sha256sum -c -
 test "$(stat -c %s "$file")" = "$(printf '%s\n' "$meta" | awk '/^Size: /{print $2;exit}')"
 test "$(dpkg-deb -f "$file" Package)" = "$pkg"
 test "$(dpkg-deb -f "$file" Architecture)" = arm64
 test "$(dpkg-deb -f "$file" Version)" = 3.7.2-2ubuntu0.9
 dpkg-deb -x "$file" local
done
cd local/usr
sha256sum include/archive*.h lib/aarch64-linux-gnu/libarchive.so.13
ls -l lib/aarch64-linux-gnu/libarchive.so*
ldd lib/aarch64-linux-gnu/libarchive.so.13
cc --version | head -1
set -eu
cd /tmp
sha256sum formats.c formats.py
: > config.h
export LD_LIBRARY_PATH=/tmp/local/usr/lib/aarch64-linux-gnu TZ=UTC
cc -std=c11 -Wall -Wextra -Werror -I/tmp/local/usr/include formats.c -L"$LD_LIBRARY_PATH" -larchive -o formats
ldd ./formats | grep -F "libarchive.so.13 => $LD_LIBRARY_PATH/libarchive.so.13 "
timeout 12 python3 -I -B formats.py
```
