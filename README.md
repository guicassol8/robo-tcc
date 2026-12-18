# robo-tcc

Robô móvel de duas rodas em que uma LLM planeja pelo Model Context Protocol (MCP) e um ESP32-S3 garante, de forma determinística, que nenhum comando baseado em um estado do mundo desatualizado seja executado.

Trabalho de Conclusão de Curso de Engenharia de Computação, PUCRS. Título preliminar: *Preempção Determinística de Planos Gerados por LLM em Robôs Móveis de Baixo Custo: uma Arquitetura em Três Camadas com ESP32 e Model Context Protocol*.

![Robô montado](cad/renders/montagem_4vistas.png)

## A ideia em um parágrafo

A LLM leva de 1 a 3 s para responder, e nesse tempo o mundo muda. O ESP32 mantém um contador `world_epoch` que sobe a cada evento de segurança (obstáculo, bumper, timeout). Todo comando carrega o epoch que seu autor observou; se não bate com o atual, o ESP32 rejeita. Um decisor rápido e calibrado (Sistema 1, ~50 ms) no middleware valida comandos e conduz recuperações, chamando a LLM só quando não tem confiança.

```
LLM (Sistema 2, ~1–3 s) ──MCP──▶ middleware + FastDecider (~50 ms) ──WebSocket──▶ ESP32-S3 (~10 ms)
                                        │
                                        └──HTTP──▶ câmera XIAO ESP32S3 (foto sob demanda)
```

## Estado

Fase 0 (setup). Veja [docs/roadmap.md](docs/roadmap.md).

## Estrutura

| Pasta | Conteúdo |
| --- | --- |
| [`protocol/`](protocol/) | JSON Schema de todas as mensagens; gera `protocol.h` e `types.ts` |
| [`hardware/`](hardware/) | Medidas dos componentes e pinagem do ESP32-S3 |
| [`cad/`](cad/) | Chassi paramétrico em build123d, checks geométricos, renders, cupons de calibração |
| [`print/`](print/) | STLs liberados para a Bambu Lab A1 mini |
| [`firmware/`](firmware/) | Camada reativa, ESP-IDF v6.0 |
| [`camera/`](camera/) | Módulo de câmera |
| [`middleware/`](middleware/) | Servidor MCP e FastDecider, Node 22 + TypeScript |
| [`experiments/`](experiments/) | Configurações A–E, cenários, resultados |
| [`docs/`](docs/) | Proposta, decisões (ADR), roadmap |

## Começar

Requisitos: Python 3.12+, Node 22+, gcc. Para o firmware: ESP-IDF v6.0.3 pelo instalador EIM (`eim install -i v6.0.3 -t esp32s3`).

```
make setup     # .venv, dependências Node e hooks do git
make check     # protocolo, pinagem, testes do epoch, middleware, CAD e harness (~5 s)
make fw-build  # compila o firmware
make cad       # STLs em cad/out/ e renders em cad/renders/
```

## Hardware

ESP32-S3-DevKitC-1, 2× N20 1:150 com encoder Hall, DRV8833, 3× VL53L0X, 2 microchaves, 1× 18650, XIAO ESP32S3 Sense. Chassi redondo de 120 mm impresso em PLA/PETG na Bambu Lab A1 mini; pneus em TPU.

Lista completa e medidas em [`hardware/components.yaml`](hardware/components.yaml).

## Desenvolvimento com agentes

O repositório foi organizado para ser editado com Claude Code. [`AGENTS.md`](AGENTS.md) na raiz e por pasta (o `CLAUDE.md` só importa ele), o processo em [`docs/fluxo.md`](docs/fluxo.md) (issue, branch, PR, bancada), skills em [`.claude/skills/`](.claude/skills/), um hook que barra edição de arquivo gerado e force push, e hooks do git que rodam `make check` em todo commit. Servidores MCP em [`.mcp.json`](.mcp.json): [build123d-mcp](https://github.com/pzfreo/build123d-mcp) para CAD e [ESP-IDF Tools MCP](https://developer.espressif.com/blog/2026/04/esp-idf-tools-mcp-server/) para o firmware.

## Licença

MIT, ver [LICENSE](LICENSE). Rodas e pneus derivados do [mdd32-bot](https://github.com/rhammell/mdd32-bot) (MIT), ver [THIRD_PARTY.md](THIRD_PARTY.md).
