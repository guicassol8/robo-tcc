# 0016 · Protocolo como fonte única em JSON Schema

- Data: 2026-12-17
- Status: aceita

## Contexto

Agentes alterando um lado do protocolo quebram o outro em silêncio.

## Decisão

`protocol/schema` gera `protocol.h` e `types.ts`; o CI falha se estiverem desatualizados; exemplos validados em teste de contrato.

## Consequências

Mudança de mensagem segue a skill `protocol-change`.
