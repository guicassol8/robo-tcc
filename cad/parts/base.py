import math

from build123d import Align, Box, BuildPart, Cylinder, Location, Locations, Mode

from params import (BAT_CY, BAT_TIE_GAP, BAT_TIE_X, BAT_W, BRACKET_HOLE_SPACING, BRACKET_INSET, GEARBOX_FACE_X, M2_HOLE,
                    M3_HOLE, PLATE_T, R, SKID_Y_FRONT, SKID_Y_REAR, STANDOFFS, SW_ANGLES, SW_HOLE_SPACING, SW_RADIUS, TIE_SLOT,
                    TOF_ANGLES, TOF_OUTER_CLEAR, TOF_SLOT_FROM, TOF_SLOT_TO, TOF_TAB_H, TOF_TAB_T, TOF_TAB_W, WHEEL_SLOT_HALF_Y,
                    WHEEL_SLOT_X0, WHEEL_SLOT_X1, WIRE_SLOT_L, WIRE_SLOT_W, WIRE_SLOT_X, polar)


def base():
    cut = 3 * PLATE_T
    with BuildPart() as p:
        Cylinder(R, PLATE_T, align=(Align.CENTER, Align.CENTER, Align.MIN))
        for sx in (1, -1):
            with Locations((sx * (WHEEL_SLOT_X0 + WHEEL_SLOT_X1) / 2, 0, 0)):
                Box(WHEEL_SLOT_X1 - WHEEL_SLOT_X0, 2 * WHEEL_SLOT_HALF_Y, cut, mode=Mode.SUBTRACT)
            hx = sx * (GEARBOX_FACE_X - BRACKET_INSET)
            with Locations((hx, BRACKET_HOLE_SPACING / 2, 0), (hx, -BRACKET_HOLE_SPACING / 2, 0)):
                Cylinder(M2_HOLE / 2, cut, mode=Mode.SUBTRACT)
            with Locations((sx * WIRE_SLOT_X, 0, 0)):
                Box(WIRE_SLOT_W, WIRE_SLOT_L, cut, mode=Mode.SUBTRACT)
        with Locations(*[(x, y, 0) for x, y in STANDOFFS]):
            Cylinder(M3_HOLE / 2, cut, mode=Mode.SUBTRACT)
        with Locations((0, SKID_Y_FRONT, 0), (0, SKID_Y_REAR, 0)):
            Cylinder(M3_HOLE / 2, cut, mode=Mode.SUBTRACT)
        ties = [(sx * BAT_TIE_X, y, 0) for sx in (1, -1)
                for y in (BAT_CY + BAT_W / 2 + BAT_TIE_GAP, BAT_CY - BAT_W / 2 - BAT_TIE_GAP)]
        with Locations(*ties):
            Box(*TIE_SLOT, cut, mode=Mode.SUBTRACT)
        for ang in SW_ANGLES:
            cx, cy = polar(SW_RADIUS, ang)
            tx, ty = math.cos(math.radians(ang)), -math.sin(math.radians(ang))
            pts = [(cx + tx * s * SW_HOLE_SPACING / 2, cy + ty * s * SW_HOLE_SPACING / 2, 0) for s in (1, -1)]
            with Locations(*pts):
                Cylinder(M2_HOLE / 2, cut, mode=Mode.SUBTRACT)
        for ang in TOF_ANGLES:
            cx, cy = polar(R - TOF_OUTER_CLEAR - TOF_TAB_T / 2, ang)
            tab = Location((cx, cy, PLATE_T), (0, 0, -ang))
            with Locations(tab):
                Box(TOF_TAB_W, TOF_TAB_T, TOF_TAB_H, align=(Align.CENTER, Align.CENTER, Align.MIN))
                with Locations((0, -(TOF_TAB_T / 2 + 2.0), 0)):
                    Box(TOF_TAB_W, 4.0, 4.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
            for s in (1, -1):
                slot = tab * Location((s * (TOF_SLOT_FROM + TOF_SLOT_TO) / 2, 0, TOF_TAB_H - 5.0), (90, 0, 0))
                with Locations(slot):
                    Box(TOF_SLOT_TO - TOF_SLOT_FROM + M2_HOLE, M2_HOLE, 10, mode=Mode.SUBTRACT)
    return p.part
