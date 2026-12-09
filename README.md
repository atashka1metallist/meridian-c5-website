# Meridian C5 website

Static site for Meridian C5 (critical minerals and mining advisory, Central Asia). Plain HTML, CSS and a little JavaScript; no build step.

| Folder | What it is |
|---|---|
| `meridian-c5-website/` | The site. The HTML files are the source of truth; edit them directly. |
| `meridian-c5-deploy/` | `meridian-c5-site.zip` (ready to upload) and `DEPLOY_GUIDE.md` (Netlify + Squarespace DNS steps). |
| `tools/` | Helper scripts. |

## After any change to the site

Delete the old zip, then rebuild it. This also regenerates `robots.txt`, `sitemap.xml` and `404.html`, and checks every local link.

```
python -X utf8 tools/package_site.py meridian-c5-website meridian-c5-deploy/meridian-c5-site.zip
```

## Preview locally

```
python -m http.server 8765 --directory meridian-c5-website
```

## Map

The Central Asia map on the Services page was drawn by `tools/make_map.py` from Natural Earth 1:50m country boundaries (public domain). To redraw it, download `ne_50m_admin_0_countries.geojson` from the `nvkelso/natural-earth-vector` repository and run:

```
python -I -X utf8 tools/make_map.py <path to geojson> meridian-c5-website/services.html
```

## Shareable preview (GitHub Pages)

Settings → Pages → Source "Deploy from a branch" → branch `main-two1fx`, folder `/ (root)`. The root `index.html` forwards to the site folder. Pages is public to anyone with the link, and on a private repository it needs a paid GitHub plan.

## Claude Code skills

`.claude/settings.json` installs the ponytail plugin for anyone who opens this repository in Claude Code.
