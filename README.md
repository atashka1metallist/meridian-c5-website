# Meridian C5 website

Static site for Meridian C5 (market entry and project development, critical minerals and mining, Central Asia). Plain HTML, CSS and a little JavaScript, built by one Python script.

| Folder | What it is | Edit it? |
|---|---|---|
| `content/insights/` | Articles, research and media pieces: one Markdown file each | Yes |
| `content/news/` | News and engagements: one Markdown file each | Yes |
| `content/commodities.txt` | Commodity coverage shown on the home and Opportunities pages | Yes |
| `site-src/pages/` | Page bodies (home, about, services, opportunities, insights, news, contact, privacy) | Yes |
| `site-src/layout.html` | Header, menu and footer shared by every page | Yes |
| `meridian-c5-website/` | The built site. HTML here is generated; `assets/` (CSS, JS, images) is edited directly | Assets only |
| `meridian-c5-deploy/` | `DEPLOY_GUIDE.md` (Netlify + Squarespace DNS) and, once built, the deploy zip | |
| `tools/` | Build, packaging and map scripts | |

## Adding an article, media piece or news item

1. Copy `content/insights/_template.md` (or `content/news/_template.md`) to a new file. The file name becomes the address: `water-code.md` → `insights/water-code.html`.
2. Fill in the fields at the top. `category` decides the section: Meridian C5 Insights, Research & Publications, In the Media, or Market & Regulatory Updates.
3. For a piece published elsewhere, set `source` (publication name, plain text, never a logo) and `source_url`. The card then links to the original; do not paste the third-party text.
4. Put images in `meridian-c5-website/assets/insights/` or `assets/news/` and refer to them as `assets/...`.
5. Set `status: published`. `featured: yes` moves an item to the front of the home page lists.

In GitHub's web editor that is all: the **Build site** action rebuilds the pages and the preview. Locally:

```
pip install -r requirements.txt
python -X utf8 tools/build_site.py
python -m http.server 8765 --directory meridian-c5-website
```

The build checks every local link and fails on a broken one.

## Placeholders

Entries with `placeholder: yes` show a yellow "Placeholder" badge. They exist so reviewers can see the layout. `tools/package_site.py`, which makes the deploy zip, refuses to run while any are still shown.

## Confidentiality

This repository is public. Never put project names, asset owners, locations, resource figures, documents or commercial terms in it, including in drafts, comments or Git history. The confidential pipeline is managed outside this repository.

## Shareable preview (GitHub Pages)

https://atashka1metallist.github.io/meridian-c5-website/ serves branch `main-two1fx`. Forms do not send from the preview; they work once the site is on Netlify (see the deploy guide).

## Map

The Central Asia map on the About page was drawn by `tools/make_map.py` from Natural Earth 1:50m country boundaries (public domain). To redraw it, download `ne_50m_admin_0_countries.geojson` from the `nvkelso/natural-earth-vector` repository and run:

```
python -I -X utf8 tools/make_map.py <path to geojson> site-src/pages/about.html
```

## Claude Code skills

`.claude/settings.json` installs the ponytail plugin for anyone who opens this repository in Claude Code.
