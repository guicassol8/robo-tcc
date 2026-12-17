"""Todas as medidas do robô. Componentes vêm de hardware/components.yaml,
a impressora de cad/printer.yaml. Peças e checks importam daqui; nada de
número mágico em parts/."""
import math
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
_comp = yaml.safe_load((ROOT / "hardware" / "components.yaml").read_text(encoding="utf-8"))
_prn = yaml.safe_load((ROOT / "cad" / "printer.yaml").read_text(encoding="utf-8"))


def c(part, field):
    return float(_comp[part][field]["valor"])


def status(part, field):
    return _comp[part][field]["status"]


BED_X, BED_Y, BED_Z = (float(v) for v in _prn["mesa_mm"])
BED_MARGIN = float(_prn["margem_mesa_mm"])
HOLE_COMP = float(_prn["compensacao_furo_mm"])
FIT_CLEAR = float(_prn["folga_encaixe_mm"])


def hole(nominal):
    return nominal + HOLE_COMP


M2_HOLE = hole(2.0)
M25_HOLE = hole(2.5)
M3_HOLE = hole(3.0)

ROBOT_D = 120.0
R = ROBOT_D / 2
PLATE_T = 3.0
DECK_D = 116.0
DECK_T = 3.0
STANDOFF_H = c("espacador_m3", "altura")
STANDOFF_OD = c("espacador_m3", "diametro_externo")

TIRE_D = c("roda_mdd32", "diametro_pneu")
WHEEL_W = c("roda_mdd32", "largura")
AXLE_Z = TIRE_D / 2

MOTOR_W = c("motor_n20", "largura")
MOTOR_H = c("motor_n20", "altura")
MOTOR_L = c("motor_n20", "comprimento_com_encoder")
SHAFT_D = c("motor_n20", "eixo_diametro")
SHAFT_L = c("motor_n20", "eixo_comprimento")
MOTOR_GAP = 2.0
WHEEL_GAP = 1.0

BRACKET_HOLE_SPACING = c("suporte_n20", "espacamento_furos")
BRACKET_INSET = c("suporte_n20", "recuo_furos_da_caixa")

PLATE_BOTTOM_Z = AXLE_Z + MOTOR_H / 2
PLATE_TOP_Z = PLATE_BOTTOM_Z + PLATE_T
DECK_Z = PLATE_TOP_Z + STANDOFF_H
TOP_Z = DECK_Z + DECK_T

GEARBOX_FACE_X = MOTOR_GAP / 2 + MOTOR_L
WHEEL_IN_X = GEARBOX_FACE_X + WHEEL_GAP
WHEEL_CX = WHEEL_IN_X + WHEEL_W / 2
TRACK = 2 * WHEEL_CX
WHEEL_SLOT_MARGIN = 2.5
WHEEL_SLOT_X0 = WHEEL_IN_X - WHEEL_SLOT_MARGIN
WHEEL_SLOT_X1 = WHEEL_IN_X + WHEEL_W + WHEEL_SLOT_MARGIN
WHEEL_SLOT_HALF_Y = TIRE_D / 2 + WHEEL_SLOT_MARGIN
WIRE_SLOT_X, WIRE_SLOT_W, WIRE_SLOT_L = 14.0, 8.0, 14.0

BAT_L = c("bateria", "comprimento")
BAT_W = c("bateria", "largura")
BAT_H = c("bateria", "altura")
BAT_CY = -31.0
BAT_TIE_X = 24.0
BAT_TIE_GAP = 3.5
TIE_SLOT = (4.5, 2.2)

STANDOFFS = [(15.0, 22.0), (-15.0, 22.0), (45.0, -28.0), (-45.0, -28.0)]

TOF_ANGLES = [0.0, 45.0, -45.0]
TOF_W = c("vl53l0x", "largura")
TOF_H = c("vl53l0x", "altura")
TOF_T = c("vl53l0x", "espessura")
TOF_TAB_W, TOF_TAB_H, TOF_TAB_T = 26.0, 14.0, 2.5
TOF_OUTER_CLEAR = 5.0
TOF_SLOT_FROM, TOF_SLOT_TO = 8.0, 12.0
TOF_SENSOR_Z = PLATE_TOP_Z + TOF_TAB_H - 5.0

SW_ANGLES = [25.0, -25.0]
SW_RADIUS = 46.0
SW_L = c("microchave", "comprimento")
SW_W = c("microchave", "largura")
SW_H = c("microchave", "altura")
SW_HOLE_SPACING = c("microchave", "espacamento_furos")

SKID_Y_FRONT = 44.0
SKID_Y_REAR = -48.0
SKID_D = 12.0
SKID_LIFT = 0.6
SKID_H = PLATE_BOTTOM_Z - SKID_LIFT
M3_NUT_AF = 5.5 + 1.0
M3_NUT_T = 2.8

GRID_PITCH = 10.0
MDD32_HOLES = [(28.0, 11.0), (-28.0, 11.0), (28.0, -11.0), (-28.0, -11.0)]
DECK_CABLE_HOLE = (24.0, 10.0)


def polar(r, deg):
    a = math.radians(deg)
    return (r * math.sin(a), r * math.cos(a))
