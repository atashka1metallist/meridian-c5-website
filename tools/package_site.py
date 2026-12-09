# Adds robots.txt, sitemap.xml and 404.html, checks local links, builds the deploy zip.
# Usage: python package_site.py <site dir> <zip path>
import re, os, sys, zipfile

S, Z = sys.argv[1], sys.argv[2]
D = 'https://meridianc5.com'
pages = ['index.html', 'about.html', 'services.html', 'contacts.html']

open(f'{S}/robots.txt', 'w', newline='\n').write(f'User-agent: *\nAllow: /\nSitemap: {D}/sitemap.xml\n')
urls = ''.join(f'  <url><loc>{D}/{"" if p == "index.html" else p}</loc></url>\n' for p in pages)
open(f'{S}/sitemap.xml', 'w', newline='\n').write(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + '</urlset>\n')

# 404 page from the About page shell; root-absolute links so it works at any path
h = open(f'{S}/about.html', encoding='utf-8').read()
main = ('<main id="main">\n<section class="dark page-hero">\n<div class="wrap">\n<p class="label">Error 404</p>\n'
        '<h1>This page does not exist</h1>\n<p class="lead">The address may be mistyped, or the page may have moved.</p>\n'
        '<div class="actions"><a class="btn" href="/">Go to the home page</a></div>\n</div>\n</section>\n</main>')
h = re.sub(r'<main id="main">.*?</main>', lambda m: main, h, flags=re.S)
h = re.sub(r'<title>.*?</title>', '<title>Page not found | Meridian C5</title>\n<meta name="robots" content="noindex">', h)
h = re.sub(r'<link rel="canonical"[^>]*>\n|<meta property="og:[^>]*>\n|<meta name="description"[^>]*>\n', '', h)
h = h.replace(' aria-current="page"', '')
h = re.sub(r'(href|src)="(?!https?:|mailto:|#|/)', lambda m: m.group(1) + '="/', h)
open(f'{S}/404.html', 'w', encoding='utf-8', newline='\n').write(h)

bad = []
for p in pages:
    t = open(f'{S}/{p}', encoding='utf-8').read()
    for m in re.findall(r'(?:href|src)="([^"]+)"', t):
        if re.match(r'https?:|mailto:|#', m):
            continue
        f, _, frag = m.partition('#')
        if not os.path.exists(f'{S}/{f}'):
            bad.append((p, m))
        elif frag and f'id="{frag}"' not in open(f'{S}/{f}', encoding='utf-8').read():
            bad.append((p, m))
assert not bad, bad

with zipfile.ZipFile(Z, 'w', zipfile.ZIP_DEFLATED) as zf:
    for r, _, fs in os.walk(S):
        for f in fs:
            full = os.path.join(r, f)
            zf.write(full, os.path.relpath(full, S).replace(os.sep, '/'))
with zipfile.ZipFile(Z) as zf:
    assert zf.testzip() is None
    for i in zf.infolist():
        print(f'{i.file_size:>7}  {i.filename}')
print('links ok; zip bytes', os.path.getsize(Z))
