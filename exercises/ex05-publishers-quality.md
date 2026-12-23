# Exercise 5 · How the publishers of my data judge its quality

*Comparison report. My question: until what time can you leave Piazza del Duomo and still be home within an hour by public transport, in each of Milan's 88 neighbourhoods?*

## 1. The sets of criteria I found

**Set 1. Istat, on the residents of the census blocks.** «Nota metodologica. Dati del Censimento Permanente al 31.12.2023 sulle Basi Territoriali 2021» ([PDF, in Italian](https://www.istat.it/wp-content/uploads/2025/12/Nota-Metodologica-sezioni-censimento-2023_6marzo2026.pdf)). Published by Istat, the publisher of the data. It is about the exact file I use for the residents.

**Set 2. The European data portal, on the two timetables.** The Metadata Quality Assessment (MQA) of data.europa.eu gives every dataset a score. It judges the same timetables that I use, but it is not their publisher. The answers I received are saved in [`ex05-evidence`](ex05-evidence):

- timetable of the City of Milan (`ds929`), assessed on 20 December 2026 ([link](https://data.europa.eu/api/mqa/cache/datasets/ds929));
- timetable of Trenord (`trenord-3z4k-mxz9`), assessed on 14 December 2026 ([link](https://data.europa.eu/api/mqa/cache/datasets/trenord-3z4k-mxz9)).

**A short statement by the portal of Lombardy**, where the train timetable is published. Its legal notes say that each administration is responsible for the quality of the data it publishes, «con particolare riferimento alle dimensioni di accuratezza, completezza ed attualità» (accuracy, completeness, being up to date) ([legal notes, section 3](https://www.dati.lombardia.it/stories/s/ide6-ffgv)). It names three criteria, but gives no measure.

## 2. What each one checks, and how

| | Istat (set 1) | European portal (set 2) |
|---|---|---|
| **What is judged** | The content: is each person counted in the right block? | The label: is the dataset described well enough to be found and reused? |
| **How** | People and homes come from registers. Istat links them by address, compares the block of the address with the block of the building, and decides which one to trust when they differ | A program checks a list of fields: title, keywords, dates, publisher, access rights, format, licence. Each field has a weight |
| **Result** | No score. A description of the method, of what improved since 2021 (about 400,000 families in Italy placed better) and of what still does not match | A score: City of Milan 7.5 of 7.5 for the dataset; Trenord 7.0 of 7.5, because the period covered by the data is missing |
| **Who does it** | The people who made the data | An independent portal, automatically |
| **What it admits** | Not every change between 2021 and 2023 is real: some come from the better method | Nothing about the content |

## 3. My choice, and what it tells me

**Istat's note fits my question better.** My result depends on where people live. Istat explains exactly that: how people are placed in blocks, and who cannot be placed. This note is where I understood the block with 10,038 residents and no homes: people without a home are put in a fictitious block for each municipality.

**The perfect score taught me something too.** The timetable of Milan has the highest possible score for its description. The same file has the trap that would have ruined my work: one night is filed under two dates, and without the second date 77 neighbourhoods seem to go dark instead of 38. A good label does not tell you how to read what is in the box.

**Compared with my own judgement in [Exercise 4](ex04-cleaning-report.md):**

- Istat confirms two of my limits: people with no fixed address have no place on the map, and small blocks can be wrong when the archives do not agree. This is why I read the results by neighbourhood and not by single block.
- No publisher says how far the planned timetable is from the real service. The City of Milan says only what the file is for: monitoring the service contract with ATM ([dataset page](https://dati.comune.milano.it/dataset/ds929-orari-del-trasporto-pubblico-locale-nel-comune-di-milano-in-formato-gtfs)). For me this is the biggest open question of my data, and I say so in the limits of the project work.
