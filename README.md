# Meridian C5 website

Static site for Meridian C5 (market entry and project development, critical minerals and mining, Central Asia). Plain HTML, CSS and a little JavaScript, built by one Python script.

| Folder | What it is | Edit it? |
|---|---|---|
| `content/insights/` | Insights & Updates: one Markdown file per publication or firm update | Yes |
| `site-src/pages/` | Page bodies (home, team, services, insights, contact, privacy) | Yes |
| `site-src/layout.html` | Header, menu and footer shared by every page | Yes |
| `meridian-c5-website/` | The built site. HTML here is generated; `assets/` (CSS, JS, images) is edited directly | Assets only |
| `meridian-c5-deploy/` | `DEPLOY_GUIDE.md` (Netlify + Squarespace DNS) and, once built, the deploy zip | |
| `tools/` | Build, packaging and map scripts | |

## Adding a publication or firm update

1. Copy `content/insights/_template.md` to a new file. The file name becomes the address: `water-code.md` → `insights/water-code.html`.
2. Fill in the fields. `category` is one of: Research & Analysis, Publications, Media Contributions, Firm Updates.
3. For a piece published elsewhere, set `publisher` (plain text, never a logo) and `source_url`. The entry then links to the original; do not paste third-party text.
4. Put images in `meridian-c5-website/assets/insights/` and refer to them as `assets/insights/...`. Use genuine photographs for firm updates.
5. Set `status: published`. Only verified, approved content should be published.

The home page shows the three latest entries; with none published, that section is left out. Category filters appear once more than one category has entries.

In GitHub's web editor that is all: the **Build site** action rebuilds the pages and the preview. Locally:

```
pip install -r requirements.txt
python -X utf8 tools/build_site.py
python -m http.server 8765 --directory meridian-c5-website
```

The build checks every local link and fails on a broken one. It also writes forwarding pages for removed addresses (`about.html`, `opportunities.html`, `news.html`) and a `_redirects` file for Netlify.

## Adding a team member

Copy one `<article class="person">` block in `site-src/pages/team.html` and add a 600 × 750 px photo to `meridian-c5-website/assets/team/`. For future groups such as Affiliated Experts or an Independent Specialist Network, add a new `<h2 class="section-title">` and grid below Founding Partners, only once approved profiles exist.

## Contact form

The form posts to FormSubmit, which emails info@meridianc5.com. It must be activated once from that mailbox; see Step 2b of `meridian-c5-deploy/DEPLOY_GUIDE.md`. No secrets are stored in this repository.

## Confidentiality

This repository is public. Never put project names, asset owners, locations, resource figures, documents or commercial terms in it, including in drafts, comments or Git history. The confidential pipeline is managed outside this repository.

## Shareable preview (GitHub Pages)

https://atashka1metallist.github.io/meridian-c5-website/ serves branch `main-two1fx`.

## Map

The Central Asia map on the home page was drawn by `tools/make_map.py` from Natural Earth 1:50m country boundaries (public domain). To redraw it, download `ne_50m_admin_0_countries.geojson` from the `nvkelso/natural-earth-vector` repository and run:

```
python -I -X utf8 tools/make_map.py <path to geojson> site-src/pages/index.html
```

## Claude Code skills

`.claude/settings.json` installs the ponytail plugin for anyone who opens this repository in Claude Code.
