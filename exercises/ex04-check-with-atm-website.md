# A check from outside: my times against ATM's own website

On 23 December 2026 the page of ATM ([GiroMilano](https://giromilano.atm.it/), «Search for stops», stop **11491**, Via Orefici P.za Cordusio, tram **12** towards Roserio; timetable in force since 17 September 2026) was compared with the rides in my cleaned files. This is the tram that decides the Cinderella hour of Quarto Oggiaro.

| | ATM website | My data (`rides_tue.csv.gz`, `rides_sat.csv.gz`) | The same |
|---|---|---|---|
| Monday to Friday, 21:00 to 01:59 | 21:09 21:22 21:38 21:55 22:13 22:30 22:47 23:06 23:24 23:42 00:00 00:18 00:40 **01:00** 01:30 | 21:09 21:22 21:38 21:55 22:13 22:30 22:47 23:06 23:24 23:42 00:00 00:18 00:40 **01:00** 01:30 | 15 of 15 |
| Monday to Friday, 05:00 to 06:59 | 05:38 05:47 05:55 06:03 06:11 06:19 06:27 06:35 06:43 06:53 | 05:38 05:47 05:55 06:03 06:11 06:19 06:27 06:35 06:43 06:53 | 10 of 10 |
| Saturday, 21:00 to 01:59 | 21:08 21:23 21:38 21:54 22:10 22:28 22:47 23:06 23:25 23:42 23:59 00:17 00:40 01:00 01:30 | 21:08 21:23 21:38 21:54 22:10 22:28 22:47 23:06 23:25 23:42 23:59 00:17 00:40 01:00 01:30 | 15 of 15 |

**40 of 40 times are the same, to the minute.** The website and the open data have the same origin, so this does not prove that the trams are on time. It proves that I read the files in the right way, also after midnight.

**How to repeat it:** open GiroMilano, choose «Search for stops», write 11491, open tram 12.
