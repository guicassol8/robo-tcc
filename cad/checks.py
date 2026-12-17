"""Verificações geométricas. Qualquer falha encerra com código 1.
Uso: python cad/checks.py  (ou make cad-check)"""
import itertools
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import params as P
from assembly import ALLOWED_CONTACT, build
from parts import PRINTABLE

OUT = Path(__file__).resolve().parent / "out"
INTERFERENCE_TOL_MM3 = 0.01
MIN_CLEARANCE = {("base", "wheel_left"): 1.0, ("base", "wheel_right"): 1.0,
                 ("motor_left", "wheel_left"): 0.8, ("motor_right", "wheel_right"): 0.8,
                 ("battery", "standoffs"): 1.0, ("battery", "deck"): 5.0}
CRITICAL_NOMINAL = [("motor_n20", "comprimento_com_encoder"), ("roda_mdd32", "diametro_pneu"),
                    ("suporte_n20", "espacamento_furos")]


def run():
    results, warnings = [], []

    def check(name, ok, detail):
        results.append({"check": name, "ok": bool(ok), "detail": detail})

    for name, fn in PRINTABLE.items():
        part = fn()
        bb = part.bounding_box().size
        check(f"{name}: sólido válido", part.is_valid, "")
        fits = bb.X <= P.BED_X - 2 * P.BED_MARGIN and bb.Y <= P.BED_Y - 2 * P.BED_MARGIN and bb.Z <= P.BED_Z
        check(f"{name}: cabe na mesa da A1 mini", fits, f"{bb.X:.1f} × {bb.Y:.1f} × {bb.Z:.1f} mm")

    a = build()
    for (n1, s1), (n2, s2) in itertools.combinations(a.items(), 2):
        if frozenset((n1, n2)) in ALLOWED_CONTACT:
            continue
        v = (s1 & s2).volume if s1.bounding_box().overlaps(s2.bounding_box()) else 0.0
        if v > INTERFERENCE_TOL_MM3:
            check(f"interferência {n1} × {n2}", False, f"{v:.2f} mm³")
    if not any(r["check"].startswith("interferência") for r in results):
        check("sem interferência entre peças", True, f"{len(a)} peças, {len(a) * (len(a) - 1) // 2} pares")

    for (n1, n2), need in MIN_CLEARANCE.items():
        d = a[n1].distance_to(a[n2])
        check(f"folga {n1} ↔ {n2} ≥ {need} mm", d >= need, f"{d:.2f} mm")

    wheel_bottom = P.AXLE_Z - P.TIRE_D / 2
    check("roda toca o chão (z = 0)", abs(wheel_bottom) < 1e-6, f"{wheel_bottom:.2f} mm")
    skid_bottom = min(a[k].bounding_box().min.Z for k in ("skid_front", "skid_rear"))
    check("pinos de apoio entre 0,2 e 1,0 mm do chão", 0.2 <= skid_bottom <= 1.0, f"{skid_bottom:.2f} mm")
    check("ToF entre 25 e 45 mm do chão", 25 <= P.TOF_SENSOR_Z <= 45, f"{P.TOF_SENSOR_Z:.1f} mm")
    top = max(s.bounding_box().max.Z for s in a.values())
    check("altura total ≤ 60 mm", top <= 60.0, f"{top:.1f} mm")
    width = max(abs(s.bounding_box().min.X) for s in a.values()), max(s.bounding_box().max.X for s in a.values())
    check("largura total ≤ 124 mm", max(width) * 2 <= 124.0, f"{max(width) * 2:.1f} mm")

    for part, field in CRITICAL_NOMINAL:
        if P.status(part, field) != "medido":
            warnings.append(f"{part}.{field} ainda é nominal ({P.c(part, field)}); meça antes da impressão final")
    if not P._prn.get("calibrado"):
        warnings.append("compensacao_furo_mm não calibrada; imprima cad/coupons")
    return results, warnings


if __name__ == "__main__":
    results, warnings = run()
    OUT.mkdir(exist_ok=True)
    (OUT / "report.json").write_text(json.dumps({"results": results, "warnings": warnings}, ensure_ascii=False, indent=2),
                                     encoding="utf-8")
    for r in results:
        print(f"{'OK  ' if r['ok'] else 'FAIL'}  {r['check']}  {r['detail']}")
    for w in warnings:
        print(f"WARN  {w}")
    failed = [r for r in results if not r["ok"]]
    print(f"\n{len(results) - len(failed)}/{len(results)} checks ok, {len(warnings)} avisos")
    sys.exit(1 if failed else 0)
