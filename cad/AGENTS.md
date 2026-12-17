# cad/

Chassi do robô em build123d (Python, kernel OpenCascade). Impressora: **Bambu Lab A1 mini**, mesa 180 × 180 × 180 mm, bico 0,4 mm.

## Arquivos

- `params.py`: todas as medidas. Lê `hardware/components.yaml` e `cad/printer.yaml`. Furos usam `hole(nominal)`, que soma a compensação da impressora.
- `parts/`: uma peça imprimível por arquivo, cada uma uma função sem argumentos que devolve o sólido na origem.
- `assembly.py`: robô montado; componentes comprados como sólidos simples nas medidas do YAML.
- `checks.py`: asserts geométricos. Interferência entre todos os pares, folgas mínimas, cabe na mesa, altura, apoio.
- `render.py`: `renders/montagem_4vistas.png` e `renders/mesas_a1mini.png`.
- `coupons/`: peças de calibração (furos M2/M3 e encaixe do N20), sem compensação.
- `build.py`: exporta tudo para `out/` (ignorado no git).

## Ciclo obrigatório para qualquer mudança de geometria

1. Edite `params.py` ou `parts/`. Medida nova de componente vai em `hardware/components.yaml`.
2. `make cad` (build + checks + renders).
3. Abra e **olhe** os PNGs de `renders/`. Descreva o que mudou e confira se é o que foi pedido.
4. Se a mudança cria uma relação física nova (encaixe, folga, peça que não pode tocar outra), **adicione o check correspondente** em `checks.py` antes de considerar pronto.
5. Commite os renders junto com o código.

Se o servidor MCP `build123d` estiver disponível, use-o para medir e renderizar durante a edição (furos, distâncias, `validate()`), mas a verdade final é `make cad`.

## Regras

- Unidades em mm, ângulos em graus. Frente do robô = +Y, direita = +X, chão = Z 0.
- Não edite STLs à mão nem use geradores de malha por IA. Só código paramétrico.
- `print/` só recebe arquivos via `make release-print V=vX.Y`, nunca direto.
- Paredes mínimas de 1,2 mm (3 perímetros de 0,4 mm). Overhang acima de 45° precisa de justificativa ou de suporte.
- Medidas com `status: nominal` podem estar erradas. Peça para o dono medir antes de uma impressão final.
- Pneus em TPU 95A pela bobina externa da A1 mini; o AMS lite não alimenta TPU.
