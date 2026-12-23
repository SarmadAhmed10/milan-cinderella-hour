"""Step 6. The charts made with Python (Matplotlib).

  charts/lights.svg   twelve maps: how often each block is home within the hour, hour by hour, both nights
  charts/piano.svg    88 neighbourhoods as the 88 keys of a piano, Tuesday night (and what Saturday adds)
  charts/swell.svg    the city measured in minutes: 18:00 against 02:00
  charts/cover.svg    the 02:00 map alone, for the cover
"""
import sys

import numpy as np
import pandas as pd
from matplotlib.patches import Circle, Polygon, Rectangle

from night import HOUR, START, dark_spell
from style import (CHARTS, DARK, DATA, FAINT, INK, LIGHT, LIT, MONO, NIGHT, SANS, SATURDAY, SEMI, SOFT, TUESDAY, plt, save)

homes = pd.read_csv(DATA / "homes.csv")
hoods = pd.read_csv(DATA / "neighbourhoods.csv")
people = homes.residents.values
minutes = {n: np.load(DATA / f"minutes_{n}.npz")["minutes"] for n in ("tue", "sat")}
at = lambda minute: int(minute - START)
WIDE = 12.08                   # inches: the width of a chart on the page


def lights():
    """Every dot is a census block. Its brightness is the part of the hour in which leaving works."""
    x, y = homes.x.values, homes.y.values
    left, right, low, high = x.min() - 200, x.max() + 200, y.min() - 200, y.max() + 200
    wide = 0.1555 * WIDE
    tall = wide * (high - low) / (right - left)
    height = 2 * tall + 0.95
    figure = plt.figure(figsize=(WIDE, height))
    size = np.clip(people / 300, 0.15, 3.6)
    for row, (night, name, colour) in enumerate((("tue", "Tuesday", TUESDAY), ("sat", "Saturday", SATURDAY))):
        bottom = (0.62 + (1 - row) * (tall + 0.03)) / height
        for column, hour in enumerate(range(24, 30)):
            on = minutes[night][at(hour * 60):at(hour * 60 + 60)] <= HOUR
            often = on.mean(axis=0)
            axis = figure.add_axes([0.046 + column * 0.1585, bottom, 0.1555, tall / height])
            order = np.argsort(often)
            axis.scatter(x[order], y[order], c=often[order], cmap=LIT, vmin=0, vmax=1, s=size[order], lw=0, rasterized=True)
            axis.set_xlim(left, right), axis.set_ylim(low, high), axis.axis("off")
            share = 100 * (on @ people / people.sum()).mean()
            axis.text(0.995, 0.02, f"{share:.0f}%", transform=axis.transAxes, ha="right", va="bottom", fontsize=18, family=SEMI)
            if row == 0:
                axis.text(0.5, 1.03, f"{hour % 24:02d}:00-{hour % 24:02d}:59", transform=axis.transAxes, ha="center",
                          va="bottom", fontsize=10.5, family=MONO, color=INK)
        middle = bottom + tall / height / 2
        figure.text(0.004, middle, name, fontsize=13, family=SEMI, rotation=90, va="center", ha="left")
        figure.add_artist(plt.Line2D([0.028, 0.028], [middle - .13, middle + .13], color=colour, lw=3, solid_capstyle="round"))
    scale = figure.add_axes([0.445, 0.17 / height, 0.20, 0.11 / height])
    scale.imshow(np.linspace(0, 1, 200)[None], aspect="auto", cmap=LIT), scale.set_xticks([]), scale.set_yticks([])
    [s.set_visible(False) for s in scale.spines.values()]
    figure.text(0.438, 0.225 / height, "Leaving in this hour never gets you home within 60 minutes", ha="right", va="center", fontsize=9.5, color=INK)
    figure.text(0.652, 0.225 / height, "always does", ha="left", va="center", fontsize=9.5, color=INK)
    save(figure, "lights")


def cover():
    """Milan between 02:00 and 02:59 on a Tuesday night, one light for each census block."""
    figure = plt.figure(figsize=(7.5, 7.5))
    axis = figure.add_axes([0, 0, 1, 1])
    often = (minutes["tue"][at(26 * 60):at(27 * 60)] <= HOUR).mean(axis=0)
    order = np.argsort(often)
    x, y, often, size = homes.x.values[order], homes.y.values[order], often[order], np.clip(people / 28, 1.2, 34)[order]
    lit = often > 0.6
    for grow, alpha in ((9, .018), (5, .035), (2.6, .06)):                 # a soft glow around the windows that are lit
        axis.scatter(x[lit], y[lit], s=size[lit] * grow, c=LIGHT, alpha=alpha, lw=0, rasterized=True)
    axis.scatter(x, y, c=often, cmap=LIT, vmin=0, vmax=1, s=size, lw=0, rasterized=True)
    half = max(np.ptp(x), np.ptp(y)) / 2 + 500
    axis.set_xlim((x.min() + x.max()) / 2 - half, (x.min() + x.max()) / 2 + half)
    axis.set_ylim((y.min() + y.max()) / 2 - half, (y.min() + y.max()) / 2 + half), axis.axis("off")
    save(figure, "cover", dpi=220)


def keyboard(axis, first_key=9, keys=88):
    """Draw a real piano keyboard: 88 keys, the lowest is an A. Tails are one unit wide, fronts are wider."""
    fronts, tails = {}, []                                   # C, D, E share 5 units; F, G, A, B share 7, as on a real piano
    for k, tone in enumerate((0, 2, 4)):
        fronts[tone] = (k * 5 / 3, (k + 1) * 5 / 3)
    for k, tone in enumerate((5, 7, 9, 11)):
        fronts[tone] = (5 + k * 7 / 4, 5 + (k + 1) * 7 / 4)
    for key in range(keys):
        octave, tone = divmod(key + first_key, 12)
        base = octave * 12 - first_key
        if tone in fronts:
            a, b = (max(0, base + v) for v in fronts[tone])
            b = min(b, keys)
            axis.add_patch(Polygon([(a, 0), (b, 0), (b, .42), (key + 1, .42), (key + 1, 1), (key, 1), (key, .42), (a, .42)],
                                   closed=True, fc="#efe9d9", ec=NIGHT, lw=0.7))
        else:
            tails.append(key)
    for key in tails:
        axis.add_patch(Rectangle((key + 0.02, .36), .96, .64, fc="#060a1c", ec="#4a5585", lw=0.5))


def piano():
    """One key for each neighbourhood. Low keys are far from the Duomo, high keys are close to it.
    A key is lit for every minute in which at least half of the residents would be home within the hour."""
    names = pd.DataFrame({"nil_id": range(1, 89)}).merge(hoods, on="nil_id", how="left")
    names.loc[names.nil_id == 8, ["neighbourhood", "km_from_duomo", "residents"]] = ["Parco Sempione", 1.6, 0]
    names = names.sort_values("km_from_duomo", ascending=False).reset_index(drop=True)
    share = pd.read_csv(DATA / "neighbourhood_share_tue.csv")
    figure = plt.figure(figsize=(WIDE, 4.95))
    roll, keys = figure.add_axes([0.046, 0.172, 0.950, 0.80]), figure.add_axes([0.046, 0.004, 0.950, 0.16])
    first, last = 20 * 60, 30 * 60
    for key, row in names.iterrows():
        if row.nil_id == 8:
            roll.text(key + .5, 25 * 60, "Parco Sempione: a park, no residents", rotation=90, ha="center", va="center", fontsize=7.6, color=SOFT)
            continue
        part = share[str(row.nil_id)].values
        on = part[at(first):] >= 0.5
        edges = np.flatnonzero(np.diff(np.r_[0, on.astype(int), 0]))
        for a, b in zip(edges[::2], edges[1::2]):
            roll.add_patch(Rectangle((key + .09, first + a), .82, b - a, fc=LIGHT, lw=0))
        if row.tue_kind == "goes dark":
            length, off, on_again = dark_spell(part >= 0.5)
            text = row.neighbourhood.replace("Ronchetto sul Naviglio", "Ronchetto Nav.").replace("Ronchetto delle Rane", "Ronchetto Rane")
            roll.text(key + .5, off + length / 2, text, rotation=90, ha="center", va="center", fontsize=8.2, color=INK)
        elif row.tue_kind == "out of reach":
            roll.text(key + .5, 25 * 60, row.neighbourhood, rotation=90, ha="center", va="center", fontsize=8.2, color=SOFT)
    roll.set_xlim(0, 88), roll.set_ylim(last, first)
    roll.set_yticks(range(first, last + 1, 60), [f"{h % 24:02d}:00" for h in range(20, 31)], family=MONO, fontsize=9.5)
    roll.set_xticks([]), roll.tick_params(length=0)
    for h in range(first, last + 1, 60):
        roll.axhline(h, color=FAINT, lw=0.6, zorder=0)
    [s.set_visible(False) for s in roll.spines.values()]
    keyboard(keys)
    keys.set_xlim(0, 88), keys.set_ylim(0, 1), keys.axis("off")
    for x, text, side in ((0.7, "Low notes: 10 km from the Duomo", "left"), (87.3, "High notes: next to the Duomo", "right")):
        keys.text(x, 0.17, text, ha=side, va="center", fontsize=9.5, family=SEMI, color=NIGHT,
                  bbox=dict(fc="#efe9d9", ec="none", pad=2.2))
    save(figure, "piano")


def swell():
    """Direction as on a map, distance in minutes: the same neighbourhoods, eight hours apart."""
    height, limit = 4.95, 256
    figure = plt.figure(figsize=(WIDE, height))
    # where each name goes: r, l = right or left of the dot, a, b = above or below it
    named = {"Quarto Oggiaro": "r", "Bovisasca": "l", "Bruzzano": "l", "Bicocca": "r", "Niguarda": "r", "Greco": "r", "Adriano": "r",
             "Maciachini": "r", "Lambrate - Ortica": "r", "Parco Forlanini": "r", "Taliedo - Forlanini": "r", "Ponte Lambro": "r",
             "Chiaravalle": "r", "Scalo Romana": "r", "Vigentino": "b", "Parco delle Abbazie": "r", "Cantalupa": "l", "Barona": "l",
             "Gratosoglio": "l", "Baggio": "l", "Muggiano": "l", "Stadio": "r", "Figino": "l", "Trenno": "l", "Villapizzone": "r",
             "Certosa - Musocco": "l", "Ronchetto sul Naviglio": "l", "Morivione": "l"}
    unit = height / (2 * limit)                                         # inches for one minute, the same in both panels
    panels = (("tue_minutes_18", 0.0, 3.3, "18:00-18:59"), ("tue_minutes_02", 3.3, WIDE - 3.3, "02:00-02:59 Tuesday"))
    for column, start, wide, title in panels:
        axis = figure.add_axes([start / WIDE, 0, wide / WIDE, 1])
        late = column.endswith("02")
        for ring in (60, 120, 180, 240) if late else (60,):
            axis.add_patch(Circle((0, 0), ring, fc="#182150" if ring == 60 else "none", ec=LIGHT if ring == 60 else FAINT, lw=1.5 if ring == 60 else 0.8, zorder=0))
            turn = np.radians((152 if ring == 60 else 55) if late else 180)
            axis.text((ring + 3) * np.sin(turn), (ring + (3 if late else 8)) * np.cos(turn), "1 hour" if ring == 60 else f"{ring // 60} hours",
                      ha="left" if late else "center", va="top" if ring == 60 else "bottom", fontsize=9.5, family=SANS, color=LIGHT if ring == 60 else SOFT)
        data = hoods[hoods.tue_kind != "out of reach"]                 # three small ones are far even in the evening
        far, angle = data[column], np.radians(data.bearing)
        x, y, size = far * np.sin(angle), far * np.cos(angle), np.sqrt(data.residents) * 0.95 + 7
        lit = data[column] <= 60
        axis.scatter(x[lit], y[lit], s=size[lit], c=LIGHT, ec=NIGHT, lw=0.8, zorder=3)
        axis.scatter(x[~lit], y[~lit], s=size[~lit], c=TUESDAY, ec=NIGHT, lw=0.8, zorder=3)
        if late:
            for _, row in data[data.neighbourhood.isin(named)].iterrows():
                a, r, where = np.radians(row.bearing), row[column], named[row.neighbourhood]
                px, py = r * np.sin(a), r * np.cos(a)
                gap = 3.5 + np.sqrt(np.sqrt(row.residents) * 0.95 + 7) / 2 / 72 / unit
                dx, dy = {"r": (gap, 0), "l": (-gap, 0), "a": (0, gap), "b": (0, -gap)}[where]
                axis.text(px + dx, py + dy, row.neighbourhood, ha={"r": "left", "l": "right"}.get(where, "center"),
                          va={"a": "bottom", "b": "top"}.get(where, "center"), fontsize=8.8)
        axis.scatter([0], [0], marker="+", s=70, c=INK, lw=1.5, zorder=4)
        axis.set_xlim(-wide / 2 / unit, wide / 2 / unit), axis.set_ylim(-limit, limit), axis.axis("off")
        axis.text(-wide / 2 / unit + 6, limit - 6, title, ha="left", va="top", fontsize=15, family=MONO, color=INK)
    save(figure, "swell")


if __name__ == "__main__":
    for name in sys.argv[1:] or ["lights", "piano", "swell", "cover"]:
        globals()[name]()
