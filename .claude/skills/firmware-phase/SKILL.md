---
name: firmware-phase
description: Use ao implementar uma fase do firmware do ESP32-S3 (locomoção, percepção, reflexo, rede, log) em firmware/.
---

# Fase de firmware

1. Leia `firmware/CLAUDE.md` e confirme qual fase o dono pediu. Não implemente fases seguintes.
2. Confira a pinagem em `hardware/pinout.yaml`. Pino novo: adicione lá e rode `make pins` (o validador barra strapping, USB, flash/PSRAM e ADC2).
3. Separe a lógica em duas partes: decisão em componente puro C (sem FreeRTOS) com teste em `firmware/test_host/`; acesso a hardware em componente próprio usando drivers do ESP-IDF v6.0.
4. Escreva o teste de host primeiro e rode `make fw-test`.
5. Implemente o driver respeitando: controle no core 1 sem bloqueio, rede no core 0.
6. Rode `make fw-build` se o ESP-IDF estiver instalado (ou use o MCP `esp-idf`). Se não estiver, diga isso claramente.
7. Termine com uma lista "testar na bancada": o que medir, com qual critério de aprovação da fase.
