# 0001 · Preempção por épocas como contribuição principal

- Data: 2026-09-30
- Status: aceita

## Contexto

A LLM leva de 1 a 3 s para responder e o mundo pode mudar nesse intervalo. Arquiteturas hierárquicas com LLM já existem, mas nenhuma define como a camada embarcada rejeita de forma determinística um comando que perdeu a validade.

## Decisão

O ESP32 mantém `world_epoch`, incrementado a cada evento de segurança. Todo comando carrega `observed_epoch`; se diferente do atual, é rejeitado com `nack STALE_EPOCH`.

## Consequências

O MCP vira escolha de engenharia, não contribuição. Toda a avaliação gira em torno de colisões, tempo de reação e comandos obsoletos rejeitados.
