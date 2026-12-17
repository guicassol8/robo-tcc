"""Cupons de calibração para a A1 mini. Os furos aqui NÃO recebem compensação:
são os valores brutos, para descobrir a compensação real da impressora.

furos: duas fileiras, do lado do entalhe para fora
  M2: 2.0 2.1 2.2 2.3 2.4 2.5 2.6
  M3: 3.0 3.1 3.2 3.3 3.4 3.5 3.6
n20: quatro bolsos para a caixa do N20, do lado do entalhe para fora
  largura × altura: 12.0×10.0  12.2×10.2  12.4×10.4  12.6×10.6

Depois de imprimir: o menor furo em que o parafuso entra sem forçar define
compensacao_furo_mm = (furo escolhido) - (nominal). O bolso em que o N20 entra
justo define folga_encaixe_mm. Atualize cad/printer.yaml e marque calibrado: true."""
from build123d import Align, Box, Cylinder, Location, Locations, BuildPart, Mode

M2 = [2.0 + 0.1 * i for i in range(7)]
M3 = [3.0 + 0.1 * i for i in range(7)]
N20 = [(12.0 + 0.2 * i, 10.0 + 0.2 * i) for i in range(4)]
PITCH = 9.0


def holes_coupon():
    w = PITCH * (len(M3) + 1)
    with BuildPart() as p:
        Box(w, 24, 3, align=(Align.MIN, Align.MIN, Align.MIN))
        Box(3, 3, 6, mode=Mode.SUBTRACT, align=(Align.CENTER, Align.CENTER, Align.MIN))
        for i, d in enumerate(M2):
            with Locations((PITCH * (i + 1), 7, 0)):
                Cylinder(d / 2, 10, mode=Mode.SUBTRACT)
        for i, d in enumerate(M3):
            with Locations((PITCH * (i + 1), 17, 0)):
                Cylinder(d / 2, 10, mode=Mode.SUBTRACT)
    return p.part


def n20_coupon():
    pitch = 20.0
    w = pitch * len(N20) + 4
    with BuildPart() as p:
        Box(w, 16, 14, align=(Align.MIN, Align.MIN, Align.MIN))
        Box(3, 3, 30, mode=Mode.SUBTRACT, align=(Align.CENTER, Align.CENTER, Align.MIN))
        for i, (pw, ph) in enumerate(N20):
            with Locations(Location((pitch * i + pitch / 2 + 2, 8, 14 - ph / 2 + 0.01))):
                Box(pw, 20, ph, mode=Mode.SUBTRACT)
    return p.part


COUPONS = {"coupon_furos": holes_coupon, "coupon_n20": n20_coupon}
