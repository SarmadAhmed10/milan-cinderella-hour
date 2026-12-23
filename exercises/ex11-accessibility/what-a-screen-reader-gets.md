# What a screen reader gets from the PDF

Written by [`15_screen_reader.py`](../../scripts/15_screen_reader.py) from the tags of [the report](../../report/milan-cinderella-hour.pdf), in the order of the file. Language of the file: en. Pictures: 8, all with an alternative text.

## Page 1

- **Picture** Map of Milan made of dots, one for each census block, between 02:00 and 02:59 on a Tuesday night. The centre and some arms along the night bus lines are yellow: home within the hour. The areas between the arms and the edge of the city are blue: not.
- **P** Data Visualization 2026/27, University of Milano-Bicocca Project work, draft for feedback, 23 December 2026. All sections are complete; Appendix B comes after the feedback.
- **H1** Milan's Cinderella hour
- **P** Leave the Duomo at half past midnight and 98% of residents are home within the hour. Leave after two and it is 58%.
- **Text** Student name Sarmad Ahmed Repository github.com/SarmadAhmed10/milan-cinderella-hour Licence This work is licensed under CC BY 4.0 . Details: section 9.
- **P** Milan, 02:00 to 02:59, a Tuesday night. One dot for each census block. Yellow: home within the hour. Blue: not. The bright arms are the night buses.

## Page 2

- **H1** 1 · Research questions
- **H2** When does the night close the way home?
- **P** Q1 Until what time can you leave Piazza del Duomo and still be home within an hour by public transport, in each of Milan's 88 neighbourhoods?
- **P** Q2 How many residents lose their way home, minute by minute?
- **P** Q3 Which neighbourhoods does Saturday's night network save, and which does it leave in the dark?
- **P** Q4 How much bigger does Milan become at night, if we measure it in minutes?
- **P** Q1 is the primary question. Q2, Q3 and Q4 help to answer it.
- **H3** Why it matters
- **P** A timetable tells you when a bus leaves. It does not tell you until when you can still get home. That second answer is spread over hundreds of lines and thousands of stops, and nobody adds it up for you.
- **H3** For whom
- **P** For people who live in Milan and sometimes come home late: from an evening shift, a library, a theatre, a dinner. And for the people who plan the night network of the city.
- **H3** What makes it different
- **P** I cross two timetables with the homes of 1,361,461 residents, minute by minute. The unit is not a bus line. It is a person who wants to go home.
- **Text** Milan's Cinderella hour 2

## Page 3

- **P** 1 · Research questions
- **H2** One definition, four questions, six charts
- **H3** Home within the hour
- **P** At most 60 minutes from Piazza del Duomo to your door. Waiting, riding, changing and walking are all included.
- **H3** A neighbourhood goes dark
- **P** when, for an hour or more, fewer than half of its residents would be home within the hour. Before and after that, its light is on.
- **H3** Its Cinderella hour
- **P** is the last minute before the dark. Leave by then, or your neighbourhood turns into a pumpkin.
- **H3** Two nights
- **P** Tuesday 15 and Saturday 19 December 2026. From Monday to Thursday the same neighbourhoods go dark, on Sunday almost the same; Friday is like Saturday ( page 10 ).
- **Row** Chart | What you see | Answers | Tool
- **Row** 1 Heartbeat | The whole city, minute by minute | Q2 | ggplot2
- **Row** 2 Lights | Every census block, hour by hour, on both nights | Q1, Q2 | Matplotlib
- **Row** 3 Piano | 88 neighbourhoods as 88 keys, on a Tuesday | Q1 | Matplotlib
- **Row** 4 Pumpkins | The exact Cinderella hour of each neighbourhood | Q1, Q3 | RAWGraphs
- **Row** 5 Saturday | Who is saved, and who stays in the dark | Q3 | ggplot2
- **Row** 6 Distance | The city measured in minutes, at 18:00 and at 02:00 | Q4 | Matplotlib
- **Text** Milan's Cinderella hour 3

## Page 4

- **H1** 2 · About the data
- **H2** Two timetables, 5,898 census blocks, 88 neighbourhoods
- **Row** Dataset | Published by | What it measures | Variables I used | Place and time | The part I used
- **Row** City timetable (GTFS, ds929, version 426) | City of Milan; made by AMAT from ATM data | The planned service of buses, trams, trolleybuses and metro, stop by stop | line, trip, stop, position, arrival, departure, days of service | Milan and nearby towns, 1 to 24 December 2026 | 1,794,420 of 3,233,562 stop times: 15, 16, 19 and 20 December
- **Row** Train timetable (GTFS, 3z4k-mxz9) | Trenord, on Open Data Lombardia | The planned service of regional and suburban trains | the same | Lombardy, from 13 December 2026 | 40,669 of 44,688 stop times, the same days
- **Row** Residents of each census block | Istat | Who lives in each block, from registers and surveys | block code, residents, age, citizenship, work, families, cars | Milan, 31 December 2023 | 5,898 of 6,059 blocks: 1,361,461 of 1,371,499 residents
- **Row** Shapes of the census blocks | Istat | Where each block is | block code, shape | Lombardy, 2021 | the 7,095 blocks of Milan, of 99,886
- **Row** Neighbourhoods (NIL, ds964) | City of Milan | The borders of the 88 «nuclei d'identità locale» | number, name, border | Milan, city plan 2030 | all 88; one, Parco Sempione, has no residents
- **Row** Register of residents (ds27) | City of Milan | Residents by neighbourhood, age, citizenship | year, neighbourhood, residents | Milan, 1999 to 2025 | the year 2023, only to check the census
- **P** Why these data. I wanted people, not lines on a map. Only census blocks tell where people live with enough detail to ask if a stop is at walking distance, and only the full timetable tells what happens at 00:57.
- **P** A problem on the way. I also looked for income, to ask if poorer areas lose their ride first. Income exists by postcode, but I found no open map of the postcodes of Milan, so I left it out instead of guessing.
- **Text** Milan's Cinderella hour 4

## Page 5

- **P** 2 · About the data
- **H2** Good data, three traps
- **Text** 92% or 34%?
- **H3** The midnight trap
- **P** A night belongs to two dates. The bus of two o'clock on Tuesday night is filed under Wednesday. With Tuesday's file alone, 92% of residents seem to live in the dark. With both dates it is 34%.
- **Text** 10,038
- **H3** People with no home on the map
- **P** One tiny block next to the town hall has 10,038 residents and no homes. Istat places there the people without a home or a fixed address. The data do not say where they sleep, so I set them aside, and I say it here: this work is about getting home, and they are the residents it cannot describe.
- **Text** 1 of 87
- **H3** Names that do not match
- **P** To check the census against the city register I joined them by neighbourhood name: one match in 87, because of capitals, spaces and apostrophes. Joined by number: 87 of 87. The two sources agree (correlation 0.998, typical difference 3.2%).
- **H3** What I changed
- **P** Text to times, also past midnight ( 25:14 is 01:14). Stops to rides. Two timetables into one, joined by walking distance. Residents of 2023 to shapes of 2021 by block code: 5,898 of 5,898 matched. Nothing was estimated, no duplicate had to be removed.
- **H3** Limits
- **P** Planned service, not real: no delays, no strikes. Residents of 2023, timetable of 2026. Walks are straight lines × 1.3. 797 residents have no stop within a 10 minute walk.
- **P** Full log: cleaning report . Merges: merge log .
- **Text** Milan's Cinderella hour 5

## Page 6

- **H1** 3 · Sources and licences
- **H2** Every source allows reuse and asks for credit: CC BY 4.0
- **Row** Source and link to the data | Published by | Licence | Terms of use I checked (23 December 2026)
- **Row** City timetable, GTFS (ds929) | City of Milan, with AMAT | CC BY 4.0 , on the page of the file | Footer of the portal : the contents of the site are CC BY 4.0, unless clearly stated otherwise
- **Row** Neighbourhoods, NIL (ds964) Register of residents (ds27) | City of Milan | CC BY 4.0 , on the pages of the files
- **Row** Train timetable, GTFS (3z4k-mxz9) | Trenord, on the portal of the Lombardy Region | CC BY 4.0 , on the page of the dataset | Legal notes, section 5 : the licence is the one in the metadata of each dataset; always cite the source. The FAQ of the portal names another licence (IODL 2.0): I follow the legal notes
- **Row** Residents by census block, 2023 Shapes of the census blocks, 2021 | Istat | CC BY 4.0 | Legal notice : contents are CC BY 4.0, unless otherwise stated. Credit, link to the licence, say if you made changes
- **H3** Permissions
- **P** No written permission is needed: every licence allows adaptations, and the copy of the raw data in my repository.
- **H3** Other materials that are not mine
- **P** The typeface Atkinson Hyperlegible , SIL Open Font License 1.1. No images, icons or background maps by others. All the code is in my repository: it was written with AI (Appendix A).
- **H3** My Data Management project
- **P** Nothing in this work comes from it: other data, other questions, other charts.
- **P** The same check, with the same links, is in the README of my repository .
- **Text** Milan's Cinderella hour 6

## Page 7

- **H1** 4 · Methodology
- **H2** From six open files to this PDF: a line with seven stops
- **Row** Stop | What happens | Tool | Script | Result
- **Row** 1 | Data collection | Six open files, downloaded with a script on 23 December 2026 and never edited | Python 3.9.6 | 01_get_data.py | raw files and fingerprints
- **Row** 2 | Cleaning | Keep the four dates of the two nights. Turn text into minutes, also past midnight. Set aside the block of people with no fixed address | pandas 2.3.3 | 02_clean.py | rows before and after
- **Row** 3 | Merging | Residents to shapes by block code, blocks to neighbourhoods by position, trains to city stops by walking distance | Shapely 2.0.7, pyproj 3.6.1 | 02_clean.py | homes , stops
- **Row** 4 | Trips | The fastest way home to every block, for every minute of departure (next page) | own program, NumPy 2.0.2 | router.py | minutes home
- **Row** 5 | Aggregation | From blocks to neighbourhoods and to the city: shares, typical trips, longest time in the dark | pandas 2.3.3 | 04_tables.py | neighbourhoods , city by minute
- **Row** 6 | Checks | Try to break the result. Then calculate every number of this PDF a second time, with other code | Python 3.9.6 | 05_checks.py | checks , every number
- **Row** 7 | Charts | Six charts, three tools. The PDF is an HTML page printed with Chrome | Matplotlib 3.9.4, ggplot2 4.0.3 (R 4.6.1), RAWGraphs 2.1.0 | 06_charts.py | charts , tests
- **H3** Analytical techniques
- **P** Shares and medians weighted by residents. Trends minute by minute. Comparison of two nights and of two groups of blocks. Nine other sets of rules, to see if the answer changes.
- **H3** Reproducibility
- **P** In my repository: raw data in data/raw , transformations in scripts , data of each chart in data/processed , the method and the commands in the README . The chain was run twice, with the same numbers.
- **Text** Milan's Cinderella hour 7

## Page 8

- **P** 4 · Methodology
- **H2** One trip home, 8.5 million times
- **H3** The rules of a trip, the same for everybody
- **Row** Start | Piazza del Duomo, at the metro stop, once a minute from 18:00 to 06:00
- **Row** Walk | At 4.5 km/h, at most 10 minutes at a time. Streets are 1.3 times longer than the straight line
- **Row** Change | At least 3 minutes before every ride, the walk to the stop included
- **Row** Ride | Any bus, tram, trolleybus, metro or train of the two timetables
- **Row** On foot | If the whole way takes 30 minutes or less, you may simply walk
- **Row** Home | The middle of your census block
- **H3** How the computer finds the way
- **P** It reads the timetable as a careful person would: one ride at a time, in the order in which they leave. For each ride it asks a single question: can I be at this stop in time? If yes, it writes down when I would arrive at the next stop.
- **P** At the end every stop has the earliest time at which I can be there. Add the walk to the door, and you have the minutes home. The method is called Connection Scan Algorithm (Dibbelt and others) .
- **P** 721 departures × 2 nights × 5,898 blocks = 8.5 million trips.
- **H3** From blocks to neighbourhoods
- **P** For each neighbourhood and each minute: the part of its residents who would be home within 60 minutes. Half or more, the light is on. Then I look for the longest time without a break when it is off.
- **Text** Milan's Cinderella hour 8

## Page 9

- **P** 4 · Methodology
- **H2** One number followed back: 00:56, Quarto Oggiaro
- **P** Quarto Oggiaro has 30,753 residents. Leave the Duomo at 00:56 and 99% of them would be home within the hour. Leave at 00:57 and it is 0%. This is why, for one census block near via Grassi:
- **Picture** Two trips compared on a line of 60 minutes. Leave at 00:56: 48 minutes, home at 01:44. Leave at 00:57: 76 minutes, home at 02:13.
- **Text** 60 minutes Leave at 00:56 walk tram 12, 01:00 to 01:38 walk 48 minutes, home at 01:44 Leave at 00:57 walk too late for tram 12: wait tram 1, 01:27 to 02:07 walk 76 minutes, home at 02:13
- **H3** The same number, step by step
- **Row** 1 | Raw timetable, stop_times.txt in ds929_gtfs.zip : lines 2,660,296 and 2,660,321 | …_12_15373_82245768, 25:00:00 , stop 11491 (via Orefici, piazza Cordusio) …_12_15373_82245768, 25:38:24 , stop 10472 (via Grassi)
- **Row** 2 | One ride after the other: rides_tue.csv.gz | 25:00 becomes minute 1500 of the night. From the Duomo to stop 11491: 185 metres in a straight line, a walk of 3 minutes and 13 seconds
- **Row** 3 | Minutes home for every block: minutes_tue.npz | Block 151460005202: 48 minutes leaving at 00:56, 76 minutes leaving at 00:57 (13 seconds late for tram 12, then tram 1 from La Scala)
- **Row** 4 | neighbourhood_share_tue.csv , column 76 | 99.3% at 00:56, 0.0% at 00:57. In chart 3 the light ends here, in chart 4 it is the ring at 00:56, in chart 5 the bar starts here
- **Text** Milan's Cinderella hour 9

## Page 10

- **P** 4 · Methodology
- **H2** I tried to break the result
- **H3** What if my rules were different?
- **Row** Rule | Neighbourhoods that go dark Tuesday, Saturday | Residents in the dark Tuesday, Saturday
- **Row** As in the project | 38 | 24 | 34% | 18%
- **Row** Walks up to 8 minutes, not 10 | 44 | 29 | 42% | 26%
- **Row** Walks up to 15 minutes | 25 | 10 | 18% | 4%
- **Row** Limit of 45 minutes, not 60 | 36 | 26 | 40% | 29%
- **Row** Limit of 75 minutes | 36 | 21 | 30% | 14%
- **Row** 1 minute before each ride, not 3 | 36 | 18 | 31% | 13%
- **Row** 5 minutes before each ride | 38 | 24 | 34% | 18%
- **Row** Light on if 2 residents in 3 are home, not 1 in 2 | 44 | 27 | 34% | 18%
- **Row** Without the neighbourhood buses (BdQ) | 38 | 24 | 34% | 18%
- **Row** Without trains | 38 | 24 | 34% | 18%
- **P** The number on Tuesday moves between 25 and 44. How far people walk matters most. In every case Saturday is better than Tuesday.
- **H3** Five more tests
- **P** ATM's own website. Tram 12 at via Orefici: 40 times of 40 are the same as in my data, to the minute ( the comparison ).
- **P** A second planner. I solved the same trips with a different method (Dijkstra). 128,280 arrival times compared, 0 different.
- **P** The other nights. Monday, Wednesday and Thursday: the same 38 neighbourhoods as Tuesday. Sunday: 36 of them. Friday: the same 24 as Saturday ( the table ).
- **P** No borderline cases. On Tuesday the longest time in the dark is at most 24 minutes for the neighbourhoods that stay on, and at least 93 for the others. The limit of one hour falls in an empty space.
- **P** Every number, twice. A second script calculates the numbers of this PDF again from the data, with other code, and compares them with the printed text ( the list ).
- **H3** What I dropped
- **P** A first line chart (it needed a legend), a filled map (parks looked more important than people), a piano with two nights in one (unreadable), two versions of the bubble chart. All five are in my log of tests .
- **Text** Milan's Cinderella hour 10

## Page 11

- **H1** 5 · Findings
- **H2** What the night looks like in numbers
- **H3** 98% at 00:30, 58% after two
- **P** On a Tuesday, residents who would be home within the hour fall from 98% at 00:30 to a mean of 58% between 02:00 and 02:59. The lowest minute is 02:30: 46%. On Saturday the mean is 70%. From: share by minute, chart 1. Answers: Q2
- **H3** 38 neighbourhoods of 88 go dark on a Tuesday
- **P** The first Cinderella hour after midnight is Chiaravalle at 00:13; the last are Baggio, Forze Armate and Lorenteggio at 02:15. 462,045 residents, one in three, live in a block that goes dark. From: longest dark spell, charts 3 and 4. Answers: Q1
- **H3** One minute is enough
- **P** In Quarto Oggiaro (30,753 residents) 99% would be home within the hour leaving at 00:56, nobody leaving at 00:57. From: share by neighbourhood and minute, charts 3 and 4. Answers: Q1
- **H3** Saturday saves 14 neighbourhoods and leaves 24
- **P** 244,218 people live in the 14 that stay lit on Saturday. In 18 of the other 24, the dark is longer on Saturday than on Tuesday, mostly because Sunday's first buses leave later. From: Tuesday against Saturday, chart 5. Answers: Q3
- **H3** 27 minutes become 78
- **P** The typical trip home takes 27 minutes at 18:00 and 78 at 02:00 on a Tuesday, 2.9 times as long. On Saturday: 57. From: minutes home, weighted by residents, chart 6. Answers: Q4
- **H3** What surprised me: not who, but how
- **P** I expected different people in the dark. Age, citizenship and work are almost the same (foreign residents: 20% against 19%). What changes is cars: 77 for every 100 families in the dark blocks, 65 in the others. This does not prove that the missing buses cause the cars: the edge of a city has more cars for many reasons. From: residents of the two groups of blocks. Answers: Q1
- **H3** And our own campus?
- **P** Bicocca goes dark on both nights: on a Tuesday after 01:12, until 04:43; on a Saturday after 01:27, until 04:39. From: longest dark spell, chart 5. Answers: Q1, Q3
- **Text** Milan's Cinderella hour 11

## Page 12

- **H1** 6 · Visualisations and story
- **H2** At half past midnight almost everyone can get home. Then the city starts to blink.
- **Picture** Line chart: share of Milan's residents who would be home within an hour, for every minute of departure from Piazza del Duomo between 22:00 and 06:00, on a Tuesday and on a Saturday night. The long description follows.
- **P** Until 00:30 the night looks like the day. Then the metro stops and the line starts to beat: after two, each night line leaves the Duomo every half hour, and in between the way home closes. Between 02:00 and 02:59 the mean is 58% on Tuesday (thick line) and 70% on Saturday (thin line).
- **P** What it does not show. Real life: this is the planned service, without delays. A single minute can mislead, so I quote the mean of the hour.
- **Text** Chart 1 · Answers: Q2 Source: timetables by City of Milan (AMAT) and Trenord; residents by Istat. All CC BY 4.0 Tool: ggplot2 4.0.3 (R) Long description of this chart Milan's Cinderella hour 12

## Page 13

- **P** 6 · Visualisations and story
- **H2** Hour by hour, the edge of Milan switches off
- **Picture** Twelve small maps of Milan, six hours by two nights. Each dot is a census block; the brighter it is, the more often leaving the Duomo in that hour gets its residents home within 60 minutes. The long description follows.
- **P** Each dot is a census block, larger if more people live there. At midnight all the windows are lit. After two, the centre and some bright arms remain: they are the night buses that replace the metro. Between the arms the city is dark, and on Saturday a part of it lights up again.
- **P** What it does not show. Dots are placed in the middle of a block. People who work or study in Milan but are registered elsewhere are not in the data.
- **Text** Chart 2 · Answers: Q1, Q2 Source: timetables by City of Milan (AMAT) and Trenord; blocks and residents by Istat. All CC BY 4.0 Tool: Matplotlib 3.9.4 (Python) Long description of this chart Milan's Cinderella hour 13

## Page 14

- **P** 6 · Visualisations and story
- **H2** 88 neighbourhoods, 88 piano keys: on a Tuesday night, 38 fall silent
- **Picture** Piano roll with one column for each of Milan's 88 neighbourhoods, above a keyboard with 88 keys. Time goes down from 20:00 to 06:00. A column is lit while at least half of the residents would be home within the hour. The long description follows.
- **P** Time goes down, like the paper roll of a mechanical piano. On the right, near the Duomo, the notes never stop. On the left, one key after the other falls silent, and the name is written in the silence. You can listen to this night : each key plays when its last ride leaves.
- **P** What it does not show. A column is on or off, at half of the residents. Inside a neighbourhood, blocks can differ.
- **Text** Chart 3 · Answers: Q1 Source: timetables by City of Milan (AMAT) and Trenord; residents by Istat; neighbourhoods by City of Milan. All CC BY 4.0 Tool: Matplotlib 3.9.4 (Python) Long description of this chart Milan's Cinderella hour 14

## Page 15

- **P** 6 · Visualisations and story
- **H2** The pumpkin arrives between 00:13 and 02:15
- **Picture** Bubble chart on a time axis from 00:10 to 02:20: the Cinderella hour of 37 neighbourhoods on a Tuesday night. The size of a bubble is the number of residents. Full bubbles are dark on both nights, rings are saved on Saturday. The long description follows.
- **P** Size is the number of residents. Full bubbles are dark on both nights, rings are saved on Saturday. For one neighbourhood in three it happens before one o'clock. Most of the others follow by 01:48. Bicocca, home of our campus, is at 01:12.
- **P** What it does not show. Height has no meaning, it only makes room. Roserio (237 residents) goes dark at 20:32, off this axis.
- **Text** Chart 4 · Answers: Q1, Q3 Source: timetables by City of Milan (AMAT) and Trenord; residents by Istat; neighbourhoods by City of Milan. All CC BY 4.0 Tool: RAWGraphs 2.1.0, finished with a script Long description of this chart Milan's Cinderella hour 15

## Page 16

- **P** 6 · Visualisations and story
- **H2** Saturday's night buses save 14 neighbourhoods. The other 24 stay dark.
- **Picture** Two groups of horizontal bars on a time axis from 22:00 to 06:00: the time each neighbourhood spends in the dark on a Tuesday night, upper bar, and on a Saturday night, lower bar. The long description follows.
- **P** The upper bar is Tuesday, the lower bar is Saturday. On the left the lower bar is missing: on Saturday more lines run all night, like the 57 to Quarto Oggiaro and the N15 to Gratosoglio, and the light stays on. On the right, in 18 neighbourhoods of 24 the dark even lasts longer, mostly because Sunday's first buses leave later.
- **P** What it does not show. Some residents of a dark neighbourhood still have a way home.
- **Text** Chart 5 · Answers: Q3 Source: timetables by City of Milan (AMAT) and Trenord; residents by Istat; neighbourhoods by City of Milan. All CC BY 4.0 Tool: ggplot2 4.0.3 (R) Long description of this chart Milan's Cinderella hour 16

## Page 17

- **P** 6 · Visualisations and story
- **H2** At two in the morning Milan is almost three times bigger
- **Picture** Two round maps with the Duomo in the centre and the same scale. Each dot is a neighbourhood, in its real direction, but its distance is the number of minutes it takes to get there. The long description follows.
- **P** Direction is as on a map; distance is time. At 18:00, 84 neighbourhoods are less than an hour from the Duomo; at 02:00 on a Tuesday, 44. The others fly out to two, three, almost four hours: their way home is to wait for the morning. The typical trip grows from 27 to 78 minutes.
- **P** What it does not show. Three neighbourhoods that are far even in the evening are not drawn.
- **Text** Chart 6 · Answers: Q4 Source: timetables by City of Milan (AMAT) and Trenord; residents by Istat; neighbourhoods by City of Milan. All CC BY 4.0 Tool: Matplotlib 3.9.4 (Python) Long description of this chart Milan's Cinderella hour 17

## Page 18

- **H1** 7 · Answer and limits
- **H2** Until 00:56 in Quarto Oggiaro, until 01:12 in Bicocca, all night in Porta Romana
- **Text** Q1
- **P** Until what time can you leave Piazza del Duomo and still be home within an hour by public transport, in each of Milan's 88 neighbourhoods?
- **P** It depends on where you live. On a Tuesday night, in 46 neighbourhoods the way home never closes for long. In 38 it closes: in tiny Roserio at 20:32, in all the others between 00:13 (Chiaravalle) and 02:15 (Baggio, Forze Armate and Lorenteggio). Three are more than an hour away even in the evening, and one, Parco Sempione, has no residents. The minute for each neighbourhood is in charts 4 and 5.
- **Text** Q2
- **P** How many residents lose their way home, minute by minute?
- **P** At 00:30 almost nobody: 98% would be home within the hour. Between 02:00 and 02:59 it is 58% on a Tuesday and 70% on a Saturday. The way opens and closes every half hour, with the night buses, and returns to normal after 05:00.
- **Text** Q3
- **P** Which neighbourhoods does Saturday's night network save, and which does it leave in the dark?
- **P** It saves 14, home to 244,218 people, among them Quarto Oggiaro, Villapizzone, Niguarda and Gratosoglio. It leaves 24 in the dark, home to 186,109, among them Baggio, Adriano, Barona and Bicocca.
- **Text** Q4
- **P** How much bigger does Milan become at night, if we measure it in minutes?
- **P** Almost three times: the typical trip home grows from 27 minutes at 18:00 to 78 at 02:00 on a Tuesday, and to 57 on a Saturday.
- **Text** Milan's Cinderella hour 18

## Page 19

- **P** 7 · Answer and limits
- **H2** What these data cannot tell
- **H3** They describe a plan, not a night
- **P** I read the timetable, not the street. A bus that is late, full or cancelled is on time in my charts. How different the real night is, I cannot say.
- **H3** They count residents, not travellers
- **P** I know how many people live in a block. I do not know how many are at the Duomo at two in the morning, or would like to be. I cannot say how many people are left waiting.
- **H3** They start from one square
- **P** The Duomo is the centre of the night network. From the Navigli, from a hospital or from a factory the answer is different.
- **H3** They do not explain why
- **P** Dark blocks have more cars, but I cannot say that the missing buses are the reason. And a longer wait is not the only thing that matters at night: safety and price are not in my data.
- **H3** Small things to remember
- **P** Results are for two nights of December 2026, with the roadworks of those weeks. Residents are of 2023: new districts, like Cascina Merlata, are too small here. Walks are estimates, because I used no street map. If people walk for 15 minutes and not 10, the dark neighbourhoods on Tuesday are 25 and not 38.
- **H3** What someone could do next
- **P** Other starting points. The same program can start from any stop: a hospital at the end of a shift, a station after the last train.
- **P** The missing line. Which single new night line would give light back to most people? The table of the 24 neighbourhoods is a good place to start.
- **P** The real night. With open data on real arrival times, the plan could be compared with what happens.
- **P** Other cities. Timetables in the same format exist for many cities. Which one never turns into a pumpkin?
- **Text** Milan's Cinderella hour 19

## Page 20

- **H1** 8 · Exercises
- **H2** Nine exercises, each with its evidence
- **Row** No. | Exercise | Status | What you find | Evidence in my repository
- **Row** 1 | Your Learning Agreement | Mandatory | My plan for the use of AI | ex01-learning-agreement.md
- **Row** 4 | Quality assessment and cleaning of your data | Mandatory | Plan, log, before and after, limits. The midnight trap and the 10,038 people with no address | ex04-cleaning-report.md
- **Row** 5 | How the publishers of your data judge its quality | Optional | Istat's method note against the score of the European data portal | ex05-publishers-quality.pdf
- **Row** 6 | Merge different datasets | Optional | Three merges: from 0 to 6,059 matches, from 1 to 87, and by distance | ex06-merge-log.md
- **Row** 7 | Tests with several tools and libraries | Mandatory | 13 tests with four tools; 5 dropped, with the reason | ex07-tool-tests.md
- **Row** 8 | How your research questions changed | Optional | Five changes, from «last ride» to «home within the hour» | ex08-questions.md
- **Row** 9 | An alternative output | Optional | The night as a piano piece: page with sound | ex09-note.md
- **Row** 10 | A communication plan | Optional | One plan for residents, one for the people who plan the network | ex10-communication-plan.md
- **Row** 11 | Accessibility check | Mandatory | Contrast, colour blindness and alternative texts of the six charts; four charts changed | ex11-accessibility-report.md
- **P** All four mandatory exercises (1, 4, 7, 11) are here. Exercises 2 and 3 have no row: on 23 December 2026 they were not published yet.
- **Text** Milan's Cinderella hour 20

## Page 21

- **H1** 9 · Licence of this work
- **H2** Take it, change it, say where it comes from
- **P** «Milan's Cinderella hour» by Sarmad Ahmed is licensed under Creative Commons Attribution 4.0 International (CC BY 4.0) .
- **P** The licence covers this report, the charts, the texts, the exercises, the page with sound, the code and the processed data in my repository.
- **H3** Why it is compatible with my data
- **P** My charts are derivative works of the data. All my sources have the same licence, CC BY 4.0. It allows adaptations, also commercial ones, and it asks for three things: give credit, link the licence, say what was changed.
- **P** It has no ShareAlike, so it does not ask me to choose the same licence. It has no NoDerivatives, so I need no written permission. CC BY 4.0 is compatible with every one of my sources.
- **H3** How I respect them
- **P** Credit and licence are under every chart. The links are in section 3 and in my repository. What I changed is in section 2 and in the cleaning report.
- **H3** Why not a stricter licence
- **P** I could have forbidden commercial use or changes. But the data were given to me with open hands, and the people who could use this work best, the ones who plan the night network, may need to change it.
- **Text** Milan's Cinderella hour 21

## Page 22

- **H1** A · Generative AI Usage (appendix)
- **P** The tool of every row is Claude (Anthropic), model Claude Opus 5.6, in the Claude Code desktop app. I chose the idea, the plan for AI use and the place of the repository; Claude wrote the code, the charts and the first version of the texts; I answer for all of it. My plan is in Exercise 1 . No data, image or voice was generated by AI.
- **Row** Phase, date | Tool, model and purpose | Prompt and iterations | Verification, outcome and reason | Conversation
- **Row** 1 | Find, 23 Dec 2026 | Claude Opus 5.6. Ideas for a question; where to look for open data and licences | «…it should be different from anything done… you can give me ideas prompt me them i will select and then you complete the rest…» 2 iterations: my request, then my choices among four ideas and on the AI plan | Modified. Claude recommended another idea, on earthquakes. I chose this one. Every source and licence was opened on its own page | Part «find»
- **Row** 2 | Find, 23 Dec 2026 | Claude Opus 5.6. Claude read column names, some rows and the results of the scripts. Restricted | Same request, no new prompt: Claude went on step by step | Accepted. Why AI: I wanted code that fits the real files. All data are CC BY 4.0 and hold no personal data | Part «data»
- **Row** 3 | Clean, 23 Dec 2026 | Claude Opus 5.6. Code that cleans and joins the files; cleaning report | Same request, no new prompt: Claude went on step by step | Modified. A check against the city register showed a block with no homes: it was taken out. Reading only one date gave 92% of residents in the dark: corrected to 34% | Part «clean»
- **Row** 4 | Analyze, 23 Dec 2026 | Claude Opus 5.6. Code of the trip planner; definitions; other questions to compare | Same request, no new prompt: Claude went on step by step | Modified. «Last ride» became «home within the hour». A second planner compared 128,280 arrivals: 0 different | Part «analyze»
- **Row** 5 | Analyze, 23 Dec 2026 | Claude Opus 5.6. First draft of findings and answers. Restricted | Same request, no new prompt: Claude went on step by step | Modified. Why AI: to have a complete draft early. All the numbers were calculated a second time with other code ( list ): four mistakes corrected. I send this draft only after reading every sentence | Part «write»
- **Row** 6 | Visualize, 23 Dec 2026 | Claude Opus 5.6. Chart types to compare; code of the six charts and of the layout | Same request, no new prompt. 13 tests made by Claude | Modified. Five versions dropped; names, colours and line widths changed. Values compared with the tables | Part «charts»
- **Row** 7 | Visualize, 23 Dec 2026 | Claude Opus 5.6. Accessibility: colours, colour blindness, alternative texts | Same request, no new prompt: Claude went on step by step | Modified. WebAIM gave 1.01 to 1 between my two colours: lines and bubbles now differ also in shape | Part «access»
- **Row** 8 | Present, 23 Dec 2026 | Claude Opus 5.6. Texts of this PDF and of the exercises; page and sound of Exercise 9; check of the draft against the rules | «complete it properly read rules then give me to read then i will submit myself…» 1 more prompt | Modified. The draft was compared with the template and with the instructions of each exercise: the open parts were closed, one page was added to section 4 | Part «check»
- **Text** Milan's Cinderella hour 22
