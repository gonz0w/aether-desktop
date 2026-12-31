# Fontconfig paths in the Aether client SDK

For #13 and #52, the [builder](../../tools/maintenance/aether_fontconfig.py)
checks the path directives in the generated fontconfig 2.18.4 XML before
writing it into the SDK. The [packaging guide](../../tools/maintenance/AETHER-PACKAGING.md)
records the ordered paths. The pinned XML includes four font directories,
one optional system include and three cache directories.

The original builder accepted ten altered fixtures, including malformed
XML and a host font directory. All 11 [dependency tests](../../tools/maintenance/tests/test_aether_c_deps.py)
now pass. The final set of 13 negative subcases adds cache reordering,
nested directives and a legacy cache path to those ten.

## Regeneration

Run from the source root with the retained [SDK](slate-684/pair.json)
and [archive](slate-684/dependencies.json). The first comparison looked
under the X11 recipe and stopped on a missing key. The archive belongs
to the graphics and desktop recipe. Its size and SHA-256 matched there.

```sh
python3 -B -m unittest discover -s tools/maintenance/tests -p test_aether_c_deps.py
PYTHONPATH=tools/maintenance python3 -B - <<'PY'
import json,hashlib,tempfile,tarfile
from pathlib import Path
from aether_clients import verify_overlay
from aether_wm import CLIENTS
from aether_fontconfig import configure
root=verify_overlay(Path('builddir/port52-module/native'),CLIENTS)
archive=Path('builddir/port52-event-fontconfig-20261218/inputs/fontconfig-2.18.4.tar.gz')
pin=json.loads(Path('dev-docs/verification/slate-684/dependencies.json').read_text())['graphics_and_desktop_recipe'][archive.name]
assert archive.stat().st_size==pin['bytes'] and hashlib.sha256(archive.read_bytes()).hexdigest()==pin['sha256']
with tempfile.TemporaryDirectory() as tmp, tarfile.open(archive) as tar:
    source=Path(tmp)
    for name in ['fontconfig/fontconfig.h.in','src/fcstdint.h.in','fonts.conf.in','fonts.dtd']:
        p=source/name
        p.parent.mkdir(exist_ok=True)
        p.write_bytes(tar.extractfile('fontconfig-2.18.4/'+name).read())
    out=source/'out'
    configure(source,out)
    for name,p in [('etc/fonts/fonts.conf',out/'etc/fonts/fonts.conf'),('usr/share/xml/fontconfig/fonts.dtd',out/'usr/share/xml/fontconfig/fonts.dtd'),('usr/include/fontconfig/fontconfig.h',source/'fontconfig/fontconfig.h')]:
        data=p.read_bytes()
        assert data==(root/name).read_bytes(),name
        print(name,len(data),hashlib.sha256(data).hexdigest())
PY
```

All three outputs matched the retained SDK byte for byte.

| Output | Bytes | SHA-256 |
| --- | ---: | --- |
| fonts.conf | 2,710 | `4ac8580cd48b465777b04795b76dd8deec0fbd041582b907aac905b255e90b23` |
| fonts.dtd | 8,254 | `76afafd572f6194858eef6d28389505d591d8d2a026da46568046554a87c207f` |
| fontconfig.h | 33,626 | `984da68f057cdbe88a0b7975769a0833860683b38f6bc4bb1cd646e53213516a` |

An independent XPath query on the retained file confirmed all eight
directives. The first explicit DTD check warned that the system URN
was unresolved. Mapping it to the retained DTD in a temporary XML
catalog allowed offline validation to pass without that warning.

```sh
cd builddir/port52-module/native/sysroot
python3 -B - <<'PY'
from pathlib import Path
import tempfile,os,subprocess
dtd=Path('usr/share/xml/fontconfig/fonts.dtd').resolve().as_uri()
with tempfile.TemporaryDirectory() as tmp:
    catalog=Path(tmp)/'catalog.xml'
    catalog.write_text(f'<catalog xmlns="urn:oasis:names:tc:entity:xmlns:xml:catalog"><system systemId="urn:fontconfig:fonts.dtd" uri="{dtd}"/></catalog>')
    subprocess.run(['xmllint','--nonet','--valid','--noout','etc/fonts/fonts.conf'],env=dict(os.environ,XML_CATALOG_FILES=str(catalog)),check=True)
    print('local DTD valid')
PY
xmllint --nonet --xpath '/fontconfig/dir|/fontconfig/include|/fontconfig/cachedir' etc/fonts/fonts.conf
```

The builder checks path directives only. The [six-package comparison](XLIB-DATA-2026-12-31.md)
found no fonts.conf in that stage. Verify the complete installed system,
including any additional configuration, available fonts, actual selection
and cache behavior, with Aether. No target program ran.
