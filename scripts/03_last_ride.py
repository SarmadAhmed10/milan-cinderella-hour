"""Step 3. For every minute of the night, how long does it take to get home?

Leaves Piazza del Duomo once a minute from 18:00 to 06:00, on both nights, and
stores the minutes needed to reach each of the 5,898 census blocks with residents.

  data/processed/minutes_tue.npz, minutes_sat.npz   (rows: minute of departure, columns: block)
"""
import sys
import time

import numpy as np

from night import START, STOP
from router import DATA, City

for night in sys.argv[1:] or ["tue", "sat"]:
    begin = time.time()
    city = City(night)
    departures = np.arange(START, STOP + 1)
    table = np.array([city.minutes_home(int(m)) for m in departures], dtype=np.float32)
    np.savez_compressed(DATA / f"minutes_{night}.npz", departures=departures, minutes=np.round(table, 2),
                        block=city.homes.block.values)
    alone = city.homes.residents[~np.isin(np.arange(len(city.homes)), city.door_home)].sum()
    print(f"{night}: {table.shape[0]} departures x {table.shape[1]} blocks in {time.time() - begin:.0f} s;"
          f" residents with no stop within a 10 minute walk: {alone}")
