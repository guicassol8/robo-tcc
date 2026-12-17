"""Gera tudo de CAD: STLs imprimíveis, STEP, peças de montagem e cupons em cad/out/.
Uso: python cad/build.py [--coupons]"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from build123d import Axis, Compound, export_step, export_stl

from assembly import build
from coupons.tolerance_coupon import COUPONS
from parts import PRINTABLE

OUT = Path(__file__).resolve().parent / "out"
PRINT_ORIENTATION = {"skid": lambda s: s.rotate(Axis.X, 180)}


def main():
    (OUT / "asm").mkdir(parents=True, exist_ok=True)
    for name, fn in PRINTABLE.items():
        part = PRINT_ORIENTATION.get(name, lambda s: s)(fn())
        export_stl(part, str(OUT / f"print_{name}.stl"))
        print(f"print_{name}.stl  {part.volume / 1000:.1f} cm³")
    asm = build()
    for name, shape in asm.items():
        export_stl(shape, str(OUT / "asm" / f"{name}.stl"))
    export_step(Compound(list(asm.values())), str(OUT / "robo_montado.step"))
    print(f"asm/ {len(asm)} peças, robo_montado.step")
    if "--coupons" in sys.argv:
        for name, fn in COUPONS.items():
            export_stl(fn(), str(OUT / f"{name}.stl"))
            print(f"{name}.stl")


if __name__ == "__main__":
    main()
