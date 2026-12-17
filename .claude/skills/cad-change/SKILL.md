---
name: cad-change
description: Use ao criar ou alterar qualquer peça impressa do robô (chassi, suportes, encaixes) em cad/, ou ao mudar medidas em hardware/components.yaml.
---

# Mudança de CAD

1. Leia `cad/CLAUDE.md` e `cad/params.py`. Identifique quais parâmetros e peças a mudança toca.
2. Se a mudança depende de uma medida de componente que não está em `hardware/components.yaml`, adicione-a com `status: nominal` e avise o dono que ela precisa ser medida.
3. Escreva primeiro o **check** que prova que a mudança está certa em `cad/checks.py` (folga, interferência, posição, cabe na mesa). Rode `make cad-check` e confirme que ele falha ou que mede o que deveria.
4. Faça a mudança em `cad/params.py` ou `cad/parts/`. Peça nova: novo arquivo em `parts/`, registrado em `parts/__init__.py` e posicionado em `assembly.py`.
5. Rode `make cad`. Todos os checks devem passar.
6. Abra `cad/renders/montagem_4vistas.png` e `cad/renders/mesas_a1mini.png` com a ferramenta de leitura de imagem. Descreva em uma frase o que mudou em cada vista. Se algo não bate com o pedido, volte ao passo 4.
7. Se o MCP `build123d` estiver disponível, meça os pontos críticos (diâmetro de furo, distância entre furos, espessura) e compare com o pedido.
8. Ao terminar, informe: arquivos alterados, checks novos, medidas nominais envolvidas e o que o dono deve conferir numa impressão de teste.
