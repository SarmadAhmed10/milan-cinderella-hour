"""Colours, typeface and small helpers shared by all the charts made with Matplotlib."""
import pathlib

import matplotlib
from matplotlib import font_manager
from matplotlib.colors import LinearSegmentedColormap

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA, CHARTS = ROOT / "data" / "processed", ROOT / "charts"
CHARTS.mkdir(exist_ok=True)
for path in (ROOT / "assets" / "fonts").glob("AtkinsonHyperlegible*.ttf"):
    font_manager.fontManager.addfont(str(path))

NIGHT = "#0f1631"        # background of every chart
TUESDAY = "#f0762b"      # pumpkin orange
SATURDAY = "#5a9cf2"     # moonlight blue
LIGHT = "#ffd56b"        # a window that is lit: home within the hour
DARK = "#5865a3"         # a window that is dark: still 3.2 to 1 against the night, so everybody can see it
INK, SOFT, FAINT = "#f6f2e7", "#b9c1de", "#39436f"      # text, secondary text, thin lines
SANS, SEMI, MONO = "Atkinson Hyperlegible Next", "Atkinson Hyperlegible Next SemiBold", "Atkinson Hyperlegible Mono"

# from dark to lit, one step after the other always lighter
LIT = LinearSegmentedColormap.from_list("lit", ["#5865a3", "#7c7a94", "#a39382", "#ccb176", "#ffd56b"])

plt.rcParams.update({
    "font.family": SANS, "font.size": 9, "text.color": INK, "axes.labelcolor": SOFT,
    "axes.facecolor": NIGHT, "figure.facecolor": NIGHT, "savefig.facecolor": NIGHT,
    "xtick.color": SOFT, "ytick.color": SOFT, "axes.edgecolor": FAINT, "grid.color": FAINT,
    "svg.fonttype": "none", "svg.hashsalt": "cinderella", "axes.spines.top": False, "axes.spines.right": False,
})


def save(figure, name, dpi=300):
    """One SVG for the PDF (text stays text), one PNG to look at in the repository."""
    figure.savefig(CHARTS / f"{name}.svg", dpi=dpi, metadata={"Date": None})
    figure.savefig(CHARTS / f"{name}.png", dpi=160)
    plt.close(figure)
    print("saved", name)
