# Exercise 6 · Merge log

Three merges, made on copies: the raw files stay as they are. The counts come from [`scripts/merge_counts.py`](../scripts/merge_counts.py) and are saved in [`merge_counts.json`](../data/processed/merge_counts.json).

## Merge A · Who lives in each block (2023) with where the block is (2021)

| | Rows | Key |
|---|---|---|
| Istat, residents of the census blocks of Milan, 31 December 2023 | 6,059 | `SEZ21_ID` |
| Istat, shapes of the census blocks of Milan, 2021 | 7,095 | `SEZ21_ID` |

| Count | First try | After the correction |
|---|---|---|
| Rows of residents with a shape | **0** | **6,059** |
| Rows of residents without a shape | 6,059 | 0 |
| Shapes without residents | 7,095 | 1,036 |

**Correction 1.** Reason: the code is a number in one file (`151460000001`) and text in the other (`"151460000001"`). For the computer they are never equal. I read both as text.

**What the codes without a match say.** The 1,036 shapes without residents are places where nobody lives: parks, railways, offices, water. This is what I expect, so I leave them out.

**Correction 2.** One match was correct for the computer and wrong for me: block `151468888888` is a placeholder for 10,038 people with no fixed address (see the [cleaning report](ex04-cleaning-report.md)). I set it aside. After this and after removing the blocks with zero residents, **5,898 blocks** go into the analysis, all of them with a shape.

**Files.** Before: [`istat_Milano_2023_sezioni.xlsx`](../data/raw/istat_Milano_2023_sezioni.xlsx) and [`istat_R03_21.zip`](../data/raw/istat_R03_21.zip). After: [`homes.csv`](../data/processed/homes.csv).

## Merge B · Census with city register, by neighbourhood

I use this merge to check the census, not to make charts.

| | Rows | Key |
|---|---|---|
| Census residents, summed by neighbourhood | 87 | name, then number |
| City register, 31 December 2023, summed by neighbourhood | 87 | name, then number |

| Key used | Matches | Without a match |
|---|---|---|
| Name, exactly as written | **1** of 87 | 86 |
| Name, all in capital letters | 85 of 87 | 2 |
| **Number of the neighbourhood (`ID_NIL`)** | **87** of 87 | 0 |

The two names that still differ: `MAGENTA - S. VITTORE` against `Magenta - S.Vittore` (a space), and `NIGUARDA - CA' GRANDA…` against `Niguarda - Ca’ Granda…` (two kinds of apostrophe). **Decision:** I use the number. A name can be written in many ways, a number in one.

The neighbourhood without residents in both files is number 8, Parco Sempione.

**Files.** Before: [`homes.csv`](../data/processed/homes.csv) and [`ds27_residents_by_neighbourhood.zip`](../data/raw/ds27_residents_by_neighbourhood.zip). After: [`checks_f_census_register.csv`](../data/processed/checks_f_census_register.csv).

## Merge C · City timetable with train timetable

The two timetables share no code. I join them by position: two stops are connected if the walk between them takes at most 10 minutes (straight line × 1.3, at 4.5 km/h).

| Count | |
|---|---|
| Stops of buses, trams and metro in use | 4,871 |
| Train stations in use | 474 |
| Train stations with a city stop at walking distance | 41 |
| Train stations without one | 433 |

The 433 stations without a match are in the rest of Lombardy and beyond, far from the network of Milan: they are not an error.

**Files.** Before: [`ds929_gtfs.zip`](../data/raw/ds929_gtfs.zip) and [`trenord_gtfs.zip`](../data/raw/trenord_gtfs.zip). After: [`stops.csv`](../data/processed/stops.csv), with the stops of both, and the rides of the two nights in [`rides_tue.csv.gz`](../data/processed/rides_tue.csv.gz) and [`rides_sat.csv.gz`](../data/processed/rides_sat.csv.gz).

**What was lost:** nothing in A and B after the corrections; in C, nothing that matters for a trip from the Duomo to a home in Milan. Without the trains the result does not change: 38 neighbourhoods go dark on Tuesday and 24 on Saturday, as with the trains.
