# 0012 · Chassi em código paramétrico (build123d)

- Data: 2026-11-11
- Status: aceita

## Contexto

Medidas vão mudar quando os componentes chegarem; geradores de malha por IA não têm precisão de furo.

## Decisão

Chassi redondo de 120 mm, dois andares, em build123d. Medidas em `hardware/components.yaml`, checks geométricos em `cad/checks.py`.

## Consequências

Agentes podem editar o CAD como código, com renders e checks como verificação.
