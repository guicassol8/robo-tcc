---
name: run-experiment
description: Use ao preparar, executar ou analisar execuções dos experimentos do TCC (configurações A–E, cenários 1–5).
---

# Experimento

1. Leia `experiments/scenarios.yaml` e a config em `experiments/configs/<X>.yaml`.
2. Antes de rodar, registre em `experiments/results/<data>_<exp>_<config>_<cenario>/meta.yaml`: commit do repo, versão do protocolo, modelo e versão da LLM, temperatura, decisor e hash dos pesos, tensão inicial da bateria.
3. O log bruto JSONL vai em `experiments/results/raw/` (ignorado no git; guarde fora do repo também).
4. Analise com `python tools/analyze_log.py <log>.jsonl --json` e salve o resumo em `<pasta da execução>/summary.json` (este sim vai para o git).
5. Nunca descarte uma execução sem registrar o motivo em `<pasta da execução>/meta.yaml` (`descartada: <motivo>`).
6. Ao agregar, informe n por célula (config × cenário) e não misture o cenário 5 com os cenários 1–4.
