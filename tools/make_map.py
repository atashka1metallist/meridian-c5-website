# Draws the five Central Asian republics from Natural Earth 50m data as an inline SVG.
# Usage: python make_map.py <ne50.geojson> site-src/pages/about.html  (replaces the <svg class="map"> there)
import json, math, sys

GEO, PAGE = sys.argv[1], sys.argv[2]
LON0, LAT1, W = 46.0, 56.0, 640
C = math.cos(math.radians(45))
K = W / ((88.0 - LON0) * C)
H = round((LAT1 - 35.0) * K)


def xy(lon, lat):
    return ((lon - LON0) * C * K, (LAT1 - lat) * K)


def simplify(pts, tol):
    # Douglas-Peucker
    if len(pts) < 3:
        return pts
    keep = [False] * len(pts)
    keep[0] = keep[-1] = True
    stack = [(0, len(pts) - 1)]
    while stack:
        a, b = stack.pop()
        (x1, y1), (x2, y2) = pts[a], pts[b]
        dx, dy = x2 - x1, y2 - y1
        n = math.hypot(dx, dy) or 1e-9
        best, bi = 0, None
        for i in range(a + 1, b):
            d = abs(dy * (pts[i][0] - x1) - dx * (pts[i][1] - y1)) / n
            if d > best:
                best, bi = d, i
        if bi is not None and best > tol:
            keep[bi] = True
            stack += [(a, bi), (bi, b)]
    return [p for p, k in zip(pts, keep) if k]


def area(pts):
    return abs(sum(pts[i][0] * pts[i - 1][1] - pts[i - 1][0] * pts[i][1] for i in range(len(pts)))) / 2


feats = {f["properties"]["ADM0_A3"]: f for f in json.load(open(GEO, encoding="utf-8"))["features"]}
paths = {}
for code in ["KAZ", "UZB", "TKM", "KGZ", "TJK"]:
    g = feats[code]["geometry"]
    polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
    d = ""
    for poly in polys:
        ring = [xy(*p[:2]) for p in poly[0]]
        if area(ring) < 12:  # drop specks (small islands and exclaves) at this scale
            continue
        far = max(range(len(ring)), key=lambda i: math.hypot(ring[i][0] - ring[0][0], ring[i][1] - ring[0][1]))
        ring = simplify(ring[:far + 1], 0.5) + simplify(ring[far:], 0.5)[1:-1]  # a closed ring needs two open halves
        d += "M" + "L".join("%.1f %.1f" % p for p in ring) + "Z"
    assert d, code
    paths[code] = d

LABELS = [("KAZAKHSTAN", 66.5, 48.6), ("UZBEKISTAN", 61.6, 42.5), ("TURKMENISTAN", 59.2, 39.4),
          ("KYRGYZSTAN", 74.9, 41.35), ("TAJIKISTAN", 71.2, 38.6)]
CITIES = []  # no city markers: the map shows coverage, not offices or asset locations

out = ['<svg class="map" viewBox="0 0 %d %d" role="img" aria-label="Map of the five Central Asian republics: Kazakhstan, Kyrgyzstan, Tajikistan, Turkmenistan and Uzbekistan">' % (W, H)]
for code in ["UZB", "TKM", "KGZ", "TJK", "KAZ"]:  # all five shown equally
    out.append('<path d="%s" fill="#1C2B42" stroke="#EDE6DA" stroke-width="1.4" stroke-linejoin="round"/>' % paths[code])
for name, lon, lat in LABELS:
    x, y = xy(lon, lat)
    out.append('<text class="map-country" x="%.0f" y="%.0f" text-anchor="middle">%s</text>' % (x, y, name))
for name, lon, lat, dx, dy, anchor in CITIES:
    x, y = xy(lon, lat)
    out.append('<circle cx="%.1f" cy="%.1f" r="5" fill="#EDE6DA"/>' % (x, y))
    out.append('<text class="map-city" x="%.0f" y="%.0f" text-anchor="%s">%s</text>' % (x + dx, y + dy, anchor, name))
out.append("</svg>")
svg = "\n".join(out)

t = open(PAGE, encoding="utf-8").read()
a = t.index('<svg class="map"')
b = t.index("</svg>", a) + len("</svg>")
t = t[:a] + svg + t[b:]
open(PAGE, "w", encoding="utf-8", newline="\n").write(t)
print("map", len(svg), "bytes; viewBox", W, H, {k: len(v) for k, v in paths.items()})
