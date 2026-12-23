# Exercise 4 · Quality assessment and cleaning report

**My question:** until what time can you leave Piazza del Duomo and still be home within an hour by public transport, in each of Milan's 88 neighbourhoods?

**My data:** two timetables (ATM: 3,233,562 stop times; Trenord: 44,688), the shapes of 99,886 census blocks, the residents of 6,059 census blocks of Milan, the borders of 88 neighbourhoods. The raw files are in [`data/raw`](../data/raw) and are never edited: their fingerprints are in [`checksums.csv`](../data/raw/checksums.csv). All the cleaning is done by [`scripts/02_clean.py`](../scripts/02_clean.py) and [`scripts/timetable.py`](../scripts/timetable.py), so it can be repeated.

**First look.** I read whole rows of each file and followed one night bus (NM1) from its first to its last stop. The files are well made: no trip goes back in time, no stop has a missing position. The dangers are in what the files *mean*, not in how they are typed.

## 1. Cleaning plan

Tasks use the names of the eight items of the checklist (pill M5.02). Problems 1 to 5 and 7 to 9 were written after the first look, before cleaning. Problem 6 was found later, by a check, and the cleaning was done again from the raw files.

| | Problem | Task (checklist item) | Priority |
|---|---|---|---|
| 1 | One night is filed under two dates: the bus of 02:00 on Tuesday night belongs to Wednesday | Structure | 1 |
| 2 | The files list stops, one row for each stop of a trip. I need rides from one stop to the next | Structure | 1 |
| 3 | Times are text and run past midnight: `25:14:30` means 01:14:30 | Type and format, Conventions | 1 |
| 4 | Two timetables with their own codes; the same number could be two different stops | Disambiguation | 2 |
| 5 | Census block codes are numbers in one file and text in the other; positions are in degrees in one file and in metres in the other | Type and format, Conventions | 2 |
| 6 | A block next to the town hall has 10,038 residents and no homes | NULL values: a missing place written as if it were a place | 1 |
| 7 | Stop names are written in many ways: `DUOMO M1`, `duomo m1 m3` | Spelling | 3 |
| 8 | Blocks with zero residents (parks, stations, offices) | Structure | 3 |
| 9 | Rides that are identical: same line, same stops, same minute | Duplicates | Last |

Multiple values in one cell: checked, none found.

## 2. Cleaning log

| Step | What changed | Rows or cells affected | File version (before → after) |
|---|---|---|---|
| 1 | Kept the trips that run on the four service days I need (15, 16, 19, 20 December 2026) | ATM 3,233,562 → 1,794,420; Trenord 44,688 → 40,669 | raw → v1 |
| 2 | Times from text to minutes, clock allowed to run past 24:00 | 1,835,089 rows, two columns | v1 → v2 |
| 3 | Joined the evening of one day and the early morning of the next into one night; `ATM:` or `TN:` added in front of every code | all rows | v2 → v3 |
| 4 | Stops turned into rides (from stop, to stop, leaves, arrives); kept from 18:00 to 09:00 | Tuesday 1,200,349 → 307,649 rides; Saturday 861,006 → 211,535 | v3 → `rides_tue.csv.gz`, `rides_sat.csv.gz` |
| 5 | Stops never used on these nights removed; positions in metres added | 5,479 → 5,345 stops | raw → `stops.csv` |
| 6 | Placeholder block of people with no fixed address set aside | 1 block, 10,038 residents | raw → v1 |
| 7 | Blocks without residents removed | 6,058 → 5,898 blocks | v1 → v2 |
| 8 | Block codes read as text, joined to the shapes and to the neighbourhoods | 5,898 of 5,898 matched | v2 → `homes.csv` |
| 9 | Identical rides: checked, **kept** | 560 on Tuesday, 273 on Saturday | no change |

- **Step 7 of the plan (spelling).** I did not repair the names: I use codes and positions to join stops, and names only as labels.
- **Step 9.** I checked the identical rides before deciding. They have different trip codes: they are two vehicles that leave in the same minute, not one vehicle written twice. Removing them would change nothing in the result, so I kept them.

The counts are written by the script itself in [`cleaning_counts.csv`](../data/processed/cleaning_counts.csv).

## 3. Before and after

| | Before | After |
|---|---|---|
| Rides between 00:00 and 04:59 on Tuesday night | 17,291 (one date only) | 21,813 (both dates) |
| Neighbourhoods that go dark on Tuesday night | **77** | **38** |
| Residents in blocks that go dark on Tuesday night | **92.5%** | **33.9%** |
| Residents of the neighbourhood Duomo | 26,269 | 16,231 (the city register says 16,650) |
| Residents in the analysis | 1,371,499 | 1,361,461 |

**Where the files are.** Before: [`data/raw`](../data/raw), untouched. After: [`rides_tue.csv.gz`](../data/processed/rides_tue.csv.gz), [`rides_sat.csv.gz`](../data/processed/rides_sat.csv.gz), [`stops.csv`](../data/processed/stops.csv) and [`homes.csv`](../data/processed/homes.csv). Every step can be repeated from the raw files with one command, so I keep no copies of the versions in between.

The first three rows are the reason why cleaning mattered: with one date only, the data "prove" that nine residents in ten cannot get home. The number comes from [`checks_c_all_nights.csv`](../data/processed/checks_c_all_nights.csv).

**How I found problem 6.** I compared the census with the register of the city, neighbourhood by neighbourhood ([`checks_f_census_register.csv`](../data/processed/checks_f_census_register.csv)). They agree well (correlation 0.998, typical difference 3.2%), but in a first version the Duomo had about half more residents in the census than in the register. One block had thousands of residents, no homes and the code 8888888. Istat explains the code: these are fictitious blocks where people without a home or a fixed address are placed, drawn next to the town hall ([Istat, description of the data](https://www.istat.it/wp-content/uploads/2024/07/Descrizione-dei-dati-Basi-territoriali.pdf), [note on the 2023 data](https://www.istat.it/wp-content/uploads/2026/03/Nota-Informativa-sezioni-censimento-2023.pdf)). I set them aside because the data do not say where they sleep, not because they do not count.

**A check from outside.** At the end I compared the times of one tram stop with the website of ATM: [40 of 40 are the same](ex04-check-with-atm-website.md), also after midnight.

## 4. Limits of my data

- **Planned, not real.** The timetables say when a bus should leave. Delays, strikes and cancelled trips are not in the data.
- **One season.** The city timetable is version 426, valid from 1 to 24 December 2026, with the roadworks of those weeks. Another season can be different.
- **Three years apart.** Residents are of 31 December 2023, the timetable of December 2026. New districts are too small in my data: Cascina Merlata has 951 residents here.
- **Residents only.** Students and workers who live in Milan but are registered elsewhere are not counted. Tourists are not counted.
- **Walking is an estimate.** I have no map of the streets. I take the straight line and multiply it by 1.3. A river or a railway in between can make the real walk longer.
- **No stop nearby.** 797 residents have no stop within a 10 minute walk: for them the way home is always closed.
- **Neighbourhood buses.** The lines BdQ run from 22:00 to 02:00 and can need a booking. I tested the result without them: it does not change (38 neighbourhoods on Tuesday, 24 on Saturday).
- **Missing values.** I filled no missing value with an estimate.
