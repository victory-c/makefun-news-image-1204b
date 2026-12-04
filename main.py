"""Render the 4 December 2026 world news front page to entry.png."""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.dont_write_bytecode = True

from illustrations import hormuz_map, pictogram
from raster import Canvas
from typeface import Face

PAPER = (247, 241, 227)
INK = (24, 44, 44)
TEAL = (18, 50, 53)
SOFT = (63, 80, 76)
RED = (151, 55, 35)
COPPER = (184, 89, 56)
CREAM = (252, 242, 218)
PALE = (208, 224, 209)
GOLD = (244, 193, 124)
RULE = (188, 184, 162)
WASH = (231, 223, 204)

# Each entry has a location, illustration, headline, and supporting lines.
STORIES = (
    ("INDONESIA", "papua", ("Thousands flee", "Papua unrest"),
     ("Police say 64 people died and", "over 11,000 were displaced.")),
    ("EUROPE", "fleet", ("Russia’s shadow", "fleet faces curbs"),
     ("Allies in Paris pledged more", "sanctions and interceptions.")),
    ("RUSSIA", "sarov", ("Sarov blast", "kills five"),
     ("Fire hit a nuclear research site.", "Officials report no radiation leak.")),
    ("UNITED STATES", "jobs", ("US sheds 6,000", "jobs in November"),
     ("The new payroll report puts", "unemployment at 4.0 percent.")),
    ("DR CONGO", "congo", ("Congo fighting", "defies peace deal"),
     ("A year on, at least 6,000 fled", "to Burundi this week, AP reports.")),
    ("SOUTH AMERICA", "trade", ("Brazil breaks with", "Mercosur rule"),
     ("Brazil will pursue its own deals,","Lula told the Montevideo summit.")),
)


def render():
    c = Canvas(1024, 1024, PAPER)
    serif = Face(ROOT / "fonts/DejaVuSerif-Bold.ttf")
    sans = Face(ROOT / "fonts/DejaVuSans.ttf")
    bold = Face(ROOT / "fonts/DejaVuSans-Bold.ttf")

    def text(value, x, y, size, color=INK, face=sans, tracking=0, max_width=None):
        if max_width is not None and face.width(value, size, tracking) > max_width:
            raise ValueError(f"Text exceeds {max_width}px: {value}")
        face.draw(c, value, x, y, size, color, tracking)

    def label(value, x, y, size, color=RED, tracking=1.7):
        text(value, x, y, size, color, bold, tracking)

    c.rect(32, 27, 960, 5, INK)
    c.rect(32, 27, 98, 5, COPPER)
    text("World in View", 33, 91, 59, face=serif)
    date = "FRIDAY  /  4 DECEMBER 2026"
    label(date, 992 - bold.width(date, 23, 1.2), 85, 23, TEAL, 1.2)

    c.rect(32, 111, 960, 360, TEAL)
    hormuz_map(c, label)
    c.rect(58, 149, 34, 3, COPPER)
    label("MIDDLE EAST  /  IRAN WAR", 103, 157, 14, GOLD, 1.4)
    for baseline, line in zip((221, 273), ("Iran says mines", "hit three tankers")):
        text(line, 54, baseline, 40, CREAM, serif, max_width=413)
    for baseline, line in zip((311, 337, 363),
                              ("Iran’s Revolutionary Guard says the", "ships caught fire or exploded in the",
                               "Strait of Hormuz, a key oil route.")):
        text(line, 58, baseline, 20, PALE, max_width=408)
    c.rect(58, 384, 389, 1, (78, 108, 103))
    text("150+", 57, 436, 42, GOLD, serif)
    text("commercial vessel incidents", 185, 411, 16, CREAM)
    text("in the Gulf region by 2 Dec · IMO", 185, 435, 16, CREAM)

    columns = (32, 359, 686)
    for index, (place, symbol, headline, deck) in enumerate(STORIES):
        x = columns[index % 3]
        y = 493 + 199 * (index // 3)
        c.rect(x, y, 306, 1, RULE)
        c.rect(x, y, 46, 2, COPPER)
        label(place, x, y + 35, 16)
        pictogram(c, symbol, x + 281, y + 31, TEAL, WASH)
        for i, line in enumerate(headline):
            text(line, x - 1, y + 76 + i * 33, 29, INK, serif, max_width=307)
        for i, line in enumerate(deck):
            text(line, x, y + 142 + i * 24, 17.5, SOFT, max_width=306)

    c.rect(32, 891, 960, 83, WASH)
    c.rect(32, 891, 5, 83, COPPER)
    pictogram(c, "trial", 66, 933, TEAL, PAPER)
    label("PHILIPPINES", 98, 919, 14)
    text("Sara Duterte testifies at impeachment trial", 97, 954, 26, INK, serif, max_width=650)
    c.rect(761, 908, 1, 49, RULE)
    text("VP denies charge of", 778, 927, 17, SOFT)
    text("unexplained wealth.", 778, 950, 17, SOFT, max_width=205)

    c.rect(32, 991, 960, 3, INK)
    return c.png()


if __name__ == "__main__":
    Path(os.environ["MAKEFUN_OUTPUT_DIR"], "entry.png").write_bytes(render())
