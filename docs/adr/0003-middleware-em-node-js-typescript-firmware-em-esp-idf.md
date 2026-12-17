# 0003 · Middleware em Node.js/TypeScript, firmware em ESP-IDF

- Data: 2026-09-30
- Status: aceita

## Contexto

Stack dominada pelo autor; SDK oficial de MCP maduro em TypeScript.

## Decisão

Middleware em Node 22 + TypeScript. Firmware em ESP-IDF com FreeRTOS. Rust descartado.

## Consequências

Protocolo gerado para C e TS a partir de JSON Schema (ver ADR 0016).
