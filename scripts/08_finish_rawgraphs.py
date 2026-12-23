"""Step 8. Finish the beeswarm chart made with RAWGraphs.

RAWGraphs (https://app.rawgraphs.io, version 2.1.0) decided the position and the size of every bubble.
Its export is kept as it is in exercises/ex07-tests/rawgraphs_beeswarm_v3.svg. This script only changes
the look of that file: background, colours, typeface, the axis written as clock times, the side on which each
name is placed, and rings instead of full circles for the neighbourhoods saved on Saturday. No bubble is moved or resized.

  charts/cinderella.svg
"""
import csv
import html
import re

from style import CHARTS, FAINT, INK, LIGHT, MONO, NIGHT, ROOT, SANS, SATURDAY, SEMI, SOFT, TUESDAY

source = (ROOT / "exercises" / "ex07-tests" / "rawgraphs_beeswarm_v3.svg").read_text(encoding="utf-8")
rows = {r["neighbourhood"]: r for r in csv.DictReader(open(ROOT / "data" / "processed" / "rawgraphs_input.csv", encoding="utf-8"))}
width, height = (int(re.search(rf'<svg[^>]* {side}="(\d+)"', source).group(1)) for side in ("width", "height"))
left, top = (float(v) for v in re.search(r'translate\(([\d.]+),([\d.]+)\)" id="viz"', source).groups())
bubbles = [(html.unescape(name), float(x) + left, float(y) + top, float(r)) for name, x, y, r in
           re.findall(r'<circle id="([^"]+)" cx="([\d.-]+)" cy="([\d.-]+)" r="([\d.]+)"', source)]
ticks = [(float(x) + left, int(text)) for x, text in
         re.findall(r'class="tick"[^>]*transform="translate\(([\d.]+),0\)"><line[^>]*/><text[^>]*>(\d+)</text>', source)]
floor = float(re.search(r'<g id="axis"><g transform="translate\(0,([\d.]+)\)', source).group(1)) + top
assert len(bubbles) == len(rows) == 37, "a bubble is missing"

# where each name goes: l, r, a, b = left, right, above, below; or an exact shift in pixels and an alignment
SIDE = {"Chiaravalle": "l", "Parco delle Abbazie": "l", "Ponte Lambro": "l", "Quintosole": "l", "Quinto Romano": "l", "Bosco in Città": "l",
        "Muggiano": "l", "Figino": "l", "Cantalupa": "l", "Quarto Oggiaro": "a", "Bruzzano": "l", "Bicocca": "l", "Parco Nord": "l",
        "Parco Forlanini": "l", "Adriano": "l", "Stephenson": "l", "Certosa - Musocco": "l", "Greco": "l", "Stadio": "l", "Villapizzone": "b",
        "Niguarda": "l", "Ronchetto sul Naviglio": "l", "Scalo Romana": "a", "Vigentino": (6, 29, "middle"),
        "Taliedo - Forlanini": (22, 14, "start"), "Baggio": "l", "Lorenteggio": "l", "Forze Armate": "l"}
SHORTER = {"Lambrate - Ortica": "Lambrate"}

out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
       f'<rect width="{width}" height="{height}" fill="{NIGHT}"/>']
for x, minute in ticks:
    strong = minute % 30 == 0
    out.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{top + 14:.1f}" y2="{floor:.1f}" stroke="{FAINT}" stroke-width="{1 if strong else 0.4}"/>')
    out.append(f'<text x="{x:.1f}" y="{floor + 20:.1f}" text-anchor="middle" font-family="{MONO}" font-size="{13.5 if strong else 11.5}"'
               f' fill="{INK if strong else SOFT}">{minute // 60:02d}:{minute % 60:02d}</text>')
for name, x, y, r in bubbles:
    if rows[name]["saturday"].startswith("saved"):             # a ring: shape and colour say the same thing
        edge = min(3.4, r * 0.62)
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r - edge / 2:.2f}" fill="{NIGHT}" stroke="{SATURDAY}" stroke-width="{edge:.2f}"/>')
    else:
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.2f}" fill="{TUESDAY}"/>')
for name, x, y, r in bubbles:
    side = SIDE.get(name, "r")
    dx, dy, anchor = side if isinstance(side, tuple) else {"r": (r + 5, 4.4, "start"), "l": (-r - 5, 4.4, "end"), "a": (0, -r - 6, "middle"), "b": (0, r + 16, "middle")}[side]
    out.append(f'<text x="{x + dx:.1f}" y="{y + dy:.1f}" text-anchor="{anchor}" font-family="{SANS}" font-size="13" fill="{INK}">{html.escape(SHORTER.get(name, name))}</text>')
out.append("</svg>")
(CHARTS / "cinderella.svg").write_text("\n".join(out), encoding="utf-8")
print("saved cinderella", width, "x", height, "bubbles", len(bubbles), "ticks", [t[1] for t in ticks])
