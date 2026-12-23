# Exercise 11 · Accessibility report

One block for each chart of the project work.

**How I measured.** Contrast: [WebAIM Contrast Checker](https://webaim.org/resources/contrastchecker/), called for each pair on 23 December 2026; the answers are saved in [`contrast_webaim.json`](../data/processed/contrast_webaim.json). Thresholds: WCAG 2.2, 4.5:1 for text, 3:1 for large text and for the parts of a chart you need to understand it. Colour blindness: simulation of protanopia, deuteranopia and tritanopia (Machado, Oliveira and Fernandes, 2009) and black and white, with [`colour_blind.py`](../scripts/colour_blind.py).

**For all the charts.** The typeface is Atkinson Hyperlegible, made by the Braille Institute for people with low vision. No chart uses red against green. In the PDF every chart has its alternative text; the long descriptions below are for everybody, and each chart page links here.

**The PDF, as a screen reader gets it.** The script [`15_screen_reader.py`](../scripts/15_screen_reader.py) reads the tags of the PDF in their order, as a screen reader does. The language is set, the sections are headings, the order follows the page, and all 8 pictures have an alternative text ([the result, page by page](ex11-accessibility/what-a-screen-reader-gets.md)). One thing was fixed: each chart sat inside a second picture tag without a text. This is a check of the file: I have not listened to it with a screen reader.

## Chart 1 · At half past midnight almost everyone can get home. Then the city starts to blink.

![Line chart: share of Milan's residents who would be home within an hour, for every minute of departure from Piazza del Duomo between 22:00 and 06:00, on a Tuesday and on a Saturday night. The long description follows.](../charts/heartbeat.png)

**Contrast** (tool: WebAIM Contrast Checker)

| Pair | Colours | Ratio | Needed | Passes |
|---|---|---|---|---|
| Text | `#f6f2e7` on `#0f1631` | **15.9** : 1 | 4.5:1 | yes |
| Secondary text, axis | `#b9c1de` on `#0f1631` | **9.95** : 1 | 4.5:1 | yes |
| Tuesday line | `#f0762b` on `#0f1631` | **6.21** : 1 | 3:1 | yes |
| Saturday line | `#5a9cf2` on `#0f1631` | **6.33** : 1 | 3:1 | yes |
| Tuesday line against Saturday line | `#f0762b` on `#5a9cf2` | **1.01** : 1 | 3:1 | **no** |
| Grid lines | `#39436f` on `#0f1631` | **1.87** : 1 | 3:1 | **no** |

**Colour-blind safety.** No red against green. Orange and blue stay different in the three simulations. In black and white they are the same grey: colour alone was not enough.

![Chart 1 seen with protanopia, deuteranopia, tritanopia and in black and white](ex11-accessibility/heartbeat.png)

**Alternative text.** Line chart: share of Milan's residents who would be home within an hour, for every minute of departure from Piazza del Duomo between 22:00 and 06:00, on a Tuesday and on a Saturday night. The long description follows.

**Long description.** Both lines stay close to 99% until 00:30. After the last metro leaves the Duomo at 00:39 they fall. After two they go up and down every half hour, when the night buses leave. Between 02:00 and 02:59 the mean is 58% on Tuesday, a thick line, and 70% on Saturday, a thin line above it. The lowest points are 46% on Tuesday at 02:30 and 57% on Saturday at 02:31. From about 04:30 both lines climb again; after 05:00 Tuesday is above Saturday. At 06:00 both are at 99%.

**After the check.** **Changed.** Saturday is now thinner (0.5) and Tuesday thicker (1.25), and each line carries its name. **Not changed:** the grid lines are weak on purpose, because the values are also written on the axis and in the text.

## Chart 2 · Hour by hour, the edge of Milan switches off

![Twelve small maps of Milan, six hours by two nights. Each dot is a census block; the brighter it is, the more often leaving the Duomo in that hour gets its residents home within 60 minutes. The long description follows.](../charts/lights.png)

**Contrast** (tool: WebAIM Contrast Checker)

| Pair | Colours | Ratio | Needed | Passes |
|---|---|---|---|---|
| Text | `#f6f2e7` on `#0f1631` | **15.9** : 1 | 4.5:1 | yes |
| Secondary text, axis | `#b9c1de` on `#0f1631` | **9.95** : 1 | 4.5:1 | yes |
| Lit block | `#ffd56b` on `#0f1631` | **12.7** : 1 | 3:1 | yes |
| Dark block | `#5865a3` on `#0f1631` | **3.22** : 1 | 3:1 | yes |
| Lit block against dark block | `#ffd56b` on `#5865a3` | **3.93** : 1 | 3:1 | yes |

**Colour-blind safety.** The scale goes from dark blue to light yellow and always gets lighter, so it also works in black and white. The percentage is written on every map.

![Chart 2 seen with protanopia, deuteranopia, tritanopia and in black and white](ex11-accessibility/lights.png)

**Alternative text.** Twelve small maps of Milan, six hours by two nights. Each dot is a census block; the brighter it is, the more often leaving the Duomo in that hour gets its residents home within 60 minutes. The long description follows.

**Long description.** Top row, Tuesday night: 95% of residents home within the hour between 00:00 and 00:59, then 73%, 58%, 59%, 71% and 97% between 05:00 and 05:59. Bottom row, Saturday night: 95%, 79%, 70%, 70%, 73% and 94%. At midnight the whole city is yellow. Between 02:00 and 03:59 the centre stays yellow, with bright arms along the night buses that replace the metro, while the north west, the north, the far west and the south turn blue. On Saturday some of those areas, mostly in the north west and in the south, stay partly lit.

**After the check.** **Changed.** The first colour of the dark blocks (`#2a3360`) had a contrast of 1.5 to 1 and the blocks disappeared ([first version](ex07-tests/m3_lights_too_dark.png)). The new one has 3.2 to 1.

## Chart 3 · 88 neighbourhoods, 88 piano keys: on a Tuesday night, 38 fall silent

![Piano roll with one column for each of Milan's 88 neighbourhoods, above a keyboard with 88 keys. Time goes down from 20:00 to 06:00. A column is lit while at least half of the residents would be home within the hour. The long description follows.](../charts/piano.png)

**Contrast** (tool: WebAIM Contrast Checker)

| Pair | Colours | Ratio | Needed | Passes |
|---|---|---|---|---|
| Text | `#f6f2e7` on `#0f1631` | **15.9** : 1 | 4.5:1 | yes |
| Secondary text, axis | `#b9c1de` on `#0f1631` | **9.95** : 1 | 4.5:1 | yes |
| Lit column | `#ffd56b` on `#0f1631` | **12.7** : 1 | 3:1 | yes |
| Text on the white keys | `#0f1631` on `#efe9d9` | **14.6** : 1 | 4.5:1 | yes |

**Colour-blind safety.** One colour only: lit or not lit. Nothing depends on colour.

![Chart 3 seen with protanopia, deuteranopia, tritanopia and in black and white](ex11-accessibility/piano.png)

**Alternative text.** Piano roll with one column for each of Milan's 88 neighbourhoods, above a keyboard with 88 keys. Time goes down from 20:00 to 06:00. A column is lit while at least half of the residents would be home within the hour. The long description follows.

**Long description.** Columns are ordered by distance: the farthest neighbourhood is on the left, over the low notes, the closest to the Duomo on the right, over the high notes. On the right almost all the columns are lit from top to bottom. On the left most of them stop between 00:13 and 02:15 and start again between 03:16 and 05:46: in the dark gap you read the name, for example Quarto Oggiaro from 00:56 to 05:08, Bicocca from 01:12 to 04:43. In the middle many columns are broken into short pieces, one for each half-hourly night bus. Three small neighbourhoods are never lit and one key, Parco Sempione, has no residents.

**After the check.** **Changed.** A second colour for Saturday was removed ([first version](ex07-tests/m4_piano_two_nights.png)): names on blue bars could not be read. **Not changed:** the names are small (8 points), because 38 of them must fit in 88 columns. All the values are also in a [table](../data/processed/neighbourhoods.csv) and on the page with sound.

## Chart 4 · The pumpkin arrives between 00:13 and 02:15

![Bubble chart on a time axis from 00:10 to 02:20: the Cinderella hour of 37 neighbourhoods on a Tuesday night. The size of a bubble is the number of residents. Full bubbles are dark on both nights, rings are saved on Saturday. The long description follows.](../charts/cinderella.png)

**Contrast** (tool: WebAIM Contrast Checker)

| Pair | Colours | Ratio | Needed | Passes |
|---|---|---|---|---|
| Text | `#f6f2e7` on `#0f1631` | **15.9** : 1 | 4.5:1 | yes |
| Secondary text, axis | `#b9c1de` on `#0f1631` | **9.95** : 1 | 4.5:1 | yes |
| Full bubble, dark on both nights | `#f0762b` on `#0f1631` | **6.21** : 1 | 3:1 | yes |
| Ring, saved on Saturday | `#5a9cf2` on `#0f1631` | **6.33** : 1 | 3:1 | yes |
| Full bubble against ring | `#f0762b` on `#5a9cf2` | **1.01** : 1 | 3:1 | **no** |

**Colour-blind safety.** Orange and blue are safe for the three kinds of colour blindness, but equally bright.

![Chart 4 seen with protanopia, deuteranopia, tritanopia and in black and white](ex11-accessibility/cinderella.png)

**Alternative text.** Bubble chart on a time axis from 00:10 to 02:20: the Cinderella hour of 37 neighbourhoods on a Tuesday night. The size of a bubble is the number of residents. Full bubbles are dark on both nights, rings are saved on Saturday. The long description follows.

**Long description.** The first is Chiaravalle at 00:13. A group in the west follows between 00:36 and 00:41: Muggiano, Figino, Quinto Romano, Trenno, Quarto Cagnino. Quarto Oggiaro, a large ring with 31,000 residents, is at 00:56. The largest group is between 01:11 and 01:48, with Bicocca at 01:12 and the two largest rings, Villapizzone and Niguarda, at 01:26 and 01:27. The last three are at 02:15: Baggio, Forze Armate and Lorenteggio. Roserio, with 237 residents, turns dark at 20:32 and is not on the axis.

**After the check.** **Changed.** In the RAWGraphs export the two groups differed only by colour. Now they also differ by shape: full bubble or ring.

## Chart 5 · Saturday's night buses save 14 neighbourhoods. The other 24 stay dark.

![Two groups of horizontal bars on a time axis from 22:00 to 06:00: the time each neighbourhood spends in the dark on a Tuesday night, upper bar, and on a Saturday night, lower bar. The long description follows.](../charts/saturday.png)

**Contrast** (tool: WebAIM Contrast Checker)

| Pair | Colours | Ratio | Needed | Passes |
|---|---|---|---|---|
| Text | `#f6f2e7` on `#0f1631` | **15.9** : 1 | 4.5:1 | yes |
| Secondary text, axis | `#b9c1de` on `#0f1631` | **9.95** : 1 | 4.5:1 | yes |
| Tuesday bar | `#f0762b` on `#0f1631` | **6.21** : 1 | 3:1 | yes |
| Saturday bar | `#5a9cf2` on `#0f1631` | **6.33** : 1 | 3:1 | yes |
| Tuesday bar against Saturday bar | `#f0762b` on `#5a9cf2` | **1.01** : 1 | 3:1 | **no** |

**Colour-blind safety.** The two bars are equally bright, but position tells them apart: Tuesday is always the upper one. The two groups have their own titles.

![Chart 5 seen with protanopia, deuteranopia, tritanopia and in black and white](ex11-accessibility/saturday.png)

**Alternative text.** Two groups of horizontal bars on a time axis from 22:00 to 06:00: the time each neighbourhood spends in the dark on a Tuesday night, upper bar, and on a Saturday night, lower bar. The long description follows.

**Long description.** Left group, 14 neighbourhoods with one bar only: they go dark on Tuesday and not on Saturday. Among them Quarto Oggiaro, from 00:56 to 05:08, Villapizzone, from 01:26 to 04:24, and Niguarda, from 01:27 to 04:38. Right group, 24 neighbourhoods with two bars: dark on both nights. In 18 of them the Saturday bar is longer, mostly because on Sunday the first buses leave later. Baggio is dark from 02:15 to 04:38 on Tuesday and from 02:12 to 05:08 on Saturday; Bicocca from 01:12 to 04:43 and from 01:27 to 04:39.

**After the check.** **Not changed.** Position and titles already say what the colours say, and the text under the chart says that Tuesday is the upper bar.

## Chart 6 · At two in the morning Milan is almost three times bigger

![Two round maps with the Duomo in the centre and the same scale. Each dot is a neighbourhood, in its real direction, but its distance is the number of minutes it takes to get there. The long description follows.](../charts/swell.png)

**Contrast** (tool: WebAIM Contrast Checker)

| Pair | Colours | Ratio | Needed | Passes |
|---|---|---|---|---|
| Text | `#f6f2e7` on `#0f1631` | **15.9** : 1 | 4.5:1 | yes |
| Secondary text, axis | `#b9c1de` on `#0f1631` | **9.95** : 1 | 4.5:1 | yes |
| Dot inside the hour, on the disc | `#ffd56b` on `#182150` | **10.9** : 1 | 3:1 | yes |
| Dot outside the hour | `#f0762b` on `#0f1631` | **6.21** : 1 | 3:1 | yes |
| Yellow dot against orange dot | `#ffd56b` on `#f0762b` | **2.04** : 1 | 3:1 | **no** |
| Circles of 2, 3 and 4 hours | `#39436f` on `#0f1631` | **1.87** : 1 | 3:1 | **no** |

**Colour-blind safety.** Yellow and orange become two yellows for some readers, one lighter and one darker.

![Chart 6 seen with protanopia, deuteranopia, tritanopia and in black and white](ex11-accessibility/swell.png)

**Alternative text.** Two round maps with the Duomo in the centre and the same scale. Each dot is a neighbourhood, in its real direction, but its distance is the number of minutes it takes to get there. The long description follows.

**Long description.** On the left, leaving between 18:00 and 18:59, all 84 neighbourhoods are inside the circle of one hour, crowded near the centre: the typical trip home takes 27 minutes. On the right, leaving between 02:00 and 02:59 on a Tuesday night, only 44 are inside that circle. The others are spread out to four hours: Maciachini and Gratosoglio near two hours, Bicocca, Adriano and Vigentino near three, Quarto Oggiaro, Bovisasca, Trenno and Lambrate between three and four. The typical trip takes 78 minutes.

**After the check.** **Not changed.** The position says the same as the colour: yellow dots are inside the circle of one hour, orange dots are outside. The weak circles have their hours written next to them.
