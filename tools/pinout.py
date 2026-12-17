"""Valida hardware/pinout.yaml contra as regras do ESP32-S3 e gera board_pins.h.
Uso: python tools/pinout.py [--check]"""
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "hardware" / "pinout.yaml"
OUT = ROOT / "firmware" / "components" / "board" / "include" / "board_pins.h"

VALID = set(range(0, 22)) | set(range(26, 49))
FORBIDDEN = {19: "USB-JTAG", 20: "USB-JTAG", 43: "UART0 TX (console)", 44: "UART0 RX (console)",
             **{g: "flash/PSRAM octal" for g in range(26, 38)}}
STRAPPING = {0, 3, 45, 46}
ADC1 = set(range(1, 11))


def validate(pins):
    errors, seen = [], {}
    for name, p in pins.items():
        g = p["gpio"]
        if g not in VALID:
            errors.append(f"{name}: GPIO{g} não existe no ESP32-S3")
        if g in FORBIDDEN:
            errors.append(f"{name}: GPIO{g} reservado ({FORBIDDEN[g]})")
        if g in STRAPPING:
            errors.append(f"{name}: GPIO{g} é strapping pin")
        if p.get("analogico") and g not in ADC1:
            errors.append(f"{name}: GPIO{g} não é ADC1; ADC2 não funciona com Wi-Fi ligado")
        if g in seen:
            errors.append(f"{name}: GPIO{g} já usado por {seen[g]}")
        seen[g] = name
    return errors


def header(pins, board):
    lines = ["/* Gerado por tools/pinout.py a partir de hardware/pinout.yaml. Não edite à mão. */", "#pragma once", "",
             f"/* {board} */", ""]
    for name, p in pins.items():
        lines.append(f"#define PIN_{name.upper():<18} {p['gpio']:>2}  /* {p['uso']} */")
    return "\n".join(lines) + "\n"


def main():
    data = yaml.safe_load(SRC.read_text(encoding="utf-8"))
    errors = validate(data["pinos"])
    for e in errors:
        print(f"ERRO  {e}")
    if errors:
        sys.exit(1)
    txt = header(data["pinos"], data["placa"])
    if "--check" in sys.argv:
        if not OUT.exists() or OUT.read_text(encoding="utf-8") != txt:
            print("board_pins.h desatualizado (rode: python tools/pinout.py)")
            sys.exit(1)
        print(f"pinagem ok: {len(data['pinos'])} pinos")
        return
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(txt, encoding="utf-8")
    print(f"pinagem ok, gerado {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
