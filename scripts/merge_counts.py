"""Exercise 6: the counts of the merges, before and after the corrections.  -> data/processed/merge_counts.json"""
import io, json, zipfile

import pandas as pd
import shapefile

from router import DATA, ROOT

RAW = ROOT / "data" / "raw"
people = pd.read_excel(RAW / "istat_Milano_2023_sezioni.xlsx", sheet_name=0, dtype={"SEZ21_ID": str})[["SEZ21_ID", "P1"]]
with zipfile.ZipFile(RAW / "istat_R03_21.zip") as z:
    table = shapefile.Reader(dbf=io.BytesIO(z.read("SHP/R03_21_WGS84.dbf")))
    f = [x[0] for x in table.fields[1:]]
    codes = [r[f.index("SEZ21_ID")] for r in table.iterRecords() if str(r[f.index("PRO_COM")]) == "15146"]
out = dict(residents_rows=len(people), shapes_rows=len(codes), type_in_shapes=type(codes[0]).__name__, example=str(codes[0]))
as_text = {str(c) for c in codes}
out["matched_first"] = int(people.SEZ21_ID.isin(set(codes)).sum())             # text against number: nothing matches
out["matched_after"] = int(people.SEZ21_ID.isin(as_text).sum())
out["shapes_without_residents"] = len(as_text - set(people.SEZ21_ID))
out["placeholder_shape_exists"] = "151468888888" in as_text

homes = pd.read_csv(DATA / "homes.csv")
census = homes.groupby(["nil_id", "nil"], as_index=False).residents.sum()
with zipfile.ZipFile(RAW / "ds27_residents_by_neighbourhood.zip") as z:
    register = pd.read_csv(z.open("ds27_pop_sto_quartiere.csv"), sep=";", usecols=["Anno", "IdNil", "Nil", "Residenti"])
register = register[register.Anno == 2023].groupby(["IdNil", "Nil"], as_index=False).Residenti.sum()
out |= dict(census_neighbourhoods=len(census), register_neighbourhoods=len(register),
            by_name_exact=int(census.nil.isin(register.Nil).sum()),
            by_name_capitals=int(census.nil.str.upper().str.strip().isin(register.Nil.str.upper().str.strip()).sum()),
            by_number=int(census.nil_id.isin(register.IdNil).sum()),
            only_in_register=sorted(set(register.IdNil) - set(census.nil_id)),
            names_that_differ=[[a, b] for a, b in census.merge(register, left_on="nil_id", right_on="IdNil")[["nil", "Nil"]].values if a.upper().strip() != b.upper().strip()][:12],
            duomo_census=int(census.residents[census.nil_id == 1].iloc[0]), duomo_register=int(register.Residenti[register.IdNil == 1].iloc[0]))
stops = pd.read_csv(DATA / "stops.csv")
out |= dict(city_stops=int((stops.kind == "city").sum()), train_stops=int((stops.kind == "train").sum()))
import numpy as np
a, b = stops[stops.kind == "city"][["x", "y"]].values, stops[stops.kind == "train"][["x", "y"]].values
near = np.sqrt(((b[:, None] - a[None]) ** 2).sum(-1)).min(1) * 1.3 <= 750
out["train_stops_with_city_stop"] = int(near.sum())
(DATA / "merge_counts.json").write_text(json.dumps(out, indent=1, ensure_ascii=False)), print(json.dumps(out, ensure_ascii=False))
