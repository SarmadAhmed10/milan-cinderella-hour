"""Step 4. From minutes per block to the small tables behind the charts.
The definitions (ON, dark spell, goes dark, Cinderella hour) are in night.py.

  data/processed/city_by_minute.csv              share of residents home within the hour, every minute
  data/processed/neighbourhoods.csv              one row for each neighbourhood
  data/processed/neighbourhood_share_tue / _sat  share home within the hour, every minute, every neighbourhood
  data/processed/blocks_at_times.csv             minutes home from every block at chosen times
  data/processed/who.csv                         who lives in the blocks that go dark
"""
import numpy as np
import pandas as pd

from night import HOUR, START, dark_spell, kind
from router import DATA, ORIGIN, clock

homes = pd.read_csv(DATA / "homes.csv")
people = homes.residents.values
stops = pd.read_csv(DATA / "stops.csv").set_index("stop_id")
centre = stops.loc[ORIGIN, ["x", "y"]].astype(float).values
minutes = {n: np.load(DATA / f"minutes_{n}.npz")["minutes"] for n in ("tue", "sat")}
departures = np.arange(START, START + len(minutes["tue"]))
at = lambda minute: int(minute - START)


def weighted_median(values, weights):
    order = np.argsort(values)
    return values[order][np.searchsorted(np.cumsum(weights[order]), weights.sum() / 2)]


SHORT = {3: "Giardini P.ta Venezia", 5: "Porta Vigentina", 6: "Porta Ticinese", 9: "Porta Garibaldi",
         10: "Stazione Centrale", 14: "Niguarda", 18: "Cimiano", 19: "Padova - Crescenzago", 20: "Loreto - NoLo",
         21: "Buenos Aires", 22: "Città Studi", 23: "Lambrate - Ortica", 24: "Parco Forlanini", 26: "XXII Marzo",
         27: "Porta Romana", 28: "Calvairate", 30: "Taliedo - Forlanini", 31: "Ponte Lambro", 33: "Rogoredo",
         35: "Corvetto", 42: "Chiesa Rossa", 44: "Conchetta", 45: "San Cristoforo", 58: "De Angeli",
         48: "Ronchetto sul Naviglio", 65: "Gallaratese", 72: "Certosa - Musocco", 71: "Villapizzone",
         76: "Quarto Oggiaro", 88: "Bosco in Città", 66: "QT8", 38: "Vigentino", 41: "Gratosoglio", 55: "Baggio"}


def short_name(number, full):
    if number in SHORT:
        return SHORT[number]
    first = full.split(" - ")[0].strip().title()
    return first.replace(" Delle ", " delle ").replace(" Dei ", " dei ").replace(" Di ", " di ")


# ---------------------------------------------------------------- the whole city, minute by minute
city = pd.DataFrame({"minute": departures, "clock": [clock(m) for m in departures]})
for night in minutes:
    city[night] = ((minutes[night] <= HOUR) @ people / people.sum()).round(5)
city.to_csv(DATA / "city_by_minute.csv", index=False)

# ---------------------------------------------------------------- neighbourhoods
rows, shares = [], {"tue": {}, "sat": {}}
for number, group in homes.groupby("nil_id"):
    index, w = group.index.values, group.residents.values
    x, y = np.average(group.x, weights=w), np.average(group.y, weights=w)
    row = dict(nil_id=number, neighbourhood=short_name(number, group.nil.iloc[0]), official_name=group.nil.iloc[0],
               residents=int(w.sum()), km_from_duomo=round(np.hypot(x - centre[0], y - centre[1]) / 1000, 2),
               bearing=round(np.degrees(np.arctan2(x - centre[0], y - centre[1])) % 360, 1))
    for night in minutes:
        table = minutes[night][:, index]
        share = (table <= HOUR) @ w / w.sum()
        shares[night][number] = share.round(4)
        length, off, on_again = dark_spell(share >= 0.5)
        what = kind(share)
        dark = what == "goes dark"
        row |= {f"{night}_kind": what, f"{night}_evening_share": round(share[:120].mean(), 3),
                f"{night}_dark_minutes": length,
                f"{night}_last": clock(off - 1) if dark else "",
                f"{night}_back": ("" if not dark else clock(on_again) if on_again else "after 06:00"),
                f"{night}_minutes_18": round(np.mean([weighted_median(r, w) for r in table[at(1080):at(1140)]]), 1),
                f"{night}_minutes_02": round(np.mean([weighted_median(r, w) for r in table[at(1560):at(1620)]]), 1)}
    rows.append(row)
hoods = pd.DataFrame(rows)
hoods.to_csv(DATA / "neighbourhoods.csv", index=False)
for night in shares:
    table = pd.DataFrame(shares[night])
    table.insert(0, "clock", [clock(m) for m in departures])
    table.to_csv(DATA / f"neighbourhood_share_{night}.csv", index=False)

# ---------------------------------------------------------------- blocks: minutes at chosen times, and their own spells
TIMES = [1080, 1470, 1485, 1500, 1515, 1530, 1545, 1560, 1590, 1620, 1650, 1680, 1710, 1740, 1770]
blocks = homes[["block", "residents", "x", "y", "nil_id"]].copy()
for night in minutes:
    for t in TIMES:
        value = minutes[night][at(t)]
        blocks[f"{night}_{clock(t).replace(':', '')}"] = np.where(np.isfinite(value), value, np.nan).round(1)
    on = minutes[night] <= HOUR
    blocks[f"{night}_kind"] = [kind(column.astype(float)) for column in on.T]
    blocks[f"{night}_dark_minutes"] = [dark_spell(column)[0] for column in on.T]
blocks.to_csv(DATA / "blocks_at_times.csv", index=False)

# ---------------------------------------------------------------- who lives where it goes dark
groups = {"whole city": blocks.residents > 0, "stays on, Tuesday": blocks.tue_kind == "stays on",
          "goes dark, Tuesday": blocks.tue_kind == "goes dark",
          "goes dark, Saturday": blocks.sat_kind == "goes dark",
          "saved on Saturday": (blocks.tue_kind == "goes dark") & (blocks.sat_kind == "stays on")}
who = []
for name, chosen in groups.items():
    h = homes[chosen]
    who.append(dict(group=name, blocks=len(h), residents=h.residents.sum(), part_of_city=h.residents.sum() / people.sum(),
                    age_20_34=h[["age_20_24", "age_25_29", "age_30_34"]].sum().sum() / h.residents.sum(),
                    foreign=h.foreign.sum() / h.residents.sum(), employed=h.employed.sum() / h.residents.sum(),
                    cars_per_100=100 * h.cars.sum() / h.residents.sum(), cars_per_100_families=100 * h.cars.sum() / h.families.sum()))
who = pd.DataFrame(who).round(4)
who.to_csv(DATA / "who.csv", index=False)

if __name__ == "__main__":
    print("share home within the hour, mean of the 60 minutes")
    for h in range(18, 30):
        piece = city[(city.minute >= h * 60) & (city.minute < h * 60 + 60)]
        print(f"  {h % 24:02d}:00  tue {piece.tue.mean():.3f} [{piece.tue.min():.3f} {piece.tue.max():.3f}]"
              f"   sat {piece.sat.mean():.3f} [{piece.sat.min():.3f} {piece.sat.max():.3f}]")
    for night in minutes:
        print(night, "neighbourhoods", hoods.groupby(f"{night}_kind").residents.agg(["size", "sum"]).to_dict("index"))
        print(night, "blocks        ", blocks.groupby(f"{night}_kind").residents.agg(["size", "sum"]).to_dict("index"))
    dark, still = hoods.tue_kind == "goes dark", hoods.sat_kind == "goes dark"
    print("saved on Saturday:", int((dark & (hoods.sat_kind == "stays on")).sum()), hoods[dark & (hoods.sat_kind == "stays on")].neighbourhood.tolist())
    print("dark on both:", int((dark & still).sum()), hoods[dark & still].neighbourhood.tolist())
    print("other changes:", hoods[(hoods.tue_kind != hoods.sat_kind) & ~(dark & (hoods.sat_kind == "stays on"))][["neighbourhood", "tue_kind", "sat_kind"]].values.tolist())
    print("out of reach on Tuesday:", hoods[hoods.tue_kind == "out of reach"][["neighbourhood", "residents"]].values.tolist())
    both = hoods[dark & still]
    print("spell longer on Saturday:", int((both.sat_dark_minutes > both.tue_dark_minutes).sum()), "of", len(both),
          "mean change", round((both.sat_dark_minutes - both.tue_dark_minutes).mean(), 1), "min")
    print("spells near one hour, Tuesday:", sorted(hoods.tue_dark_minutes)[-46:-32], " Saturday:", sorted(hoods.sat_dark_minutes)[-33:-20])
    mean = lambda c: (hoods[c].replace(np.inf, np.nan) * hoods.residents).sum() / hoods.residents[np.isfinite(hoods[c])].sum()
    print("typical minutes home: 18:00", round(mean("tue_minutes_18"), 1), " 02:00 Tuesday", round(mean("tue_minutes_02"), 1), " Saturday", round(mean("sat_minutes_02"), 1))
    print(who.to_string(index=False))
