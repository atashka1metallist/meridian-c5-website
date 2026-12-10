# Builds the site, refuses to continue while placeholders remain, then writes the deploy zip.
# Usage: python -X utf8 tools/package_site.py meridian-c5-deploy/meridian-c5-site.zip [--allow-placeholders]
import os, sys, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_site import OUT, build

Z = sys.argv[1]
build()
pages = [os.path.join(r, f) for r, _, fs in os.walk(OUT) for f in fs if f.endswith('.html')]
left = [os.path.relpath(p, OUT) for p in pages if 'data-placeholder' in open(p, encoding='utf-8').read()]
if left and '--allow-placeholders' not in sys.argv:
    sys.exit('Not packaged: placeholders are still shown on ' + ', '.join(sorted(left))
             + '\nReplace or delete the placeholder-*.md files in content/, then run this again.')

with zipfile.ZipFile(Z, 'w', zipfile.ZIP_DEFLATED) as zf:
    for r, _, fs in os.walk(OUT):
        for f in fs:
            full = os.path.join(r, f)
            zf.write(full, os.path.relpath(full, OUT).replace(os.sep, '/'))
with zipfile.ZipFile(Z) as zf:
    assert zf.testzip() is None
    print(len(zf.infolist()), 'files; zip bytes', os.path.getsize(Z))
