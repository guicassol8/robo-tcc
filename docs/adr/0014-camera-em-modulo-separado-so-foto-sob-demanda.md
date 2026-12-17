# 0014 · Câmera em módulo separado, só foto sob demanda

- Data: 2026-12-05
- Status: aceita

## Contexto

Uma câmera DVP ocupa ~16 pinos e disputaria memória com o laço de controle.

## Decisão

XIAO ESP32S3 Sense, `GET /capture` → JPEG 640×480, sem vídeo. Foto anotada pelo middleware com o epoch da captura.

## Consequências

A preempção cobre planos feitos a partir de imagens sem lógica nova no ESP32. Cenário 5 opcional.
