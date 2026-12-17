import math

from build123d import Align, Axis, BuildSketch, Cylinder, Location, Plane, RegularPolygon, extrude, fillet

from params import M3_HOLE, M3_NUT_AF, M3_NUT_T, SKID_D, SKID_H


def skid():
    part = Cylinder(SKID_D / 2, SKID_H, align=(Align.CENTER, Align.CENTER, Align.MIN))
    part = fillet(part.edges().group_by(Axis.Z)[0], SKID_D / 2 - 1.0)
    part = part - Cylinder(M3_HOLE / 2, 12.0, align=(Align.CENTER, Align.CENTER, Align.MAX)).moved(Location((0, 0, SKID_H)))
    with BuildSketch(Plane.XY.offset(SKID_H - 6.0 - M3_NUT_T)) as nut:
        RegularPolygon(M3_NUT_AF / math.sqrt(3), 6)
    return part - extrude(nut.sketch, amount=M3_NUT_T)
