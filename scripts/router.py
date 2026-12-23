"""The trip planner of this project, in plain Python.

It reads the timetable the way a careful person would: one ride at a time, in the
order in which they leave, asking a single question: can I be at this stop in time?
If yes, it writes down when I would arrive at the next stop.
(The method is called Connection Scan Algorithm: Dibbelt, Pajor, Strasser and
Wagner, "Intriguingly Simple and Fast Transit Routing", 2013.)

Rules, the same for every home and every night:
  - we start in Piazza del Duomo, at the metro stop DUOMO M1
  - we walk at 4.5 km/h; streets are 1.3 times longer than the straight line
  - one walk lasts at most 10 minutes (to a stop, between stops, or to the door)
  - before every ride we keep at least 3 minutes
  - if the whole way home takes 30 minutes on foot or less, we may simply walk
"""
import bisect
import math
import pathlib

import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"

SPEED = 4500 / 60          # metres per minute
DETOUR = 1.3               # street distance / straight line
MAX_WALK = 10              # minutes, one walk
CHANGE = 3                 # minutes kept before each ride
WALK_HOME = 30             # minutes, walking all the way
NEVER = 10 ** 6
ORIGIN = "ATM:DUOMO M1"


def walk_minutes(distance):
    return distance * DETOUR / SPEED


class City:
    """The rides of one night, the stops, the homes and all the short walks."""

    def __init__(self, night, without=(), max_walk=MAX_WALK, change=CHANGE, walk_home=WALK_HOME):
        rides = pd.read_csv(DATA / f"rides_{night}.csv.gz")
        if without:
            rides = rides[~rides.route.str.startswith(tuple(without))]
        self.stops = pd.read_csv(DATA / "stops.csv")
        self.homes = pd.read_csv(DATA / "homes.csv")
        number = {s: i for i, s in enumerate(self.stops.stop_id)}
        trips = {t: i for i, t in enumerate(rides.trip.unique())}
        self.trip_names = list(trips)
        self.start = [number[s] for s in rides.start]
        self.end = [number[s] for s in rides.end]
        self.leave = rides.leave.tolist()
        self.arrive = rides.arrive.tolist()
        self.trip = [trips[t] for t in rides.trip]
        self.route = rides.route.tolist()
        self.change, self.max_walk = change, max_walk

        xy = self.stops[["x", "y"]].values
        self.origin = number[ORIGIN]
        reach = max_walk * SPEED / DETOUR
        self.near = []                               # stop -> [(other stop, minutes before I can board there)]
        for i, point in enumerate(xy):
            distance = np.hypot(*(xy - point).T)
            close = np.flatnonzero(distance <= reach)
            self.near.append([(int(j), max(walk_minutes(distance[j]), change)) for j in close])

        doors = self.homes[["x", "y"]].values        # home -> stops at walking distance
        self.door_home, self.door_stop, self.door_walk = [], [], []
        for h, point in enumerate(doors):
            distance = np.hypot(*(xy - point).T)
            for s in np.flatnonzero(distance <= reach):
                self.door_home.append(h), self.door_stop.append(int(s))
                self.door_walk.append(walk_minutes(distance[s]))
        self.door_home, self.door_stop = np.array(self.door_home), np.array(self.door_stop)
        self.door_walk = np.array(self.door_walk)
        on_foot = walk_minutes(np.hypot(*(doors - xy[self.origin]).T))
        self.on_foot = np.where(on_foot <= walk_home, on_foot, np.inf)

    def scan(self, minute, horizon=360, trace=False):
        """Leave the Duomo at `minute`. Return the earliest time a vehicle drops us at each stop."""
        ready = [NEVER] * len(self.near)             # when could I board here?
        drop = [NEVER] * len(self.near)              # when does a vehicle drop me here?
        aboard = bytearray(len(self.trip_names))     # am I already on this vehicle?
        how, got_on = {}, {}
        for stop, minutes in self.near[self.origin]:
            ready[stop] = minute + minutes
        start, end, leave, arrive, trip, near = self.start, self.end, self.leave, self.arrive, self.trip, self.near
        first, last = bisect.bisect_left(leave, minute), bisect.bisect_right(leave, minute + horizon)
        for r in range(first, last):
            vehicle = trip[r]
            if not aboard[vehicle]:
                if ready[start[r]] > leave[r]:
                    continue                         # I cannot be here in time
                aboard[vehicle] = 1
                if trace:
                    got_on[vehicle] = r
            here, now = end[r], arrive[r]
            if now < drop[here]:
                drop[here] = now
                if trace:
                    how[here] = (got_on[vehicle], r)
                for stop, minutes in near[here]:
                    if now + minutes < ready[stop]:
                        ready[stop] = now + minutes
                        if trace:
                            how[("walk", stop)] = here
        return (drop, how) if trace else drop

    def minutes_home(self, minute, horizon=360):
        """Minutes from the Duomo to every home, waiting and walking included."""
        drop = np.array(self.scan(minute, horizon), dtype=float)
        at_door = drop[self.door_stop] + self.door_walk - minute
        best = np.full(len(self.homes), np.inf)
        np.minimum.at(best, self.door_home, at_door)
        best = np.minimum(best, self.on_foot)
        best[best > 720] = np.inf
        return best

    def journey(self, minute, home):
        """The steps of one trip home, in words (used to check single results by hand)."""
        drop, how = self.scan(minute, trace=True)
        mine = self.door_home == home
        total = np.array(drop, dtype=float)[self.door_stop[mine]] + self.door_walk[mine]
        stop = int(self.door_stop[mine][total.argmin()])
        name = self.stops.stop_name
        steps = [f"{clock(total.min())} at the door, after {self.door_walk[mine][total.argmin()]:.0f} min on foot"]
        while True:
            got_on, got_off = how[stop]
            steps.append(f"{clock(self.leave[got_on])} {self.route[got_on].split(':')[1]} from {name[self.start[got_on]]}"
                         f" to {name[self.end[got_off]]} at {clock(self.arrive[got_off])}")
            if ("walk", self.start[got_on]) not in how:
                break
            origin_ready = dict(self.near[self.origin]).get(self.start[got_on], NEVER) + minute
            if origin_ready <= self.leave[got_on]:
                break
            stop = how[("walk", self.start[got_on])]
        return [f"{clock(minute)} Piazza del Duomo"] + steps[::-1]


def clock(minute):
    if not math.isfinite(minute):
        return "never"
    minute = int(minute + 1e-6)
    return f"{minute // 60 % 24:02d}:{minute % 60:02d}"
