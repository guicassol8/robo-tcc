# v0.1 · base de teste e cupons

Impressora: **Bambu Lab A1 mini** (mesa 180 × 180 × 180 mm, bico 0,4 mm). Medidas de componentes ainda **nominais**.

| Ordem | Arquivo | Material | Para quê |
| --- | --- | --- | --- |
| 1 | `coupon_furos.stl`, `coupon_n20.stl` | PLA/PETG | Calibrar `compensacao_furo_mm` e `folga_encaixe_mm` em `cad/printer.yaml` |
| 2 | `print_base.stl` | PLA/PETG, 25% gyroid | Conferir furos do suporte do N20, abas dos ToF e recortes das rodas |
| 3 | `print_deck.stl`, 2× `print_skid.stl`, 2× `mdd32_roda.stl` | PLA/PETG | Mesa 2 (ver `mesas_a1mini.png`); pinos com a ponta arredondada para cima |
| 4 | 2× `mdd32_pneu_TPU.stl` | TPU 95A | Bobina externa, devagar |

Fatiamento: camada 0,2 mm, 3 paredes, 20% de preenchimento. Depois de calibrar e medir o N20, gere a v0.2 com `make release-print V=v0.2`.
