# robo-tcc

Robô móvel de duas rodas para o TCC de Engenharia de Computação (PUCRS): uma LLM planeja via MCP e um ESP32-S3
garante, de forma determinística, que nenhum comando baseado em estado desatualizado seja executado
(preempção por épocas). Contribuição secundária: decisor rápido calibrado (Sistema 1) no middleware.

Leia `docs/proposta.md` para o contexto acadêmico e `docs/adr/` para as decisões já tomadas.
Não reabra uma decisão registrada em ADR sem o dono do projeto pedir.

## Mapa

| Pasta | O quê | Fonte única de |
|---|---|---|
| `protocol/` | JSON Schema das mensagens + gerador | formato de toda mensagem robô ↔ PC |
| `hardware/` | `components.yaml`, `pinout.yaml` | medidas dos componentes, pinagem |
| `cad/` | chassi em build123d, checks, renders, cupons | geometria impressa |
| `print/` | STLs liberados por versão para a Bambu Lab A1 mini | o que foi impresso de fato |
| `firmware/` | ESP-IDF v6.0, ESP32-S3, camada reativa | epoch, FSM, laço de controle |
| `camera/` | XIAO ESP32S3 Sense, foto sob demanda | — |
| `middleware/` | Node 22 + TypeScript, servidor MCP + FastDecider | — |
| `experiments/` | configs A–E, cenários, resultados | desenho experimental |
| `tools/` | pinout, análise de logs | — |

Cada pasta com código tem seu próprio `CLAUDE.md`. Leia o da pasta antes de editar nela.

## Invariantes (nunca quebrar)

1. **O epoch é do ESP32.** Só o firmware incrementa `world_epoch`. Middleware, LLM e Sistema 1 apenas o leem e o carimbam em `observed_epoch`.
2. **A camada reativa não depende da rede.** Parada por obstáculo, bumper e timeout acontecem no ESP32 mesmo sem Wi-Fi.
3. **Rede no core 0, controle no core 1.** Nada de Wi-Fi, JSON ou log pesado na task de controle.
4. **O Sistema 1 só restringe.** Ele pode bloquear um comando ou escolher uma recuperação, que ainda passa pelo epoch. Nunca libera algo que o ESP32 rejeitaria.
5. **A câmera fica fora da camada reativa.** Só foto sob demanda, em microcontrolador separado, anotada com o epoch da captura.
6. **Arquivos gerados não se editam à mão:** `protocol.h`, `types.ts`, `board_pins.h`. Mude a fonte e rode o gerador.
7. **Medidas vêm de `hardware/components.yaml`.** Nada de número mágico em `cad/parts/`.

## Comandos

```
make setup          dependências Python e Node
make check          tudo que o CI roda (rode antes de dizer que terminou)
make cad            gera STLs/STEP, roda checks geométricos e renders
make protocol       regenera protocol.h e types.ts a partir dos schemas
make pins           valida a pinagem e regenera board_pins.h
make fw-test        testa a lógica de epoch no host (gcc, sem ESP-IDF)
make fw-build       compila o firmware (precisa do ESP-IDF v6.0)
make mw-test        typecheck + testes do middleware
```

## Como trabalhar aqui

- Trabalhe por fase, na ordem de `docs/roadmap.md`. Não adiante fases sem pedido.
- Uma mudança só está pronta quando `make check` passa. Se não der para rodar algo (ex.: ESP-IDF ausente), diga explicitamente o que não foi verificado.
- Mudança de mensagem: use a skill `protocol-change`. Mudança de peça: use a skill `cad-change`.
- Não invente medidas. Se faltar uma, adicione em `components.yaml` com `status: nominal` e avise.
- Hardware real não está ao seu alcance: tudo que depende de bancada (pinagem, tempo de reação, encaixe impresso) vira item explícito para o dono testar.
- Commits pequenos, em português, no imperativo: `cad: adiciona suporte da câmera`.
