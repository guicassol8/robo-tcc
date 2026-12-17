# 0005 · kev local, fine-tunado por destilação

- Data: 2026-10-01
- Status: aceita

## Contexto

O Jev (TypeSafe) é API fechada em early access e pode mudar entre TCC I e II.

## Decisão

kev (Qwen2.5-0.5B + LoRA, Apache-2.0) roda no PC do middleware, compatível com `/v1/systemone`. Rótulos de recuperação vêm da LLM professora; rótulos da checagem vêm do próprio robô. Comparação com regra fixa, kev zero-shot e LLM pura.

## Consequências

Treino no cluster da universidade; inferência local. Jev fica como trabalho futuro via mesma interface.
