"""Robô montado: peças impressas na posição final + componentes comprados
como sólidos simples nas medidas de hardware/components.yaml."""
from build123d import Align, Box, Compound, Cylinder, Location

from params import (AXLE_Z, BAT_CY, BAT_H, BAT_L, BAT_W, DECK_Z, GEARBOX_FACE_X, MOTOR_GAP, MOTOR_H, MOTOR_L, MOTOR_W,
                    PLATE_BOTTOM_Z, PLATE_TOP_Z, R, SHAFT_D, SHAFT_L, SKID_LIFT, SKID_Y_FRONT, SKID_Y_REAR, STANDOFF_H,
                    STANDOFF_OD, STANDOFFS, SW_ANGLES, SW_H, SW_L, SW_RADIUS, SW_W, TIRE_D, TOF_ANGLES, TOF_H,
                    TOF_OUTER_CLEAR, TOF_SENSOR_Z, TOF_T, TOF_W, WHEEL_CX, WHEEL_W, polar)
from parts import base, deck, skid

PRINTED = ("base", "deck", "skid_front", "skid_rear")
ALLOWED_CONTACT = {frozenset(("shaft_left", "wheel_left")), frozenset(("shaft_right", "wheel_right"))}
BOUGHT = ("motor_left", "motor_right", "shaft_left", "shaft_right", "wheel_left", "wheel_right", "battery", "tof_0", "tof_l45", "tof_r45",
          "switch_left", "switch_right", "standoffs")


def build():
    a = {}
    a["base"] = base().moved(Location((0, 0, PLATE_BOTTOM_Z)))
    a["deck"] = deck().moved(Location((0, 0, DECK_Z)))
    sk = skid()
    a["skid_front"] = sk.moved(Location((0, SKID_Y_FRONT, SKID_LIFT)))
    a["skid_rear"] = sk.moved(Location((0, SKID_Y_REAR, SKID_LIFT)))
    for name, sx in (("right", 1), ("left", -1)):
        body = Box(MOTOR_L, MOTOR_W, MOTOR_H).moved(Location((sx * (MOTOR_GAP / 2 + MOTOR_L / 2), 0, AXLE_Z)))
        shaft = Cylinder(SHAFT_D / 2, SHAFT_L, rotation=(0, 90, 0)).moved(
            Location((sx * (GEARBOX_FACE_X + SHAFT_L / 2), 0, AXLE_Z)))
        a[f"motor_{name}"] = body
        a[f"shaft_{name}"] = shaft
        a[f"wheel_{name}"] = Cylinder(TIRE_D / 2, WHEEL_W, rotation=(0, 90, 0)).moved(Location((sx * WHEEL_CX, 0, AXLE_Z)))
    a["battery"] = Box(BAT_L, BAT_W, BAT_H, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(
        Location((0, BAT_CY, PLATE_TOP_Z)))
    for key, ang in zip(("tof_0", "tof_l45", "tof_r45"), TOF_ANGLES):
        cx, cy = polar(R - TOF_OUTER_CLEAR + 1.5, ang)
        a[key] = Box(TOF_W, TOF_T, TOF_H).moved(Location((cx, cy, TOF_SENSOR_Z), (0, 0, -ang)))
    for key, ang in zip(("switch_right", "switch_left"), SW_ANGLES):
        cx, cy = polar(SW_RADIUS, ang)
        a[key] = Box(SW_L, SW_W, SW_H, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(
            Location((cx, cy, PLATE_TOP_Z), (0, 0, -ang)))
    a["standoffs"] = Compound([Cylinder(STANDOFF_OD / 2, STANDOFF_H, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(
        Location((x, y, PLATE_TOP_Z))) for x, y in STANDOFFS])
    return a
