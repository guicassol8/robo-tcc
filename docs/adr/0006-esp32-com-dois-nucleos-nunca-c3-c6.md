# 0006 · ESP32 com dois núcleos, nunca C3/C6

- Data: 2026-10-30
- Status: aceita

## Contexto

A arquitetura separa rede e controle por núcleo.

## Decisão

ESP32-S3. Rede no core 0, controle no core 1.

## Consequências

ESP32-C3 e C6 (um núcleo) estão descartados.
