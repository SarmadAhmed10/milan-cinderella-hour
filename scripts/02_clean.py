"""Step 2. Clean the raw files and build three simple tables.

  data/processed/stops.csv              every stop, with metres coordinates
  data/processed/rides_tue.csv.gz / _sat   every ride between two stops, in time order
  data/processed/homes.csv              every census block of Milan with its residents (31 December 2023)
  data/processed/cleaning_counts.csv    rows before and after each step (for Exercise 4)

Times are minutes after midnight of the evening we leave: 18:00 is 1080,
midnight is 1440, 05:30 of the next morning is 1770.
"""
import io
import json

import pandas as pd
import shapefile
from pyproj import Transformer
from shapely.geometry import shape
from shapely.ops import transform
from shapely.strtree import STRtree
import zipfile

from timetable import FEEDS, OUT, RAW, load_feed, night_rides, read

OUT.mkdir(parents=True, exist_ok=True)
NIGHTS = {"tue": ("20261215", "20261216"),   # Tuesday evening, then Wednesday early morning
          "sat": ("20261219", "20261220")}   # Saturday evening, then Sunday early morning
MILAN = "15146"                              # Istat code of the municipality of Milan
to_metres = Transformer.from_crs(4326, 32632, always_xy=True).transform
counts = []


def log(step, what, before, after, note=""):
    counts.append(dict(step=step, what=what, before=before, after=after, note=note))
    print(f"{step:<4}{what:<66}{before:>10} -> {after:>10}  {note}")


# ---------------------------------------------------------------- stops
city_stops = read("ds929_gtfs.zip", "stops.txt")[["stop_id", "stop_name", "stop_lat", "stop_lon"]]
city_stops["stop_id"], city_stops["kind"] = "ATM:" + city_stops.stop_id, "city"
train_stops = read("trenord_gtfs.zip", "stops.txt")[["stop_id", "stop_name", "stop_lat", "stop_lon"]]
train_stops["stop_id"], train_stops["kind"] = "TN:" + train_stops.stop_id, "train"
stops = pd.concat([city_stops, train_stops], ignore_index=True)
before = len(stops)
stops[["stop_lat", "stop_lon"]] = stops[["stop_lat", "stop_lon"]].astype(float)
stops["x"], stops["y"] = to_metres(stops.stop_lon.values, stops.stop_lat.values)
stops["stop_name"] = stops.stop_name.str.strip().str.replace(r"\s+", " ", regex=True)

# ---------------------------------------------------------------- rides
days = sorted({day for pair in NIGHTS.values() for day in pair})
feeds = {prefix: load_feed(archive, prefix, days, log) for archive, prefix in FEEDS}
used = set()
for night, (evening, morning) in NIGHTS.items():
    rides = night_rides(feeds, evening, morning, log, night)
    known = rides.start.isin(stops.stop_id) & rides.end.isin(stops.stop_id)
    log("B3", f"{night}: rides from or to a stop with no position", len(rides), int(known.sum()),
        f"{int((~known).sum())} removed")
    rides = rides[known]
    pairs = rides.duplicated(["route", "start", "end", "leave", "arrive"]).sum()
    log("B4", f"{night}: identical rides (checked last, kept)", len(rides), len(rides),
        f"{int(pairs)} pairs: two vehicles in the same minute, different trips")
    rides.round({"leave": 3, "arrive": 3}).to_csv(OUT / f"rides_{night}.csv.gz", index=False,
                                                   compression={"method": "gzip", "mtime": 1})
    used |= set(rides.start) | set(rides.end)

stops = stops[stops.stop_id.isin(used)]
log("C1", "stops used by at least one ride", before, len(stops))
stops.round({"x": 1, "y": 1, "stop_lat": 6, "stop_lon": 6}).to_csv(OUT / "stops.csv", index=False)

# ---------------------------------------------------------------- neighbourhoods
nil = json.loads((RAW / "ds964_nil_wm.geojson").read_text())
shapes, names = [], []
for item in nil["features"]:
    outline = shape(item["geometry"])
    shapes.append(transform(to_metres, outline))
    names.append((item["properties"]["ID_NIL"], item["properties"]["NIL"]))
log("D1", "neighbourhoods (NIL)", len(names), len({n[0] for n in names}), "ids are unique")

# ---------------------------------------------------------------- homes: census blocks with residents
WHO = {"P1": "residents", "P18": "age_20_24", "P19": "age_25_29", "P20": "age_30_34", "P101": "employed",
       "ST1": "foreign", "PF1": "families", "NA1": "cars"}
people = pd.read_excel(RAW / "istat_Milano_2023_sezioni.xlsx", sheet_name=0, dtype={"SEZ21_ID": str})
people = people.rename(columns={"SEZ21_ID": "block"} | WHO)[["block", *WHO.values()]]
log("E1", "2023 residents: census blocks of Milan in the table", len(people), len(people), f"{people.residents.sum()} residents")
placeholder = people.block.str[-7:].str.startswith("888888")
log("E2", "placeholder block for people with no fixed address", len(people), int((~placeholder).sum()),
    f"{people.residents[placeholder].sum()} residents with no home on the map, set aside")
people = people[~placeholder]
log("E3", "blocks with at least one resident", len(people), int((people.residents > 0).sum()))
people = people[people.residents > 0].set_index("block")

with zipfile.ZipFile(RAW / "istat_R03_21.zip") as z:
    part = lambda ext: io.BytesIO(z.read(f"SHP/R03_21_WGS84.{ext}"))
    reader = shapefile.Reader(shp=part("shp"), shx=part("shx"), dbf=part("dbf"))
    fields = [f[0] for f in reader.fields[1:]]
    town, code = fields.index("PRO_COM"), fields.index("SEZ21_ID")
    region = milan = 0
    rows, tree = [], STRtree(shapes)
    for number, record in enumerate(reader.iterRecords()):
        region += 1
        if str(record[town]) != MILAN:
            continue
        milan += 1
        if str(record[code]) not in people.index:
            continue
        inside = shape(reader.shape(number).__geo_interface__).representative_point()
        hits = [i for i in tree.query(inside) if shapes[i].contains(inside)]
        near = hits[0] if hits else int(tree.nearest(inside))
        rows.append((str(record[code]), round(inside.x, 1), round(inside.y, 1), names[near][0], names[near][1], bool(hits)))
places = pd.DataFrame(rows, columns=["block", "x", "y", "nil_id", "nil", "inside_nil"]).set_index("block")
log("E4", "2021 shapes: Lombardy to Milan", region, milan)
homes = people.join(places, how="inner")
log("E5", "2023 residents joined to the 2021 shapes by block code", len(people), len(homes),
    f"{len(people) - len(homes)} without a shape")
log("E6", "blocks inside a neighbourhood", len(homes), int(homes.inside_nil.sum()),
    f"{int((~homes.inside_nil).sum())} on the border, given to the nearest one")
homes.reset_index().sort_values("block").to_csv(OUT / "homes.csv", index=False)
pd.DataFrame(counts).to_csv(OUT / "cleaning_counts.csv", index=False)
print("residents:", homes.residents.sum(), "| neighbourhoods with residents:", homes.nil_id.nunique())
