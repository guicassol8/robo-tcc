import math

from build123d import Align, Box, BuildPart, Cylinder, Locations, Mode

from params import DECK_CABLE_HOLE, DECK_D, DECK_T, GRID_PITCH, M25_HOLE, M3_HOLE, MDD32_HOLES, STANDOFFS


def grid_points():
    keep_out = STANDOFFS + MDD32_HOLES
    hw, hh = DECK_CABLE_HOLE[0] / 2 + 2, DECK_CABLE_HOLE[1] / 2 + 2
    n = int(DECK_D / GRID_PITCH)
    pts = []
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            x, y = (i + 0.5) * GRID_PITCH, (j + 0.5) * GRID_PITCH
            if math.hypot(x, y) > DECK_D / 2 - 6:
                continue
            if abs(x) < hw and abs(y) < hh:
                continue
            if any(math.hypot(x - a, y - b) < 5.0 for a, b in keep_out):
                continue
            pts.append((x, y, 0))
    return pts


def deck():
    cut = 3 * DECK_T
    with BuildPart() as p:
        Cylinder(DECK_D / 2, DECK_T, align=(Align.CENTER, Align.CENTER, Align.MIN))
        with Locations(*[(x, y, 0) for x, y in STANDOFFS]):
            Cylinder(M3_HOLE / 2, cut, mode=Mode.SUBTRACT)
        with Locations(*[(x, y, 0) for x, y in MDD32_HOLES]):
            Cylinder(M25_HOLE / 2, cut, mode=Mode.SUBTRACT)
        Box(*DECK_CABLE_HOLE, cut, mode=Mode.SUBTRACT)
        with Locations(*grid_points()):
            Cylinder(M3_HOLE / 2, cut, mode=Mode.SUBTRACT)
    return p.part
