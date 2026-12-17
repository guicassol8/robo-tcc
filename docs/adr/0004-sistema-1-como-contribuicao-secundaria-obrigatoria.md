# 0004 · Sistema 1 como contribuição secundária obrigatória

- Data: 2026-10-01
- Status: aceita

## Contexto

Com preempção, toda recuperação depende da LLM e o robô fica parado de 1 a 3 s.

## Decisão

Um decisor rápido calibrado faz checagem pré-execução (só pode bloquear) e recuperação pós-rejeição (escala para a LLM se a confiança for baixa).

## Consequências

Experimento de ablação com configurações B–E. Princípio de autoridade monotônica: o Sistema 1 só restringe.
