"""Resume um log de execução (JSONL gravado pelo middleware) nas métricas do TCC.
Cada linha: {"ts_host_ms": <float>, "dir": "rx"|"tx", "msg": {...mensagem do protocolo...}}
Uso: python tools/analyze_log.py experiments/results/<run>.jsonl [--json]"""
import json
import statistics
import sys
from collections import Counter
from pathlib import Path


def summarize(lines):
    msgs = [json.loads(l) for l in lines if l.strip()]
    rx = [m["msg"] for m in msgs if m["dir"] == "rx"]
    tx = [m["msg"] for m in msgs if m["dir"] == "tx"]
    stops = [m for m in rx if m["type"] == "stop"]
    reaction = [(s["t_motor_off_us"] - s["t_detect_us"]) / 1000 for s in stops]
    braking = [(s["t_wheels_still_us"] - s["t_motor_off_us"]) / 1000 for s in stops]
    nacks = Counter(m["reason"] for m in rx if m["type"] == "nack")
    states = [m for m in rx if m["type"] == "state"]

    def stats(v):
        if not v:
            return None
        return {"n": len(v), "media": round(statistics.fmean(v), 2), "max": round(max(v), 2),
                "p95": round(sorted(v)[max(0, int(len(v) * 0.95) - 1)], 2)}

    return {
        "mensagens": {"rx": len(rx), "tx": len(tx)},
        "tempo_reacao_ms": stats(reaction),
        "frenagem_ms": stats(braking),
        "colisoes": sum(1 for m in rx if m["type"] == "contact"),
        "rejeicoes": dict(nacks),
        "abortados": sum(1 for m in rx if m["type"] == "aborted"),
        "comandos_por_origem": dict(Counter(m["origin"] for m in tx if m["type"] == "cmd")),
        "epoch_final": states[-1]["epoch"] if states else None,
        "laco_us_max": max((s["loop_us"]["max"] for s in states), default=None),
        "bateria_mv_min": min((s["bat_mv"] for s in states), default=None),
        "faults": dict(Counter(m["code"] for m in rx if m["type"] == "fault")),
    }


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    result = summarize(Path(sys.argv[1]).read_text(encoding="utf-8").splitlines())
    if "--json" in sys.argv:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return
    for k, v in result.items():
        print(f"{k:22} {v}")


if __name__ == "__main__":
    main()
