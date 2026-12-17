# protocol

Fonte única do formato das mensagens entre ESP32, câmera e middleware.

- `schema/*.schema.json`: uma mensagem por arquivo (JSON Schema 2020-12); enums compartilhados em `common.schema.json`.
- `examples/<tipo>.json`: um exemplo válido por mensagem, validado nos testes do middleware.
- `VERSION`: versão do protocolo; incremente em mudança incompatível.
- `gen.py`: gera `firmware/components/protocol/include/protocol.h` e `middleware/src/protocol/types.ts` (`make protocol`; `make protocol-check` no CI).
