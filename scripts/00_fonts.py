"""Step 0. Cut fixed weights out of the variable Atkinson Hyperlegible files (SIL Open Font License 1.1).

Matplotlib and R cannot choose a weight inside a variable font, so each weight becomes its own file.
Source: https://github.com/google/fonts/tree/main/ofl/atkinsonhyperlegiblenext and .../atkinsonhyperlegiblemono
"""
import pathlib

from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

FONTS = pathlib.Path(__file__).resolve().parents[1] / "assets" / "fonts"
JOBS = (("Next-var.ttf", "Atkinson Hyperlegible Next", {"Regular": 400, "SemiBold": 600, "Bold": 700}),
        ("Mono-var.ttf", "Atkinson Hyperlegible Mono", {"Regular": 400}))

for source, family, weights in JOBS:
    for style, weight in weights.items():
        font = instantiateVariableFont(TTFont(FONTS / source), {"wght": weight})
        font["OS/2"].usWeightClass = weight
        own_family = family if style in ("Regular", "Bold") else f"{family} {style}"
        names = {1: own_family, 2: "Bold" if style == "Bold" else "Regular", 3: f"{family} {style} fixed",
                 4: f"{family} {style}", 6: f"{family}-{style}".replace(" ", "")}
        for number in (16, 17, 21, 22, 25):
            font["name"].removeNames(nameID=number)
        for number, text in names.items():
            font["name"].setName(text, number, 3, 1, 0x409)
        font.save(FONTS / f"{family.replace(' ', '')}-{style}.ttf")
        print(own_family, style)
