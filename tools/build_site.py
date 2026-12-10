# Builds meridian-c5-website/ from site-src/ (page bodies + shared layout) and content/ (Markdown entries),
# then writes sitemap.xml, robots.txt and 404.html and checks every local link.
# Usage: python -X utf8 tools/build_site.py      Needs: pip install -r requirements.txt
import datetime, html, os, re, shutil, sys
import markdown

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC, CON, OUT = f'{R}/site-src', f'{R}/content', f'{R}/meridian-c5-website'
DOMAIN = 'https://meridianc5.com'  # the one place to change when the site moves to its own domain
NAV = {'about': 'about.html', 'services': 'services.html', 'opportunities': 'opportunities.html',
       'insights': 'insights.html', 'news': 'news.html', 'contacts': 'contacts.html'}
INSIGHT_CATS = ['Meridian C5 Insights', 'Research & Publications', 'In the Media', 'Market & Regulatory Updates']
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


def entries(kind):
    out = []
    for f in sorted(os.listdir(f'{CON}/{kind}')):
        if not f.endswith('.md') or f.startswith('_'):  # files starting with _ are templates
            continue
        m, body = front(read(f'{CON}/{kind}/{f}'), f)
        if m.get('status', 'published') != 'published':
            continue
        for k in ('title', 'date', 'category', 'summary'):
            assert m.get(k), f'{kind}/{f}: missing "{k}"'
        datetime.date.fromisoformat(m['date'])
        m.update(slug=m.get('slug', f[:-3]), kind=kind, body=body,
                 tags=[t.strip() for t in m.get('tags', '').split(',') if t.strip()])
        m['external'] = bool(m.get('source_url'))
        m['path'] = None if m['external'] else f'{kind}/{m["slug"]}.html'
        out.append(m)
    return sorted(out, key=lambda m: m['date'], reverse=True)


def card(m, root):
    href = m['source_url'] if m['external'] else root + m['path']
    ph = m.get('placeholder') == 'yes'
    cover = f'<img src="{root}{esc(m["cover"])}" alt="" loading="lazy">' if m.get('cover') else ''
    byline = ' &middot; '.join(esc(x) for x in [m.get('author'), m.get('source'), m.get('location')] if x)
    more = 'Read the original publication' if m['external'] else ('Read more' if m['kind'] == 'news' else 'Read the article')
    search = ' '.join([m['title'], m['summary'], m.get('author', ''), m.get('source', ''), *m['tags']]).lower()
    return (f'<a class="post" href="{esc(href)}"{" data-placeholder" if ph else ""} data-cat="{esc(m["category"])}" '
            f'data-tags="{esc("|".join(m["tags"]))}" data-search="{esc(search)}">'
            f'<span class="post-cover">{cover}{"<span class=ph>Placeholder</span>" if ph else ""}</span>'
            f'<span class="label">{esc(m["category"])}</span><h3>{esc(m["title"])}</h3>'
            f'<p>{esc(m["summary"])}</p><span class="post-meta">{byline}{"<br>" if byline else ""}'
            f'<time datetime="{m["date"]}">{nice_date(m["date"])}</time></span>'
            f'<span class="more">{more} <span aria-hidden="true">{"&nearr;" if m["external"] else "&rarr;"}</span></span></a>')


def cards(items, root, n, empty):
    items = sorted(items, key=lambda m: m.get('featured') != 'yes')[:n] if n else items
    if not items:
        return f'<p class="empty">{empty}</p>'
    return '<div class="posts">' + ''.join(card(m, root) for m in items) + '</div>'


def media_list(items, n):
    rows = [m for m in items if m['category'] == 'In the Media'][:n]
    if not rows:
        return '<p class="empty">Media coverage will appear here.</p>'
    return '<ul class="media-list">' + ''.join(
        f'<li{" data-placeholder" if m.get("placeholder") == "yes" else ""}><span class="media-src">{esc(m.get("source", ""))}</span>'
        f'<a href="{esc(m.get("source_url") or m["path"])}">{esc(m["title"])}</a>'
        f'<span class="post-meta">{esc(m.get("author", ""))} &middot; {nice_date(m["date"])}'
        f'{" &middot; <b class=ph>Placeholder</b>" if m.get("placeholder") == "yes" else ""}</span></li>' for m in rows) + '</ul>'


def filters(items):
    tags = sorted({t for m in items for t in m['tags']})
    return ('<div class="filters" id="filters"><div class="chips" role="group" aria-label="Content type">'
            '<button type="button" aria-pressed="true" data-cat="">All</button>'
            + ''.join(f'<button type="button" aria-pressed="false" data-cat="{esc(c)}">{esc(c)}</button>' for c in INSIGHT_CATS)
            + '</div><div class="row-2"><div class="field"><label for="f-tag">Topic</label><select id="f-tag"><option value="">All topics</option>'
            + ''.join(f'<option>{esc(t)}</option>' for t in tags)
            + '</select></div><div class="field"><label for="f-q">Search</label><input id="f-q" type="search" placeholder="Title, author or publication"></div></div>'
            '<p class="empty" id="f-none" hidden>Nothing matches these filters.</p></div>')


def commodity_rows():
    return [l.split(None, 1) for l in read(f'{CON}/commodities.txt').splitlines() if l.strip() and not l.startswith('#')]


def commodity_checks():
    return '<div class="checks">' + ''.join(
        f'<label><input type="checkbox" name="commodities" value="{esc(n)}"> {esc(n)}</label>' for _, n in commodity_rows()) + '</div>'


def commodities():
    rows = commodity_rows()
    return '<ul class="minerals" aria-label="Commodity coverage">' + ''.join(
        f'<li{" class=cu" if i == 0 else ""}><b>{esc(s)}</b><span>{esc(n)}</span></li>' for i, (s, n) in enumerate(rows)) + '</ul>'


LAYOUT = read(f'{SRC}/layout.html')
RESEARCH_CTA = read(f'{SRC}/research-cta.html')
INTRO = read(f'{SRC}/intro.html')


def page(body, root, path, meta, nav=''):
    h = LAYOUT
    if nav:
        h = h.replace(f'href="{{{{root}}}}{NAV[nav]}"', f'href="{{{{root}}}}{NAV[nav]}" aria-current="page"', 1)
    v = {'title': esc(meta['title']), 'description': esc(meta['description']), 'root': root,
         'url': DOMAIN + '/' + ('' if path == 'index.html' else path), 'og_type': meta.get('og_type', 'website'),
         'image': DOMAIN + '/' + meta.get('image', 'assets/share.png'), 'year': str(datetime.date.today().year),
         'head_extra': meta.get('head_extra', ''), 'body_start': meta.get('body_start', ''), 'body': body}
    return re.sub(r'\{\{(\w+)\}\}', lambda m: v[m.group(1)], h)


def article(m, items):
    root = '../'
    ph = m.get('placeholder') == 'yes'
    related = [o for o in items if o is not m and (o['category'] == m['category'] or set(o['tags']) & set(m['tags']))][:3]
    share = f'https://www.linkedin.com/sharing/share-offsite/?url={DOMAIN}/{m["path"]}'
    aside = (f'<aside class="article-aside">'
             + (f'<div><span class="label">Author</span><p><strong>{esc(m["author"])}</strong></p>'
                + (f'<p class="muted">{esc(m["author_bio"])}</p>' if m.get('author_bio') else '')
                + f'<p><a class="more" href="{root}about.html#team">Our team <span aria-hidden="true">&rarr;</span></a></p></div>' if m.get('author') else '')
             + (f'<div><span class="label">Location</span><p>{esc(m["location"])}</p></div>' if m.get('location') else '')
             + (f'<div><a class="btn ghost" href="{root}{esc(m["download"])}" download>Download the report</a></div>' if m.get('download') else '')
             + f'<div><span class="label">Share</span><p><a href="{esc(share)}" rel="noopener" target="_blank">Share on LinkedIn</a></p></div>'
             + (f'<div><span class="label">Topics</span><ul class="tags">' + ''.join(f'<li>{esc(t)}</li>' for t in m['tags']) + '</ul></div>' if m['tags'] else '')
             + '</aside>')
    body = markdown.markdown(m['body'], extensions=['tables', 'attr_list', 'footnotes'])
    back = ('insights.html', 'All insights') if m['kind'] == 'insights' else ('news.html', 'All news')
    main = (f'<main id="main"><article>'
            f'<section class="dark page-hero"><div class="wrap"><p class="label">{esc(m["category"])}</p><h1>{esc(m["title"])}</h1>'
            f'<p class="lead">{esc(m.get("subtitle") or m["summary"])}</p>'
            f'<p class="byline">{esc(m.get("author", ""))}{" &middot; " if m.get("author") else ""}<time datetime="{m["date"]}">{nice_date(m["date"])}</time></p></div></section>'
            + ('<div class="banner" data-placeholder><div class="wrap">Placeholder for review. This text shows the layout only and must be replaced before the site goes live.</div></div>' if ph else '')
            + f'<section><div class="wrap article-grid"><div class="article-body">{body}</div>{aside}</div></section></article>'
            + (f'<section class="cream"><div class="wrap"><div class="head"><p class="label">Related</p><h2>Read next</h2></div>{cards(related, root, 3, "")}</div></section>' if related else '')
            + (RESEARCH_CTA if m['kind'] == 'insights' else '')
            + f'<section><div class="wrap"><a class="more" href="{root}{back[0]}"><span aria-hidden="true">&larr;</span> {back[1]}</a></div></section></main>')
    meta = {'title': f'{m["title"]} | Meridian C5', 'description': m['summary'], 'og_type': 'article',
            'image': m['cover'] if m.get('cover') else 'assets/share.png'}
    return page(rebase(main, root), root, m['path'], meta, m['kind'])


def build():
    insights, news = entries('insights'), entries('news')
    for d in ('insights', 'news'):
        shutil.rmtree(f'{OUT}/{d}', ignore_errors=True)
    built = []
    for f in sorted(os.listdir(f'{SRC}/pages')):
        meta, body = front(read(f'{SRC}/pages/{f}'), f)
        marks = {
            'cards:insights:3': lambda: cards(insights, '', 3, 'Insights will appear here.'),
            'cards:insights:all': lambda: cards(insights, '', 0, 'Insights will appear here.'),
            'cards:news:3': lambda: cards(news, '', 3, 'News will appear here.'),
            'cards:news:all': lambda: cards(news, '', 0, 'News will appear here.'),
            'media:5': lambda: media_list(insights, 5), 'filters': lambda: filters(insights),
            'commodities': commodities, 'commodity-checks': commodity_checks, 'research-cta': lambda: RESEARCH_CTA}
        body = re.sub(r'<!-- ([\w:-]+) -->', lambda x: marks[x.group(1)]() if x.group(1) in marks else x.group(0), body)
        if f == 'index.html':
            meta['head_extra'], meta['body_start'] = INTRO.split('<!-- split -->')
        write(f'{OUT}/{f}', page(body, '', f, meta, meta.get('nav', '')))
        built.append(f)
    for m in insights + news:
        if m['path']:
            write(f'{OUT}/{m["path"]}', article(m, insights if m['kind'] == 'insights' else news))
            built.append(m['path'])

    # 404 uses root-absolute links so it works at any depth
    main = ('<main id="main"><section class="dark page-hero"><div class="wrap"><p class="label">Error 404</p>'
            '<h1>This page does not exist</h1><p class="lead">The address may be mistyped, or the page may have moved.</p>'
            '<div class="actions"><a class="btn" href="/">Go to the home page</a></div></div></section></main>')
    h = page(main, '/', '404.html', {'title': 'Page not found | Meridian C5', 'description': 'Page not found.'})
    write(f'{OUT}/404.html', h.replace('<head>', '<head>\n<meta name="robots" content="noindex">', 1))
    write(f'{OUT}/robots.txt', f'User-agent: *\nAllow: /\nSitemap: {DOMAIN}/sitemap.xml\n')
    write(f'{OUT}/sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
          + ''.join(f'  <url><loc>{DOMAIN}/{"" if p == "index.html" else p}</loc></url>\n' for p in built) + '</urlset>\n')

    bad = []
    for p in built:
        t = read(f'{OUT}/{p}')
        base = os.path.dirname(f'{OUT}/{p}')
        for u in re.findall(r'(?:href|src)="([^"]+)"', t):
            if re.match(r'https?:|mailto:|#', u):
                continue
            f, _, frag = html.unescape(u).split('?')[0].partition('#')
            target = os.path.normpath(os.path.join(base, f))
            if not os.path.exists(target) or (frag and f'id="{frag}"' not in read(target)):
                bad.append((p, u))
    assert not bad, f'broken links: {bad}'
    ph = sum(read(f'{OUT}/{p}').count('data-placeholder') for p in built)
    print(f'built {len(built)} pages, {len(insights)} insights, {len(news)} news; links ok; placeholders shown: {ph}')


if __name__ == '__main__':
    build()
