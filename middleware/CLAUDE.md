# middleware/

Camada executiva. Node 22 + TypeScript (ESM, `strict`), roda no PC da rede local.

## Hoje

- `src/protocol/types.ts`: gerado por `make protocol`. Não edite.
- `src/protocol/validate.ts`: valida qualquer mensagem contra `protocol/schema` (Ajv, draft 2020-12).
- `src/epoch.ts`: `EpochTracker`, guarda o último `state` e carimba `observed_epoch` nos comandos. Nunca incrementa epoch.
- `test/`: testes de contrato do protocolo e do tracker (Vitest).

## Fases

4. **Ponte WebSocket com o ESP32:** cliente `ws`, valida toda mensagem recebida, log JSONL (`{"ts_host_ms", "dir", "msg"}`) em `experiments/results/raw/`.
5. **Servidor MCP:** SDK oficial `@modelcontextprotocol/sdk`. Tools `move(dist_cm)`, `turn(deg)`, `stop()`, `scan()`, `capture_image()`; resource `robot://state`. Erros de `nack` viram erro estruturado para a LLM com o estado atual.
6. **FastDecider:** interface única com implementações `regra_fixa`, `kev_zero_shot`, `kev_finetuned`, `llm`, todas no contrato `/v1/systemone`. Checagem pré-execução só bloqueia; recuperação gera comando que ainda passa pelo epoch.
7. **Câmera:** `capture_image()` faz GET no módulo da câmera e anota a foto com o epoch do último `state`.

## Regras

- Toda mensagem que entra ou sai passa por `validateMessage`. Mensagem inválida é logada e descartada, nunca repassada.
- O log JSONL é o dado bruto dos experimentos: não mude o formato sem atualizar `tools/analyze_log.py`.
- Configuração por variável de ambiente (`.env`, ignorado no git). Nunca commite chave de API.
- `npm run typecheck && npm test` antes de considerar pronto.
