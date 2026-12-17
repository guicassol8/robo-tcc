# 0007 · ToF VL53L0X no lugar de HC-SR04

- Data: 2026-10-30
- Status: aceita

## Contexto

Três HC-SR04 sofrem crosstalk, a leitura bloqueia e o echo é 5 V.

## Decisão

3 VL53L0X no mesmo I²C, endereços trocados via XSHUT na inicialização.

## Consequências

Taxa de ~30 Hz por sensor; o laço roda a 50–100 Hz e usa a última leitura válida.
