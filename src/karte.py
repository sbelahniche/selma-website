"""Draw the Einzugsgebiet map (src/content/karte.svg) for the page /einzugsgebiet.

Not part of the normal build. Run it again only when the Kieze or the starting points change:

  curl -L -o ortsteile.json "https://gdi.berlin.de/services/wfs/alkis_ortsteile?service=WFS&version=2.0.0&request=GetFeature&typeNames=alkis_ortsteile:ortsteile&outputFormat=application/json&srsName=EPSG:4326"
  curl -L -o dichte.html "https://de.wikipedia.org/wiki/Liste_der_Bezirke_und_Ortsteile_Berlins"
  curl -A "map-script" --data-urlencode 'data=[out:json][timeout:90];(way["waterway"~"^(river|canal)$"](52.38,13.36,52.55,13.72);way["natural"="water"](52.38,13.36,52.55,13.72);relation["natural"="water"](52.38,13.36,52.55,13.72););out geom;' https://overpass-api.de/api/interpreter -o wasser.json
  python3 src/karte.py ortsteile.json dichte.html wasser.json

Shapes: official Berlin Ortsteile (Geoportal Berlin, ALKIS). Water: OpenStreetMap (ODbL). Population density per Ortsteil: Wikipedia list
(Amt für Statistik Berlin-Brandenburg, 31.12.2025). The rings around the two starting points reach further
in directions with more inhabitants per km² and less far towards forest, water and the city edge.
"""
import html, json, math, pathlib, re, sys

SRC = pathlib.Path(__file__).parent
OUT = SRC / "content" / "karte.svg"

# Starting points: the practice and Köpenick (Altstadt, deliberately not a private address)
BASES = [(52.48460, 13.51103), (52.44460, 13.57470)]
PRAXIS = BASES[0]  # both starting points get a dot on the map
SERVED = ["Karlshorst", "Köpenick", "Adlershof", "Altglienicke", "Baumschulenweg", "Biesdorf", "Bohnsdorf", "Friedrichsfelde",
          "Friedrichshagen", "Friedrichshain", "Grünau", "Johannisthal", "Kaulsdorf", "Lichtenberg", "Mahlsdorf",
          "Niederschöneweide", "Oberschöneweide", "Plänterwald", "Rudow", "Rummelsburg",
          "Alt-Treptow"]
LABEL = {"Alt-Treptow": "Treptow", "Alt-Hohenschönhausen": "Hohenschönhausen", "Niederschöneweide": "Nieder-\nschöneweide", "Oberschöneweide": "Ober-\nschöneweide"}
ORIENT = ["Mitte", "Kreuzberg", "Neukölln", "Hellersdorf", "Britz", "Müggelheim", "Rahnsdorf", "Schmöckwitz", "Marzahn",
          "Prenzlauer Berg", "Tempelhof", "Weißensee", "Alt-Hohenschönhausen", "Buckow", "Tiergarten", "Schöneberg", "Mariendorf"]
VIEW = ["Mitte", "Prenzlauer Berg", "Tempelhof", "Hellersdorf", "Müggelheim", "Rahnsdorf"]  # also fully in the picture
FS, FS_O, FS_K = 11, 10, 9  # label font size in SVG units (served / orientation / Kiez inside an Ortsteil)
# Well-known Kieze inside the large Ortsteile (positions from OpenStreetMap), so the map does not look empty there
WATER_LINES = {"Spree", "Dahme", "Britzer Verbindungskanal", "Teltowkanal", "Neuköllner Schifffahrtskanal", "Landwehrkanal"}
WATER_NAMES = {"Spree": (52.4905, 13.4760), "Dahme": (52.4300, 13.5760), "Müggelsee": (52.4390, 13.6400)}
KIEZE = {"Elsengrund": (52.4603, 13.5909), "Dammvorstadt": (52.4549, 13.5766),
         "Allende-Viertel": (52.4400, 13.5957), "Wendenschloss": (52.4202, 13.5906)}

LAT0, LON0 = 52.50, 13.40
KX, KY = math.cos(math.radians(LAT0)) * 111.32, 110.57
U = 20  # SVG units per km (1 unit = 50 m)


def km(lat, lon):
    return ((lon - LON0) * KX, (LAT0 - lat) * KY)


def simplify(pts, tol):
    if len(pts) < 4: return pts
    a, b = pts[0], pts[-1]
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy) or 1e-9
    i, dmax = 0, -1
    for k in range(1, len(pts) - 1):
        d = abs(dy * (pts[k][0] - a[0]) - dx * (pts[k][1] - a[1])) / L if L > 1e-9 else math.hypot(pts[k][0] - a[0], pts[k][1] - a[1])
        if d > dmax: i, dmax = k, d
    if dmax <= tol: return [a, b]
    return simplify(pts[:i + 1], tol)[:-1] + simplify(pts[i:], tol)


def inside(x, y, ring):
    c = False
    for (x1, y1), (x2, y2) in zip(ring, ring[1:] + ring[:1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: c = not c
    return c


def main(geo_path, wiki_path, water_path):
    feats = json.load(open(geo_path, encoding="utf-8"))["features"]
    # density per Ortsteil from the Wikipedia table rows: [code, name, bezirk, area, inhabitants, density]
    dens = {}
    for row in re.findall(r"<tr[^>]*>(.*?)</tr>", open(wiki_path, encoding="utf-8").read(), re.S):
        c = [re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", x))).strip() for x in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", row, re.S)]
        if len(c) >= 6 and re.fullmatch(r"\d{4}", c[0]):
            dens[c[1]] = float(c[5].replace(".", "").replace(",", "."))
    shapes = {}
    for f in feats:
        name = f["properties"]["nam"]
        polys = f["geometry"]["coordinates"] if f["geometry"]["type"] == "MultiPolygon" else [f["geometry"]["coordinates"]]
        shapes[name] = [[km(lat, lon) for lon, lat in p[0]] for p in polys]
    missing = [n for n in shapes if n not in dens]
    assert not missing, missing
    assert all(n in shapes for n in SERVED + ORIENT)

    bbox = {n: (min(x for r in rs for x, _ in r), min(y for r in rs for _, y in r), max(x for r in rs for x, _ in r), max(y for r in rs for _, y in r)) for n, rs in shapes.items()}

    def density_at(x, y):
        for n, rs in shapes.items():
            b = bbox[n]
            if b[0] <= x <= b[2] and b[1] <= y <= b[3] and any(inside(x, y, r) for r in rs):
                return dens[n]
        return 250.0  # outside Berlin: Brandenburg edge, sparse

    # ---- reach per direction: more inhabitants along the way -> rings reach further
    R0, STEPS = 7.2, 72
    rings_by_base = []
    for lat, lon in BASES:
        bx, by = km(lat, lon)
        logs = []
        for s in range(STEPS):
            t = 2 * math.pi * s / STEPS
            samples = [math.log(density_at(bx + d * math.cos(t), by + d * math.sin(t))) for d in [1 + 0.5 * k for k in range(19)]]
            w = [1 / (1 + 0.15 * k) for k in range(len(samples))]  # nearer counts more
            logs.append(sum(a * b for a, b in zip(samples, w)) / sum(w))
        ref = sorted(logs)[len(logs) // 2]
        reach = [R0 * min(1.4, max(0.7, math.exp(0.38 * (v - ref)))) for v in logs]
        reach = [sum(reach[(s + k) % STEPS] for k in range(-4, 5)) / 9 for s in range(STEPS)]  # smooth
        rings_by_base.append((bx, by, reach))

    # ---- view: the east half of Berlin, so the city centre and the city edge show where the area lies
    xs = [x for n in SERVED + VIEW for x in (bbox[n][0], bbox[n][2])]
    ys = [y for n in SERVED + VIEW for y in (bbox[n][1], bbox[n][3])]
    x0, y0, x1, y1 = min(xs) - 0.8, min(ys) - 0.8, max(xs) + 0.8, max(ys) + 0.8
    W, H = round((x1 - x0) * U), round((y1 - y0) * U)

    def P(x, y): return f"{round((x - x0) * U)},{round((y - y0) * U)}"

    def path(rs, tol=0.04):
        out = []
        for r in rs:
            pts = simplify(r, tol)
            if len(pts) >= 3: out.append("M" + "L".join(P(x, y) for x, y in pts) + "Z")
        return "".join(out)

    def centre(rs):
        r = max(rs, key=len)
        a = cx = cy = 0
        for (xa, ya), (xb, yb) in zip(r, r[1:] + r[:1]):
            c = xa * yb - xb * ya; a += c; cx += (xa + xb) * c; cy += (ya + yb) * c
        return cx / (3 * a), cy / (3 * a)

    svg = [f'<svg class="karte-svg" viewBox="0 0 {W} {H}" role="img" aria-labelledby="karte-t karte-d" xmlns="http://www.w3.org/2000/svg">',
           '<title id="karte-t">Karte: Einzugsgebiet von SELMA Zuhause rund um Karlshorst und Köpenick</title>',
           '<desc id="karte-d">Hausbesuche in ' + ", ".join(LABEL.get(n, n).replace("-\n", "") for n in SERVED) +
           '. Die Hausbesuche starten in Karlshorst und Köpenick.</desc>',
           '<defs><clipPath id="karte-kieze"><path d="' + "".join(path(shapes[n]) for n in SERVED) + '"/></clipPath>'
           '<path id="karte-alle" d="' + "".join(path(rs) for rs in shapes.values()) + '"/>'
           '<clipPath id="karte-berlin"><use href="#karte-alle"/></clipPath>'
           '<filter id="karte-soft" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation="7"/></filter></defs>']
    # Ortsteile
    for n, rs in shapes.items():
        cls = "ot is-served" if n in SERVED else "ot"
        svg.append(f'<path class="{cls}" d="{path(rs)}"/>')
    # rings, shown only inside the served Kieze (no shading where we do not come)
    svg.append('<g clip-path="url(#karte-kieze)"><g class="rings" filter="url(#karte-soft)">')
    for frac in (1.0, 0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3, 0.2):
        for bx, by, reach in rings_by_base:
            pts = [(bx + frac * r * math.cos(2 * math.pi * s / STEPS), by + frac * r * math.sin(2 * math.pi * s / STEPS)) for s, r in enumerate(reach)]
            svg.append('<path d="M' + "L".join(P(x, y) for x, y in pts) + 'Z"/>')
    svg.append("</g></g>")
    # water: rivers, canals and lakes from OpenStreetMap, clipped to Berlin
    els = json.load(open(water_path, encoding="utf-8"))["elements"]

    def join(segs):  # glue the outer ways of a multipolygon into closed rings
        rings, segs = [], [s_[:] for s_ in segs if len(s_) > 1]
        while segs:
            cur, changed = segs.pop(), True
            while cur[0] != cur[-1] and changed:
                changed = False
                for i, s2 in enumerate(segs):
                    if s2[0] == cur[-1]: cur = cur + s2[1:]
                    elif s2[-1] == cur[-1]: cur = cur + s2[::-1][1:]
                    elif s2[-1] == cur[0]: cur = s2 + cur[1:]
                    elif s2[0] == cur[0]: cur = s2[::-1] + cur[1:]
                    else: continue
                    segs.pop(i); changed = True; break
            if cur[0] == cur[-1]: rings.append(cur)
        return rings

    def ring_area(r):
        return abs(sum(xa * yb - xb * ya for (xa, ya), (xb, yb) in zip(r, r[1:] + r[:1]))) / 2

    def in_view(r):
        return max(x for x, _ in r) > x0 and min(x for x, _ in r) < x1 and max(y for _, y in r) > y0 and min(y for _, y in r) < y1

    lakes, lines = [], []
    for e in els:
        t = e.get("tags", {})
        geo = lambda g: [km(p["lat"], p["lon"]) for p in g]
        if t.get("natural") == "water":
            if e["type"] == "way" and len(e.get("geometry", [])) > 3:
                g = geo(e["geometry"])
                if g[0] == g[-1]: lakes.append(g)
            elif e["type"] == "relation":
                lakes += join([geo(m["geometry"]) for m in e.get("members", []) if m.get("role") == "outer" and m.get("geometry")])
        elif e["type"] == "way" and t.get("name") in WATER_LINES:
            lines.append(geo(e["geometry"]))
    lakes = [r for r in lakes if ring_area(r) > 0.04 and in_view(r)]
    lines = [r for r in lines if in_view(r)]
    line_d = "".join("M" + "L".join(P(x, y) for x, y in simplify(r, 0.02)) for r in lines)
    svg.append(f'<g clip-path="url(#karte-berlin)"><path class="wl" d="{line_d}"/><path class="wa" d="{path(lakes, 0.02)}"/></g>')
    svg.append('<use href="#karte-alle" class="ot-line"/>')  # Ortsteil borders again on top of the colour
    # labels: placed automatically inside their Ortsteil, as close to its centre as possible without overlapping
    def su(x, y): return ((x - x0) * U, (y - y0) * U)
    pins = [su(*km(*b)) for b in BASES]
    placed = [(x - 9, y - 9, x + 9, y + 9) for x, y in pins]

    def free(b):
        return 0 <= b[0] and 0 <= b[1] and b[2] <= W and b[3] <= H and not any(
            b[0] < q[2] + 2 and q[0] < b[2] + 2 and b[1] < q[3] + 1 and q[1] < b[3] + 1 for q in placed)

    def label(n, cls, fs):
        lines = LABEL.get(n, n).split("\n")
        w, h = max(len(l) for l in lines) * 0.57 * fs + 2, len(lines) * 1.1 * fs
        rings = [[su(x, y) for x, y in r] for r in shapes[n]]
        cx, cy = su(*centre(shapes[n]))
        xs_, ys_ = [x for r in rings for x, _ in r], [y for r in rings for _, y in r]
        cands = []
        for gx in range(int(min(xs_)) - 20, int(max(xs_)) + 21, 3):
            for gy in range(int(min(ys_)) - 20, int(max(ys_)) + 21, 3):
                ins = any(inside(gx, gy, r) for r in rings)
                cands.append(((0 if ins else 400) + math.hypot(gx - cx, gy - cy), gx, gy))
        for _, gx, gy in sorted(cands):
            b = (gx - w / 2, gy - h / 2, gx + w / 2, gy + h / 2)
            if free(b):
                placed.append(b)
                top = gy - h / 2 + 0.82 * fs
                dy = ' dy="1.1em"'
                tsp = "".join(f'<tspan x="{gx:.0f}"{dy if i else ""}>{l}</tspan>' for i, l in enumerate(lines))
                return f'<text class="{cls}" y="{top:.0f}">{tsp}</text>'
        print("no room for", n)
        return ""

    area = lambda n: (bbox[n][2] - bbox[n][0]) * (bbox[n][3] - bbox[n][1])
    labels = [label(n, "lb", FS) for n in sorted(SERVED, key=area)] + [label(n, "lb-o", FS_O) for n in ORIENT]

    def kiez(n, lat, lon, cls="lb-k"):  # small name near a point, nudged until it fits
        x, y = su(*km(lat, lon))
        w, h = len(n) * 0.55 * FS_K + 2, 1.1 * FS_K
        for r in range(0, 30, 2):
            for a in range(0, 360, 30):
                gx, gy = x + r * math.cos(math.radians(a)), y + r * math.sin(math.radians(a))
                b = (gx - w / 2, gy - h / 2, gx + w / 2, gy + h / 2)
                if free(b):
                    placed.append(b)
                    return f'<text class="{cls}" x="{gx:.0f}" y="{gy - h / 2 + 0.82 * FS_K:.0f}">{n}</text>'
        print("no room for", n)
        return ""
    labels += [kiez(n, *p) for n, p in KIEZE.items()] + [kiez(n, *p, cls="lb-w") for n, p in WATER_NAMES.items()]
    svg.append('<g class="labels">' + "".join(labels) + "</g>")
    # practice marker
    svg.append('<g class="pin">' + "".join(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="6"/>' for x, y in pins) + '</g>')
    svg.append("</svg>")
    OUT.write_text("\n".join(svg) + "\n", encoding="utf-8")
    print(f"wrote {OUT} ({OUT.stat().st_size // 1024} KB, {W}x{H})")
    for (bx, by, reach), nm in zip(rings_by_base, ("Blockdammweg", "Köpenick")):
        print(nm, "reach km min/max:", round(min(reach), 1), round(max(reach), 1))


if __name__ == "__main__":
    main(*sys.argv[1:4])
