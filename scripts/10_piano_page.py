"""Step 10. The night as music (Exercise 9): sound and data for the page docs/index.html.

How the data become sound
  - 88 neighbourhoods, 88 keys: the lowest note is the neighbourhood farthest from the Duomo,
    the highest is the closest. Parco Sempione has no residents: its key is never played.
  - the night from 22:00 to 06:00 lasts 60 seconds (8 minutes of the night in one second)
  - a key is struck, loud, in the minute its dark spell begins (its last ride home has left);
    it is struck again, softly, when it becomes possible to get home within the hour again
  - below the keys, a low chord: the louder it is, the more residents can get home within the hour

The sound is computed here with NumPy. No recording, no sample and no AI music generator is used.
  docs/data.js, docs/audio/milan-tuesday.mp3, docs/audio/milan-saturday.mp3
"""
import json
import subprocess
import wave

import numpy as np
import pandas as pd

from night import HOUR, START, dark_spell
from router import DATA, ROOT, clock

DOCS, RATE, SECONDS = ROOT / "docs", 44100, 60
FIRST, LAST = 22 * 60, 30 * 60
at = lambda m: m - START
when = lambda m: (m - FIRST) / (LAST - FIRST) * SECONDS

hoods = pd.read_csv(DATA / "neighbourhoods.csv")
order = pd.concat([hoods, pd.DataFrame([{"nil_id": 8, "neighbourhood": "Parco Sempione", "residents": 0, "km_from_duomo": 1.6}])])
order = order.sort_values("km_from_duomo", ascending=False).reset_index(drop=True)
share = {n: pd.read_csv(DATA / f"neighbourhood_share_{n}.csv") for n in ("tue", "sat")}
city = pd.read_csv(DATA / "city_by_minute.csv")


def key_sound(key, loud):
    """A simple piano-like tone: a few harmonics, a quick start, a decay that is longer for low notes."""
    pitch = 27.5 * 2 ** (key / 12)
    length = 3.4 - 2.2 * key / 88
    t = np.arange(int(RATE * length)) / RATE
    tone = sum(np.sin(2 * np.pi * pitch * n * t) * np.exp(-t * (1.1 + 0.5 * n)) / n ** 1.15
               for n in range(1, 13) if pitch * n < 9000)
    return loud * tone / np.abs(tone).max() * np.minimum(1, t / 0.004) * np.minimum(1, (length - t) / 0.05)


def compose(night, name):
    sound = np.zeros(RATE * (SECONDS + 4))
    t = np.arange(len(sound)) / RATE
    minute = np.clip(FIRST + t / SECONDS * (LAST - FIRST), FIRST, LAST)
    part = np.interp(minute, city.minute, city[night].rolling(9, center=True, min_periods=1).mean())
    volume = np.clip((part - 0.42) / 0.58, 0, 1) ** 1.6 * np.minimum(1, t / 1.5) * np.clip((SECONDS + 3 - t) / 3, 0, 1)
    sound += 0.10 * volume * sum(np.sin(2 * np.pi * f * t) for f in (110.0, 164.81, 220.0, 277.18))
    events = []
    for key, row in order.iterrows():
        if row.nil_id == 8 or row[f"{night}_kind"] != "goes dark":
            continue
        length, off, on = dark_spell(share[night][str(row.nil_id)].values >= 0.5)
        for moment, loud, what in ((off, 0.5, "goes dark"), (on, 0.16, "back")):
            if moment is None or not FIRST <= moment <= LAST:
                continue
            tone, start = key_sound(key, loud), int(when(moment) * RATE)
            sound[start:start + len(tone)] += tone[:len(sound) - start]
            events.append([clock(moment), what, row.neighbourhood])
    sound /= np.abs(sound).max() * 1.08
    raw = DOCS / "audio" / f"{name}.wav"
    with wave.open(str(raw), "wb") as file:
        file.setparams((1, 2, RATE, 0, "NONE", ""))
        file.writeframes((sound * 32767).astype("<i2").tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw), "-codec:a", "libmp3lame", "-b:a", "128k",
                    "-metadata", f"title=Milan's piano, {name.split('-')[1]} night", "-metadata", "artist=Sarmad Ahmed",
                    "-metadata", "comment=CC BY 4.0. Data: City of Milan, Trenord, Istat", str(raw.with_suffix(".mp3"))], check=True)
    raw.unlink()
    print(name, "notes", len(events), "size", raw.with_suffix(".mp3").stat().st_size)
    return sorted(events, key=lambda e: (e[0] < "12:00", e[0]))


def intervals(night, number):
    on = share[night][str(number)].values[at(FIRST):] >= 0.5
    edges = np.flatnonzero(np.diff(np.r_[0, on.astype(int), 0]))
    return [[int(a), int(b)] for a, b in zip(edges[::2], edges[1::2])]


data = dict(keys=[], city={n: [round(float(v), 3) for v in city[n][at(FIRST):]] for n in ("tue", "sat")}, events={})
for key, row in order.iterrows():
    item = dict(name=row.neighbourhood, residents=int(row.residents), km=float(row.km_from_duomo))
    for night in ("tue", "sat"):
        if row.nil_id != 8:
            item[night] = dict(kind=row[f"{night}_kind"], on=intervals(night, int(row.nil_id)),
                               last=row[f"{night}_last"] if isinstance(row[f"{night}_last"], str) else "",
                               back=row[f"{night}_back"] if isinstance(row[f"{night}_back"], str) else "")
    data["keys"].append(item)
data["events"]["tue"], data["events"]["sat"] = compose("tue", "milan-tuesday"), compose("sat", "milan-saturday")
(DOCS / "data.js").write_text("window.NIGHT = " + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
print("data.js", (DOCS / "data.js").stat().st_size)
