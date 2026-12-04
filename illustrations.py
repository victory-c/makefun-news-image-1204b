"""Original schematic map and small editorial illustrations."""

SEA = (18, 56, 63)
MAP_GRID = (36, 77, 82)
MAP_LAND = (69, 104, 95)
COAST = (112, 140, 122)
SAND = (244, 212, 154)
MAP_TYPE = (197, 218, 206)
MAP_DARK = (15, 44, 47)
CORAL = (247, 149, 108)


def hormuz_map(canvas, label):
    x, y, w, h = 480, 123, 500, 336
    canvas.rect(x, y, w, h, SEA)

    def point(lon, lat):
        return x + (lon - 49) * w / 12, y + (30 - lat) * h / 7

    def shoreline(coords):
        return [point(*p) for p in coords]

    for lon in (50, 52, 54, 56, 58, 60):
        a, _ = point(lon, 30)
        canvas.rect(a, y, 0.5, h, MAP_GRID)
    for lat in (24, 25, 26, 27, 28, 29):
        _, b = point(49, lat)
        canvas.rect(x, b, w, 0.5, MAP_GRID)

    iran = shoreline([
        (49, 29.99), (61, 29.99), (61, 25.16), (60.63, 25.29),
        (60.24, 25.41), (59.74, 25.4), (59.14, 25.49), (58.68, 25.57),
        (58.2, 25.69), (57.84, 25.67), (57.65, 25.85), (57.18, 26.1),
        (57.04, 26.67), (56.8, 27.02), (56.51, 27.17), (56.24, 27.12),
        (55.77, 27.03), (55.48, 26.83), (55.33, 26.59), (54.91, 26.54),
        (54.55, 26.6), (54.03, 26.7), (53.64, 26.93), (53.04, 27.05),
        (52.53, 27.49), (52.17, 27.72), (51.52, 27.93), (51.28, 28.32),
        (50.88, 28.49), (50.84, 28.94), (50.23, 29.29), (49.72, 29.9),
        (49, 29.91),
    ])
    arabia = shoreline([
        (49, 27.55), (49.81, 26.71), (50.13, 26.24), (50.39, 25.91),
        (50.62, 25.32), (50.81, 25.18), (50.91, 25.65), (51.17, 26.12),
        (51.43, 25.97), (51.62, 25.32), (51.48, 24.82), (51.31, 24.55),
        (51.62, 24.18), (52.18, 23.96), (52.57, 24.1), (53.11, 24.13),
        (53.49, 24.18), (54.09, 24.33), (54.46, 24.55), (54.87, 24.92),
        (55.3, 25.28), (55.52, 25.59), (55.88, 25.86), (56.07, 26.19),
        (56.28, 26.43), (56.43, 26.38), (56.34, 26.04), (56.39, 25.67),
        (56.36, 25.25), (56.61, 24.97), (56.74, 24.53), (56.92, 24.15),
        (57.37, 23.86), (58.06, 23.73), (58.6, 23.57), (59.14, 23.35),
        (59.7, 23.0), (49, 23.0),
    ])
    qeshm = shoreline([(55.28, 26.62), (55.78, 26.76), (56.28, 26.97),
                         (56.25, 26.78), (55.65, 26.63), (55.37, 26.55)])
    for land in (iran, arabia, qeshm):
        canvas.poly(land, MAP_LAND)
        canvas.line(land[1:-1] if land is iran else land[:-2] if land is arabia else land + land[:1],
                    1.2, COAST)
    canvas.disc(*point(50.55, 26.03), 3, MAP_LAND)

    label("IRAN", 723, 193, 21, MAP_TYPE, 3)
    label("PERSIAN GULF", 521, 281, 16, MAP_TYPE, 0.9)
    label("ARABIAN", 510, 407, 17, MAP_TYPE, 1.7)
    label("PENINSULA", 510, 430, 17, MAP_TYPE, 1.7)
    label("GULF OF OMAN", 804, 386, 16, MAP_TYPE, 0.9)
    mx, my = point(56.52, 26.49)
    canvas.line([(mx, my), (831, 276), (850, 276)], 1.5, SAND)
    canvas.disc(mx, my, 12, SAND)
    canvas.disc(mx, my, 8, SEA)
    canvas.disc(mx, my, 4, CORAL)
    canvas.rect(841, 241, 124, 62, MAP_DARK)
    label("STRAIT OF", 851, 264, 13, SAND, 1)
    label("HORMUZ", 851, 288, 19, SAND, 0.7)
    canvas.rect(x, y, w, 1, COAST)
    canvas.rect(x, y + h - 1, w, 1, COAST)


def pictogram(canvas, name, x, y, ink, wash):
    canvas.disc(x, y, 20, wash)

    def line(*points):
        canvas.line([(x + a, y + b) for a, b in points], 2, ink)

    if name == "fleet":
        line((-12, 3), (-7, 9), (8, 9), (13, 3), (-12, 3))
        line((-7, 3), (-7, -5), (3, -5), (3, 3))
        line((6, -5), (10, -5), (10, 0))
    elif name == "sarov":
        line((-11, 10), (-11, -8), (11, -8), (11, 10), (-11, 10))
        line((-8, 2), (-4, 2), (-1, -3), (2, 6), (5, 0), (8, 0))
    elif name == "papua":
        line((-13, 9), (-13, 0), (-5, -8), (3, 0), (3, 9), (-13, 9))
        line((3, -8), (13, -8), (13, 2))
        line((13, -8), (6, -1))
    elif name == "jobs":
        line((-12, -10), (-12, 10), (12, 10))
        line((-8, -4), (-2, -7), (4, 0), (11, 5))
        line((6, 5), (11, 5), (11, 0))
    elif name == "congo":
        line((-12, 8), (-12, 3), (-8, 0), (2, 0), (6, -4), (12, -4))
        line((7, -9), (12, -4), (7, 1))
        line((-13, -5), (-11, -8), (-8, -5), (-5, -8), (-2, -5))
    elif name == "trade":
        line((-12, -5), (12, -5), (7, -10))
        line((12, 5), (-12, 5), (-7, 10))
        line((12, -5), (7, 0))
        line((-12, 5), (-7, 0))
    elif name == "trial":
        line((-12, 5), (12, 5), (9, 11), (-9, 11), (-12, 5))
        line((1, 5), (1, -1), (7, -8), (11, -8))
        line((-11, -3), (-5, -3))
