"""Reading the two timetables (GTFS files) and turning them into rides.

One ride = one vehicle going from one stop to the next. Times are minutes after
midnight of the evening we leave: 18:00 is 1080, midnight 1440, 05:30 is 1770.
A night is made of two service days: the evening of the first day, and the early
morning of the second one, which the timetable files list separately.
"""
import pathlib
import zipfile

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW, OUT = ROOT / "data" / "raw", ROOT / "data" / "processed"
FIRST, LAST = 18 * 60, 33 * 60               # keep rides from 18:00 to 09:00 of the next morning
FEEDS = (("ds929_gtfs.zip", "ATM"), ("trenord_gtfs.zip", "TN"))


def read(archive, name, **options):
    with zipfile.ZipFile(RAW / archive) as z:
        return pd.read_csv(z.open(name), dtype=str, keep_default_na=False, **options)


def minutes(column):
    """'25:14:30' -> 1514.5 (GTFS lets the clock run past 24:00)."""
    parts = column.str.split(":", expand=True).astype(int)
    return parts[0] * 60 + parts[1] + parts[2] / 60


def load_feed(archive, prefix, days, log=lambda *a: None):
    """Return the calendar, the trips and the stop times of the days we need."""
    calendar = read(archive, "calendar_dates.txt")
    trips = read(archive, "trips.txt")
    running = calendar[calendar.date.isin(days) & (calendar.exception_type == "1")]
    trips = trips[trips.service_id.isin(running.service_id)]
    wanted, total, pieces = set(trips.trip_id), 0, []
    columns = ["trip_id", "arrival_time", "departure_time", "stop_id", "stop_sequence"]
    with zipfile.ZipFile(RAW / archive) as z:
        for piece in pd.read_csv(z.open("stop_times.txt"), dtype=str, keep_default_na=False,
                                 usecols=columns, chunksize=1_000_000):
            total += len(piece)
            pieces.append(piece[piece.trip_id.isin(wanted)])
    times = pd.concat(pieces)
    log("A1", f"{prefix}: stop times on the days we need", total, len(times))
    times["arrive"], times["leave"] = minutes(times.arrival_time), minutes(times.departure_time)
    times["order"] = times.stop_sequence.astype(int)
    times = times.sort_values(["trip_id", "order"], kind="stable")
    twice = times.duplicated(["trip_id", "order"]).sum()
    back = (times.groupby("trip_id").leave.diff() < 0).sum()
    log("A2", f"{prefix}: same trip and stop order written twice", len(times), len(times) - twice, f"{twice} found")
    log("A3", f"{prefix}: rides that go back in time", len(times), len(times) - back, f"{back} found")
    return calendar, trips[["trip_id", "route_id", "service_id"]], times


def night_rides(feeds, evening, morning, log=lambda *a: None, night=""):
    """All the rides of one night, both feeds together, in the order in which they leave."""
    tables = []
    for prefix, (calendar, trips, times) in feeds.items():
        for day, shift in ((evening, 0), (morning, 1440)):
            services = calendar[(calendar.date == day) & (calendar.exception_type == "1")].service_id
            table = times.merge(trips[trips.service_id.isin(services)], on="trip_id")
            tables.append(pd.DataFrame(dict(trip=prefix + ":" + day[-2:] + ":" + table.trip_id,
                                            route=prefix + ":" + table.route_id, order=table.order,
                                            stop=prefix + ":" + table.stop_id, day=day,
                                            arrive=table.arrive + shift, leave=table.leave + shift)))
    table = pd.concat(tables).sort_values(["trip", "order"], kind="stable")
    nxt = table.shift(-1)
    same = table.trip == nxt.trip
    rides = pd.DataFrame(dict(trip=table.trip, route=table.route, start=table.stop, end=nxt.stop,
                              leave=table.leave, arrive=nxt.arrive, day=table.day))[same]
    everything = len(rides)
    rides = rides[(rides.leave >= FIRST) & (rides.leave <= LAST)]
    log("B1", f"{night}: rides between 18:00 and 09:00", everything, len(rides))
    small = rides[(rides.leave >= 1440) & (rides.leave < 1740)]
    log("B2", f"{night}: rides 00:00 to 04:59, with the evening's service day only", len(small),
        int((small.day == evening).sum()), "the rest is filed under the next day: kept")
    return rides.drop(columns="day").sort_values(["leave", "arrive"], kind="stable")
