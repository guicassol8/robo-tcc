---
name: protocol-change
description: Use ao adicionar, remover ou alterar qualquer mensagem ou campo trocado entre o ESP32, a câmera e o middleware.
---

# Mudança de protocolo

1. Edite só `protocol/schema/*.schema.json` (enums compartilhados em `common.schema.json`). Toda mensagem tem `type` constante, `additionalProperties: false` e `x-direction`.
2. Mudança incompatível (campo removido ou renomeado, enum alterado): incremente `protocol/VERSION`.
3. Atualize ou crie o exemplo em `protocol/examples/<tipo>.json`.
4. Rode `make protocol`. Isso regenera `firmware/components/protocol/include/protocol.h` e `middleware/src/protocol/types.ts`.
5. Rode `make mw-test` e `make fw-test`. Os testes de contrato validam todos os exemplos.
6. Ajuste quem consome a mensagem (firmware, middleware, `tools/analyze_log.py`) e rode `make check`.
7. Se a mudança afeta uma métrica do TCC, atualize `docs/proposta.md` na seção de telemetria.
