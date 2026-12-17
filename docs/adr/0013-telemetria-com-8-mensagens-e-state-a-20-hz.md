# 0013 · Telemetria com 8 mensagens e `state` a 20 Hz

- Data: 2026-12-05
- Status: aceita

## Contexto

Cada métrica do TCC precisa de um campo que a meça.

## Decisão

hello, state, ack/nack, aborted, stop (3 instantes), contact, fault, pong. ~8 kB/s.

## Consequências

O evento `stop` separa tempo de reação do sistema da frenagem mecânica.
