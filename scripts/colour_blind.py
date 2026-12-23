"""Exercise 11: every chart as three kinds of colour-blind readers, and a black and white printer, would see it.
Matrices: Machado, Oliveira and Fernandes, 2009, full severity.  -> exercises/ex11-accessibility/*.png"""
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from style import CHARTS, ROOT

OUT = ROOT / "exercises" / "ex11-accessibility"
OUT.mkdir(exist_ok=True)
SEE = {"protanopia": [[0.152286, 1.052583, -0.204868], [0.114503, 0.786281, 0.099216], [-0.003882, -0.048116, 1.051998]],
       "deuteranopia": [[0.367322, 0.860646, -0.227968], [0.280085, 0.672501, 0.047413], [-0.011820, 0.042940, 0.968881]],
       "tritanopia": [[1.255528, -0.076749, -0.178779], [-0.078411, 0.930809, 0.147602], [0.004733, 0.691367, 0.303900]],
       "black and white": [[0.2126, 0.7152, 0.0722]] * 3}
font = ImageFont.truetype(str(ROOT / "assets/fonts/AtkinsonHyperlegibleNext-SemiBold.ttf"), 22)
for name in ("heartbeat", "lights", "piano", "cinderella", "saturday", "swell"):
    picture = Image.open(CHARTS / f"{name}.png").convert("RGB")
    picture = picture.resize((1000, round(1000 * picture.height / picture.width)), Image.LANCZOS)
    x = np.asarray(picture) / 255
    linear = np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)
    sheet = Image.new("RGB", (2010, 2 * (picture.height + 40)), "#0f1631")
    for k, (kind, matrix) in enumerate(SEE.items()):
        with np.errstate(all="ignore"):                       # harmless warnings of the Mac maths library
            y = np.clip(linear @ np.array(matrix).T, 0, 1)
        y = np.where(y <= 0.0031308, y * 12.92, 1.055 * y ** (1 / 2.4) - 0.055)
        left, top = (k % 2) * 1010, (k // 2) * (picture.height + 40)
        sheet.paste(Image.fromarray((y * 255).round().astype("uint8")), (left, top + 34))
        ImageDraw.Draw(sheet).text((left + 8, top + 4), kind, font=font, fill="#f6f2e7")
    sheet.save(OUT / f"{name}.png", optimize=True)
    print("checked", name)
