# Exercise 9 · An alternative output: Milan's piano

**The output:** a web page with sound, *Milan has 88 neighbourhoods. A piano has 88 keys.*

- Page: [`docs/index.html`](../docs/index.html), online at https://sarmadahmed10.github.io/milan-cinderella-hour/
- The sound alone, one minute each: [Tuesday night](../docs/audio/milan-tuesday.mp3), [Saturday night](../docs/audio/milan-saturday.mp3)

## Audience and form

**Audience:** people who live in Milan and have never opened a table of open data. They are on their phone, for one or two minutes.

**Form:** a data sonification with a picture that moves with it. I chose it because the result is about silence: one neighbourhood after the other stops. In a chart you see a gap. With sound you wait for the next note, like a person at a bus stop. The coincidence of 88 neighbourhoods and 88 keys makes it easy to remember.

First the page controls the order (press play: eight hours in one minute). Then the reader can explore: move through the night, change night, look up a neighbourhood. The headline, a short introduction and the key numbers in words are on the page, and all the values are in a table for people who cannot see the picture or hear the sound.

## How the data become sound

| In the data | In the sound |
|---|---|
| A neighbourhood | One key. The farthest from the Duomo is the lowest note, the closest is the highest. Parco Sempione has no residents: its key is never played |
| The night from 22:00 to 06:00 | 60 seconds: 8 minutes of the night in one second |
| The dark spell begins | The key is struck, loud. On Tuesday 37 keys, on Saturday 23 |
| The dark spell ends | The same key, softly |
| Residents who would be home within the hour | A low chord: louder when they are more |

One dark spell begins before 22:00 (Roserio, 20:32) and has no first note.

## Sources, licences and licence of this output

The same data and results as my project work: City of Milan and AMAT (timetable, neighbourhoods), Trenord on Open Data Lombardia (train timetable), Istat (residents), all CC BY 4.0. Typeface: Atkinson Hyperlegible, SIL Open Font License 1.1.

«Milan's piano» by Sarmad Ahmed is licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## Tools, and what was made with AI

Python and NumPy for the sound ([`scripts/10_piano_page.py`](../scripts/10_piano_page.py)), ffmpeg for the MP3 files, HTML, CSS and JavaScript for the page. The code of the sound and of the page, and the first version of the texts, were written with Claude (see Appendix A of the project work). The sound itself is calculated from the data: no recording, no sample, no synthetic voice and no AI music generator is used.
