# Builds the site, then writes the deploy zip of meridian-c5-website/.
# Usage: python -X utf8 tools/package_site.py meridian-c5-deploy/meridian-c5-site.zip
import os, sys, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_site import OUT, build

Z = sys.argv[1]
build()
with zipfile.ZipFile(Z, 'w', zipfile.ZIP_DEFLATED) as zf:
    for r, _, fs in os.walk(OUT):
        for f in fs:
            if f != '.gitkeep':
                full = os.path.join(r, f)
                zf.write(full, os.path.relpath(full, OUT).replace(os.sep, '/'))
with zipfile.ZipFile(Z) as zf:
    assert zf.testzip() is None
    print(len(zf.infolist()), 'files; zip bytes', os.path.getsize(Z))
