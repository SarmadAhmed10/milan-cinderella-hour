"""Step 11. The report: one HTML page for each slide, printed to PDF by a private headless Chrome.

  report/milan-cinderella-hour.pdf            the public version, without student number and e-mail
  private/Ahmed_Data-Visualization_DRAFT.pdf  the version for the course (never in the repository)

Most numbers of the text come from data/processed/facts.json, a few are written here. Step 14 calculates all of
them again with other code and compares them with the printed PDF. The student number and the e-mail are read
from private/identity.json, which is not in the repository.
"""
import html
import json
import re
import subprocess

from router import ROOT

F = json.loads((ROOT / "data/processed/facts.json").read_text(encoding="utf-8"))
ALT = json.loads((ROOT / "scripts/alt_texts.json").read_text(encoding="utf-8"))
REPO = "https://github.com/SarmadAhmed10/milan-cinderella-hour"
PAGE = "https://sarmadahmed10.github.io/milan-cinderella-hour/"
CCBY = "https://creativecommons.org/licenses/by/4.0/"
n = lambda v: f"{v:,}"
r0 = lambda v: f"{v:.0f}"
QO, BI = F["Quarto Oggiaro"], F["Bicocca"]
link = lambda url, text: f'<a href="{url}">{text}</a>'
repo = lambda path, text=None: link(f"{REPO}/blob/main/{path}", text or path)

CSS = """
@font-face{font-family:"Atkinson Hyperlegible Next";src:url(FONTS/AtkinsonHyperlegibleNext-Regular.ttf);font-weight:400}
@font-face{font-family:"Atkinson Hyperlegible Next";src:url(FONTS/AtkinsonHyperlegibleNext-SemiBold.ttf);font-weight:600}
@font-face{font-family:"Atkinson Hyperlegible Next";src:url(FONTS/AtkinsonHyperlegibleNext-Bold.ttf);font-weight:700}
@font-face{font-family:"Atkinson Hyperlegible Next SemiBold";src:url(FONTS/AtkinsonHyperlegibleNext-SemiBold.ttf)}
@font-face{font-family:"Atkinson Hyperlegible Mono";src:url(FONTS/AtkinsonHyperlegibleMono-Regular.ttf)}
@page{size:1280px 720px;margin:0}
*{box-sizing:border-box;margin:0;padding:0}
html{-webkit-print-color-adjust:exact;print-color-adjust:exact}
body{font:17px/1.45 "Atkinson Hyperlegible Next",sans-serif}
.page{width:1280px;height:720px;position:relative;overflow:hidden;break-after:page;padding:34px 60px 0}
.day{background:#faf6ec;color:#141a33;--accent:#b5440b;--soft:#4b5270;--line:#d8cfb9;--card:#f1ead9;--blue:#2457ad}
.night{background:#0f1631;color:#f6f2e7;--accent:#ffd56b;--soft:#b9c1de;--line:#39436f;--card:#182150;--blue:#5a9cf2}
.sec{font-weight:600;font-size:17px;line-height:1.45;color:var(--accent);margin-bottom:5px}
.title{font-size:36px;line-height:1.12;font-weight:700;letter-spacing:-.01em;margin-bottom:20px;text-wrap:balance}
.night .title{font-size:30px;margin-bottom:10px}
h3{font-size:19px;font-weight:600;line-height:1.25;margin-bottom:5px}
a{color:inherit;text-decoration:underline;text-underline-offset:2px;text-decoration-thickness:1px}
p+p{margin-top:9px}
.foot{position:absolute;left:60px;right:60px;bottom:17px;display:flex;align-items:center;gap:16px;font-size:13px;color:var(--soft)}
.foot .bar{flex:1;height:1px;background:var(--line);position:relative}
.foot .bar i{position:absolute;top:-4px;width:9px;height:9px;border-radius:50%;background:var(--accent)}
.grid{display:grid;gap:26px 34px}
.two{grid-template-columns:1fr 1fr}
.three{grid-template-columns:1fr 1fr 1fr}
table{border-collapse:collapse;width:100%;font-size:14.6px;line-height:1.36}
th{text-align:left;font-weight:600;color:var(--soft);padding:0 14px 6px 0;border-bottom:1.5px solid var(--soft);vertical-align:bottom}
td{padding:7px 14px 7px 0;border-bottom:1px solid var(--line);vertical-align:top}
td:last-child,th:last-child{padding-right:0}
.num{font-variant-numeric:tabular-nums;white-space:nowrap}
.mono b{font-weight:400;color:var(--accent)}
.mono{font-family:"Atkinson Hyperlegible Mono",monospace;font-size:.93em}
.wrap .num{white-space:normal}
.big{font-size:54px;font-weight:700;line-height:1;letter-spacing:-.02em}
.soft{color:var(--soft)}
.q{font-weight:700;color:var(--accent)}
.todo{display:inline-block;border:1.5px dashed var(--accent);border-radius:5px;padding:1px 8px;font-size:14px;color:var(--accent);font-weight:600}
.chart svg{display:block;width:100%;height:auto}
.under{display:grid;grid-template-columns:1fr 392px;gap:32px;margin-top:7px;font-size:14.7px;line-height:1.36}
.under p+p{margin-top:5px}
.meta{font-size:12.8px;line-height:1.38;color:var(--soft);border-left:1px solid var(--line);padding-left:18px}
.meta b{color:var(--accent);font-weight:600}
sup{font-size:.7em}
.line td.stop{position:relative;border-bottom:0;padding:0}
.line td.stop::before{content:"";position:absolute;left:12px;top:0;bottom:-1px;width:4px;background:var(--accent)}
.line tr:first-child td.stop::before{top:20px}
.line tr:last-child td.stop::before{bottom:auto;height:20px}
.line td.stop i{position:absolute;left:0;top:6px;width:28px;height:28px;border-radius:50%;background:#faf6ec;border:4px solid var(--accent);font-style:normal;font-weight:700;font-size:14px;line-height:20px;text-align:center}
"""
pages = []


def page(kind, section, title, body, style=""):
    pages.append((kind, section, title, body, style))


def svg(name):
    """Put a chart inside the page. The identifiers of each drawing get their own prefix, so they never mix."""
    text = (ROOT / "charts" / f"{name}.svg").read_text(encoding="utf-8")
    text = re.sub(r"<\?xml.*?\?>|<!DOCTYPE.*?>|<metadata>.*?</metadata>", "", text, flags=re.S)
    text = re.sub(r'\bid="', f'id="{name}-', text)
    text = re.sub(r"url\((['\"]?)#", rf"url(\1#{name}-", text)
    text = re.sub(r'(xlink:href|href)="#', rf'\1="#{name}-', text)
    if "viewBox" not in text[:600]:
        w, h = re.search(r"width=['\"]([\d.]+)[a-z]*['\"]", text).group(1), re.search(r"height=['\"]([\d.]+)[a-z]*['\"]", text).group(1)
        text = text.replace("<svg ", f'<svg viewBox="0 0 {w} {h}" ', 1)
    return text.replace("<svg ", '<svg aria-hidden="true" ', 1)


charts = []


def for_screen_readers(text):
    """Chrome writes an alternative text into the PDF only for <img>, not for drawings. So every drawing gets
    an empty, transparent image of the same size on top of it, which carries its alternative text."""
    blank = "data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7"
    return f'<img src="{blank}" alt="{html.escape(text)}" style="position:absolute;left:0;top:0;width:100%;height:100%">'


def chart(name, answers, tool, data, see, limits, width=1160):
    alt = ALT[name]
    charts.append(name)
    source = "Source: " + data + ". All CC BY 4.0"
    page("night", "6 · Visualisations and story", alt["title"],
         f'<div class="chart" style="position:relative;width:{width}px;margin:0 auto">{svg(name)}{for_screen_readers(alt["short"])}</div>'
         f'<div class="under"><div><p>{see}</p><p class="soft"><b>What it does not show.</b> {limits}</p></div>'
         f'<div class="meta"><b>Chart {len(charts)} · Answers: {answers}</b><br>{source}<br>Tool: {tool}<br>'
         f'{link(f"{REPO}/blob/main/exercises/ex11-accessibility-report.md", "Long description of this chart")}</div></div>')


# ------------------------------------------------------------------------------------------------ 1
page("day", "1 · Research questions", "When does the night close the way home?", f"""
<div class="grid" style="grid-template-columns:680px 1fr;gap:56px">
<div>
 <p style="font-size:34px;line-height:1.28;font-weight:600"><span class="q">Q1</span> Until what time can you leave Piazza del Duomo and still be home within an hour by public transport, in each of Milan's 88 neighbourhoods?</p>
 <div style="margin-top:38px;font-size:22px;line-height:1.4">
 <p><span class="q">Q2</span> How many residents lose their way home, minute by minute?</p>
 <p style="margin-top:14px"><span class="q">Q3</span> Which neighbourhoods does Saturday's night network save, and which does it leave in the dark?</p>
 <p style="margin-top:14px"><span class="q">Q4</span> How much bigger does Milan become at night, if we measure it in minutes?</p></div>
 <p class="soft" style="margin-top:30px">Q1 is the primary question. Q2, Q3 and Q4 help to answer it.</p>
</div>
<div style="border-left:1px solid var(--line);padding-left:34px;font-size:18.5px">
 <h2>Why it matters</h2>
 <p>A timetable tells you when a bus leaves. It does not tell you until when you can still get home. That second answer is spread over hundreds of lines and thousands of stops, and nobody adds it up for you.</p>
 <h2 style="margin-top:22px">For whom</h2>
 <p>For people who live in Milan and sometimes come home late: from an evening shift, a library, a theatre, a dinner. And for the people who plan the night network of the city.</p>
 <h2 style="margin-top:22px">What makes it different</h2>
 <p>I cross two timetables with the homes of {n(F['residents'])} residents, minute by minute. The unit is not a bus line. It is a person who wants to go home.</p>
</div></div>""")

page("day", "1 · Research questions", "One definition, four questions, six charts", f"""
<div class="grid" style="grid-template-columns:500px 1fr;gap:52px">
<div>
 <h2>Home within the hour</h2>
 <p>At most 60 minutes from Piazza del Duomo to your door. Waiting, riding, changing and walking are all included.</p>
 <h2 style="margin-top:22px">A neighbourhood goes dark</h2>
 <p>when, for an hour or more, fewer than half of its residents would be home within the hour. Before and after that, its light is on.</p>
 <h2 style="margin-top:22px">Its Cinderella hour</h2>
 <p>is the last minute before the dark. Leave by then, or your neighbourhood turns into a pumpkin.</p>
 <h2 style="margin-top:22px">Two nights</h2>
 <p>Tuesday 15 and Saturday 19 December 2026. From Monday to Thursday the same neighbourhoods go dark, on Sunday almost the same; Friday is like Saturday (<a href="#check">page CHECK_PAGE</a>).</p>
</div>
<table><thead><tr><th>Chart</th><th>What you see</th><th>Answers</th><th>Tool</th></tr></thead><tbody>
<tr><td><b>1 Heartbeat</b></td><td>The whole city, minute by minute</td><td class="q">Q2</td><td>ggplot2</td></tr>
<tr><td><b>2 Lights</b></td><td>Every census block, hour by hour, on both nights</td><td class="q">Q1, Q2</td><td>Matplotlib</td></tr>
<tr><td><b>3 Piano</b></td><td>88 neighbourhoods as 88 keys, on a Tuesday</td><td class="q">Q1</td><td>Matplotlib</td></tr>
<tr><td><b>4 Pumpkins</b></td><td>The exact Cinderella hour of each neighbourhood</td><td class="q">Q1, Q3</td><td>RAWGraphs</td></tr>
<tr><td><b>5 Saturday</b></td><td>Who is saved, and who stays in the dark</td><td class="q">Q3</td><td>ggplot2</td></tr>
<tr><td><b>6 Distance</b></td><td>The city measured in minutes, at 18:00 and at 02:00</td><td class="q">Q4</td><td>Matplotlib</td></tr>
</tbody></table></div>""")

# ------------------------------------------------------------------------------------------------ 2
page("day", "2 · About the data", "Two timetables, 5,898 census blocks, 88 neighbourhoods", """
<table class="wrap" style="font-size:14px;table-layout:fixed"><thead><tr><th style="width:178px">Dataset</th><th style="width:146px">Published by</th><th style="width:232px">What it measures</th><th style="width:218px">Variables I used</th><th style="width:160px">Place and time</th><th>The part I used</th></tr></thead><tbody>
<tr><td><b>City timetable</b> (GTFS, ds929, version 426)</td><td>City of Milan; made by AMAT from ATM data</td><td>The planned service of buses, trams, trolleybuses and metro, stop by stop</td><td>line, trip, stop, position, arrival, departure, days of service</td><td>Milan and nearby towns, 1 to 24 December 2026</td><td class="num">1,794,420 of 3,233,562 stop times: 15, 16, 19 and 20 December</td></tr>
<tr><td><b>Train timetable</b> (GTFS, 3z4k-mxz9)</td><td>Trenord, on Open Data Lombardia</td><td>The planned service of regional and suburban trains</td><td>the same</td><td>Lombardy, from 13 December 2026</td><td class="num">40,669 of 44,688 stop times, the same days</td></tr>
<tr><td><b>Residents of each census block</b></td><td>Istat</td><td>Who lives in each block, from registers and surveys</td><td>block code, residents, age, citizenship, work, families, cars</td><td>Milan, 31 December 2023</td><td class="num">5,898 of 6,059 blocks: 1,361,461 of 1,371,499 residents</td></tr>
<tr><td><b>Shapes of the census blocks</b></td><td>Istat</td><td>Where each block is</td><td>block code, shape</td><td>Lombardy, 2021</td><td class="num">the 7,095 blocks of Milan, of 99,886</td></tr>
<tr><td><b>Neighbourhoods</b> (NIL, ds964)</td><td>City of Milan</td><td>The borders of the 88 «nuclei d'identità locale»</td><td>number, name, border</td><td>Milan, city plan 2030</td><td class="num">all 88; one, Parco Sempione, has no residents</td></tr>
<tr><td><b>Register of residents</b> (ds27)</td><td>City of Milan</td><td>Residents by neighbourhood, age, citizenship</td><td>year, neighbourhood, residents</td><td>Milan, 1999 to 2025</td><td>the year 2023, only to check the census</td></tr>
</tbody></table>
<div class="grid two" style="margin-top:20px;gap:40px">
<p><b>Why these data.</b> I wanted people, not lines on a map. Only census blocks tell where people live with enough detail to ask if a stop is at walking distance, and only the full timetable tells what happens at 00:57.</p>
<p style="margin-top:0"><b>A problem on the way.</b> I also looked for income, to ask if poorer areas lose their ride first. Income exists by postcode, but I found no open map of the postcodes of Milan, so I left it out instead of guessing.</p></div>""")

page("day", "2 · About the data", "Good data, three traps", f"""
<div class="grid three" style="gap:30px">
<div><div class="big" style="color:var(--accent)">{r0(F['nights']['Tuesday, one day only'][1])}% <span style="font-size:27px;color:var(--ink)">or</span> {r0(F['tue_dark_share'])}%?</div>
<h2 style="margin-top:14px">The midnight trap</h2><p>A night belongs to two dates. The bus of two o'clock on Tuesday night is filed under Wednesday. With Tuesday's file alone, {r0(F['nights']['Tuesday, one day only'][1])}% of residents seem to live in the dark. With both dates it is {r0(F['tue_dark_share'])}%.</p></div>
<div><div class="big" style="color:var(--accent)">{n(F['placeholder'])}</div>
<h2 style="margin-top:14px">People with no home on the map</h2><p>One tiny block next to the town hall has {n(F['placeholder'])} residents and no homes. Istat places there the people without a home or a fixed address. The data do not say where they sleep, so I set them aside, and I say it here: this work is about getting home, and they are the residents it cannot describe.</p></div>
<div><div class="big" style="color:var(--accent)">1 of 87</div>
<h2 style="margin-top:14px">Names that do not match</h2><p>To check the census against the city register I joined them by neighbourhood name: one match in 87, because of capitals, spaces and apostrophes. Joined by number: 87 of 87. The two sources agree (correlation {F['register_correlation']}, typical difference {F['register_median_difference']}%).</p></div>
</div>
<div class="grid two" style="margin-top:26px;gap:40px;border-top:1px solid var(--line);padding-top:18px;font-size:16px">
<div><h2>What I changed</h2><p>Text to times, also past midnight (<span class="mono">25:14</span> is 01:14). Stops to rides. Two timetables into one, joined by walking distance. Residents of 2023 to shapes of 2021 by block code: 5,898 of 5,898 matched. Nothing was estimated, no duplicate had to be removed.</p></div>
<div><h2>Limits</h2><p>Planned service, not real: no delays, no strikes. Residents of 2023, timetable of 2026. Walks are straight lines × 1.3. 797 residents have no stop within a 10 minute walk.</p>
<p>Full log: {repo('exercises/ex04-cleaning-report.md', 'cleaning report')}. Merges: {repo('exercises/ex06-merge-log.md', 'merge log')}.</p></div></div>""", "--ink:#141a33")

# ------------------------------------------------------------------------------------------------ 3
page("day", "3 · Sources and licences", "Every source allows reuse and asks for credit: CC BY 4.0", f"""
<table><thead><tr><th style="width:255px">Source and link to the data</th><th style="width:175px">Published by</th><th style="width:215px">Licence</th><th>Terms of use I checked (23 December 2026)</th></tr></thead><tbody>
<tr><td>{link('https://dati.comune.milano.it/dataset/ds929-orari-del-trasporto-pubblico-locale-nel-comune-di-milano-in-formato-gtfs','City timetable, GTFS (ds929)')}</td><td>City of Milan, with AMAT</td><td>{link(CCBY,'CC BY 4.0')}, on the page of the file</td><td rowspan="2">{link('https://dati.comune.milano.it/','Footer of the portal')}: the contents of the site are CC BY 4.0, unless clearly stated otherwise</td></tr>
<tr><td>{link('https://dati.comune.milano.it/dataset/ds964-nil-vigenti-pgt-2030','Neighbourhoods, NIL (ds964)')}<br>{link('https://dati.comune.milano.it/dataset/ds27-popolazione-residenti-cittadinanza-quartiere-serie-storica','Register of residents (ds27)')}</td><td>City of Milan</td><td>{link(CCBY,'CC BY 4.0')}, on the pages of the files</td></tr>
<tr><td>{link('https://www.dati.lombardia.it/Mobilit-e-trasporti/Orario-Ferroviario-Regionale-Gtfs/3z4k-mxz9/about_data','Train timetable, GTFS (3z4k-mxz9)')}</td><td>Trenord, on the portal of the Lombardy Region</td><td>{link(CCBY,'CC BY 4.0')}, on the page of the dataset</td><td>{link('https://www.dati.lombardia.it/stories/s/ide6-ffgv','Legal notes, section 5')}: the licence is the one in the metadata of each dataset; always cite the source. The {link('https://www.dati.lombardia.it/faq','FAQ')} of the portal names another licence (IODL 2.0): I follow the legal notes</td></tr>
<tr><td>{link('https://www.istat.it/notizia/dati-per-sezioni-di-censimento/','Residents by census block, 2023')}<br>{link('https://www.istat.it/notizia/basi-territoriali-e-variabili-censuarie/','Shapes of the census blocks, 2021')}</td><td>Istat</td><td>{link(CCBY,'CC BY 4.0')}</td><td>{link('https://www.istat.it/en/legal-notice/','Legal notice')}: contents are CC BY 4.0, unless otherwise stated. Credit, link to the licence, say if you made changes</td></tr>
</tbody></table>
<div class="grid three" style="margin-top:24px;gap:34px">
<div><h2>Permissions</h2><p>No written permission is needed: every licence allows adaptations, and the copy of the raw data in my repository.</p></div>
<div><h2>Other materials that are not mine</h2><p>The typeface {link('https://github.com/googlefonts/atkinson-hyperlegible-next','Atkinson Hyperlegible')}, SIL Open Font License 1.1. No images, icons or background maps by others. All the code is in my repository: it was written with AI (Appendix A).</p></div>
<div><h2>My Data Management project</h2><p>Nothing in this work comes from it: other data, other questions, other charts.</p></div></div>
<p class="soft" style="margin-top:20px">The same check, with the same links, is in the {link(REPO + '#sources-licences-and-terms-of-use','README of my repository')}.</p>""")

# ------------------------------------------------------------------------------------------------ 4
STEPS = [("Data collection", "Six open files, downloaded with a script on 23 December 2026 and never edited", "Python 3.9.6", "01_get_data.py", [("data/raw", "raw files and fingerprints")]),
         ("Cleaning", "Keep the four dates of the two nights. Turn text into minutes, also past midnight. Set aside the block of people with no fixed address", "pandas 2.3.3", "02_clean.py", [("data/processed/cleaning_counts.csv", "rows before and after")]),
         ("Merging", "Residents to shapes by block code, blocks to neighbourhoods by position, trains to city stops by walking distance", "Shapely 2.0.7, pyproj 3.6.1", "02_clean.py", [("data/processed/homes.csv", "homes"), ("data/processed/stops.csv", "stops")]),
         ("Trips", "The fastest way home to every block, for every minute of departure (next page)", "own program, NumPy 2.0.2", "router.py", [("data/processed", "minutes home")]),
         ("Aggregation", "From blocks to neighbourhoods and to the city: shares, typical trips, longest time in the dark", "pandas 2.3.3", "04_tables.py", [("data/processed/neighbourhoods.csv", "neighbourhoods"), ("data/processed/city_by_minute.csv", "city by minute")]),
         ("Checks", "Try to break the result. Then calculate every number of this PDF a second time, with other code", "Python 3.9.6", "05_checks.py", [("data/processed", "checks"), ("report/every-number.md", "every number")]),
         ("Charts", "Six charts, three tools. The PDF is an HTML page printed with Chrome", "Matplotlib 3.9.4, ggplot2 4.0.3 (R 4.6.1), RAWGraphs 2.1.0", "06_charts.py", [("charts", "charts"), ("exercises/ex07-tool-tests.md", "tests")])]
steps = "".join(f'<tr><td class="stop"><i>{k}</i></td><td><b>{a}</b></td><td>{b}</td><td>{c}</td><td>{repo("scripts/" + d, d)}</td><td>{", ".join(repo(p, w) for p, w in e)}</td></tr>' for k, (a, b, c, d, e) in enumerate(STEPS, 1))
page("day", "4 · Methodology", "From six open files to this PDF: a line with seven stops", f"""
<table class="line" style="font-size:14.8px"><thead><tr><th style="width:44px"></th><th style="width:132px">Stop</th><th>What happens</th><th style="width:236px">Tool</th><th style="width:122px">Script</th><th style="width:202px">Result</th></tr></thead><tbody>{steps}</tbody></table>
<div class="grid two" style="margin-top:18px;gap:44px;font-size:15.4px;line-height:1.4">
<div><h2>Analytical techniques</h2><p>Shares and medians weighted by residents. Trends minute by minute. Comparison of two nights and of two groups of blocks. Nine other sets of rules, to see if the answer changes.</p></div>
<div><h2>Reproducibility</h2><p>In my repository: raw data in {repo('data/raw')}, transformations in {repo('scripts')}, data of each chart in {repo('data/processed')}, the method and the commands in the {link(REPO + '#how-to-run-it-again','README')}. The chain was run twice, with the same numbers.</p></div></div>""")

page("day", "4 · Methodology", "One trip home, 8.5 million times", f"""
<div class="grid" style="grid-template-columns:1fr 1fr;gap:52px">
<div>
 <h2>The rules of a trip, the same for everybody</h2>
 <table style="font-size:16px"><tbody>
 <tr><td class="q" style="width:98px">Start</td><td>Piazza del Duomo, at the metro stop, once a minute from 18:00 to 06:00</td></tr>
 <tr><td class="q">Walk</td><td>At 4.5 km/h, at most 10 minutes at a time. Streets are 1.3 times longer than the straight line</td></tr>
 <tr><td class="q">Change</td><td>At least 3 minutes before every ride, the walk to the stop included</td></tr>
 <tr><td class="q">Ride</td><td>Any bus, tram, trolleybus, metro or train of the two timetables</td></tr>
 <tr><td class="q">On foot</td><td>If the whole way takes 30 minutes or less, you may simply walk</td></tr>
 <tr><td class="q">Home</td><td>The middle of your census block</td></tr></tbody></table>
</div>
<div>
 <h2>How the computer finds the way</h2>
 <p>It reads the timetable as a careful person would: one ride at a time, in the order in which they leave. For each ride it asks a single question: <b>can I be at this stop in time?</b> If yes, it writes down when I would arrive at the next stop.</p>
 <p>At the end every stop has the earliest time at which I can be there. Add the walk to the door, and you have the minutes home. The method is called Connection Scan Algorithm {link('https://arxiv.org/abs/1703.05997','(Dibbelt and others)')}.</p>
 <p>721 departures × 2 nights × {n(F['blocks'])} blocks = {F['trips_computed'] / 1e6:.1f} million trips.</p>
 <h2 style="margin-top:20px">From blocks to neighbourhoods</h2>
 <p>For each neighbourhood and each minute: the part of its residents who would be home within 60 minutes. Half or more, the light is on. Then I look for the longest time without a break when it is off.</p>
</div></div>""")


def timeline(rows):
    scale, out = 9.6, []
    for label, parts, total, ok in rows:
        x, bars = 0, ""
        for kind, long, text in parts:
            colour, pattern = {"walk": ("#cdbf9d", ""), "wait": ("transparent", "border:1.5px dashed #4b5270;"), "ride": ("#b5440b", "")}[kind]
            ink = "#fff" if kind == "ride" else "#141a33"
            bars += f'<div style="position:absolute;left:{x * scale:.1f}px;width:{long * scale - 2:.1f}px;top:0;height:34px;background:{colour};{pattern}color:{ink};font-size:{12 if long < 4 else 14}px;line-height:34px;text-align:center;white-space:nowrap;border-radius:3px">{text}</div>'
            x += long
        out.append(f'<div style="display:flex;align-items:center;margin-top:16px"><div style="width:148px;font-size:17px">Leave at <span class="mono">{label}</span></div><div style="position:relative;width:{80 * scale}px;height:34px">{bars}</div>'
                   f'<div style="font-size:19px;font-weight:600;white-space:nowrap;padding-left:14px">{total} minutes, {ok}</div></div>')
    mark = 148 + 60 * scale
    words = "Two trips compared on a line of 60 minutes. " + " ".join(f"Leave at {label}: {total} minutes, {ok}." for label, _, total, ok in rows)
    return (f'<div style="position:relative;padding-top:22px">{for_screen_readers(words)}<div style="position:absolute;left:{mark}px;top:0;bottom:-6px;border-left:2px dashed #141a33"></div>'
            f'<div style="position:absolute;left:{mark + 7}px;top:-4px;font-size:14px">60 minutes</div>{"".join(out)}</div>')


page("day", "4 · Methodology", f"One number followed back: 00:56, Quarto Oggiaro", f"""
<p style="font-size:19px;max-width:1080px">Quarto Oggiaro has {n(QO['residents'])} residents. Leave the Duomo at 00:56 and {r0(F['qo_0056'])}% of them would be home within the hour. Leave at 00:57 and it is {r0(F['qo_0057'])}%. This is why, for one census block near via Grassi:</p>
<div style="margin:18px 0 26px">{timeline([("00:56", [("walk", 3.2, "walk"), ("wait", 0.8, ""), ("ride", 38.4, "tram 12, 01:00 to 01:38"), ("walk", 5.4, "walk")], 48, "home at 01:44"), ("00:57", [("walk", 5.7, "walk"), ("wait", 24.3, "too late for tram 12: wait"), ("ride", 40.4, "tram 1, 01:27 to 02:07"), ("walk", 5.4, "walk")], 76, "home at 02:13")])}</div>
<h2>The same number, step by step</h2>
<table style="font-size:14.6px"><tbody>
<tr><td style="width:32px" class="q">1</td><td style="width:345px">Raw timetable, <span class="mono">stop_times.txt</span> in {repo('data/raw/ds929_gtfs.zip','ds929_gtfs.zip')}: lines 2,660,296 and 2,660,321</td><td class="mono" style="font-size:12.6px;line-height:1.5">…_12_15373_82245768, <b>25:00:00</b>, stop 11491 (via Orefici, piazza Cordusio)<br>…_12_15373_82245768, <b>25:38:24</b>, stop 10472 (via Grassi)</td></tr>
<tr><td class="q">2</td><td>One ride after the other: {repo('data/processed/rides_tue.csv.gz','rides_tue.csv.gz')}</td><td>25:00 becomes minute 1500 of the night. From the Duomo to stop 11491: 185 metres in a straight line, a walk of 3 minutes and 13 seconds</td></tr>
<tr><td class="q">3</td><td>Minutes home for every block: <span class="mono">minutes_tue.npz</span></td><td>Block 151460005202: 48 minutes leaving at 00:56, 76 minutes leaving at 00:57 (13 seconds late for tram 12, then tram 1 from La Scala)</td></tr>
<tr><td class="q">4</td><td>{repo('data/processed/neighbourhood_share_tue.csv','neighbourhood_share_tue.csv')}, column 76</td><td>{F['qo_0056']}% at 00:56, {F['qo_0057']}% at 00:57. In chart 3 the light ends here, in chart 4 it is the ring at 00:56, in chart 5 the bar starts here</td></tr></tbody></table>""")

RULES = [("As in the project", "as in the project"), ("Walks up to 8 minutes, not 10", "walks up to 8 minutes"), ("Walks up to 15 minutes", "walks up to 15 minutes"),
         ("Limit of 45 minutes, not 60", "limit 45 minutes"), ("Limit of 75 minutes", "limit 75 minutes"), ("1 minute before each ride, not 3", "1 minute before each ride"),
         ("5 minutes before each ride", "5 minutes before each ride"), ("Light on if 2 residents in 3 are home, not 1 in 2", "ON when 2 residents in 3 are home"),
         ("Without the neighbourhood buses (BdQ)", "without neighbourhood buses (BdQ)"), ("Without trains", "without trains")]
rows = "".join(f'<tr{" style=font-weight:600" if k == 0 else ""}><td>{text}</td><td class="num">{F["rules"][key]["tue"][0]}</td><td class="num">{F["rules"][key]["sat"][0]}</td><td class="num">{F["rules"][key]["tue"][1]:.0f}%</td><td class="num">{F["rules"][key]["sat"][1]:.0f}%</td></tr>' for k, (text, key) in enumerate(RULES))
page("day", "4 · Methodology", "I tried to break the result", f"""<a id="check"></a>
<div class="grid" style="grid-template-columns:590px 1fr;gap:46px">
<div><h2>What if my rules were different?</h2>
<table><thead><tr><th>Rule</th><th colspan="2">Neighbourhoods that go dark<br>Tuesday, Saturday</th><th colspan="2">Residents in the dark<br>Tuesday, Saturday</th></tr></thead><tbody>{rows}</tbody></table>
<p style="margin-top:10px;font-size:15.4px">The number on Tuesday moves between {F['rule_range_tue'][0]} and {F['rule_range_tue'][1]}. How far people walk matters most. In every case Saturday is better than Tuesday.</p></div>
<div style="font-size:15.6px;line-height:1.41"><h2>Five more tests</h2>
<p><b>ATM's own website.</b> Tram 12 at via Orefici: 40 times of 40 are the same as in my data, to the minute ({repo('exercises/ex04-check-with-atm-website.md','the comparison')}).</p>
<p><b>A second planner.</b> I solved the same trips with a different method (Dijkstra). {n(F['compared'])} arrival times compared, {F['different']} different.</p>
<p><b>The other nights.</b> Monday, Wednesday and Thursday: the same {F['tue_dark']} neighbourhoods as Tuesday. Sunday: {F['nights']['Sunday'][0]} of them. Friday: the same {F['sat_dark']} as Saturday ({repo('data/processed/checks_c_neighbourhoods_by_night.csv','the table')}).</p>
<p><b>No borderline cases.</b> On Tuesday the longest time in the dark is at most {F['longest_break_on']} minutes for the neighbourhoods that stay on, and at least {F['shortest_spell']} for the others. The limit of one hour falls in an empty space.</p>
<p><b>Every number, twice.</b> A second script calculates the numbers of this PDF again from the data, with other code, and compares them with the printed text ({repo('report/every-number.md','the list')}).</p>
<h2 style="margin-top:14px">What I dropped</h2>
<p>A first line chart (it needed a legend), a filled map (parks looked more important than people), a piano with two nights in one (unreadable), two versions of the bubble chart. All five are in my {repo('exercises/ex07-tool-tests.md','log of tests')}.</p></div></div>""")

# ------------------------------------------------------------------------------------------------ 5
W, L = F["who_dark"], F["who_lit"]
finding = lambda number, text, answers: f'<div style="break-inside:avoid;margin-bottom:17px"><h2 style="font-size:30px;font-weight:700;line-height:1.1;letter-spacing:-.01em;margin:0">{number}</h2><p style="margin-top:3px">{text} <span class="q" style="white-space:nowrap">Answers: {answers}</span></p></div>'
page("day", "5 · Findings", "What the night looks like in numbers", '<div style="columns:2;column-gap:52px;font-size:15.8px;line-height:1.4">' + "".join([
    finding(f"{F['tue_0030']:.0f}% at 00:30, {F['tue_hour_02']:.0f}% after two", f"On a Tuesday, residents who would be home within the hour fall from {F['tue_0030']:.0f}% at 00:30 to a mean of {F['tue_hour_02']:.0f}% between 02:00 and 02:59. The lowest minute is {F['tue_low_at']}: {F['tue_low']:.0f}%. On Saturday the mean is {F['sat_hour_02']:.0f}%. <i>From: share by minute, chart 1.</i>", "Q2"),
    finding(f"{F['tue_dark']} neighbourhoods of 88 go dark on a Tuesday", f"The first Cinderella hour after midnight is {F['first_name']} at {F['first_hour']}; the last are {', '.join(F['last_names'][:-1])} and {F['last_names'][-1]} at {F['last_hour']}. {n(F['tue_dark_residents'])} residents, one in three, live in a block that goes dark. <i>From: longest dark spell, charts 3 and 4.</i>", "Q1"),
    finding("One minute is enough", f"In Quarto Oggiaro ({n(QO['residents'])} residents) {F['qo_0056']:.0f}% would be home within the hour leaving at 00:56, nobody leaving at 00:57. <i>From: share by neighbourhood and minute, charts 3 and 4.</i>", "Q1"),
    finding(f"Saturday saves {F['saved']} neighbourhoods and leaves {F['both']}", f"{n(F['saved_residents'])} people live in the {F['saved']} that stay lit on Saturday. In {F['longer_on_saturday']} of the other {F['both']}, the dark is longer on Saturday than on Tuesday, mostly because Sunday's first buses leave later. <i>From: Tuesday against Saturday, chart 5.</i>", "Q3"),
    finding(f"{F['typical_18']:.0f} minutes become {F['typical_02']:.0f}", f"The typical trip home takes {F['typical_18']:.0f} minutes at 18:00 and {F['typical_02']:.0f} at 02:00 on a Tuesday, {F['times_bigger']} times as long. On Saturday: {F['typical_02_sat']:.0f}. <i>From: minutes home, weighted by residents, chart 6.</i>", "Q4"),
    finding("What surprised me: not who, but how", f"I expected different people in the dark. Age, citizenship and work are almost the same (foreign residents: {W['foreign']:.0f}% against {L['foreign']:.0f}%). What changes is cars: {W['cars_per_100_families']:.0f} for every 100 families in the dark blocks, {L['cars_per_100_families']:.0f} in the others. This does not prove that the missing buses cause the cars: the edge of a city has more cars for many reasons. <i>From: residents of the two groups of blocks.</i>", "Q1"),
    finding("And our own campus?", f"Bicocca goes dark on both nights: on a Tuesday after {BI['tue_last']}, until {BI['tue_back']}; on a Saturday after {BI['sat_last']}, until {BI['sat_back']}. <i>From: longest dark spell, chart 5.</i>", "Q1, Q3")]) + "</div>")

# ------------------------------------------------------------------------------------------------ 6
timetables = "timetables by City of Milan (AMAT) and Trenord"
chart("heartbeat", "Q2", "ggplot2 4.0.3 (R)", f"{timetables}; residents by Istat",
      f"Until 00:30 the night looks like the day. Then the metro stops and the line starts to beat: after two, each night line leaves the Duomo every half hour, and in between the way home closes. Between 02:00 and 02:59 the mean is {F['tue_hour_02']:.0f}% on Tuesday (thick line) and {F['sat_hour_02']:.0f}% on Saturday (thin line).",
      "Real life: this is the planned service, without delays. A single minute can mislead, so I quote the mean of the hour.")
chart("lights", "Q1, Q2", "Matplotlib 3.9.4 (Python)", f"{timetables}; blocks and residents by Istat",
      "Each dot is a census block, larger if more people live there. At midnight all the windows are lit. After two, the centre and some bright arms remain: they are the night buses that replace the metro. Between the arms the city is dark, and on Saturday a part of it lights up again.",
      "Dots are placed in the middle of a block. People who work or study in Milan but are registered elsewhere are not in the data.")
chart("piano", "Q1", "Matplotlib 3.9.4 (Python)", f"{timetables}; residents by Istat; neighbourhoods by City of Milan",
      f"Time goes down, like the paper roll of a mechanical piano. On the right, near the Duomo, the notes never stop. On the left, one key after the other falls silent, and the name is written in the silence. You can {link(PAGE, 'listen to this night')}: each key plays when its last ride leaves.",
      "A column is on or off, at half of the residents. Inside a neighbourhood, blocks can differ.", 1120)
chart("cinderella", "Q1, Q3", "RAWGraphs 2.1.0, finished with a script", f"{timetables}; residents by Istat; neighbourhoods by City of Milan",
      f"Size is the number of residents. <b>Full bubbles</b> are dark on both nights, <b>rings</b> are saved on Saturday. For one neighbourhood in three it happens before one o'clock. Most of the others follow by 01:48. Bicocca, home of our campus, is at {BI['tue_last']}.",
      "Height has no meaning, it only makes room. Roserio (237 residents) goes dark at 20:32, off this axis.", 1110)
chart("saturday", "Q3", "ggplot2 4.0.3 (R)", f"{timetables}; residents by Istat; neighbourhoods by City of Milan",
      f"The upper bar is Tuesday, the lower bar is Saturday. On the left the lower bar is missing: on Saturday more lines run all night, like the 57 to Quarto Oggiaro and the N15 to Gratosoglio, and the light stays on. On the right, in {F['longer_on_saturday']} neighbourhoods of {F['both']} the dark even lasts longer, mostly because Sunday's first buses leave later.",
      "Some residents of a dark neighbourhood still have a way home.", 1130)
chart("swell", "Q4", "Matplotlib 3.9.4 (Python)", f"{timetables}; residents by Istat; neighbourhoods by City of Milan",
      f"Direction is as on a map; distance is time. At 18:00, {F['typical_18_inside']} neighbourhoods are less than an hour from the Duomo; at 02:00 on a Tuesday, {F['typical_02_inside']}. The others fly out to two, three, almost four hours: their way home is to wait for the morning. The typical trip grows from {F['typical_18']:.0f} to {F['typical_02']:.0f} minutes.",
      "Three neighbourhoods that are far even in the evening are not drawn.", 1130)

# ------------------------------------------------------------------------------------------------ 7
page("day", "7 · Answer and limits", "Until 00:56 in Quarto Oggiaro, until 01:12&nbsp;<br>in Bicocca, all night in Porta Romana", f"""
<div class="grid" style="grid-template-columns:44px 1fr;gap:20px 14px;font-size:18px;line-height:1.45">
<div class="q" style="font-size:24px;line-height:1.1">Q1</div><div><p class="soft">Until what time can you leave Piazza del Duomo and still be home within an hour by public transport, in each of Milan's 88 neighbourhoods?</p>
<p style="font-size:21px;line-height:1.4;margin-top:6px"><b>It depends on where you live.</b> On a Tuesday night, in {F['tue_on']} neighbourhoods the way home never closes for long. In {F['tue_dark']} it closes: in tiny Roserio at 20:32, in all the others between {F['first_hour']} ({F['first_name']}) and {F['last_hour']} ({', '.join(F['last_names'][:-1])} and {F['last_names'][-1]}). Three are more than an hour away even in the evening, and one, Parco Sempione, has no residents. The minute for each neighbourhood is in charts 4 and 5.</p></div>
<div class="q" style="font-size:24px;line-height:1.1">Q2</div><div><p class="soft">How many residents lose their way home, minute by minute?</p>
<p>At 00:30 almost nobody: {F['tue_0030']:.0f}% would be home within the hour. Between 02:00 and 02:59 it is {F['tue_hour_02']:.0f}% on a Tuesday and {F['sat_hour_02']:.0f}% on a Saturday. The way opens and closes every half hour, with the night buses, and returns to normal after 05:00.</p></div>
<div class="q" style="font-size:24px;line-height:1.1">Q3</div><div><p class="soft">Which neighbourhoods does Saturday's night network save, and which does it leave in the dark?</p>
<p>It saves {F['saved']}, home to {n(F['saved_residents'])} people, among them Quarto Oggiaro, Villapizzone, Niguarda and Gratosoglio. It leaves {F['both']} in the dark, home to {n(F['both_residents'])}, among them Baggio, Adriano, Barona and Bicocca.</p></div>
<div class="q" style="font-size:24px;line-height:1.1">Q4</div><div><p class="soft">How much bigger does Milan become at night, if we measure it in minutes?</p>
<p>Almost three times: the typical trip home grows from {F['typical_18']:.0f} minutes at 18:00 to {F['typical_02']:.0f} at 02:00 on a Tuesday, and to {F['typical_02_sat']:.0f} on a Saturday.</p></div></div>""")

page("day", "7 · Answer and limits", "What these data cannot tell", """
<div class="grid two" style="gap:52px;font-size:17px">
<div>
<h2>They describe a plan, not a night</h2><p>I read the timetable, not the street. A bus that is late, full or cancelled is on time in my charts. How different the real night is, I cannot say.</p>
<h2 style="margin-top:18px">They count residents, not travellers</h2><p>I know how many people live in a block. I do not know how many are at the Duomo at two in the morning, or would like to be. I cannot say how many people are left waiting.</p>
<h2 style="margin-top:18px">They start from one square</h2><p>The Duomo is the centre of the night network. From the Navigli, from a hospital or from a factory the answer is different.</p>
<h2 style="margin-top:18px">They do not explain why</h2><p>Dark blocks have more cars, but I cannot say that the missing buses are the reason. And a longer wait is not the only thing that matters at night: safety and price are not in my data.</p>
</div>
<div>
<h2>Small things to remember</h2>
<p>Results are for two nights of December 2026, with the roadworks of those weeks. Residents are of 2023: new districts, like Cascina Merlata, are too small here. Walks are estimates, because I used no street map. If people walk for 15 minutes and not 10, the dark neighbourhoods on Tuesday are 25 and not 38.</p>
<h2 style="margin-top:26px">What someone could do next</h2>
<p><b>Other starting points.</b> The same program can start from any stop: a hospital at the end of a shift, a station after the last train.</p>
<p><b>The missing line.</b> Which single new night line would give light back to most people? The table of the 24 neighbourhoods is a good place to start.</p>
<p><b>The real night.</b> With open data on real arrival times, the plan could be compared with what happens.</p>
<p><b>Other cities.</b> Timetables in the same format exist for many cities. Which one never turns into a pumpkin?</p>
</div></div>""")

# ------------------------------------------------------------------------------------------------ 8
EX = [("1", "Your Learning Agreement", "Mandatory", "ex01-learning-agreement.md", "My plan for the use of AI", ""),
      ("4", "Quality assessment and cleaning of your data", "Mandatory", "ex04-cleaning-report.md", "Plan, log, before and after, limits. The midnight trap and the 10,038 people with no address", ""),
      ("5", "How the publishers of your data judge its quality", "Optional", "ex05-publishers-quality.pdf", "Istat's method note against the score of the European data portal", ""),
      ("6", "Merge different datasets", "Optional", "ex06-merge-log.md", "Three merges: from 0 to 6,059 matches, from 1 to 87, and by distance", ""),
      ("7", "Tests with several tools and libraries", "Mandatory", "ex07-tool-tests.md", "13 tests with four tools; 5 dropped, with the reason", ""),
      ("8", "How your research questions changed", "Optional", "ex08-questions.md", "Five changes, from «last ride» to «home within the hour»", ""),
      ("9", "An alternative output", "Optional", "ex09-note.md", f"The night as a piano piece: {link(PAGE, 'page with sound')}", ""),
      ("10", "A communication plan", "Optional", "ex10-communication-plan.md", "One plan for residents, one for the people who plan the network", ""),
      ("11", "Accessibility check", "Mandatory", "ex11-accessibility-report.md", "Contrast, colour blindness and alternative texts of the six charts; four charts changed", "")]
page("day", "8 · Exercises", "Nine exercises, each with its evidence", '<table style="font-size:16px"><thead><tr><th style="width:44px">No.</th><th style="width:330px">Exercise</th><th style="width:108px">Status</th><th>What you find</th><th style="width:240px">Evidence in my repository</th></tr></thead><tbody>'
     + "".join(f'<tr><td class="q">{a}</td><td>{b}</td><td>{"<b>" + c + "</b>" if c == "Mandatory" else c}</td><td>{e}{f"<br><span class=todo>To finish</span> {t}" if t else ""}</td><td>{repo("exercises/" + d, d)}</td></tr>' for a, b, c, d, e, t in EX) + "</tbody></table>"
     + '<p class="soft" style="margin-top:14px">All four mandatory exercises (1, 4, 7, 11) are here. Exercises 2 and 3 have no row: on 23 December 2026 they were not published yet.</p>')

# ------------------------------------------------------------------------------------------------ 9
page("day", "9 · Licence of this work", "Take it, change it, say where it comes from", f"""
<p style="font-size:25px;line-height:1.4;max-width:1000px;margin-top:8px">«Milan's Cinderella hour» by Sarmad Ahmed is licensed under {link(CCBY, 'Creative Commons Attribution 4.0 International (CC BY 4.0)')}.</p>
<p style="margin-top:14px;max-width:1000px">The licence covers this report, the charts, the texts, the exercises, the page with sound, the code and the processed data in my repository.</p>
<div class="grid two" style="gap:52px;margin-top:36px">
<div><h2>Why it is compatible with my data</h2>
<p>My charts are derivative works of the data. All my sources have the same licence, CC BY 4.0. It allows adaptations, also commercial ones, and it asks for three things: give credit, link the licence, say what was changed.</p>
<p>It has no ShareAlike, so it does not ask me to choose the same licence. It has no NoDerivatives, so I need no written permission. CC BY 4.0 is compatible with every one of my sources.</p></div>
<div><h2>How I respect them</h2>
<p>Credit and licence are under every chart. The links are in section 3 and in my repository. What I changed is in section 2 and in the cleaning report.</p>
<h2 style="margin-top:20px">Why not a stricter licence</h2>
<p>I could have forbidden commercial use or changes. But the data were given to me with open hands, and the people who could use this work best, the ones who plan the night network, may need to change it.</p></div></div>""")

# ------------------------------------------------------------------------------------------------ A
LOG = "ai-conversations/2026-12-23-claude-code.md"
AI = [("Find, 23 Dec 2026", "Ideas for a question; where to look for open data and licences", "«…it should be different from anything done… you can give me ideas prompt me them i will select and then you complete the rest…» 2 iterations: my request, then my choices among four ideas and on the AI plan", "<b>Modified.</b> Claude recommended another idea, on earthquakes. I chose this one. Every source and licence was opened on its own page", "find"),
      ("Find, 23 Dec 2026", "Claude read column names, some rows and the results of the scripts. <b>Restricted</b>", "Same request, no new prompt: Claude went on step by step", "<b>Accepted.</b> Why AI: I wanted code that fits the real files. All data are CC BY 4.0 and hold no personal data", "data"),
      ("Clean, 23 Dec 2026", "Code that cleans and joins the files; cleaning report", "Same request, no new prompt: Claude went on step by step", "<b>Modified.</b> A check against the city register showed a block with no homes: it was taken out. Reading only one date gave 92% of residents in the dark: corrected to 34%", "clean"),
      ("Analyze, 23 Dec 2026", "Code of the trip planner; definitions; other questions to compare", "Same request, no new prompt: Claude went on step by step", f"<b>Modified.</b> «Last ride» became «home within the hour». A second planner compared {n(F['compared'])} arrivals: {F['different']} different", "analyze"),
      ("Analyze, 23 Dec 2026", "First draft of findings and answers. <b>Restricted</b>", "Same request, no new prompt: Claude went on step by step", f"<b>Modified.</b> Why AI: to have a complete draft early. All the numbers were calculated a second time with other code ({repo('report/every-number.md', 'list')}): four mistakes corrected. I send this draft only after reading every sentence", "write"),
      ("Visualize, 23 Dec 2026", "Chart types to compare; code of the six charts and of the layout", "Same request, no new prompt. 13 tests made by Claude", "<b>Modified.</b> Five versions dropped; names, colours and line widths changed. Values compared with the tables", "charts"),
      ("Visualize, 23 Dec 2026", "Accessibility: colours, colour blindness, alternative texts", "Same request, no new prompt: Claude went on step by step", "<b>Modified.</b> WebAIM gave 1.01 to 1 between my two colours: lines and bubbles now differ also in shape", "access"),
      ("Present, 23 Dec 2026", "Texts of this PDF and of the exercises; page and sound of Exercise 9; check of the draft against the rules", "«complete it properly read rules then give me to read then i will submit myself…» 1 more prompt", "<b>Modified.</b> The draft was compared with the template and with the instructions of each exercise: the open parts were closed, one page was added to section 4", "check")]
page("day", "A · Generative AI Usage (appendix)", "", f"""
<p style="font-size:15px;margin-bottom:8px">The tool of every row is <b>Claude (Anthropic), model Claude Opus 5.6, in the Claude Code desktop app.</b> I chose the idea, the plan for AI use and the place of the repository; Claude wrote the code, the charts and the first version of the texts; I answer for all of it. My plan is in {repo('exercises/ex01-learning-agreement.md','Exercise 1')}. No data, image or voice was generated by AI.</p>
<table style="font-size:12.9px;line-height:1.32"><thead><tr><th style="width:20px"></th><th style="width:88px">Phase, date</th><th style="width:262px">Tool, model and purpose</th><th style="width:262px">Prompt and iterations</th><th>Verification, outcome and reason</th><th style="width:106px">Conversation</th></tr></thead><tbody>"""
     + "".join(f'<tr><td class="q" style="padding:5px 8px 5px 0">{k}</td><td style="padding:5px 12px 5px 0">{a}</td><td style="padding:5px 12px 5px 0">Claude Opus 5.6. {b}</td><td style="padding:5px 12px 5px 0">{c}</td><td style="padding:5px 12px 5px 0">{d}</td><td style="padding:5px 0">{link(f"{REPO}/blob/main/{LOG}#{e}", "Part «" + e + "»")}</td></tr>' for k, (a, b, c, d, e) in enumerate(AI, 1))
     + "</tbody></table>", "padding-top:26px")


# ------------------------------------------------------------------------------------------------ build
def build(identity):
    total = len(pages) + 1
    who = [("Student name", "<b>Sarmad Ahmed</b>")] + ([("Student ID", identity["student_id"]), ("E-mail address", identity["email"])] if identity else [])
    who += [("Repository", link(REPO, REPO.replace("https://", ""))), ("Licence", f"This work is licensed under {link(CCBY, 'CC BY 4.0')}. Details: section 9.")]
    who = "".join(f'<div class="soft">{a}</div><div>{b}</div>' for a, b in who)
    cover = f"""<section class="page night" style="padding:0">
<div style="position:absolute;right:-6px;top:-10px;width:740px;height:740px">{svg('cover')}{for_screen_readers("Map of Milan made of dots, one for each census block, between 02:00 and 02:59 on a Tuesday night. The centre and some arms along the night bus lines are yellow: home within the hour. The areas between the arms and the edge of the city are blue: not.")}</div>
<div style="position:absolute;left:60px;top:44px;width:590px;height:632px;display:flex;flex-direction:column">
<p style="font-size:15.5px;color:var(--soft)">Data Visualization 2026/27, University of Milano-Bicocca<br><b style="color:var(--accent)">Project work, draft for feedback, 23 December 2026.</b> All sections are complete; Appendix B comes after the feedback.</p>
<h1 style="font-size:78px;font-weight:700;line-height:.98;margin:50px 0 24px;letter-spacing:-.025em">Milan's&nbsp;<br>Cinderella&nbsp;<br>hour</h1>
<p style="font-size:23px;line-height:1.36;max-width:520px">Leave the Duomo at half past midnight and {F['tue_0030']:.0f}% of residents are home within the hour. Leave after two and it is {F['tue_hour_02']:.0f}%.</p>
<div style="margin-top:auto;font-size:15.5px;line-height:1.55;display:grid;grid-template-columns:122px 1fr">{who}</div></div>
<p style="position:absolute;right:26px;bottom:16px;font-size:13px;color:var(--soft);text-align:right">Milan, 02:00 to 02:59, a Tuesday night. One dot for each census block.<br>Yellow: home within the hour. Blue: not. The bright arms are the night buses.</p></section>"""
    body, before = [cover], ""
    check_page = next(k for k, p in enumerate(pages, 2) if 'id="check"' in p[3])
    for k, (kind, section, title, content, style) in enumerate(pages, 2):
        # for bookmarks and screen readers: section = level 1 (once), title of the page = level 2, the rest = level 3
        level, before = ("p" if section == before else "h1"), section
        head = f'<h2 class="title">{title}</h2>' if title else ""
        content = content.replace("<h2", "<h3").replace("</h2>", "</h3>").replace("CHECK_PAGE", str(check_page))
        body.append(f'<section class="page {kind}" style="{style}"><{level} class="sec">{section}</{level}>{head}{content}'
                    f'<div class="foot"><span>Milan\'s Cinderella hour</span><span class="bar"><i style="left:calc({100 * (k - 1) / (total - 1):.1f}% - 4px)"></i></span><span>{k}</span></div></section>')
    return ("<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'><title>Milan's Cinderella hour</title><meta name='author' content='Sarmad Ahmed'><style>"
            + CSS.replace("FONTS", (ROOT / "assets/fonts").as_uri()) + "</style></head><body>" + "\n".join(body) + "</body></html>")


private = ROOT / "private"
private.mkdir(exist_ok=True)
(ROOT / "report").mkdir(exist_ok=True)
jobs = [(None, ROOT / "report" / "milan-cinderella-hour")]
if (private / "identity.json").exists():
    jobs.append((json.loads((private / "identity.json").read_text()), private / "Ahmed_Data-Visualization_DRAFT"))
for identity, target in jobs:
    page_file = target.with_suffix(".html")
    page_file.write_text(build(identity), encoding="utf-8")
    done = subprocess.run(["node", str(ROOT / "scripts/chrome.mjs"), "pdf", str(page_file), str(target.with_suffix(".pdf"))], capture_output=True, text=True)
    print(target.name, len(pages) + 1, "pages", target.with_suffix(".pdf").stat().st_size, done.stdout.strip()[-160:], done.stderr.strip()[-200:])
