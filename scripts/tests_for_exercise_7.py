"""The versions of the charts that were tried and dropped or changed (Exercise 7), drawn again from the same data.

  exercises/ex07-tests/m1_line_matplotlib.png      the heartbeat as a plain Matplotlib line
  exercises/ex07-tests/m2_choropleth.png           a filled map by neighbourhood
  exercises/ex07-tests/m3_lights_too_dark.png      the light map with unlit blocks almost invisible
  exercises/ex07-tests/m4_piano_two_nights.png     the piano with Saturday painted on top of Tuesday
"""
import json

import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import PathPatch, Rectangle
from matplotlib.path import Path
from shapely.geometry import shape

from night import HOUR, START
from style import DATA, FAINT, LIGHT, LIT, NIGHT, ROOT, SATURDAY, SOFT, TUESDAY, plt

OUT = ROOT / "exercises" / "ex07-tests"
hoods, homes = pd.read_csv(DATA / "neighbourhoods.csv"), pd.read_csv(DATA / "homes.csv")
minutes = {n: np.load(DATA / f"minutes_{n}.npz")["minutes"] for n in ("tue", "sat")}
at = lambda m: m - START


def keep(figure, name):
    figure.savefig(OUT / f"{name}.png", dpi=110), plt.close(figure), print("test", name)


def m1():
    city = pd.read_csv(DATA / "city_by_minute.csv")
    figure, axis = plt.subplots(figsize=(9, 3.6))
    axis.plot(city.minute, city.tue, color=TUESDAY, label="Tuesday"), axis.plot(city.minute, city.sat, color=SATURDAY, label="Saturday")
    axis.set_xticks(range(1080, 1801, 120), [f"{m // 60 % 24}:00" for m in range(1080, 1801, 120)]), axis.legend(frameon=False)
    keep(figure, "m1_line_matplotlib")


def m2():
    figure, axis = plt.subplots(figsize=(6, 6))
    often = hoods.set_index("nil_id")
    share = pd.read_csv(DATA / "neighbourhood_share_tue.csv").iloc[at(1560):at(1620)]
    for item in json.loads((ROOT / "data/raw/ds964_nil_wm.geojson").read_text())["features"]:
        number, outline = item["properties"]["ID_NIL"], shape(item["geometry"])
        value = share[str(number)].mean() if str(number) in share else np.nan
        for part in getattr(outline, "geoms", [outline]):
            axis.add_patch(PathPatch(Path(np.asarray(part.exterior.coords)[:, :2]), fc=LIT(value) if value == value else "none", ec=NIGHT, lw=0.8))
    axis.autoscale(), axis.set_aspect(1.43), axis.axis("off")
    keep(figure, "m2_choropleth")


def m3():
    old = LinearSegmentedColormap.from_list("old", ["#2a3360", "#5a5468", "#94775f", "#cfa35c", "#ffd56b"])
    figure, axis = plt.subplots(figsize=(6, 6))
    often = (minutes["tue"][at(1560):at(1620)] <= HOUR).mean(axis=0)
    axis.scatter(homes.x, homes.y, c=often, cmap=old, s=np.clip(homes.residents / 60, .4, 12), lw=0), axis.set_aspect("equal"), axis.axis("off")
    keep(figure, "m3_lights_too_dark")


def m4():
    order = hoods.sort_values("km_from_duomo", ascending=False).reset_index(drop=True)
    share = {n: pd.read_csv(DATA / f"neighbourhood_share_{n}.csv") for n in minutes}
    figure, axis = plt.subplots(figsize=(12, 5))
    for key, row in order.iterrows():
        tue, sat = (share[n][str(row.nil_id)].values[at(1200):] >= 0.5 for n in ("tue", "sat"))
        for on, colour in ((tue, LIGHT), (sat & ~tue, SATURDAY)):
            edges = np.flatnonzero(np.diff(np.r_[0, on.astype(int), 0]))
            for a, b in zip(edges[::2], edges[1::2]):
                axis.add_patch(Rectangle((key + .09, 1200 + a), .82, b - a, fc=colour, lw=0))
        if row.tue_kind == "goes dark":
            axis.text(key + .5, 1590, row.neighbourhood, rotation=90, ha="center", va="center", fontsize=7)
    axis.set_xlim(0, 87), axis.set_ylim(1800, 1200), axis.set_xticks([])
    axis.set_yticks(range(1200, 1801, 120), [f"{m // 60 % 24}:00" for m in range(1200, 1801, 120)])
    keep(figure, "m4_piano_two_nights")


for test in (m1, m2, m3, m4):
    test()
