# Every number of the report, calculated a second time

111 sentences of [the report](milan-cinderella-hour.pdf). [`14_every_number.py`](../scripts/14_every_number.py) calculates their numbers again from the data, with code that shares nothing with the other steps, writes the sentence and searches it in the text of the PDF. All of them are there, word for word. The tables of the checks (other rules, other nights, second planner) are read, not calculated again.

Use it to follow any number back to its file. Dates, versions and names of lines are not in the list.

| Page | What the report says | File | How to find the number |
|---|---|---|---|
| 1 | Leave the Duomo at half past midnight and 98% of residents are home within the hour. Leave after two and it is 58%. | [`city_by_minute.csv`](../data/processed/city_by_minute.csv) | column `tue`: row 00:30; mean of the 60 rows from 02:00 to 02:59 |
| 2 | the homes of 1,361,461 residents | [`homes.csv`](../data/processed/homes.csv) | sum of `residents` |
| 3 | At most 60 minutes from Piazza del Duomo to your door | [`scripts/night.py`](../scripts/night.py) | the definitions |
| 3 | Tuesday 15 and Saturday 19 December 2026. From Monday to Thursday the same neighbourhoods go dark, on Sunday almost the same; Friday is like Saturday | [`checks_c_neighbourhoods_by_night.csv`](../data/processed/checks_c_neighbourhoods_by_night.csv) | compare the columns of the seven nights |
| 3 | (page 10) | this PDF | the page of the checks |
| 4 | Two timetables, 5,898 census blocks, 88 neighbourhoods | [`homes.csv`](../data/processed/homes.csv) | count the rows; count the shapes in ds964 |
| 4 | version 426) | [`ds929_gtfs.zip`](../data/raw/ds929_gtfs.zip) | `feed_info.txt` |
| 4 | 1 to 24 December 2026 | [`ds929_gtfs.zip`](../data/raw/ds929_gtfs.zip) | `feed_info.txt`: first and last day |
| 4 | 1,794,420 of 3,233,562 stop times: 15, 16, 19 and 20 December | [`ds929_gtfs.zip`](../data/raw/ds929_gtfs.zip) | `stop_times.txt`: all the rows, and those of trips that run on the four dates |
| 4 | from 13 December 2026 | [`trenord_gtfs.zip`](../data/raw/trenord_gtfs.zip) | `calendar_dates.txt`: first date |
| 4 | 40,669 of 44,688 stop times, the same days | [`trenord_gtfs.zip`](../data/raw/trenord_gtfs.zip) | as above |
| 4 | 5,898 of 6,059 blocks: 1,361,461 of 1,371,499 residents | [`istat_Milano_2023_sezioni.xlsx`](../data/raw/istat_Milano_2023_sezioni.xlsx) | count the rows, sum of `P1` |
| 4 | the 7,095 blocks of Milan, of 99,886 | [`istat_R03_21.zip`](../data/raw/istat_R03_21.zip) | rows with `PRO_COM` = 15146 |
| 4 | all 88; one, Parco Sempione, has no residents | ds964, [`homes.csv`](../data/processed/homes.csv) | neighbourhood 8 is not in homes.csv |
| 4 | Milan, 1999 to 2025 | ds27 | first and last `Anno` |
| 5 | 92% or 34%? | [`checks_c_all_nights.csv`](../data/processed/checks_c_all_nights.csv) | row «evening only»; the second number is calculated from the minutes of each block |
| 5 | With Tuesday's file alone, 92% of residents seem to live in the dark. With both dates it is 34%. | [`checks_c_all_nights.csv`](../data/processed/checks_c_all_nights.csv) | the same |
| 5 | has 10,038 residents and no homes | [`istat_Milano_2023_sezioni.xlsx`](../data/raw/istat_Milano_2023_sezioni.xlsx) | the row with code 151468888888 |
| 5 | 1 of 87 | [`homes.csv`](../data/processed/homes.csv), ds27 | names written in the same way |
| 5 | one match in 87 | [`homes.csv`](../data/processed/homes.csv), ds27 | the same |
| 5 | Joined by number: 87 of 87 | [`homes.csv`](../data/processed/homes.csv), ds27 | join on the number of the neighbourhood |
| 5 | (correlation 0.998, typical difference 3.2%) | [`homes.csv`](../data/processed/homes.csv), ds27 | year 2023: correlation, and median of the differences |
| 5 | by block code: 5,898 of 5,898 matched | [`merge_counts.json`](../data/processed/merge_counts.json) | see Exercise 6 |
| 5 | 797 residents have no stop within a 10 minute walk | [`homes.csv`](../data/processed/homes.csv), [`stops.csv`](../data/processed/stops.csv) | distance to the nearest stop × 1.3, at 4.5 km/h |
| 7 | Six open files, downloaded with a script on 23 December 2026 | [`data/raw`](../data/raw) | count the files |
| 7 | Six charts, three tools | this PDF | pages with a chart; names after «Tool» |
| 7 | Nine other sets of rules | [`checks_b_other_rules.csv`](../data/processed/checks_b_other_rules.csv) | count the rules, without mine |
| 8 | One trip home, 8.5 million times | [`minutes_tue.npz`](../data/processed/minutes_tue.npz), [`minutes_sat.npz`](../data/processed/minutes_sat.npz) | rows × columns × 2 |
| 8 | 721 departures × 2 nights × 5,898 blocks = 8.5 million trips | [`minutes_tue.npz`](../data/processed/minutes_tue.npz), [`minutes_sat.npz`](../data/processed/minutes_sat.npz) | rows × columns × 2 |
| 8 | At 4.5 km/h, at most 10 minutes at a time. Streets are 1.3 times longer than the straight line | [`scripts/router.py`](../scripts/router.py) | the rules at the top of the file |
| 8 | At least 3 minutes before every ride | [`scripts/router.py`](../scripts/router.py) | the same |
| 8 | If the whole way takes 30 minutes or less | [`scripts/router.py`](../scripts/router.py) | the same |
| 9 | Quarto Oggiaro has 30,753 residents. Leave the Duomo at 00:56 and 99% of them would be home within the hour. Leave at 00:57 and it is 0%. | [`neighbourhood_share_tue.csv`](../data/processed/neighbourhood_share_tue.csv) | column 76, rows 00:56 and 00:57 |
| 9 | 48 minutes, home at 01:44 | [`minutes_tue.npz`](../data/processed/minutes_tue.npz) | block 151460005202, departure 00:56 |
| 9 | 76 minutes, home at 02:13 | [`minutes_tue.npz`](../data/processed/minutes_tue.npz) | block 151460005202, departure 00:57 |
| 9 | tram 12, 01:00 to 01:38 | [`rides_tue.csv.gz`](../data/processed/rides_tue.csv.gz) | line T12 from stop 11491 to stop 10472 |
| 9 | tram 1, 01:27 to 02:07 | [`rides_tue.csv.gz`](../data/processed/rides_tue.csv.gz) | line T1 from stop 11558 (La Scala) to stop 10472 |
| 9 | lines 2,660,296 and 2,660,321 | [`ds929_gtfs.zip`](../data/raw/ds929_gtfs.zip) | `stop_times.txt`: these two lines |
| 9 | _12_15373_82245768, 25:00:00, stop 11491 | [`ds929_gtfs.zip`](../data/raw/ds929_gtfs.zip) | `stop_times.txt`, line 2,660,296 |
| 9 | _12_15373_82245768, 25:38:24, stop 10472 | [`ds929_gtfs.zip`](../data/raw/ds929_gtfs.zip) | `stop_times.txt`, line 2,660,321 |
| 9 | 25:00 becomes minute 1500 of the night. From the Duomo to stop 11491: 185 metres in a straight line, a walk of 3 minutes and 13 seconds | [`stops.csv`](../data/processed/stops.csv) | distance between the two stops × 1.3, at 4.5 km/h |
| 9 | Block 151460005202: 48 minutes leaving at 00:56, 76 minutes leaving at 00:57 (13 seconds late for tram 12 | [`minutes_tue.npz`](../data/processed/minutes_tue.npz) | the same block |
| 9 | 99.3% at 00:56, 0.0% at 00:57 | [`neighbourhood_share_tue.csv`](../data/processed/neighbourhood_share_tue.csv) | column 76 |
| 10 | As in the project 38 24 34% 18% | [`checks_b_other_rules.csv`](../data/processed/checks_b_other_rules.csv) | the two rows «as in the project» |
| 10 | Walks up to 8 minutes, not 10 44 29 42% 26% | [`checks_b_other_rules.csv`](../data/processed/checks_b_other_rules.csv) | the two rows «walks up to 8 minutes» |
| 10 | Walks up to 15 minutes 25 10 18% 4% | [`checks_b_other_rules.csv`](../data/processed/checks_b_other_rules.csv) | the two rows «walks up to 15 minutes» |
| 10 | Limit of 45 minutes, not 60 36 26 40% 29% | [`checks_b_other_rules.csv`](../data/processed/checks_b_other_rules.csv) | the two rows «limit 45 minutes» |
| 10 | Limit of 75 minutes 36 21 30% 14% | [`checks_b_other_rules.csv`](../data/processed/checks_b_other_rules.csv) | the two rows «limit 75 minutes» |
| 10 | 1 minute before each ride, not 3 36 18 31% 13% | [`checks_b_other_rules.csv`](../data/processed/checks_b_other_rules.csv) | the two rows «1 minute before each ride» |
| 10 | 5 minutes before each ride 38 24 34% 18% | [`checks_b_other_rules.csv`](../data/processed/checks_b_other_rules.csv) | the two rows «5 minutes before each ride» |
| 10 | Light on if 2 residents in 3 are home, not 1 in 2 44 27 34% 18% | [`checks_b_other_rules.csv`](../data/processed/checks_b_other_rules.csv) | the two rows «ON when 2 residents in 3 are home» |
| 10 | Without the neighbourhood buses (BdQ) 38 24 34% 18% | [`checks_b_other_rules.csv`](../data/processed/checks_b_other_rules.csv) | the two rows «without neighbourhood buses (BdQ)» |
| 10 | Without trains 38 24 34% 18% | [`checks_b_other_rules.csv`](../data/processed/checks_b_other_rules.csv) | the two rows «without trains» |
| 10 | The number on Tuesday moves between 25 and 44. | [`checks_b_other_rules.csv`](../data/processed/checks_b_other_rules.csv) | smallest and largest |
| 10 | In every case Saturday is better than Tuesday. | [`checks_b_other_rules.csv`](../data/processed/checks_b_other_rules.csv) | compare the two nights |
| 10 | Tram 12 at via Orefici: 40 times of 40 | [`exercises/ex04-check-with-atm-website.md`](../exercises/ex04-check-with-atm-website.md) | count the times |
| 10 | 128,280 arrival times compared, 0 different | [`checks_a_second_planner.csv`](../data/processed/checks_a_second_planner.csv) | sum of the two rows |
| 10 | Monday, Wednesday and Thursday: the same 38 neighbourhoods as Tuesday. Sunday: 36 of them. Friday: the same 24 as Saturday | [`checks_c_neighbourhoods_by_night.csv`](../data/processed/checks_c_neighbourhoods_by_night.csv) | compare the columns |
| 10 | at most 24 minutes for the neighbourhoods that stay on, and at least 93 for the others | [`neighbourhoods.csv`](../data/processed/neighbourhoods.csv) | column `tue_dark_minutes` |
| 11 | fall from 98% at 00:30 to a mean of 58% between 02:00 and 02:59. The lowest minute is 02:30: 46%. On Saturday the mean is 70%. | [`city_by_minute.csv`](../data/processed/city_by_minute.csv) | columns `tue` and `sat` |
| 11 | 98% at 00:30, 58% after two | [`city_by_minute.csv`](../data/processed/city_by_minute.csv) | the same |
| 11 | 38 neighbourhoods of 88 go dark on a Tuesday | [`neighbourhoods.csv`](../data/processed/neighbourhoods.csv) | rows with `tue_kind` = goes dark |
| 11 | The first Cinderella hour after midnight is Chiaravalle at 00:13; the last are Baggio, Forze Armate and Lorenteggio at 02:15. 462,045 residents, one in three, live in a block that goes dark. | [`neighbourhoods.csv`](../data/processed/neighbourhoods.csv), [`blocks_at_times.csv`](../data/processed/blocks_at_times.csv) | column `tue_last`; blocks with `tue_kind` = goes dark |
| 11 | In Quarto Oggiaro (30,753 residents) 99% would be home within the hour leaving at 00:56, nobody leaving at 00:57. | [`neighbourhood_share_tue.csv`](../data/processed/neighbourhood_share_tue.csv) | column 76 |
| 11 | Saturday saves 14 neighbourhoods and leaves 24 | [`neighbourhoods.csv`](../data/processed/neighbourhoods.csv) | `tue_kind` and `sat_kind` |
| 11 | 244,218 people live in the 14 that stay lit on Saturday. In 18 of the other 24, the dark is longer on Saturday than on Tuesday, mostly because Sunday's first buses leave later. | [`neighbourhoods.csv`](../data/processed/neighbourhoods.csv) | sum of `residents`; `sat_dark_minutes` larger than `tue_dark_minutes` |
| 11 | 27 minutes become 78 | [`neighbourhoods.csv`](../data/processed/neighbourhoods.csv) | columns `tue_minutes_18` and `tue_minutes_02`, mean weighted by residents |
| 11 | The typical trip home takes 27 minutes at 18:00 and 78 at 02:00 on a Tuesday, 2.9 times as long. On Saturday: 57. | [`neighbourhoods.csv`](../data/processed/neighbourhoods.csv) | the same, and `sat_minutes_02` |
| 11 | (foreign residents: 20% against 19%). What changes is cars: 77 for every 100 families in the dark blocks, 65 in the others. | [`who.csv`](../data/processed/who.csv) | rows «goes dark, Tuesday» and «stays on, Tuesday» |
| 11 | Bicocca goes dark on both nights: on a Tuesday after 01:12, until 04:43; on a Saturday after 01:27, until 04:39. | [`neighbourhoods.csv`](../data/processed/neighbourhoods.csv) | row Bicocca |
| 12 | after two, each night line leaves the Duomo every half hour | [`rides_tue.csv.gz`](../data/processed/rides_tue.csv.gz), [`rides_sat.csv.gz`](../data/processed/rides_sat.csv.gz) | lines BN…: time between two departures, from 01:50 to 04:58 |
| 12 | Between 02:00 and 02:59 the mean is 58% on Tuesday (thick line) and 70% on Saturday (thin line). | [`city_by_minute.csv`](../data/processed/city_by_minute.csv) | mean of the 60 rows |
| 12 | Until half past midnight, 98 residents in 100 are home within the hour | [`city_by_minute.csv`](../data/processed/city_by_minute.csv) | smallest value from 18:00 to 00:30 |
| 12 | Until 00:30 the night looks like the day | [`city_by_minute.csv`](../data/processed/city_by_minute.csv) | the same |
| 12 | the metro: 05:55, on Sunday 06:15 | [`rides_tue.csv.gz`](../data/processed/rides_tue.csv.gz), [`rides_sat.csv.gz`](../data/processed/rides_sat.csv.gz) | lines M1 to M5 from the stops DUOMO: first departure after 03:00 |
| 12 | 00:39, the last metro leaves the Duomo | [`rides_tue.csv.gz`](../data/processed/rides_tue.csv.gz) | the same, last departure before 03:00 |
| 13 | 95% 00:00-00:59 73% 01:00-01:59 58% 02:00-02:59 59% 03:00-03:59 71% 04:00-04:59 97% 05:00-05:59 95% 79% 70% 70% 73% 94% | [`city_by_minute.csv`](../data/processed/city_by_minute.csv) | mean of each hour: first Tuesday, then Saturday |
| 14 | 88 neighbourhoods, 88 piano keys: on a Tuesday night, 38 fall silent | [`neighbourhoods.csv`](../data/processed/neighbourhoods.csv) | rows with `tue_kind` = goes dark |
| 14 | Low notes: 10 km from the Duomo | [`neighbourhoods.csv`](../data/processed/neighbourhoods.csv) | largest `km_from_duomo` |
| 15 | The pumpkin arrives between 00:13 and 02:15 | [`neighbourhoods.csv`](../data/processed/neighbourhoods.csv) | column `tue_last` |
| 15 | For one neighbourhood in three it happens before one o'clock. Most of the others follow by 01:48. | [`neighbourhoods.csv`](../data/processed/neighbourhoods.csv) | `tue_last`: 13 of 37 before 01:00, then 21 |
| 15 | Bicocca, home of our campus, is at 01:12. | [`neighbourhoods.csv`](../data/processed/neighbourhoods.csv) | row Bicocca |
| 15 | Roserio (237 residents) goes dark at 20:32 | [`neighbourhoods.csv`](../data/processed/neighbourhoods.csv) | row Roserio |
| 16 | Saturday's night buses save 14 neighbourhoods. The other 24 stay dark. | [`neighbourhoods.csv`](../data/processed/neighbourhoods.csv) | `tue_kind` and `sat_kind` |
| 16 | Saved on Saturday: 14 neighbourhoods | [`neighbourhoods.csv`](../data/processed/neighbourhoods.csv) | the same |
| 16 | In the dark on both nights: 24 neighbourhoods | [`neighbourhoods.csv`](../data/processed/neighbourhoods.csv) | the same |
| 16 | on Saturday more lines run all night, like the 57 to Quarto Oggiaro and the N15 to Gratosoglio | [`rides_tue.csv.gz`](../data/processed/rides_tue.csv.gz), [`rides_sat.csv.gz`](../data/processed/rides_sat.csv.gz) | lines B57 and BN15 between 02:00 and 04:30 |
| 16 | in 18 neighbourhoods of 24 the dark even lasts longer | [`neighbourhoods.csv`](../data/processed/neighbourhoods.csv) | `sat_dark_minutes` larger than `tue_dark_minutes` |
| 16 | Bovisasca Quarto Oggiaro Parco Forlanini Lambrate - Ortica Villapizzone Greco Niguarda Morivione Vigentino Taliedo - Forlanini Gratosoglio Ronchetto delle Rane Maciachini Lorenteggio 7k 31k 2k 12k 39k 16k 35k 8k 16k 19k 18k <1k 25k 15k 00:56 00:56 01:15 01:19 01:26 01:27 01:27 01:32 01:32 01:33 01:42 01:42 01:48 02:15 | [`neighbourhoods.csv`](../data/processed/neighbourhoods.csv) | the 14 names, residents and times of chart 5 |
| 16 | Roserio (from 20:32) Chiaravalle Parco delle Abbazie Ponte Lambro Quintosole Bosco in Città Figino Muggiano Quinto Romano Quarto Cagnino Trenno Cantalupa Bruzzano Parco Nord Bicocca Adriano Certosa - Musocco Stadio Stephenson Ronchetto sul Naviglio Scalo Romana Barona Baggio Forze Armate <1k 1k <1k 5k <1k <1k 2k 3k 5k 10k 4k <1k 12k <1k 9k 17k 9k 13k <1k 14k 11k 16k 29k 23k 00:13 00:23 00:25 00:34 00:36 00:36 00:36 00:36 00:41 00:41 00:50 01:11 01:11 01:12 01:19 01:26 01:26 01:26 01:27 01:32 01:42 02:15 02:15 | [`neighbourhoods.csv`](../data/processed/neighbourhoods.csv) | the 24 names, residents and times of chart 5 |
| 17 | At 18:00, 84 neighbourhoods are less than an hour from the Duomo; at 02:00 on a Tuesday, 44. The others fly out to two, three, almost four hours | [`neighbourhoods.csv`](../data/processed/neighbourhoods.csv) | columns `tue_minutes_18` and `tue_minutes_02` |
| 17 | The typical trip grows from 27 to 78 minutes. | [`neighbourhoods.csv`](../data/processed/neighbourhoods.csv) | mean weighted by residents |
| 17 | Three neighbourhoods that are far even in the evening are not drawn | [`neighbourhoods.csv`](../data/processed/neighbourhoods.csv) | `tue_kind` = out of reach |
| 18 | Until 00:56 in Quarto Oggiaro, until 01:12 in Bicocca, all night in Porta Romana | [`neighbourhoods.csv`](../data/processed/neighbourhoods.csv) | column `tue_last` |
| 18 | in 46 neighbourhoods the way home never closes for long. In 38 it closes: in tiny Roserio at 20:32, in all the others between 00:13 (Chiaravalle) and 02:15 (Baggio, Forze Armate and Lorenteggio). Three are more than an hour away even in the evening | [`neighbourhoods.csv`](../data/processed/neighbourhoods.csv) | columns `tue_kind` and `tue_last` |
| 18 | At 00:30 almost nobody: 98% would be home within the hour. Between 02:00 and 02:59 it is 58% on a Tuesday and 70% on a Saturday. | [`city_by_minute.csv`](../data/processed/city_by_minute.csv) | columns `tue` and `sat` |
| 18 | returns to normal after 05:00 | [`city_by_minute.csv`](../data/processed/city_by_minute.csv) | column `tue`: above 90% from 05:06 |
| 18 | It saves 14, home to 244,218 people, among them Quarto Oggiaro, Villapizzone, Niguarda and Gratosoglio. It leaves 24 in the dark, home to 186,109, among them Baggio, Adriano, Barona and Bicocca. | [`neighbourhoods.csv`](../data/processed/neighbourhoods.csv) | `tue_kind`, `sat_kind`, sum of `residents` |
| 18 | the typical trip home grows from 27 minutes at 18:00 to 78 at 02:00 on a Tuesday, and to 57 on a Saturday. | [`neighbourhoods.csv`](../data/processed/neighbourhoods.csv) | mean weighted by residents |
| 19 | If people walk for 15 minutes and not 10, the dark neighbourhoods on Tuesday are 25 and not 38. | [`checks_b_other_rules.csv`](../data/processed/checks_b_other_rules.csv) | row «walks up to 15 minutes» |
| 19 | The table of the 24 neighbourhoods | [`neighbourhoods.csv`](../data/processed/neighbourhoods.csv) | dark on both nights |
| 20 | the 10,038 people with no address | [`istat_Milano_2023_sezioni.xlsx`](../data/raw/istat_Milano_2023_sezioni.xlsx) | the row with code 151468888888 |
| 20 | from 0 to 6,059 matches, from 1 to 87, and by distance | [`merge_counts.json`](../data/processed/merge_counts.json) | see Exercise 6 |
| 20 | 13 tests with four tools; 5 dropped | [`exercises/ex07-tool-tests.md`](../exercises/ex07-tool-tests.md) | count the rows |
| 20 | Five changes, from «last ride» | [`exercises/ex08-questions.md`](../exercises/ex08-questions.md) | count the rows |
| 20 | of the six charts; four charts changed | [`exercises/ex11-accessibility-report.md`](../exercises/ex11-accessibility-report.md) | blocks that start with «Changed» |
| 22 | Reading only one date gave 92% of residents in the dark: corrected to 34% | [`checks_c_all_nights.csv`](../data/processed/checks_c_all_nights.csv) | row «evening only», and Tuesday |
| 22 | compared 128,280 arrivals: 0 different | [`checks_a_second_planner.csv`](../data/processed/checks_a_second_planner.csv) | sum of the two rows |
| 22 | 13 tests made by Claude | [`exercises/ex07-tool-tests.md`](../exercises/ex07-tool-tests.md) | count the rows |
| 22 | Five versions dropped | [`exercises/ex07-tool-tests.md`](../exercises/ex07-tool-tests.md) | rows with «Dropped» |
| 22 | WebAIM gave 1.01 to 1 between my two colours | [`contrast_webaim.json`](../data/processed/contrast_webaim.json) | #f0762b against #5a9cf2 |
