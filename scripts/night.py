"""The definitions of the project, in one place, used by every step after the trip planner.

  home within the hour   at most 60 minutes from Piazza del Duomo to the door,
                         waiting, riding, changing and walking included
  ON                     a neighbourhood is ON when at least half of its residents would be home within the hour
  the evening            18:00 to 20:00
  the night              20:00 to 06:00
  dark spell             the longest time without a break, during the night, when it is OFF
  goes dark              ON in the evening, and then a dark spell of one hour or more
  Cinderella hour        the last minute before the dark spell of a neighbourhood that goes dark
"""
import numpy as np

HOUR, HALF = 60, 0.5
START, STOP = 18 * 60, 30 * 60                 # first and last departure: 18:00 and 06:00
EVENING = slice(0, 120)                        # positions of 18:00-19:59 in a list of minutes
NIGHT = 120                                    # position of 20:00


def dark_spell(on):
    """Longest run of OFF minutes from 20:00: (minutes, first minute OFF, first minute ON again or None)."""
    best, i, n = (0, None, None), NIGHT, len(on)
    while i < n:
        if on[i]:
            i += 1
            continue
        j = i
        while j < n and not on[j]:
            j += 1
        if j - i > best[0]:
            best = (j - i, START + i, START + j if j < n else None)
        i = j
    return best


def kind(share, half=HALF):
    """share: for every minute from 18:00 to 06:00, the part of the residents home within the hour."""
    if np.mean(share[EVENING]) < half:
        return "out of reach"
    return "goes dark" if dark_spell(share >= half)[0] >= HOUR else "stays on"
