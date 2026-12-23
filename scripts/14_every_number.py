"""Step 14. Calculate every number of the report a second time and compare it with the printed PDF.

Nothing is imported from the other steps: this file starts from the raw files, from the rides and from the
minutes home of every block, and calculates again, with other code, what the report says. Each number is put
back into its sentence, and the sentence is searched in the text of the PDF. At the end the script lists the
numbers of the PDF that no sentence covers, so none is forgotten.

  report/every-number.md     page, sentence, where the number comes from, how to get it
"""
import datetime
import io
import json
import pathlib
import re
import sys
import zipfile

import numpy as np
import pandas as pd
import pypdfium2
import shapefile

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW, DATA = ROOT / "data/raw", ROOT / "data/processed"
PDF = ROOT / "report/milan-cinderella-hour.pdf"
squeeze = lambda s: re.sub(r"\s+", " ", s)
pages = [squeeze(p.get_textpage().get_text_range()) for p in pypdfium2.PdfDocument(PDF)]
md = lambda name: (ROOT / name).read_text(encoding="utf-8")

# ------------------------------------------------------------------ the raw files
gtfs, train = zipfile.ZipFile(RAW / "ds929_gtfs.zip"), zipfile.ZipFile(RAW / "trenord_gtfs.zip")
DAYS = {"20261215", "20261216", "20261219", "20261220"}


def stop_times(archive):
    """All the stop times, and those of the trips that run on the four dates."""
    dates = pd.read_csv(archive.open("calendar_dates.txt"), dtype=str)
    running = set(dates.service_id[dates.date.isin(DAYS) & (dates.exception_type == "1")])
    trips = pd.read_csv(archive.open("trips.txt"), dtype=str, usecols=["trip_id", "service_id"])
    wanted = set(trips.trip_id[trips.service_id.isin(running)])
    column = pd.read_csv(archive.open("stop_times.txt"), dtype=str, usecols=["trip_id"]).trip_id
    return len(column), int(column.isin(wanted).sum())


all_city, used_city = stop_times(gtfs)
all_train, used_train = stop_times(train)
info = pd.read_csv(gtfs.open("feed_info.txt"), dtype=str).iloc[0]
day = lambda text: datetime.datetime.strptime(text, "%Y%m%d").strftime("%-d %B %Y")
train_first = pd.read_csv(train.open("calendar_dates.txt"), dtype=str).date.min()
lines = {}
with gtfs.open("stop_times.txt") as f:
    for number, line in enumerate(f, 1):
        if number in (2660296, 2660321):
            lines[number] = line.decode().replace('"', "").split(",")
        if number > 2660321:
            break
census = pd.read_excel(RAW / "istat_Milano_2023_sezioni.xlsx", dtype={"SEZ21_ID": str})
nobody = census.SEZ21_ID.str.contains("8888888")
with zipfile.ZipFile(RAW / "istat_R03_21.zip") as z:
    table = shapefile.Reader(dbf=io.BytesIO(z.read("SHP/R03_21_WGS84.dbf")))
    town = [f[0] for f in table.fields[1:]].index("PRO_COM")
    towns = [str(r[town]) for r in table.iterRecords()]
nil = json.loads((RAW / "ds964_nil_wm.geojson").read_text())["features"]
register = pd.read_csv(zipfile.ZipFile(RAW / "ds27_residents_by_neighbourhood.zip").open("ds27_pop_sto_quartiere.csv"),
                       sep=";", usecols=["Anno", "IdNil", "Nil", "Residenti"])

# ------------------------------------------------------------------ minutes home, block by block
homes = pd.read_csv(DATA / "homes.csv", dtype={"block": str})
people = homes.residents.to_numpy(float)
MIN = {n: np.load(DATA / f"minutes_{n}.npz")["minutes"] for n in ("tue", "sat")}
now = lambda text: (int(text[:2]) + (24 if int(text[:2]) < 18 else 0)) * 60 + int(text[3:]) - 1080      # "00:56" -> its row
clock = lambda row: f"{(row + 1080) // 60 % 24:02d}:{(row + 1080) % 60:02d}"
SHARE = {n: np.array([people[row <= 60].sum() for row in MIN[n]]) / people.sum() * 100 for n in MIN}
hour = lambda n, h: SHARE[n][now(f"{h:02d}:00"):now(f"{h:02d}:00") + 60].mean()


def longest_dark(on):
    """The longest time without a break when the light is off, from 20:00: how long, first row off, first row on again."""
    text = "".join("1" if v else "0" for v in on[120:])
    runs = [(m.end() - m.start(), m.start() + 120, m.end() + 120) for m in re.finditer("0+", text)]
    return max(runs, key=lambda r: r[0]) if runs else (0, 0, 0)


stops = pd.read_csv(DATA / "stops.csv").set_index("stop_id")
xy, duomo = stops[["x", "y"]].to_numpy(), stops.loc["ATM:DUOMO M1", ["x", "y"]].to_numpy(float)
hoods = pd.read_csv(DATA / "neighbourhoods.csv", usecols=["nil_id", "neighbourhood"]).set_index("nil_id")          # only the short names
for number, group in homes.groupby("nil_id"):
    w, where = group.residents.to_numpy(float), group.index
    hoods.loc[number, "residents"] = w.sum()
    hoods.loc[number, "km"] = np.hypot(*((group[["x", "y"]].to_numpy() * w[:, None]).sum(axis=0) / w.sum() - duomo)) / 1000
    for n in MIN:
        block = MIN[n][:, where]
        part = np.array([w[row <= 60].sum() for row in block]) / w.sum()
        long, off, back = longest_dark(part >= 0.5)
        kind = "far" if part[:120].mean() < 0.5 else "dark" if long >= 60 else "on"
        hoods.loc[number, [f"{n}", f"{n}_long"]] = [kind, long]
        hoods.loc[number, [f"{n}_last", f"{n}_back"]] = [clock(off - 1), clock(back) if back < 721 else "after 06:00"] if kind == "dark" else ["", ""]
        for h in (18, 2):                                    # the typical trip: half of the residents need less, half need more
            middle = [np.sort(np.repeat(row, w.astype(int)))[(int(w.sum()) - 1) // 2] for row in block[now(f"{h:02d}:00"):][:60]]
            hoods.loc[number, f"{n}_{h}"] = np.mean(middle)
dark, far = hoods.tue == "dark", hoods.tue == "far"
saved, both = dark & (hoods.sat == "on"), dark & (hoods.sat == "dark")
typical = lambda c: np.average(hoods[c][np.isfinite(hoods[c])], weights=hoods.residents[np.isfinite(hoods[c])])
late = hoods[dark & (hoods.neighbourhood != "Roserio")]
first, last = late.tue_last.min(), late.tue_last.max()
names = lambda chosen: sorted(hoods.neighbourhood[chosen])
Q = homes[homes.nil_id == 76].residents.to_numpy(float)
qo = lambda text: Q[MIN["tue"][now(text), homes.index[homes.nil_id == 76]] <= 60].sum() / Q.sum() * 100
row_of = lambda name: hoods[hoods.neighbourhood == name].iloc[0]
BI, QO, RO = row_of("Bicocca"), row_of("Quarto Oggiaro"), row_of("Roserio")
blocks_dark = {n: np.array([(c[:120] <= 60).mean() >= .5 and longest_dark(c <= 60)[0] >= 60 for c in MIN[n].T]) for n in MIN}
W = {k: homes[m] for k, m in (("dark", blocks_dark["tue"]), ("on", np.array([(c[:120] <= 60).mean() >= .5 for c in MIN["tue"].T]) & ~blocks_dark["tue"]))}

# ------------------------------------------------------------------ stops, rides, walks
nearest = np.array([np.sqrt(((xy - h) ** 2).sum(axis=1).min()) for h in homes[["x", "y"]].to_numpy()])
no_stop = int(people[nearest * 1.3 / 75 > 10].sum())
metres = float(np.hypot(*(stops.loc["ATM:11491", ["x", "y"]].to_numpy(float) - duomo)))
walk = metres * 1.3 / 75
RIDES = {n: pd.read_csv(DATA / f"rides_{n}.csv.gz") for n in MIN}
at = lambda minute: f"{int(minute) // 60 % 24:02d}:{int(minute) % 60:02d}"
home = {t: MIN["tue"][now(t), homes.index[homes.block == "151460005202"][0]] for t in ("00:56", "00:57")}
arrives = lambda t: clock(int(round(now(t) + home[t])))


def ride(line, stop, leaves):
    """When does the tram that leaves `stop` at `leaves` reach via Grassi (stop 10472)?"""
    r = RIDES["tue"]
    trip = r[(r.route == "ATM:" + line) & (r.start == stop) & (r.leave.map(at) == leaves)].trip.iloc[0]
    return at(r[(r.trip == trip) & (r.end == "ATM:10472")].arrive.iloc[0])


metro = {n: r[r.route.str.fullmatch("ATM:M[1-5]") & r.start.str.contains("DUOMO")].leave for n, r in RIDES.items()}
runs = lambda n, line, a="02:00", b="04:30": int((RIDES[n].route.eq("ATM:B" + line) & RIDES[n].leave.between(now(a) + 1080, now(b) + 1080)).sum())
close = stops.index[np.hypot(*(xy - duomo).T) * 1.3 / 75 <= 10]
gaps = [set(np.diff(np.sort(g.leave)).round()) for n in RIDES for _, g in RIDES[n][RIDES[n].route.str.match("ATM:BN") & RIDES[n].start.isin(close)
        & RIDES[n].leave.between(now("01:50") + 1080, now("04:58") + 1080)].groupby(["route", "start", "end"]) if len(g) > 3]

# ------------------------------------------------------------------ tables of the checks, and the exercises
rules = pd.read_csv(DATA / "checks_b_other_rules.csv").set_index(["rule", "night"])
nights = pd.read_csv(DATA / "checks_c_all_nights.csv")
week = pd.read_csv(DATA / "checks_c_neighbourhoods_by_night.csv")
on_night = {d: set(week.nil_id[week[d] == "goes dark"]) for d in week.columns[3:]}
planner = pd.read_csv(DATA / "checks_a_second_planner.csv")
forgot = float(nights.residents_dark[nights.service_days == "evening only"].iloc[0]) * 100
yearly = register[register.Anno == 2023].groupby(["IdNil", "Nil"]).Residenti.sum().reset_index()
pair = homes.groupby(["nil_id", "nil"]).residents.sum().reset_index().merge(yearly, left_on="nil_id", right_on="IdNil")
same_name = int(homes.groupby("nil").residents.sum().index.isin(yearly.Nil).sum())
contrast = {(r["front"], r["back"]): r["ratio"] for r in json.loads(md("data/processed/contrast_webaim.json"))}
tests = [r for r in md("exercises/ex07-tool-tests.md").splitlines() if re.match(r"\| \d+ \|", r)]
atm = re.search(r"\*\*(\d+) of (\d+) times are the same", md("exercises/ex04-check-with-atm-website.md"))
questions = len([r for r in md("exercises/ex08-questions.md").splitlines() if r.startswith("| ")]) - 1
changed = md("exercises/ex11-accessibility-report.md").count("**After the check.** **Changed.**")
number_words = "zero one two three four five six seven eight nine ten eleven twelve thirteen".split()

n0, p0 = (lambda v: f"{int(round(v)):,}"), (lambda v: f"{v:.0f}%")
RES, BLO = n0(people.sum()), n0(len(homes))
CITY, HOOD, BLOCK = "city_by_minute.csv", "neighbourhoods.csv", "blocks_at_times.csv"
claims = []


def say(sentence, source, how, *true):
    """A sentence of the report with its numbers calculated again. `true`: other facts that must hold."""
    claims.append((squeeze(sentence), source, how, all(true)))


# ------------------------------------------------------------------ the sentences
say(f"Leave the Duomo at half past midnight and {p0(SHARE['tue'][now('00:30')])} of residents are home within the hour. Leave after two and it is {p0(hour('tue', 2))}.", CITY, "column `tue`: row 00:30; mean of the 60 rows from 02:00 to 02:59")
say(f"the homes of {RES} residents", "homes.csv", "sum of `residents`")
say(f"At most {re.search('HOUR, HALF = (.+?),', md('scripts/night.py')).group(1)} minutes from Piazza del Duomo to your door", "scripts/night.py", "the definitions")
say("Tuesday 15 and Saturday 19 December 2026. From Monday to Thursday the same neighbourhoods go dark, on Sunday almost the same; Friday is like Saturday", "checks_c_neighbourhoods_by_night.csv", "compare the columns of the seven nights",
    datetime.date(2026, 12, 15).weekday() == 1, datetime.date(2026, 12, 19).weekday() == 5, on_night["Monday"] == on_night["Tuesday"] == on_night["Wednesday"] == on_night["Thursday"], on_night["Friday"] == on_night["Saturday"], on_night["Sunday"] < on_night["Tuesday"])
say(f"(page {next(k for k, t in enumerate(pages, 1) if 'I tried to break the result' in t)})", "this PDF", "the page of the checks")
say(f"Two timetables, {BLO} census blocks, {len(nil)} neighbourhoods", "homes.csv", "count the rows; count the shapes in ds964")
say(f"version {info.feed_version})", "ds929_gtfs.zip", "`feed_info.txt`")
say(f"{int(info.feed_start_date[-2:])} to {day(info.surface_end_date)}", "ds929_gtfs.zip", "`feed_info.txt`: first and last day")
say(f"{all_city and n0(used_city)} of {n0(all_city)} stop times: 15, 16, 19 and 20 December", "ds929_gtfs.zip", "`stop_times.txt`: all the rows, and those of trips that run on the four dates")
say(f"from {day(train_first)}", "trenord_gtfs.zip", "`calendar_dates.txt`: first date")
say(f"{n0(used_train)} of {n0(all_train)} stop times, the same days", "trenord_gtfs.zip", "as above")
say(f"{BLO} of {n0(len(census))} blocks: {RES} of {n0(census.P1.sum())} residents", "istat_Milano_2023_sezioni.xlsx", "count the rows, sum of `P1`", int((census.P1[~nobody] > 0).sum()) == len(homes))
say(f"the {n0(towns.count('15146'))} blocks of Milan, of {n0(len(towns))}", "istat_R03_21.zip", "rows with `PRO_COM` = 15146")
say(f"all {len(nil)}; one, Parco Sempione, has no residents", "ds964, homes.csv", "neighbourhood 8 is not in homes.csv", set(range(1, 89)) - set(homes.nil_id) == {8})
say(f"Milan, {register.Anno.min()} to {register.Anno.max()}", "ds27", "first and last `Anno`")
say(f"{p0(forgot)} or {p0(people[blocks_dark['tue']].sum() / people.sum() * 100)}?", "checks_c_all_nights.csv", "row «evening only»; the second number is calculated from the minutes of each block")
say(f"With Tuesday's file alone, {p0(forgot)} of residents seem to live in the dark. With both dates it is {p0(people[blocks_dark['tue']].sum() / people.sum() * 100)}.", "checks_c_all_nights.csv", "the same")
say(f"has {n0(census.P1[nobody].sum())} residents and no homes", "istat_Milano_2023_sezioni.xlsx", "the row with code 151468888888")
say(f"{same_name} of {homes.nil_id.nunique()}", "homes.csv, ds27", "names written in the same way")
say(f"one match in {homes.nil_id.nunique()}", "homes.csv, ds27", "the same", same_name == 1)
say(f"Joined by number: {len(pair)} of {homes.nil_id.nunique()}", "homes.csv, ds27", "join on the number of the neighbourhood")
say(f"(correlation {pair.residents.corr(pair.Residenti):.3f}, typical difference {(pair.residents / pair.Residenti - 1).abs().median() * 100:.1f}%)", "homes.csv, ds27", "year 2023: correlation, and median of the differences")
say(f"by block code: {BLO} of {BLO} matched", "merge_counts.json", "see Exercise 6")
say(f"{no_stop} residents have no stop within a 10 minute walk", "homes.csv, stops.csv", "distance to the nearest stop × 1.3, at 4.5 km/h")
say("Six open files, downloaded with a script on 23 December 2026", "data/raw", "count the files", len([f for f in RAW.iterdir() if f.name != "checksums.csv" and not f.name.startswith(".")]) == 6)
say("Six charts, three tools", "this PDF", "pages with a chart; names after «Tool»", sum("Chart " in t and "Tool:" in t for t in pages) == 6, len({re.search(r"Tool: (\w+)", t).group(1) for t in pages if "Tool:" in t}) == 3)
say(f"{number_words[len(rules) // 2 - 1].capitalize()} other sets of rules", "checks_b_other_rules.csv", "count the rules, without mine")
say(f"One trip home, {len(MIN['tue']) * 2 * len(homes) / 1e6:.1f} million times", "minutes_tue.npz, minutes_sat.npz", "rows × columns × 2")
say(f"{len(MIN['tue'])} departures × 2 nights × {BLO} blocks = {len(MIN['tue']) * 2 * len(homes) / 1e6:.1f} million trips", "minutes_tue.npz, minutes_sat.npz", "rows × columns × 2")
planner_text = md("scripts/router.py")
constant = lambda name: re.search(rf"^{name} = ([\d.]+)", planner_text, re.M).group(1)
say(f"At {int(constant('SPEED')) / 1000:.1f} km/h, at most {constant('MAX_WALK')} minutes at a time. Streets are {constant('DETOUR')} times longer than the straight line", "scripts/router.py", "the rules at the top of the file")
say(f"At least {constant('CHANGE')} minutes before every ride", "scripts/router.py", "the same")
say(f"If the whole way takes {constant('WALK_HOME')} minutes or less", "scripts/router.py", "the same")
say(f"Quarto Oggiaro has {n0(QO.residents)} residents. Leave the Duomo at 00:56 and {p0(qo('00:56'))} of them would be home within the hour. Leave at 00:57 and it is {p0(qo('00:57'))}.", "neighbourhood_share_tue.csv", "column 76, rows 00:56 and 00:57")
say(f"{home['00:56']:.0f} minutes, home at {arrives('00:56')}", "minutes_tue.npz", "block 151460005202, departure 00:56")
say(f"{home['00:57']:.0f} minutes, home at {arrives('00:57')}", "minutes_tue.npz", "block 151460005202, departure 00:57")
say(f"tram 12, 01:00 to {ride('T12', 'ATM:11491', '01:00')}", "rides_tue.csv.gz", "line T12 from stop 11491 to stop 10472")
say(f"tram 1, 01:27 to {ride('T1', 'ATM:11558', '01:27')}", "rides_tue.csv.gz", "line T1 from stop 11558 (La Scala) to stop 10472")
say("lines 2,660,296 and 2,660,321", "ds929_gtfs.zip", "`stop_times.txt`: these two lines", lines[2660296][1] == "25:00:00" and lines[2660296][3] == "11491", lines[2660321][1] == "25:38:24" and lines[2660321][3] == "10472")
for k in (2660296, 2660321):
    say(f"{lines[k][0][-18:]}, {lines[k][1]}, stop {lines[k][3]}".replace(lines[k][0][-18:], "_" + "_".join(lines[k][0].split("_")[-3:])), "ds929_gtfs.zip", f"`stop_times.txt`, line {k:,}")
say(f"25:00 becomes minute {25 * 60} of the night. From the Duomo to stop 11491: {metres:.0f} metres in a straight line, a walk of {int(walk)} minutes and {(walk % 1) * 60:.0f} seconds", "stops.csv", "distance between the two stops × 1.3, at 4.5 km/h")
say(f"Block 151460005202: {home['00:56']:.0f} minutes leaving at 00:56, {home['00:57']:.0f} minutes leaving at 00:57 ({(walk - 3) * 60:.0f} seconds late for tram 12", "minutes_tue.npz", "the same block")
say(f"{qo('00:56'):.1f}% at 00:56, {qo('00:57'):.1f}% at 00:57", "neighbourhood_share_tue.csv", "column 76")
LABELS = {"as in the project": "As in the project", "walks up to 8 minutes": "Walks up to 8 minutes, not 10", "walks up to 15 minutes": "Walks up to 15 minutes", "limit 45 minutes": "Limit of 45 minutes, not 60",
          "limit 75 minutes": "Limit of 75 minutes", "1 minute before each ride": "1 minute before each ride, not 3", "5 minutes before each ride": "5 minutes before each ride",
          "ON when 2 residents in 3 are home": "Light on if 2 residents in 3 are home, not 1 in 2", "without neighbourhood buses (BdQ)": "Without the neighbourhood buses (BdQ)", "without trains": "Without trains"}
for rule, label in LABELS.items():
    a, b = rules.loc[(rule, "tue")], rules.loc[(rule, "sat")]
    say(f"{label} {a.neighbourhoods_dark:.0f} {b.neighbourhoods_dark:.0f} {a.residents_dark * 100:.0f}% {b.residents_dark * 100:.0f}%", "checks_b_other_rules.csv", f"the two rows «{rule}»")
tuesday = rules.xs("tue", level="night").neighbourhoods_dark
say(f"The number on Tuesday moves between {tuesday.min()} and {tuesday.max()}.", "checks_b_other_rules.csv", "smallest and largest")
say("In every case Saturday is better than Tuesday.", "checks_b_other_rules.csv", "compare the two nights", (rules.xs("sat", level="night").residents_dark < rules.xs("tue", level="night").residents_dark).all())
say(f"Tram 12 at via Orefici: {atm.group(1)} times of {atm.group(2)}", "exercises/ex04-check-with-atm-website.md", "count the times")
say(f"{n0(planner.stops_compared.sum())} arrival times compared, {planner.different.sum()} different", "checks_a_second_planner.csv", "sum of the two rows")
say(f"Monday, Wednesday and Thursday: the same {len(on_night['Tuesday'])} neighbourhoods as Tuesday. Sunday: {len(on_night['Sunday'] & on_night['Tuesday'])} of them. Friday: the same {len(on_night['Saturday'])} as Saturday", "checks_c_neighbourhoods_by_night.csv", "compare the columns")
say(f"at most {hoods.tue_long[hoods.tue == 'on'].max():.0f} minutes for the neighbourhoods that stay on, and at least {hoods.tue_long[dark].min():.0f} for the others", HOOD, "column `tue_dark_minutes`")
say(f"fall from {p0(SHARE['tue'][now('00:30')])} at 00:30 to a mean of {p0(hour('tue', 2))} between 02:00 and 02:59. The lowest minute is {clock(int(SHARE['tue'].argmin()))}: {p0(SHARE['tue'].min())}. On Saturday the mean is {p0(hour('sat', 2))}.", CITY, "columns `tue` and `sat`")
say(f"{p0(SHARE['tue'][now('00:30')])} at 00:30, {p0(hour('tue', 2))} after two", CITY, "the same")
say(f"{dark.sum()} neighbourhoods of {len(nil)} go dark on a Tuesday", HOOD, "rows with `tue_kind` = goes dark")
enders = names(dark & (hoods.tue_last == last))
say(f"The first Cinderella hour after midnight is {late.neighbourhood[late.tue_last == first].iloc[0]} at {first}; the last are {', '.join(enders[:-1])} and {enders[-1]} at {last}. {n0(people[blocks_dark['tue']].sum())} residents, one in three, live in a block that goes dark.", f"{HOOD}, {BLOCK}", "column `tue_last`; blocks with `tue_kind` = goes dark")
say(f"In Quarto Oggiaro ({n0(QO.residents)} residents) {p0(qo('00:56'))} would be home within the hour leaving at 00:56, nobody leaving at 00:57.", "neighbourhood_share_tue.csv", "column 76", qo("00:57") == 0)
say(f"Saturday saves {saved.sum()} neighbourhoods and leaves {both.sum()}", HOOD, "`tue_kind` and `sat_kind`")
longer = both & (hoods.sat_long > hoods.tue_long)
say(f"{n0(hoods.residents[saved].sum())} people live in the {saved.sum()} that stay lit on Saturday. In {longer.sum()} of the other {both.sum()}, the dark is longer on Saturday than on Tuesday, mostly because Sunday's first buses leave later.", HOOD, "sum of `residents`; `sat_dark_minutes` larger than `tue_dark_minutes`",
    np.mean([now(a) - now(b) for a, b in zip(hoods.sat_back[longer].replace("after 06:00", "06:01"), hoods.tue_back[longer])]) > 5 * abs(np.mean([now(a) - now(b) for a, b in zip(hoods.tue_last[longer], hoods.sat_last[longer])])))
T18, T02, S02 = typical("tue_18"), typical("tue_2"), typical("sat_2")
say(f"{T18:.0f} minutes become {T02:.0f}", HOOD, "columns `tue_minutes_18` and `tue_minutes_02`, mean weighted by residents")
say(f"The typical trip home takes {T18:.0f} minutes at 18:00 and {T02:.0f} at 02:00 on a Tuesday, {T02 / T18:.1f} times as long. On Saturday: {S02:.0f}.", HOOD, "the same, and `sat_minutes_02`")
percent = lambda k, c: W[k][c].sum() / W[k].residents.sum() * 100
cars = lambda k: W[k].cars.sum() / W[k].families.sum() * 100
say(f"(foreign residents: {percent('dark', 'foreign'):.0f}% against {percent('on', 'foreign'):.0f}%). What changes is cars: {cars('dark'):.0f} for every 100 families in the dark blocks, {cars('on'):.0f} in the others.", "who.csv", "rows «goes dark, Tuesday» and «stays on, Tuesday»", abs(percent("dark", "employed") - percent("on", "employed")) < 2)
say(f"Bicocca goes dark on both nights: on a Tuesday after {BI.tue_last}, until {BI.tue_back}; on a Saturday after {BI.sat_last}, until {BI.sat_back}.", HOOD, "row Bicocca")
say("after two, each night line leaves the Duomo every half hour", "rides_tue.csv.gz, rides_sat.csv.gz", "lines BN…: time between two departures, from 01:50 to 04:58", all(g == {30.0} for g in gaps), len(gaps) > 5)
say(f"Between 02:00 and 02:59 the mean is {p0(hour('tue', 2))} on Tuesday (thick line) and {p0(hour('sat', 2))} on Saturday (thin line).", CITY, "mean of the 60 rows")
say(f"Until half past midnight, {min(SHARE['tue'][:now('00:30') + 1].min(), SHARE['sat'][:now('00:30') + 1].min()):.0f} residents in 100 are home within the hour", CITY, "smallest value from 18:00 to 00:30")
say("Until 00:30 the night looks like the day", CITY, "the same", SHARE["tue"][:now("00:30") + 1].min() > 97.5)
say(f"the metro: {at(metro['tue'][metro['tue'] > 1620].min())}, on Sunday {at(metro['sat'][metro['sat'] > 1620].min())}", "rides_tue.csv.gz, rides_sat.csv.gz", "lines M1 to M5 from the stops DUOMO: first departure after 03:00")
say(f"{at(metro['tue'][metro['tue'] < 1620].max())}, the last metro leaves the Duomo", "rides_tue.csv.gz", "the same, last departure before 03:00", metro["tue"][metro["tue"] < 1620].max() == metro["sat"][metro["sat"] < 1620].max())
say(" ".join(f"{p0(hour('tue', h))} {h:02d}:00-{h:02d}:59" for h in range(6)) + " " + " ".join(p0(hour("sat", h)) for h in range(6)), CITY, "mean of each hour: first Tuesday, then Saturday")
say(f"{len(nil)} neighbourhoods, 88 piano keys: on a Tuesday night, {dark.sum()} fall silent", HOOD, "rows with `tue_kind` = goes dark")
say(f"Low notes: {hoods.km.max():.0f} km from the Duomo", HOOD, "largest `km_from_duomo`")
say(f"The pumpkin arrives between {first} and {last}", HOOD, "column `tue_last`")
early = (late.tue_last < "01:00").sum()
then = sorted(late.tue_last)[::-1][3]
say(f"For one neighbourhood in three it happens before one o'clock. Most of the others follow by {then}.", HOOD, f"`tue_last`: {early} of {len(late)} before 01:00, then {((late.tue_last > '01:00') & (late.tue_last <= then)).sum()}", 0.3 < early / len(late) < 0.37)
say(f"Bicocca, home of our campus, is at {BI.tue_last}.", HOOD, "row Bicocca")
say(f"Roserio ({RO.residents:.0f} residents) goes dark at {RO.tue_last}", HOOD, "row Roserio")
say(f"Saturday's night buses save {saved.sum()} neighbourhoods. The other {both.sum()} stay dark.", HOOD, "`tue_kind` and `sat_kind`")
say(f"Saved on Saturday: {saved.sum()} neighbourhoods", HOOD, "the same")
say(f"In the dark on both nights: {both.sum()} neighbourhoods", HOOD, "the same")
say("on Saturday more lines run all night, like the 57 to Quarto Oggiaro and the N15 to Gratosoglio", "rides_tue.csv.gz, rides_sat.csv.gz", "lines B57 and BN15 between 02:00 and 04:30", runs("tue", "57") == runs("tue", "N15") == 0, runs("sat", "57") > 50, runs("sat", "N15") > 50)
say(f"in {longer.sum()} neighbourhoods of {both.sum()} the dark even lasts longer", HOOD, "`sat_dark_minutes` larger than `tue_dark_minutes`")
for chosen in (saved, both):                                    # the names, the residents and the times written on chart 5
    t = hoods[chosen].assign(order=[now(v) for v in hoods.tue_last[chosen]]).sort_values(["order", "neighbourhood"])
    say(" ".join(f"{v} (from {RO.tue_last})" if v == "Roserio" else v for v in t.neighbourhood) + " " + " ".join(f"{round(r / 1000)}k" if r >= 1000 else "<1k" for r in t.residents) + " " + " ".join(t.tue_last[t.neighbourhood != "Roserio"]), HOOD, f"the {len(t)} names, residents and times of chart 5")
inside = lambda c: int((hoods[c][~far] <= 60).sum())
say(f"At 18:00, {inside('tue_18')} neighbourhoods are less than an hour from the Duomo; at 02:00 on a Tuesday, {inside('tue_2')}. The others fly out to two, three, almost four hours", HOOD, "columns `tue_minutes_18` and `tue_minutes_02`", 225 < hoods.tue_2[~far].max() < 240)
say(f"The typical trip grows from {T18:.0f} to {T02:.0f} minutes.", HOOD, "mean weighted by residents")
say(f"{number_words[far.sum()].capitalize()} neighbourhoods that are far even in the evening are not drawn", HOOD, "`tue_kind` = out of reach")
say(f"Until {QO.tue_last} in Quarto Oggiaro, until {BI.tue_last} in Bicocca, all night in Porta Romana", HOOD, "column `tue_last`", row_of("Porta Romana").tue == "on", row_of("Porta Romana").tue_long == 0)
say(f"in {(hoods.tue == 'on').sum()} neighbourhoods the way home never closes for long. In {dark.sum()} it closes: in tiny Roserio at {RO.tue_last}, in all the others between {first} ({late.neighbourhood[late.tue_last == first].iloc[0]}) and {last} ({', '.join(enders[:-1])} and {enders[-1]}). {number_words[far.sum()].capitalize()} are more than an hour away even in the evening", HOOD, "columns `tue_kind` and `tue_last`")
say(f"At 00:30 almost nobody: {p0(SHARE['tue'][now('00:30')])} would be home within the hour. Between 02:00 and 02:59 it is {p0(hour('tue', 2))} on a Tuesday and {p0(hour('sat', 2))} on a Saturday.", CITY, "columns `tue` and `sat`")
say("returns to normal after 05:00", CITY, "column `tue`: above 90% from 05:06", SHARE["tue"][now("05:06"):].min() > 90)
say(f"It saves {saved.sum()}, home to {n0(hoods.residents[saved].sum())} people, among them Quarto Oggiaro, Villapizzone, Niguarda and Gratosoglio. It leaves {both.sum()} in the dark, home to {n0(hoods.residents[both].sum())}, among them Baggio, Adriano, Barona and Bicocca.", HOOD, "`tue_kind`, `sat_kind`, sum of `residents`",
    {"Quarto Oggiaro", "Villapizzone", "Niguarda", "Gratosoglio"} <= set(names(saved)), {"Baggio", "Adriano", "Barona", "Bicocca"} <= set(names(both)))
say(f"the typical trip home grows from {T18:.0f} minutes at 18:00 to {T02:.0f} at 02:00 on a Tuesday, and to {S02:.0f} on a Saturday.", HOOD, "mean weighted by residents")
say(f"If people walk for 15 minutes and not 10, the dark neighbourhoods on Tuesday are {rules.loc[('walks up to 15 minutes', 'tue')].neighbourhoods_dark:.0f} and not {dark.sum()}.", "checks_b_other_rules.csv", "row «walks up to 15 minutes»")
say(f"The table of the {both.sum()} neighbourhoods", HOOD, "dark on both nights")
say(f"the {n0(census.P1[nobody].sum())} people with no address", "istat_Milano_2023_sezioni.xlsx", "the row with code 151468888888")
merge = json.loads(md("data/processed/merge_counts.json"))
say(f"from {merge['matched_first']} to {n0(merge['matched_after'])} matches, from {same_name} to {len(pair)}, and by distance", "merge_counts.json", "see Exercise 6")
say(f"{len(tests)} tests with four tools; {sum('**Dropped.**' in r for r in tests)} dropped", "exercises/ex07-tool-tests.md", "count the rows")
say(f"{number_words[questions].capitalize()} changes, from «last ride»", "exercises/ex08-questions.md", "count the rows")
say(f"of the six charts; {number_words[changed]} charts changed", "exercises/ex11-accessibility-report.md", "blocks that start with «Changed»")
say(f"Reading only one date gave {p0(forgot)} of residents in the dark: corrected to {p0(people[blocks_dark['tue']].sum() / people.sum() * 100)}", "checks_c_all_nights.csv", "row «evening only», and Tuesday")
say(f"compared {n0(planner.stops_compared.sum())} arrivals: {planner.different.sum()} different", "checks_a_second_planner.csv", "sum of the two rows")
say(f"{len(tests)} tests made by Claude", "exercises/ex07-tool-tests.md", "count the rows")
say(f"{number_words[sum('**Dropped.**' in r for r in tests)].capitalize()} versions dropped", "exercises/ex07-tool-tests.md", "rows with «Dropped»")
say(f"WebAIM gave {contrast[('#f0762b', '#5a9cf2')]} to 1 between my two colours", "contrast_webaim.json", "#f0762b against #5a9cf2")

# ------------------------------------------------------------------ compare with the printed text
flat = [t.replace("La mbrate", "Lambrate").replace("La mbro", "Lambro") for t in pages]
left, table, wrong = list(flat), [], []
for sentence, source, how, true in claims:
    found = [k for k, t in enumerate(flat) if sentence in t]
    if not found or not true:
        wrong.append((sentence, "not in the PDF" if not found else "another fact of the sentence is not true"))
        continue
    for k in found:
        left[k] = left[k].replace(sentence, " … ")
    table.append((found[0] + 1, sentence, source, how))
print(len(table), "sentences with their numbers: calculated again and found in the PDF. Problems:", len(wrong))
for sentence, why in wrong:
    print("  PROBLEM", why, "→", sentence)
KNOWN = (r"CC BY 4\.0|Attribution 4\.0|License 1\.1|IODL 2\.0|2026/27|\d+ (?:December|Dec) 20\d\d|Milan's Cinderella hour \d+$|ds\d+|3z4k-mxz9|Python 3\.9\.6|pandas 2\.3\.3|NumPy 2\.0\.2|Shapely 2\.0\.7|pyproj 3\.6\.1|"
         r"Matplotlib 3\.9\.4|ggplot2 4\.0\.3|R 4\.6\.1|RAWGraphs 2\.1\.0|Opus 5\.6|\bQ[1-4]\b|[Cc]harts? \d(?: and \d)?|section \d|^\d · |\d\d_\w+\.py|ex\d\d-[\w-]+\.\w+|page \d+|SarmadAhmed10|Exercises? \d+(?: and \d+)?|\d\d:\d\d")
print("\nNumbers of the PDF that no sentence covers (to read by eye):")
for k, t in enumerate(left, 1):
    rest = re.findall(r".{0,34}(?<![\w.])\d[\d,.]*%?.{0,24}", re.sub(KNOWN, "·", t))
    if rest:
        print(f"  page {k}:", " | ".join(r.strip() for r in rest))

link = lambda s: ", ".join(f"[`{x}`](../data/processed/{x})" if (DATA / x).exists() else f"[`{x}`](../data/raw/{x})" if (RAW / x).exists() else f"[`{x}`](../{x})" if (ROOT / x).exists() else x for x in s.split(", "))
out = ["# Every number of the report, calculated a second time", "",
       f"{len(table)} sentences of [the report](milan-cinderella-hour.pdf). [`14_every_number.py`](../scripts/14_every_number.py) calculates their numbers again from the data, with code that shares nothing with the other steps, "
       "writes the sentence and searches it in the text of the PDF. All of them are there, word for word. The tables of the checks (other rules, other nights, second planner) are read, not calculated again.", "",
       "Use it to follow any number back to its file. Dates, versions and names of lines are not in the list.", "", "| Page | What the report says | File | How to find the number |", "|---|---|---|---|"]
out += [f"| {p} | {s.replace('|', '/')} | {link(f)} | {h} |" for p, s, f, h in sorted(table, key=lambda r: r[0])]
(ROOT / "report/every-number.md").write_text("\n".join(out) + "\n", encoding="utf-8")
sys.exit(1 if wrong else 0)
