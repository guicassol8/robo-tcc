# robo-tcc

Robô móvel de duas rodas para o TCC de Engenharia de Computação (PUCRS): uma LLM planeja via MCP e um ESP32-S3
garante, de forma determinística, que nenhum comando baseado em estado desatualizado seja executado
(preempção por épocas). Contribuição secundária: decisor rápido calibrado (Sistema 1) no middleware.

Este arquivo é um mapa. O detalhe fica no arquivo que ele aponta. Contexto acadêmico em
`docs/proposta.md`, decisões em `docs/adr/` (não reabra uma decisão registrada sem o dono pedir),
processo em `docs/fluxo.md`.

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
| `tools/` | pinout, análise de logs, verificador das instruções, labels | — |
| `.claude/` | skills, subagente `revisor`, hook de guarda | — |
| `.githooks/` | formato do commit, `make check` no commit, build do firmware no push | — |

Cada pasta com código tem seu próprio `AGENTS.md`. Leia o da pasta antes de editar nela.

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
make setup          .venv, dependências Node e hooks do git (core.hooksPath = .githooks)
make check          tudo que o CI roda, em ~5 s (rode antes de dizer que terminou)
make fw-build       compila o firmware; acha o ESP-IDF do EIM sozinho
make fw-size        tamanho do binário por seção
make cad            gera STLs/STEP, roda checks geométricos e renders
make protocol       regenera protocol.h e types.ts a partir dos schemas
make pins           valida a pinagem e regenera board_pins.h
make fw-test        lógica de epoch no host, com ASan e UBSan
make mw-test        typecheck + testes do middleware
make docs-check     teto de linhas e caminhos citados nas instruções
make harness-test   casos da guarda e do commit-msg
```

ESP-IDF: `eim install -i v6.0.3 -t esp32s3`. O servidor MCP oficial (`.mcp.json`) compila e checa
status; gravar na placa é com o dono.

## Como trabalhar

Tarefa é issue no GitHub, com o milestone da fase. Cada passo tem uma skill:

| passo | skill |
|---|---|
| registrar ideias ou um lote | `/criar-issue` |
| escolher a próxima | `/proxima-task` |
| implementar numa branch `task/<n>-<slug>` e abrir o PR | `/implementar` |
| mudar mensagem do protocolo | `protocol-change` |
| mudar peça impressa | `cad-change` |
| fase do firmware | `firmware-phase` |
| rodar ou analisar experimento | `run-experiment` |

- Trabalhe por fase, na ordem de `docs/roadmap.md`. Não adiante fases sem pedido.
- Uma mudança só está pronta quando `make check` passa. O que não deu para rodar vai escrito no PR.
- Na dúvida sobre escopo, protocolo, pinagem, medida ou o que o TCC mede: pergunte ao dono, tudo de
  uma vez, numerado, com opções e a sua recomendação (`docs/fluxo.md`, "Perguntas ao dono").
- Não invente medidas. Se faltar uma, adicione em `components.yaml` com `status: nominal` e avise.

## Bancada

O agente não tem o robô. Tudo que depende de hardware (pinagem, tempo de reação, encaixe impresso,
erro de odometria) vira lista "Testar na bancada" no PR. Nunca escreva que algo funciona no
hardware: escreva `Bancada: NÃO TESTADO` até o dono medir. Labels `bancada` e `espera-hardware`
em `docs/fluxo.md`.

## Commits

```
<área>: <descrição no imperativo, em português, minúscula, sem ponto final>
```

Até 72 caracteres. Áreas: `protocol`, `hardware`, `cad`, `print`, `firmware`, `camera`,
`middleware`, `experiments`, `tools`, `docs`, `harness`, `ci`, `build`. Conferido pelo
`.githooks/commit-msg`. Código e identificadores em inglês; texto para pessoas em português.

## Nunca

- `--no-verify`, trocar o `core.hooksPath` ou force push.
- Push direto na `main`, merge de PR ou mudança nas configurações do repositório sem o OK do dono.
- Editar arquivo gerado ou qualquer coisa em `print/` fora do `make release-print`.
- Afrouxar um check (CAD, pinagem, docs, testes) para a tarefa passar. Se ele reprova, é pergunta ao dono.
- Assinatura de ferramenta em commit, PR ou issue (`Co-Authored-By`, "Generated with").

O hook `.claude/hooks/guarda.py` barra boa parte disso e pede confirmação para push na `main`,
merge e arquivos de CI, hooks e permissões.

## O que este repositório deliberadamente não tem

- Worktree por issue, lote paralelo e teto de memória por slot (do `template-ai-first`): um dono,
  um agente por vez, e a máquina tem pouca RAM no WSL.
- Stop hook: os hooks do git são o portão que todo agente atravessa (lição do kumite).
- Claude Code GitHub Action e revisão automática no CI: custo de cota e issue pública como porta
  de prompt injection. A revisão é o subagente `revisor`, local.
- QEMU e hardware-in-the-loop no CI: o QEMU do ESP32-S3 não emula LEDC, I2C nem PCNT. Fica para
  quando houver placa.
- Formatador automático: entra quando o código crescer e houver uma issue para isso.
