"""Step 5. Can we trust the result? Six checks, each one written to data/processed/checks_*.csv
To run only check C:  python 05_checks.py C

  A  a second, different trip planner must give the same minutes
  B  other rules (walks, changes, limit, lines) must not change the story
  C  all seven nights of the week: is Tuesday a normal weeknight, and Saturday a normal weekend night?
     (checks_c_neighbourhoods_by_night.csv says which neighbourhoods go dark on each night)
  D  the midnight trap: what happens if we forget that a night has two service days
  E  rides that are too fast to be true (wrong stop positions or wrong times)
  F  the census against the city register, neighbourhood by neighbourhood (same day: 31 December 2023)
"""
import heapq
import io
import random
import sys
import zipfile
from collections import defaultdict
from multiprocessing import Pool

import numpy as np
import pandas as pd

from night import HALF, HOUR, START, STOP, kind
from router import DATA, NEVER, City
from timetable import FEEDS, RAW, load_feed, night_rides

homes = pd.read_csv(DATA / "homes.csv")
people = homes.residents.values
departures = np.arange(START, STOP + 1)
groups = [(g.index.values, g.residents.values) for _, g in homes.groupby("nil_id")]


def summary(city, limit=HOUR, half=HALF):
    """The three numbers the story rests on, for one night, with the definitions of night.py."""
    on = np.array([city.minutes_home(int(m), limit) <= limit for m in departures])
    neighbourhoods = [kind(on[:, index] @ w / w.sum(), half) for index, w in groups]
    blocks = np.array([kind(column.astype(float)) == "goes dark" for column in on.T])
    two = (departures >= 26 * 60) & (departures < 27 * 60)
    return dict(kinds=neighbourhoods, neighbourhoods_dark=neighbourhoods.count("goes dark"),
                residents_dark=round(people[blocks].sum() / people.sum(), 3),
                home_within_hour_02h=round((on[two] @ people / people.sum()).mean(), 3))


# ---------------------------------------------------------------- A
def second_planner(city, minute, horizon=360):
    """Dijkstra's method: always open the earliest moment first. Nothing in common with router.scan."""
    if not hasattr(city, "board"):
        city.board, city.next_ride = defaultdict(list), {}
        previous = {}
        for r in range(len(city.leave)):                      # rides are sorted by time, so by trip too
            city.board[city.start[r]].append((city.leave[r], r))
        order = sorted(range(len(city.leave)), key=lambda r: (city.trip[r], city.leave[r], city.arrive[r]))
        for r in order:
            before = previous.get(city.trip[r])
            if before is not None:
                city.next_ride[before] = r
            previous[city.trip[r]] = r
    drop, ready, taken = {}, {}, set()
    queue = [(minute + wait, 0, stop) for stop, wait in city.near[city.origin]]
    heapq.heapify(queue)
    while queue:
        now, what, item = heapq.heappop(queue)
        if what == 0:                                          # standing at a stop
            if item in ready:
                continue
            ready[item] = now
            for leave, r in city.board[item]:
                if leave >= now and leave <= minute + horizon and r not in taken:
                    heapq.heappush(queue, (city.arrive[r], 1, r))
        elif item not in taken:                                # sitting in a vehicle at the end of ride `item`
            taken.add(item)
            here = city.end[item]
            if here not in drop:
                drop[here] = now
                for stop, wait in city.near[here]:
                    if stop not in ready:
                        heapq.heappush(queue, (now + wait, 0, stop))
            follow = city.next_ride.get(item)
            if follow is not None and city.leave[follow] <= minute + horizon:
                heapq.heappush(queue, (city.arrive[follow], 1, follow))
    return drop


def check_a(night):
    city, rng = City(night), random.Random(1)
    compared = different = 0
    for minute in rng.sample(range(18 * 60, 30 * 60), 12):
        first, second = city.scan(minute), second_planner(city, minute)
        for stop, time in enumerate(first):
            other = second.get(stop, NEVER)
            compared += 1
            different += abs(time - other) > 0.01
    return dict(night=night, departures=12, stops_compared=compared, different=different)


# ---------------------------------------------------------------- B
RULES = {"as in the project": {}, "limit 45 minutes": dict(limit=45), "limit 75 minutes": dict(limit=75),
         "walks up to 8 minutes": dict(max_walk=8), "walks up to 15 minutes": dict(max_walk=15),
         "1 minute before each ride": dict(change=1), "5 minutes before each ride": dict(change=5),
         "without neighbourhood buses (BdQ)": dict(without=("ATM:BQ",)), "without trains": dict(without=("TN:",)),
         "ON when 2 residents in 3 are home": dict(half=2 / 3)}


def check_b(job):
    name, night = job
    rule = dict(RULES[name])
    limit, half = rule.pop("limit", HOUR), rule.pop("half", HALF)
    return dict(rule=name, night=night) | summary(City(night, **rule), limit, half)


# ---------------------------------------------------------------- C and D
WEEK = {"Sunday": ("20261213", "20261214"), "Monday": ("20261214", "20261215"), "Tuesday": ("20261215", "20261216"),
        "Wednesday": ("20261216", "20261217"), "Thursday": ("20261217", "20261218"), "Friday": ("20261218", "20261219"),
        "Saturday": ("20261219", "20261220")}


def city_from(rides):
    """A City built on rides that are not saved as a file."""
    text = io.StringIO()
    rides.to_csv(text, index=False)
    original = pd.read_csv
    pd.read_csv = lambda source, **k: original(io.StringIO(text.getvalue())) if "rides_" in str(source) else original(source, **k)
    try:
        return City("other")
    finally:
        pd.read_csv = original


def check_c(job):
    name, evening, morning, forget = job
    feeds = {p: load_feed(a, p, [evening, morning]) for a, p in FEEDS}
    rides = night_rides(feeds, evening, "19000101" if forget else morning)
    known = set(pd.read_csv(DATA / "stops.csv").stop_id)
    city = city_from(rides[rides.start.isin(known) & rides.end.isin(known)])
    return dict(night=name, service_days="evening only" if forget else "evening and next morning") | summary(city)


if __name__ == "__main__":
    jobs_b = [(name, night) for name in RULES for night in ("tue", "sat")]
    jobs_c = [(n, e, m, False) for n, (e, m) in WEEK.items()] + [("Tuesday", *WEEK["Tuesday"], True)]

    def save_c(c):
        by_night = pd.DataFrame({r.night: r.kinds for r in c.itertuples() if r.service_days != "evening only"},
                                index=pd.Index(sorted(homes.nil_id.unique()), name="nil_id"))
        names = pd.read_csv(DATA / "neighbourhoods.csv").set_index("nil_id")[["neighbourhood", "residents"]]
        names.join(by_night).to_csv(DATA / "checks_c_neighbourhoods_by_night.csv")
        c.drop(columns="kinds").to_csv(DATA / "checks_c_all_nights.csv", index=False)

    if sys.argv[1:] == ["C"]:
        with Pool(8) as pool:
            save_c(pd.DataFrame(pool.map(check_c, jobs_c, 1)))
        sys.exit()
    with Pool(8) as pool:
        a, b, c = pool.map_async(check_a, ["tue", "sat"]), pool.map_async(check_b, jobs_b, 1), pool.map_async(check_c, jobs_c, 1)
        a, b, c = pd.DataFrame(a.get()), pd.DataFrame(b.get()), pd.DataFrame(c.get())

    # E: straight line speed between two stops, only rides longer than one minute
    stops = pd.read_csv(DATA / "stops.csv").set_index("stop_id")
    rides = pd.read_csv(DATA / "rides_tue.csv.gz")
    metres = np.hypot(stops.x.reindex(rides.end).values - stops.x.reindex(rides.start).values,
                      stops.y.reindex(rides.end).values - stops.y.reindex(rides.start).values)
    took = rides.arrive - rides.leave
    speed = metres / 1000 / (took.clip(lower=0.5) / 60)
    mode = np.where(rides.route.str.startswith("TN:"), "train", np.where(rides.route.str.match("ATM:M[1-5]"), "metro", "bus or tram"))
    e = pd.DataFrame(dict(mode=mode, speed=speed)).groupby("mode").speed.describe(percentiles=[.5, .99]).round(1)
    limit = {"train": 160, "metro": 90, "bus or tram": 80}
    fast = rides[speed.values > pd.Series(mode).map(limit).values]

    # F: census of 31 December 2023 against the register of residents of the city
    with zipfile.ZipFile(RAW / "ds27_residents_by_neighbourhood.zip") as z:
        register = pd.read_csv(z.open("ds27_pop_sto_quartiere.csv"), sep=";", usecols=["Anno", "IdNil", "Nil", "Residenti"])
    register = register[register.Anno.isin([2023, 2025])].pivot_table(index="IdNil", columns="Anno", values="Residenti", aggfunc="sum")
    census = homes.groupby("nil_id").agg(neighbourhood=("nil", "first"), census_2023=("residents", "sum"))
    f = census.join(register.rename(columns={2023: "register_2023", 2025: "register_2025"}), how="outer")
    f["difference_2023"] = (f.census_2023 / f.register_2023 - 1).round(3)

    save_c(c)
    b, c = b.drop(columns="kinds"), c.drop(columns="kinds")
    for name, table in (("a_second_planner", a), ("b_other_rules", b), ("f_census_register", f.reset_index())):
        table.to_csv(DATA / f"checks_{name}.csv", index=False)
    e.to_csv(DATA / "checks_e_speeds.csv")
    pd.set_option("display.width", 200), pd.set_option("display.max_rows", 200)
    print("A\n", a.to_string(index=False)), print("B\n", b.to_string(index=False)), print("C and D\n", c.to_string(index=False))
    print("E\n", e.to_string()), print(len(fast), "rides above the limit:", fast.groupby("route").size().to_dict())
    print(fast.drop_duplicates(["start", "end"]).head(12).to_string())
    print("F totals", f[["census_2023", "register_2023", "register_2025"]].sum().to_dict(), "unmatched", int(f.isna().any(axis=1).sum()))
    print(f.sort_values("difference_2023").iloc[[0, 1, 2, 3, -4, -3, -2, -1]].to_string())
    print("correlation", f.census_2023.corr(f.register_2023), "median abs diff", f.difference_2023.abs().median())
    big = (f.register_2025 / f.census_2023 - 1).sort_values(ascending=False).head(8)
    print("grew most since the census:", {f.neighbourhood[k]: (int(f.census_2023[k]), int(f.register_2025[k])) for k in big.index if f.census_2023[k] > 0})
