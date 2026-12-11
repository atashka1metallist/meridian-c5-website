# Builds meridian-c5-website/ from site-src/ (page bodies + shared layout) and content/insights/ (Markdown entries),
# writes redirects for removed pages, sitemap.xml, robots.txt and 404.html, and checks every local link.
# Usage: python -X utf8 tools/build_site.py      Needs: pip install -r requirements.txt
import datetime, hashlib, html, os, re, shutil
import markdown

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC, CON, OUT = f'{R}/site-src', f'{R}/content/insights', f'{R}/meridian-c5-website'
DOMAIN = 'https://meridianc5.com'  # the one place to change when the site moves to its own domain
NAV = {'home': 'index.html', 'team': 'team.html', 'services': 'services.html', 'insights': 'insights.html', 'contact': 'contacts.html'}
CATS = ['Research & Analysis', 'Publications', 'Media Contributions', 'Firm Updates']
REDIRECTS = {'about.html': 'team.html', 'opportunities.html': 'services.html', 'news.html': 'insights.html'}
esc = html.escape


def read(p):
    return open(p, encoding='utf-8').read().replace('\r\n', '\n')


def write(p, t):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8', newline='\n').write(t)


def front(text, name):
    m = re.match(r'---\n(.*?)\n---\n?', text, re.S)
    assert m, f'{name}: must start with a --- front matter block'
    meta = {k.strip(): v.strip() for k, _, v in (l.partition(':') for l in m.group(1).splitlines()) if v.strip()}
    return meta, text[m.end():]


def rebase(h, root):
    # Links written as site-relative ("assets/x.jpg") work from any folder depth.
    return re.sub(r'(href|src)="(?!https?:|mailto:|#|/|\.\./)', lambda m: f'{m.group(1)}="{root}', h)


def nice_date(s):
    d = datetime.date.fromisoformat(s)
    return f'{d:%B} {d.day}, {d.year}'


def entries():
    out = []
    for f in sorted(os.listdir(CON)):
        if not f.endswith('.md') or f.startswith('_'):  # files starting with _ are templates
            continue
        m, body = front(read(f'{CON}/{f}'), f)
        if m.get('status') != 'published':
            continue
        for k in ('title', 'date', 'category', 'summary'):
            assert m.get(k), f'{f}: missing "{k}"'
        assert m['category'] in CATS, f'{f}: category must be one of {CATS}'
        datetime.date.fromisoformat(m['date'])
        m.update(slug=f[:-3], body=body, external=bool(m.get('source_url')))
        m['path'] = None if m['external'] else f'insights/{m["slug"]}.html'
        out.append(m)
    return sorted(out, key=lambda m: m['date'], reverse=True)


def entry_list(items, root):
    rows = []
    for m in items:
        href = m['source_url'] if m['external'] else root + m['path']
        img = f'<img src="{root}{esc(m["image"])}" alt="" loading="lazy" width="480" height="300">' if m.get('image') else ''
        meta = ' &middot; '.join([esc(x) for x in (m.get('author'), m.get('publisher'), m.get('location')) if x]
                                 + [f'<time datetime="{m["date"]}">{nice_date(m["date"])}</time>'])
        more = f'Read at {esc(m["publisher"])}' if m['external'] and m.get('publisher') else ('Read the original' if m['external'] else 'Read more')
        rows.append(f'<li class="entry{" has-img" if img else ""}" data-cat="{esc(m["category"])}">{img}<div>'
                    f'<p class="label">{esc(m["category"])}</p><h3><a href="{esc(href)}">{esc(m["title"])}</a></h3>'
                    f'<p>{esc(m["summary"])}</p><p class="entry-meta">{meta}</p>'
                    f'<a class="more" href="{esc(href)}" tabindex="-1" aria-hidden="true">{more} {"&nearr;" if m["external"] else "&rarr;"}</a></div></li>')
    return '<ul class="entries">' + ''.join(rows) + '</ul>'


def latest_section(items):
    # Omitted entirely until there is published content.
    if not items:
        return ''
    return ('<section><div class="wrap"><div class="head head-row"><div><p class="label">Insights &amp; Updates</p><h2>Latest</h2></div>'
            '<a class="more" href="insights.html">All insights and updates <span aria-hidden="true">&rarr;</span></a></div>'
            + entry_list(items[:3], '') + '</div></section>')


def insights_body(items):
    if not items:
        return '<p class="lead muted">Our first publications and firm updates will appear here.</p>'
    present = [c for c in CATS if any(m['category'] == c for m in items)]
    chips = ''
    if len(present) > 1:
        chips = ('<div class="chips" id="filters" role="group" aria-label="Filter by category"><button type="button" aria-pressed="true" data-cat="">All</button>'
                 + ''.join(f'<button type="button" aria-pressed="false" data-cat="{esc(c)}">{esc(c)}</button>' for c in present) + '</div>')
    return chips + entry_list(items, '')


LAYOUT = read(f'{SRC}/layout.html')
# Asset version: changes whenever CSS or JS changes, so browsers never mix old styles with new pages.
VER = hashlib.sha1(read(f'{OUT}/assets/styles.css').encode() + read(f'{OUT}/assets/main.js').encode()).hexdigest()[:8]


def page(body, root, path, meta, nav=''):
    h = LAYOUT
    if nav:
        h = h.replace(f'href="{{{{root}}}}{NAV[nav]}"', f'href="{{{{root}}}}{NAV[nav]}" aria-current="page"', 1)
    v = {'title': esc(meta['title']), 'description': esc(meta['description']), 'root': root, 'v': VER,
         'url': DOMAIN + '/' + ('' if path == 'index.html' else path), 'og_type': meta.get('og_type', 'website'),
         'image': DOMAIN + '/' + meta.get('image', 'assets/share.png'), 'year': str(datetime.date.today().year), 'body': body}
    return re.sub(r'\{\{(\w+)\}\}', lambda m: v[m.group(1)], h)


def article(m):
    root = '../'
    body = markdown.markdown(m['body'], extensions=['tables', 'attr_list', 'footnotes'])
    share = f'https://www.linkedin.com/sharing/share-offsite/?url={DOMAIN}/{m["path"]}'
    byline = ' &middot; '.join([esc(x) for x in (m.get('author'), m.get('location')) if x] + [f'<time datetime="{m["date"]}">{nice_date(m["date"])}</time>'])
    main = (f'<main id="main"><article><section class="page-hero"><div class="wrap narrow"><p class="label">{esc(m["category"])}</p>'
            f'<h1>{esc(m["title"])}</h1><p class="lead">{esc(m.get("subtitle") or m["summary"])}</p><p class="entry-meta">{byline}</p></div></section>'
            f'<section class="tight"><div class="wrap narrow article-body">{body}'
            + (f'<p><a class="btn ghost" href="{esc(m["download"])}" download>Download the report</a></p>' if m.get('download') else '')
            + f'<p class="entry-meta"><a href="{esc(share)}" rel="noopener" target="_blank">Share on LinkedIn</a></p></div></section></article>'
            f'<section class="tight"><div class="wrap narrow"><a class="more" href="insights.html"><span aria-hidden="true">&larr;</span> All insights and updates</a></div></section></main>')
    meta = {'title': f'{m["title"]} | Meridian C5', 'description': m['summary'], 'og_type': 'article', 'image': m.get('image', 'assets/share.png')}
    return page(rebase(main, root), root, m['path'], meta, 'insights')


def redirect(target):
    return (f'<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><title>Moved | Meridian C5</title>'
            f'<meta name="robots" content="noindex"><link rel="canonical" href="{DOMAIN}/{target}">'
            f'<meta http-equiv="refresh" content="0; url={target}"></head>'
            f'<body><p>This page has moved to <a href="{target}">{target}</a>.</p></body></html>\n')


def build():
    items = entries()
    shutil.rmtree(f'{OUT}/insights', ignore_errors=True)
    shutil.rmtree(f'{OUT}/news', ignore_errors=True)
    for f in os.listdir(OUT):  # generated pages are rewritten below; nothing stale survives
        if f.endswith('.html'):
            os.remove(f'{OUT}/{f}')
    built = []
    marks = {'latest': lambda: latest_section(items), 'insights': lambda: insights_body(items)}
    for f in sorted(os.listdir(f'{SRC}/pages')):
        meta, body = front(read(f'{SRC}/pages/{f}'), f)
        body = re.sub(r'<!-- ([\w-]+) -->', lambda x: marks[x.group(1)]() if x.group(1) in marks else x.group(0), body)
        write(f'{OUT}/{f}', page(body, '', f, meta, meta.get('nav', '')))
        built.append(f)
    for m in items:
        if m['path']:
            write(f'{OUT}/{m["path"]}', article(m))
            built.append(m['path'])
    for old, new in REDIRECTS.items():
        write(f'{OUT}/{old}', redirect(new))
    # Netlify reads _redirects and answers with a real 301; GitHub Pages uses the HTML pages above.
    write(f'{OUT}/_redirects', ''.join(f'/{o} /{n} 301\n' for o, n in REDIRECTS.items()) + '/news/* /insights.html 301\n')

    main = ('<main id="main"><section class="page-hero"><div class="wrap"><p class="label">Error 404</p>'
            '<h1>This page does not exist</h1><p class="lead">The address may be mistyped, or the page may have moved.</p>'
            '<div class="actions"><a class="btn" href="/">Go to the home page</a></div></div></section></main>')
    h = page(main, '/', '404.html', {'title': 'Page not found | Meridian C5', 'description': 'Page not found.'})
    write(f'{OUT}/404.html', h.replace('<head>', '<head>\n<meta name="robots" content="noindex">', 1))
    write(f'{OUT}/robots.txt', f'User-agent: *\nAllow: /\nSitemap: {DOMAIN}/sitemap.xml\n')
    write(f'{OUT}/sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
          + ''.join(f'  <url><loc>{DOMAIN}/{"" if p == "index.html" else p}</loc></url>\n' for p in built) + '</urlset>\n')

    bad = []
    for p in built + list(REDIRECTS):
        t = read(f'{OUT}/{p}')
        base = os.path.dirname(f'{OUT}/{p}')
        for u in re.findall(r'(?:href|src)="([^"]+)"', t) + re.findall(r'url=([\w./-]+)"', t):
            if re.match(r'https?:|mailto:|#', u):
                continue
            f, _, frag = html.unescape(u).split('?')[0].partition('#')
            target = os.path.normpath(os.path.join(base, f))
            if not os.path.exists(target) or (frag and f'id="{frag}"' not in read(target)):
                bad.append((p, u))
    assert not bad, f'broken links: {bad}'
    print(f'built {len(built)} pages, {len(items)} insights and updates, {len(REDIRECTS)} redirects; links ok')


if __name__ == '__main__':
    build()
