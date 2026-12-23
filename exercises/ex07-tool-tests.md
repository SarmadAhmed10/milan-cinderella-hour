# Exercise 7 · Log of my tests with several tools

Tools tested: **Matplotlib 3.9.4** (Python), **ggplot2 4.0.3** (R), **RAWGraphs 2.1.0** (point and click, in the browser) and an **HTML canvas** page (JavaScript).

Before using an online tool I read its own pages. RAWGraphs says: «Even though RAWGraphs is a web app, the data you insert will be processed only by your web browser.» It needs no account and exports SVG.

**Sketches.** The instructions start with a sketch on paper. My first sketches were made with code instead: tests 1, 3, 4 and 6 are those quick drafts, kept here with their images.

| | Date | Tool or library | What I tried (chart and data) | Result | Kept or dropped, and why |
|---|---|---|---|---|---|
| 1 | 23 Dec 2026 | Matplotlib 3.9.4 | Line: share of residents home within the hour, minute by minute, two nights | [m1](ex07-tests/m1_line_matplotlib.png) | **Dropped.** It showed the half-hour rhythm for the first time, but it needs a legend and has no room for notes |
| 2 | 23 Dec 2026 | ggplot2 4.0.3 | The same line, with names and notes on the chart | [heartbeat](../charts/heartbeat.png) | **Kept.** Notes and names sit next to the lines. Changed once: Saturday is now thinner, because orange and blue are equally bright |
| 3 | 23 Dec 2026 | Matplotlib 3.9.4 | Filled map of the neighbourhoods, 02:00 to 02:59 | [m2](ex07-tests/m2_choropleth.png) | **Dropped.** The largest shapes are parks and fields where few people live: the map shows land, my question is about people |
| 4 | 23 Dec 2026 | Matplotlib 3.9.4 | One dot for each census block, size = residents | [m3](ex07-tests/m3_lights_too_dark.png) | **Changed.** Right idea, but the dark blocks had a contrast of 1.5 to 1 and disappeared. New colour: 3.2 to 1 |
| 5 | 23 Dec 2026 | Matplotlib 3.9.4 | Twelve dot maps: six hours, two nights | [lights](../charts/lights.png) | **Kept.** The eye compares hours from left to right and nights from top to bottom |
| 6 | 23 Dec 2026 | Matplotlib 3.9.4 | Piano roll with both nights in the same columns | [m4](ex07-tests/m4_piano_two_nights.png) | **Dropped.** Two meanings in one column; the names cannot be read on the blue bars |
| 7 | 23 Dec 2026 | Matplotlib 3.9.4 | Piano roll, Tuesday only, names inside the dark | [piano](../charts/piano.png) | **Kept.** One night, one colour. The dark gap is empty, so it can hold the name |
| 8 | 23 Dec 2026 | RAWGraphs 2.1.0 | Beeswarm: Cinderella hour of 37 neighbourhoods, size = residents | [v1](ex07-tests/rawgraphs_beeswarm_v1.svg) | **Dropped.** Good form, but the names cover each other |
| 9 | 23 Dec 2026 | RAWGraphs 2.1.0 | The same, with «Auto hide labels» | [v2](ex07-tests/rawgraphs_beeswarm_v2.svg) | **Dropped.** The tool hides some names, Bicocca among them |
| 10 | 23 Dec 2026 | RAWGraphs 2.1.0 | The same, padding 12, larger bubbles | [v3](ex07-tests/rawgraphs_beeswarm_v3.svg), [finished](../charts/cinderella.png) | **Kept.** All the names fit. Colours, typeface and name positions finished with [a script](../scripts/08_finish_rawgraphs.py); no bubble is moved |
| 11 | 23 Dec 2026 | ggplot2 4.0.3 | Dark spells as bars on a time axis, Tuesday and Saturday, two groups | [saturday](../charts/saturday.png) | **Kept.** You can look up your own neighbourhood and read the exact minute |
| 12 | 23 Dec 2026 | Matplotlib 3.9.4 | Distance from the Duomo in minutes, 18:00 against 02:00 | [swell](../charts/swell.png) | **Kept.** Same scale on both sides, so the growth is honest |
| 13 | 23 Dec 2026 | HTML canvas, JavaScript | Interactive piano with sound | [page](../docs/index.html) | **Kept** as alternative output ([Exercise 9](ex09-note.md)), not as a chart of the PDF |

**What I learned about the tools.** RAWGraphs gave me a form I had not planned in a few minutes, but it decides where the names go. ggplot2 is the best of the three when a chart needs words. Matplotlib is slower, but it let me draw things that no menu offers, like the 88 keys of a piano. The versions that I dropped can be drawn again with [`tests_for_exercise_7.py`](../scripts/tests_for_exercise_7.py).
