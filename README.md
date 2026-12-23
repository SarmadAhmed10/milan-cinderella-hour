# Milan's Cinderella hour

**Until what time can you leave Piazza del Duomo and still be home within an hour by public transport, in each of Milan's 88 neighbourhoods?**

Project work for *Data Visualization* 2026/27, University of Milano-Bicocca. Sarmad Ahmed. **Draft, December 2026.**

- **Report (PDF):** [report/milan-cinderella-hour.pdf](report/milan-cinderella-hour.pdf)
- **Listen to the night:** https://sarmadahmed10.github.io/milan-cinderella-hour/ (or open [docs/index.html](docs/index.html))

![Milan between 02:00 and 02:59 on a Tuesday night: one dot for each census block, yellow if its residents would be home within the hour, blue if not](charts/lights.png)

## The answer in four lines

1. On a Tuesday night **38 of 88 neighbourhoods go dark**: for hours, most of their residents cannot be home within the hour. After midnight the first is Chiaravalle at 00:13, the last three are at 02:15.
2. At 00:30, 98% of residents would be home within the hour. **Between 02:00 and 02:59 it is 58%.**
3. **Saturday's night buses save 14 neighbourhoods** and leave 24 in the dark.
4. The typical trip home takes 27 minutes at 18:00 and 78 at 02:00: **at night Milan is almost three times bigger.**

## What is where

| Folder | What it holds |
|---|---|
| [`report/`](report) | the PDF, and [every number of it](report/every-number.md) followed back to its file |
| [`data/raw/`](data/raw) | the files as I downloaded them on 23 December 2026, never edited, with their [fingerprints](data/raw/checksums.csv) |
| [`data/processed/`](data/processed) | the cleaned tables, the data behind each chart, the checks, and [`facts.json`](data/processed/facts.json) with every number of the report |
| [`scripts/`](scripts) | every transformation, numbered in the order in which it runs |
| [`charts/`](charts) | the six charts of the report (SVG and PNG) |
| [`exercises/`](exercises) | the evidence of the exercises |
| [`docs/`](docs) | the alternative output: page and sound |
| [`ai-conversations/`](ai-conversations) | the conversations with the AI assistant, exported |

### Data behind each chart

| Chart | File | Made by |
|---|---|---|
| 1 Heartbeat | [`city_by_minute.csv`](data/processed/city_by_minute.csv) | [`07_charts.R`](scripts/07_charts.R), ggplot2 |
| 2 Lights | `minutes_tue.npz`, `minutes_sat.npz`, [`homes.csv`](data/processed/homes.csv) | [`06_charts.py`](scripts/06_charts.py), Matplotlib |
| 3 Piano | [`neighbourhood_share_tue.csv`](data/processed/neighbourhood_share_tue.csv) | [`06_charts.py`](scripts/06_charts.py), Matplotlib |
| 4 Cinderella hours | [`rawgraphs_input.csv`](data/processed/rawgraphs_input.csv) | RAWGraphs, finished by [`08_finish_rawgraphs.py`](scripts/08_finish_rawgraphs.py) |
| 5 Saturday | [`neighbourhoods.csv`](data/processed/neighbourhoods.csv) | [`07_charts.R`](scripts/07_charts.R), ggplot2 |
| 6 Distance | [`neighbourhoods.csv`](data/processed/neighbourhoods.csv) | [`06_charts.py`](scripts/06_charts.py), Matplotlib |

## Method in short

1. Read the planned timetables of buses, trams, metro and trains for two nights: Tuesday 15 and Saturday 19 December 2026.
2. For every minute from 18:00 to 06:00, leave Piazza del Duomo and find the fastest way to each of the 5,898 census blocks with residents: 8.5 million trips. The trip planner is [`router.py`](scripts/router.py): it reads the timetable one ride at a time and asks «can I be there in time?» (Connection Scan Algorithm).
3. Rules, the same for everybody: walks of at most 10 minutes at 4.5 km/h, streets 1.3 times longer than the straight line, 3 minutes before each ride.
4. A neighbourhood is ON when at least half of its residents would be home within 60 minutes. It **goes dark** when it is OFF for an hour or more. Its **Cinderella hour** is the last minute before that. All the definitions are in [`night.py`](scripts/night.py).

**Checks** ([`05_checks.py`](scripts/05_checks.py)): the times of one tram stop are the same as on ATM's website, [40 of 40](exercises/ex04-check-with-atm-website.md); a second trip planner with a different method gives the same time for all 128,280 arrivals compared; Monday to Thursday the same 38 neighbourhoods go dark, on Sunday 36 of them, and on Friday the same 24 as on Saturday; nine other sets of rules move the number of dark neighbourhoods on Tuesday between 25 and 44, but Saturday is always better. Which neighbourhoods go dark on each of the seven nights is in [this table](data/processed/checks_c_neighbourhoods_by_night.csv). At the end, [`14_every_number.py`](scripts/14_every_number.py) calculates the numbers of the report again with other code and compares them with the printed PDF.

## How to run it again

```
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
cd scripts
../.venv/bin/python 01_get_data.py      # keeps the files that are already in data/raw
../.venv/bin/python 02_clean.py
../.venv/bin/python 03_last_ride.py
../.venv/bin/python 04_tables.py
../.venv/bin/python 05_checks.py
../.venv/bin/python 06_charts.py
Rscript 07_charts.R                     # needs ggplot2, dplyr, tidyr, svglite, ragg
../.venv/bin/python 08_finish_rawgraphs.py
../.venv/bin/python 09_facts.py
../.venv/bin/python 10_piano_page.py    # needs ffmpeg
../.venv/bin/python colour_blind.py
../.venv/bin/python 12_accessibility_report.py
../.venv/bin/python 11_report.py        # needs Node and Google Chrome
../.venv/bin/python 14_every_number.py  # every number of the PDF, calculated again
../.venv/bin/python 15_screen_reader.py # what a screen reader gets from the PDF
```

Made with Python 3.9.6 and R 4.6.1 on a Mac.

## Sources, licences and terms of use

Checked on 23 December 2026.

| Source | Publisher | Licence of the data | Terms of use I checked |
|---|---|---|---|
| [Timetable, GTFS (ds929)](https://dati.comune.milano.it/dataset/ds929-orari-del-trasporto-pubblico-locale-nel-comune-di-milano-in-formato-gtfs) | City of Milan, made by AMAT from ATM data | CC BY 4.0, on the page of the file | [The footer of the portal](https://dati.comune.milano.it/): contents are CC BY 4.0 unless stated otherwise |
| [Neighbourhoods, NIL (ds964)](https://dati.comune.milano.it/dataset/ds964-nil-vigenti-pgt-2030) and [register of residents (ds27)](https://dati.comune.milano.it/dataset/ds27-popolazione-residenti-cittadinanza-quartiere-serie-storica) | City of Milan | CC BY 4.0 | The same |
| [Train timetable, GTFS (3z4k-mxz9)](https://www.dati.lombardia.it/Mobilit-e-trasporti/Orario-Ferroviario-Regionale-Gtfs/3z4k-mxz9/about_data) | Trenord, on the portal of the Lombardy Region | CC BY 4.0, on the page of the dataset | [Legal notes, section 5](https://www.dati.lombardia.it/stories/s/ide6-ffgv): the licence is the one written in the metadata of each dataset; always cite the source. The [FAQ](https://www.dati.lombardia.it/faq) of the portal still names another licence (IODL 2.0): I follow the legal notes |
| [Census blocks 2021](https://www.istat.it/notizia/basi-territoriali-e-variabili-censuarie/) and [residents 2023](https://www.istat.it/notizia/dati-per-sezioni-di-censimento/) | Istat | CC BY 4.0 | [Legal notice](https://www.istat.it/en/legal-notice/): contents are CC BY 4.0 unless stated otherwise |

Other material: the typeface Atkinson Hyperlegible (SIL Open Font License 1.1). No images, icons or maps by others. All the code is in this repository and was written with AI (see below).

**Nothing in this project comes from my Data Management project.**

## Use of AI

This project was built with an AI assistant, Claude (Anthropic), inside Claude Code. The plan is in [Exercise 1](exercises/ex01-learning-agreement.md), every use is declared in Appendix A of the report, and the conversations are in [`ai-conversations/`](ai-conversations).

## Licence

[CC BY 4.0](LICENSE.md)
