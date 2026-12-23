"""Step 9. Every number written in the report, computed once and stored in data/processed/facts.json.

The report (step 11) reads this file. Step 14 calculates every number of the report a second time,
with other code, and compares.
"""
import json

import numpy as np
import pandas as pd

from night import HOUR, START, dark_spell
from router import DATA, City, clock

city = pd.read_csv(DATA / "city_by_minute.csv").set_index("clock")
hoods = pd.read_csv(DATA / "neighbourhoods.csv")
blocks = pd.read_csv(DATA / "blocks_at_times.csv")
who = pd.read_csv(DATA / "who.csv").set_index("group")
rules = pd.read_csv(DATA / "checks_b_other_rules.csv")
nights = pd.read_csv(DATA / "checks_c_all_nights.csv")
planner = pd.read_csv(DATA / "checks_a_second_planner.csv")
register = pd.read_csv(DATA / "checks_f_census_register.csv")
steps = pd.read_csv(DATA / "cleaning_counts.csv")
people = blocks.residents.sum()
F = {"residents": int(people), "blocks": len(blocks)}

for night in ("tue", "sat"):
    line = city[night]
    F[f"{night}_0030"] = round(100 * line["00:30"], 1)
    for hour in range(24, 30):
        F[f"{night}_hour_{hour % 24:02d}"] = round(100 * line[(city.minute >= hour * 60) & (city.minute < hour * 60 + 60)].mean(), 1)
    F[f"{night}_low"], F[f"{night}_low_at"] = round(100 * line.min(), 1), line.idxmin()
    kinds = hoods[f"{night}_kind"].value_counts()
    F[f"{night}_dark"], F[f"{night}_on"], F[f"{night}_far"] = (int(kinds[k]) for k in ("goes dark", "stays on", "out of reach"))
    dark = blocks[f"{night}_kind"] == "goes dark"
    F[f"{night}_dark_residents"] = int(blocks.residents[dark].sum())
    F[f"{night}_dark_share"] = round(100 * blocks.residents[dark].sum() / people, 1)
dark, saved = hoods.tue_kind == "goes dark", (hoods.tue_kind == "goes dark") & (hoods.sat_kind == "stays on")
both = hoods[dark & (hoods.sat_kind == "goes dark")]
F |= dict(saved=int(saved.sum()), saved_residents=int(hoods.residents[saved].sum()), both=len(both), both_residents=int(both.residents.sum()),
          longer_on_saturday=int((both.sat_dark_minutes > both.tue_dark_minutes).sum()),
          mean_extra=round(float((both.sat_dark_minutes - both.tue_dark_minutes).mean()), 0),
          longest_break_on=int(hoods.tue_dark_minutes[hoods.tue_kind == "stays on"].max()),
          longest_break_on_sat=int(hoods.sat_dark_minutes[hoods.sat_kind == "stays on"].max()),
          shortest_spell=int(hoods.tue_dark_minutes[dark].min()), shortest_spell_sat=int(both.sat_dark_minutes.min()))
for column, key in (("tue_minutes_18", "typical_18"), ("tue_minutes_02", "typical_02"), ("sat_minutes_02", "typical_02_sat")):
    good = np.isfinite(hoods[column])
    F[key] = round(float((hoods[column] * hoods.residents)[good].sum() / hoods.residents[good].sum()), 1)
    F[key + "_inside"] = int((hoods[column] <= HOUR).sum())
F["times_bigger"] = round(F["typical_02"] / F["typical_18"], 1)
times = hoods[dark].tue_last
late = times[times.str[:2].astype(int) < 12].sort_values()
F |= dict(first_hour=late.iloc[0], first_name=hoods.neighbourhood[late.index[0]], last_hour=late.iloc[-1],
          last_names=sorted(hoods.neighbourhood[late.index[late == late.iloc[-1]]]), median_hour=late.iloc[len(late) // 2],
          before_one=int((late <= "01:00").sum()), between=int(((late > "01:00") & (late <= "01:48")).sum()))
for name in ("Bicocca", "Quarto Oggiaro", "Adriano", "Baggio"):
    row = hoods[hoods.neighbourhood == name].iloc[0]
    F[name] = {k: row[k] if isinstance(row[k], str) else int(row[k]) for k in ("residents", "tue_last", "tue_back", "tue_dark_minutes", "sat_last", "sat_back") if isinstance(row[k], str) or np.isfinite(row[k])}
share = pd.read_csv(DATA / "neighbourhood_share_tue.csv").set_index("clock")["76"]
F["qo_0056"], F["qo_0057"] = round(100 * share["00:56"], 1), round(100 * share["00:57"], 1)
for g, key in (("goes dark, Tuesday", "dark"), ("stays on, Tuesday", "lit")):
    F[f"who_{key}"] = {k: round(float(who.loc[g, k]) * (1 if "cars" in k else 100), 1) for k in ("age_20_34", "foreign", "employed", "cars_per_100_families")}
F["rules"] = {r.rule: {} for r in rules.itertuples()}
for r in rules.itertuples():
    F["rules"][r.rule][r.night] = [int(r.neighbourhoods_dark), round(100 * r.residents_dark, 1)]
F["rule_range_tue"] = [int(rules[rules.night == "tue"].neighbourhoods_dark.min()), int(rules[rules.night == "tue"].neighbourhoods_dark.max())]
F["nights"] = {r.night + ("" if r.service_days.startswith("evening and") else ", one day only"): [int(r.neighbourhoods_dark), round(100 * r.residents_dark, 1)] for r in nights.itertuples()}
F["compared"], F["different"] = int(planner.stops_compared.sum()), int(planner.different.sum())
F["register_correlation"] = round(float(register.census_2023.corr(register.register_2023)), 3)
F["register_median_difference"] = round(100 * float(register.difference_2023.abs().median()), 1)
F["placeholder"] = int(steps.note[steps.step == "E2"].iloc[0].split()[0])
F["trips_computed"] = 2 * 721 * len(blocks)
(DATA / "facts.json").write_text(json.dumps(F, indent=1, ensure_ascii=False), encoding="utf-8")
print(json.dumps(F, ensure_ascii=False, indent=None))
