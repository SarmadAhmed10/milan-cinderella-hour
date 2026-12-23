"""Step 12. Write exercises/ex11-accessibility-report.md from the measured values and the alternative texts."""
import json

from router import DATA, ROOT

alt = json.loads((ROOT / "scripts/alt_texts.json").read_text(encoding="utf-8"))
measured = {(r["front"], r["back"]): r["ratio"] for r in json.loads((DATA / "contrast_webaim.json").read_text())}
NIGHT, DISC = "#0f1631", "#182150"


def row(front, back, what, needed):
    ratio = measured[(front, back)]
    return f"| {what} | `{front}` on `{back}` | **{ratio}** : 1 | {needed}:1 | {'yes' if ratio >= needed else '**no**'} |"


ALWAYS = [("#f6f2e7", NIGHT, "Text", 4.5), ("#b9c1de", NIGHT, "Secondary text, axis", 4.5)]
CHARTS = {
    "heartbeat": ([("#f0762b", NIGHT, "Tuesday line", 3), ("#5a9cf2", NIGHT, "Saturday line", 3), ("#f0762b", "#5a9cf2", "Tuesday line against Saturday line", 3), ("#39436f", NIGHT, "Grid lines", 3)],
                  "No red against green. Orange and blue stay different in the three simulations. In black and white they are the same grey: colour alone was not enough.",
                  "**Changed.** Saturday is now thinner (0.5) and Tuesday thicker (1.25), and each line carries its name. **Not changed:** the grid lines are weak on purpose, because the values are also written on the axis and in the text."),
    "lights": ([("#ffd56b", NIGHT, "Lit block", 3), ("#5865a3", NIGHT, "Dark block", 3), ("#ffd56b", "#5865a3", "Lit block against dark block", 3)],
               "The scale goes from dark blue to light yellow and always gets lighter, so it also works in black and white. The percentage is written on every map.",
               "**Changed.** The first colour of the dark blocks (`#2a3360`) had a contrast of 1.5 to 1 and the blocks disappeared ([first version](ex07-tests/m3_lights_too_dark.png)). The new one has 3.2 to 1."),
    "piano": ([("#ffd56b", NIGHT, "Lit column", 3), (NIGHT, "#efe9d9", "Text on the white keys", 4.5)],
              "One colour only: lit or not lit. Nothing depends on colour.",
              "**Changed.** A second colour for Saturday was removed ([first version](ex07-tests/m4_piano_two_nights.png)): names on blue bars could not be read. **Not changed:** the names are small (8 points), because 38 of them must fit in 88 columns. All the values are also in a [table](../data/processed/neighbourhoods.csv) and on the page with sound."),
    "cinderella": ([("#f0762b", NIGHT, "Full bubble, dark on both nights", 3), ("#5a9cf2", NIGHT, "Ring, saved on Saturday", 3), ("#f0762b", "#5a9cf2", "Full bubble against ring", 3)],
                   "Orange and blue are safe for the three kinds of colour blindness, but equally bright.",
                   "**Changed.** In the RAWGraphs export the two groups differed only by colour. Now they also differ by shape: full bubble or ring."),
    "saturday": ([("#f0762b", NIGHT, "Tuesday bar", 3), ("#5a9cf2", NIGHT, "Saturday bar", 3), ("#f0762b", "#5a9cf2", "Tuesday bar against Saturday bar", 3)],
                 "The two bars are equally bright, but position tells them apart: Tuesday is always the upper one. The two groups have their own titles.",
                 "**Not changed.** Position and titles already say what the colours say, and the text under the chart says that Tuesday is the upper bar."),
    "swell": ([("#ffd56b", DISC, "Dot inside the hour, on the disc", 3), ("#f0762b", NIGHT, "Dot outside the hour", 3), ("#ffd56b", "#f0762b", "Yellow dot against orange dot", 3), ("#39436f", NIGHT, "Circles of 2, 3 and 4 hours", 3)],
              "Yellow and orange become two yellows for some readers, one lighter and one darker.",
              "**Not changed.** The position says the same as the colour: yellow dots are inside the circle of one hour, orange dots are outside. The weak circles have their hours written next to them."),
}
out = ["# Exercise 11 · Accessibility report", "", "One block for each chart of the project work.", "",
       "**How I measured.** Contrast: [WebAIM Contrast Checker](https://webaim.org/resources/contrastchecker/), called for each pair on 23 December 2026; the answers are saved in [`contrast_webaim.json`](../data/processed/contrast_webaim.json). Thresholds: WCAG 2.2, 4.5:1 for text, 3:1 for large text and for the parts of a chart you need to understand it. Colour blindness: simulation of protanopia, deuteranopia and tritanopia (Machado, Oliveira and Fernandes, 2009) and black and white, with [`colour_blind.py`](../scripts/colour_blind.py).", "",
       "**For all the charts.** The typeface is Atkinson Hyperlegible, made by the Braille Institute for people with low vision. No chart uses red against green. In the PDF every chart has its alternative text; the long descriptions below are for everybody, and each chart page links here.", "",
       "**The PDF, as a screen reader gets it.** The script [`15_screen_reader.py`](../scripts/15_screen_reader.py) reads the tags of the PDF in their order, as a screen reader does. The language is set, the sections are headings, the order follows the page, and all 8 pictures have an alternative text ([the result, page by page](ex11-accessibility/what-a-screen-reader-gets.md)). One thing was fixed: each chart sat inside a second picture tag without a text. This is a check of the file: I have not listened to it with a screen reader.", ""]
for number, (name, (pairs, blind, change)) in enumerate(CHARTS.items(), 1):
    a = alt[name]
    out += [f"## Chart {number} · {a['title']}", "", f"![{a['short']}](../charts/{name}.png)", "",
            "**Contrast** (tool: WebAIM Contrast Checker)", "", "| Pair | Colours | Ratio | Needed | Passes |", "|---|---|---|---|---|"]
    out += [row(*p) for p in ALWAYS + pairs]
    out += ["", f"**Colour-blind safety.** {blind}", "", f"![Chart {number} seen with protanopia, deuteranopia, tritanopia and in black and white](ex11-accessibility/{name}.png)", "",
            f"**Alternative text.** {a['short']}", "", f"**Long description.** {a['long']}", "", f"**After the check.** {change}", ""]
(ROOT / "exercises/ex11-accessibility-report.md").write_text("\n".join(out), encoding="utf-8")
print("written, charts:", len(CHARTS))
