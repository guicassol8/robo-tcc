# Proposta de TCC I

## Título preliminar

**Preempção Determinística de Planos Gerados por LLM em Robôs Móveis de Baixo Custo: uma Arquitetura em Três Camadas com ESP32 e Model Context Protocol**

## Área de concentração

Sistemas Embarcados, Robótica Móvel e Arquitetura de Software para Agentes de IA (Embodied AI).

---

## 1. Contextualização e problematização

A integração de Modelos de Linguagem de Grande Porte (LLMs) a robôs físicos avançou rapidamente a partir de trabalhos como SayCan (Ahn et al., 2022) e Code as Policies (Liang et al., 2023), nos quais a LLM atua como planejador de alto nível sobre primitivas de controle pré-existentes. A aplicação direta de LLMs como laço principal de controle, porém, enfrenta três limitações bem documentadas:

1. **Latência de inferência.** Uma chamada a uma LLM via API leva tipicamente de 500 ms a 3 s, e laços agênticos com múltiplas chamadas de ferramenta multiplicam esse valor. Isso é incompatível com o tempo de reação exigido de um agente físico em movimento.
2. **Não-determinismo.** A saída de um modelo estocástico não é garantidamente correta nem segura sob condições críticas do ambiente.
3. **Bloqueio de execução.** Implementações ingênuas mantêm o hardware parado (ou, pior, em movimento sem supervisão) enquanto aguardam a resposta da IA.

A resposta clássica a esse tipo de problema é a **arquitetura hierárquica**: a subsumption architecture de Brooks (1986) e a arquitetura de três camadas de Gat (1998) — reativa, executiva e deliberativa — separam o controle de alta frequência do raciocínio de baixa frequência. Trabalhos recentes reinstanciam esse padrão com LLMs na camada deliberativa (Shentu et al., 2024; Zhang et al., 2024), executando os laços de raciocínio e de controle de forma assíncrona.

Existe, no entanto, uma lacuna reconhecida na literatura: essas abordagens priorizam flexibilidade e dependem de validação empírica, sem um mecanismo explícito que trate o **plano obsoleto** — a situação em que o mundo muda durante a latência de inferência e a LLM entrega uma ação baseada em um estado que já não existe. É exatamente essa lacuna que este trabalho ataca.

Uma segunda limitação aparece logo em seguida: mesmo com preempção, **toda recuperação depende da LLM**. Cada rejeição deixa o robô parado de 1 a 3 s aguardando um novo plano. Em setembro de 2026 surgiu uma classe de modelos voltada exatamente a decisões rápidas e estruturadas — os *System One models* (TypeSafe, 2026), que respondem a perguntas com opções fixas em milissegundos, com saída tipada e probabilidades calibradas, sem gerar texto livre. Implementações abertas dessa interface (kev, NanoJev, Laya) apareceram em poucos dias, mas nenhuma foi avaliada em um domínio físico ou como componente de um sistema robótico.

O Model Context Protocol (MCP) é usado aqui como **escolha de engenharia**, não como contribuição: por ser um padrão aberto baseado em JSON-RPC, ele permite expor as primitivas do robô como ferramentas para qualquer cliente agente compatível sem código de integração específico. Já existem servidores MCP para MoveIt2, Reachy Mini, Unitree, DJI e Universal Robots, além de demonstrações de MCP sobre MQTT em ESP32. O que esses trabalhos não fazem é definir como a camada embarcada rejeita, de forma determinística e mensurável, comandos que perderam validade.

## 2. Contribuições

### Contribuição principal

Um **protocolo de preempção baseado em épocas de estado do mundo (world epochs)**, implementado na camada reativa (ESP32), que:

- garante que nenhum comando seja executado se o estado do ambiente mudou desde que foi observado por quem o gerou;
- mantém o tempo de reação a obstáculos independente da latência da IA;
- devolve à camada superior a informação necessária para replanejar (estado atual + motivo da rejeição).

### Contribuição secundária

Um **decisor rápido tipado e calibrado (Sistema 1)** na camada executiva, com dois papéis:

- **Checagem pré-execução:** estimar a probabilidade de um comando da LLM ser seguro dado o estado atual e bloqueá-lo antes de chegar ao ESP32 quando essa probabilidade for baixa.
- **Recuperação pós-rejeição:** escolher, em dezenas de milissegundos, a ação de recuperação após uma rejeição do ESP32, escalando para a LLM apenas quando a confiança for insuficiente.

O decisor é obtido por **destilação** das decisões da LLM em um modelo aberto de 0,5B parâmetros (kev), seguido de **calibração** por temperature scaling. O trabalho reporta acurácia, calibração (ECE) e latência desse decisor em um domínio físico, comparando-o com regra fixa, com o mesmo modelo sem fine-tuning e com a LLM pura.

Complementarmente, o trabalho mede o **overhead real do MCP** em relação a um canal WebSocket direto.

## 3. Objetivos

### Objetivo geral

Projetar, implementar e avaliar uma arquitetura em três camadas para um robô móvel diferencial, na qual uma LLM planeja via MCP, um decisor rápido calibrado valida comandos e conduz recuperações na camada executiva, e um ESP32 executa uma camada reativa determinística com preempção por épocas.

### Objetivos específicos

1. **Especificar o protocolo de preempção.** Definir formalmente o `world_epoch`, os eventos que o incrementam, o formato das mensagens ESP32 ↔ middleware e a máquina de estados de aceitação/rejeição de comandos.
2. **Desenvolver o firmware reativo (C/C++, ESP-IDF).** Implementar no ESP32 uma FSM não-bloqueante com laço de controle em núcleo dedicado, leitura de sensores de distância por interrupção/RMT, odometria por encoders e parada de emergência local.
3. **Construir o middleware MCP (Node.js/TypeScript).** Expor as primitivas e o estado do robô como MCP Tools e Resources, gerenciar a fila de intenções e propagar rejeições ao agente.
4. **Implementar o decisor rápido (`FastDecider`).** Definir uma interface única com implementações intercambiáveis (regra fixa, kev zero-shot, kev fine-tunado, LLM pura), compatível com o contrato `/v1/systemone`.
5. **Construir o pipeline de destilação e calibração.** Coletar e rotular dados, treinar o kev em cluster da universidade, calibrar por temperature scaling e definir os limiares de ação e de bloqueio.
6. **Implementar o baseline.** Construir uma versão de controle bloqueante direto por LLM sobre o mesmo hardware.
7. **Avaliar experimentalmente.** Medir tempo de reação, colisões, taxa de sucesso, comandos rejeitados, tempo de recuperação, desempenho dos decisores e overhead de protocolo.

## 4. Arquitetura proposta

A arquitetura mantém as três camadas de Gat (1998) e organiza o sistema como uma **hierarquia temporal**, em que cada nível opera aproximadamente uma ordem de grandeza mais rápido que o de cima.

```
┌────────────────────────────────────────────────────────────────┐
│  CAMADA DELIBERATIVA — Sistema 2                    ~1–3 s     │
│  Agente LLM (cliente MCP)                                      │
│  - Interpreta a tarefa em linguagem natural                    │
│  - Planeja em termos de primitivas geométricas                 │
│  - Recebe escalonamentos de baixa confiança                    │
└───────────────────────────────┬────────────────────────────────┘
                                │ MCP (JSON-RPC sobre stdio/HTTP)
                                ▼
┌────────────────────────────────────────────────────────────────┐
│  CAMADA EXECUTIVA                                              │
│  Servidor MCP em Node.js/TypeScript (PC na rede local)         │
│  - Tools: move(dist_cm), turn(deg), stop(), scan(),            │
│           capture_image()                                      │
│  - Resources: robot://state (epoch, sensores, odometria)       │
│  - Anexa o epoch observado a cada comando                      │
│                                                                │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  FastDecider — Sistema 1                       ~50 ms    │  │
│  │  Implementações intercambiáveis:                         │  │
│  │    regra fixa · kev zero-shot · kev fine-tunado · LLM    │  │
│  │  (1) Checagem pré-execução  → pode apenas BLOQUEAR       │  │
│  │  (2) Recuperação pós-NACK   → age ou ESCALA para a LLM   │  │
│  └──────────────────────────────────────────────────────────┘  │
└──────────────┬──────────────────────────────────┬──────────────┘
               │ WebSocket (JSON) sobre Wi-Fi     │ HTTP sob demanda
               ▼                                  ▼
┌───────────────────────────────────────┐ ┌──────────────────────┐
│  CAMADA REATIVA              ~10 ms   │ │  MÓDULO DE CÂMERA    │
│  ESP32-S3 (FreeRTOS, ESP-IDF)         │ │  XIAO ESP32S3 Sense  │
│  Core 0: Wi-Fi, WebSocket, telemetria │ │  - GET /capture      │
│  Core 1: laço de controle 50–100 Hz   │ │    → JPEG 640×480    │
│  - FSM (IDLE/EXEC/BLOCKED/ESTOP)      │ │  - sem vídeo         │
│  - ToF ×3, encoders, bumpers          │ │  - não comanda       │
│  - Validação de epoch                 │ │    o robô            │
│  - Parada local sem depender da rede  │ │                      │
└───────────────────────────────────────┘ └──────────────────────┘
```

A câmera fica em um **microcontrolador separado**. Uma câmera paralela (DVP) ocupa cerca de 16 pinos, que no ESP32-S3 do robô competiriam com motores, encoders, I²C e bumpers, e a captura disputaria memória e barramento com o laço de controle. Com um módulo dedicado, a camada reativa permanece exatamente como especificada, e as métricas de tempo de reação não são afetadas pela câmera.

### Princípio de autoridade monotônica

O Sistema 1 **só pode restringir, nunca liberar**:

- a checagem pré-execução pode bloquear um comando, mas um comando aprovado por ela ainda passa pela validação de epoch no ESP32;
- as ações de recuperação escolhidas pelo Sistema 1 são comandos comuns, sujeitos à mesma validação de epoch e à mesma parada dura.

Assim, um erro do modelo aprendido pode causar uma recusa desnecessária ou uma recuperação ruim, mas nunca contornar a camada determinística. A garantia da contribuição principal permanece independente do desempenho do decisor.

### Implantação

| Componente | Onde roda | Requisito |
|---|---|---|
| LLM | API remota (plano B: modelo local via Ollama) | — |
| Middleware + FastDecider | PC na rede local | GPU NVIDIA ≥ 4 GB (kev em FP16 ocupa ~1 GB) |
| Treino do kev | Cluster da universidade | Uma GPU; algumas horas por execução |
| Camada reativa | ESP32-S3 | Dois núcleos, PCNT para os encoders |
| Câmera | XIAO ESP32S3 Sense (OV2640/OV3660) | Montada no andar de cima, voltada para a frente |

## 5. Protocolos

### 5.1 Preempção por épocas

- `world_epoch` é um contador monotônico de 32 bits mantido exclusivamente pelo ESP32.
- O epoch é **incrementado** por qualquer evento de segurança local: obstáculo abaixo do limiar de distância, perda de odometria, timeout de comando, acionamento de parada de emergência.
- Todo estado publicado ao middleware carrega o epoch corrente.
- Todo comando recebido carrega o epoch observado por quem o gerou (`observed_epoch`).

**Regra de aceitação no ESP32:**

```
if cmd.observed_epoch == world_epoch and fsm.state in {IDLE, EXEC}:
    aceitar → ACK → executar
else:
    rejeitar → NACK(motivo, estado_atual, world_epoch)
```

Um comando aceito pode ser **interrompido** durante a execução: se um evento de segurança ocorrer no meio de `move(80)`, o ESP32 para, incrementa o epoch e envia `ABORTED` com a distância efetivamente percorrida.

### 5.2 Checagem pré-execução

Para cada comando vindo da LLM, o middleware consulta o FastDecider com uma pergunta do tipo `noul`:

```json
{
  "state": "epoch=17 fsm=IDLE dist_front=42 dist_left=18 dist_right=90 x=120.5 y=33.0 theta=87 | cmd=move dist_cm=80",
  "questions": {
    "safe": { "type": "noul", "statement": "Executar este comando a partir deste estado não resulta em parada por obstáculo." }
  }
}
```

```
if p_safe < τ_block:
    bloquear localmente → erro "PREDICTED_UNSAFE" para a LLM (com p_safe)
else:
    encaminhar ao ESP32 → validação de epoch normal
```

### 5.3 Recuperação pós-rejeição

Ao receber `NACK` ou `ABORTED`, o middleware consulta o FastDecider com uma pergunta do tipo `choice`:

```json
{
  "state": "epoch=18 fsm=BLOCKED reason=OBSTACLE_FRONT dist_front=12 dist_left=35 dist_right=80 | goal=atravessar a arena | last_cmd=move dist_cm=80 done_cm=31.2",
  "questions": {
    "recovery": {
      "type": "choice",
      "options": ["girar_esq_30", "girar_dir_30", "girar_180", "recuar_10", "aguardar_1s", "escalar_llm"]
    }
  }
}
```

```
a, p = argmax(probabilidades)
if a != "escalar_llm" and p ≥ τ_act:
    executar a  (com observed_epoch = epoch atual)
else:
    escalar para a LLM com estado + distribuição de probabilidades
```

### 5.4 Telemetria e mensagens

Todas as mensagens são JSON sobre WebSocket. `t_us` é o relógio do ESP32 (microssegundos desde o boot); o middleware registra também o instante de recepção, e a diferença entre os dois relógios é estimada pelas mensagens `ping`/`pong`.

**Robô → middleware**

| Mensagem | Quando | Para que serve |
|---|---|---|
| `hello` | No boot e a cada reconexão | Identifica firmware e parâmetros físicos de cada execução |
| `state` | Periódica, 20 Hz | Estado completo; base do log e da entrada do FastDecider |
| `ack` / `nack` | Resposta a cada comando | Aceitação ou rejeição com motivo |
| `aborted` | Comando interrompido | Motivo e quanto foi executado |
| `stop` | Toda parada por evento de segurança | Mede o tempo de reação sem depender da taxa do `state` |
| `contact` | Bumper acionado | Conta colisões automaticamente |
| `fault` | Erro de hardware | Separa falha de sensor ou energia de falha do protocolo |
| `pong` | Resposta a `ping` | Latência de rede e sincronização de relógio |

```json
{ "type": "hello", "t_us": 1204, "fw": "0.3.1+a1b2c3d",
  "params": { "wheel_d_mm": 34.0, "track_mm": 87.0, "ticks_per_rev": 4200,
              "stop_cm": 15, "loop_hz": 100, "state_hz": 20 } }

{ "type": "state", "t_us": 18234567, "epoch": 17, "fsm": "EXEC", "cmd": "c41",
  "dist_cm": { "front": 42, "left": 18, "right": 90 },
  "odom": { "x_cm": 120.5, "y_cm": 33.0, "theta_deg": 87.0 },
  "enc": { "left": 41230, "right": 41187 },
  "vel_cms": { "left": 9.8, "right": 10.1, "target": 10.0 },
  "bumper": { "left": false, "right": false },
  "bat_mv": 3910,
  "loop_us": { "avg": 412, "max": 690 } }

{ "type": "ack", "t_us": 18240012, "id": "c41", "epoch": 17 }

{ "type": "nack", "t_us": 18240012, "id": "c41", "reason": "STALE_EPOCH",
  "expected": 18, "received": 17, "state": { "...": "..." } }

{ "type": "aborted", "t_us": 18455103, "id": "c41", "epoch": 18,
  "reason": "OBSTACLE_FRONT", "done_cm": 31.2 }

{ "type": "stop", "epoch": 18, "reason": "OBSTACLE_FRONT", "trigger_cm": 14,
  "t_detect_us": 18454870, "t_motor_off_us": 18454911, "t_wheels_still_us": 18521300 }

{ "type": "contact", "t_us": 18530044, "side": "left", "epoch": 18, "fsm": "BLOCKED" }

{ "type": "fault", "t_us": 19000100, "code": "TOF_I2C_TIMEOUT", "sensor": "left" }

{ "type": "pong", "t_us": 19100230, "seq": 812 }
```

O evento `stop` registra três instantes: a leitura abaixo do limiar, o corte do PWM e o momento em que os encoders indicam rodas paradas. O primeiro intervalo é o tempo de reação do sistema; o segundo é a frenagem mecânica, que depende da velocidade e não do protocolo.

**Middleware → robô**

```json
{ "type": "cmd", "id": "c41", "observed_epoch": 17, "origin": "llm",
  "action": "move", "params": { "dist_cm": 80 } }

{ "type": "ping", "seq": 812 }
```

O campo `origin` (`llm`, `fast_decider`) permite atribuir cada comando, rejeição e colisão à camada que o gerou.

**Registrado pelo middleware** (não sai do robô): latência ponta a ponta da LLM, overhead do MCP, consultas ao FastDecider (`p_safe`, probabilidades, ação, escalonamento), capturas de imagem e banda da rede.

A 20 Hz, o `state` ocupa cerca de 400 bytes por mensagem, ou **~8 kB/s**.

### 5.5 Sequência completa no cenário de obstáculo dinâmico

```
LLM            Middleware / FastDecider          ESP32
 │  scan()          │                              │
 │─────────────────>│         state e=17           │
 │<─────────────────│<─────────────────────────────│
 │ (pensando 1,5 s) │                              │
 │                  │   obstáculo inserido → para, e=18
 │                  │<─────────────────────────────│ state e=18
 │ move(80, e=17)   │                              │
 │─────────────────>│ checagem: p_safe ok          │
 │                  │─────────────────────────────>│ 17 ≠ 18 → NACK
 │                  │<─────────────────────────────│
 │                  │ recuperação: girar_esq_30    │
 │                  │ p=0,91 ≥ τ_act (~50 ms)      │
 │                  │─────────── turn(30, e=18) ──>│ ACK → executa
 │<─ notificação ───│                              │
 │ (replaneja sem   │                              │
 │  o robô parado)  │                              │
```

### 5.6 Captura de imagem sob demanda

A câmera não transmite vídeo. A LLM pede uma foto quando a tarefa exige, pela tool `capture_image()`:

```
LLM ── capture_image() ──> Middleware ── GET /capture ──> Módulo de câmera
                               │                              │
                               │<──────────── JPEG ───────────│
                               │ anota epoch do último state
LLM <── imagem + {epoch: 17, t_capture, dist_cm} ──│
```

O middleware associa cada imagem ao epoch vigente no momento da captura. Um plano feito a partir dessa imagem carrega `observed_epoch = 17`; se o mundo mudar antes da execução, o comando é rejeitado como qualquer outro. A imagem herda a mesma garantia de preempção que os dados de distância, sem lógica adicional no ESP32.

| Parâmetro | Valor |
|---|---|
| Resolução | 640×480 (VGA) |
| Formato | JPEG, ~30–60 kB |
| Captura + transferência estimadas | 150–400 ms |
| Entrega à LLM | Conteúdo de imagem na resposta da tool MCP |

## 6. Pipeline de destilação e calibração

### 6.1 Dados

| Tarefa | Entrada | Rótulo | Fonte do rótulo |
|---|---|---|---|
| Checagem pré-execução | estado + comando | seguro / inseguro | **Resultado observado** da execução (concluiu = seguro; `ABORTED` = inseguro) |
| Recuperação | estado + motivo da rejeição + objetivo | uma das 6 ações | **Destilação:** LLM professora rotula offline |

Os rótulos da checagem vêm do próprio robô, sem custo adicional: todo comando executado durante os experimentos e as sessões de coleta gera um exemplo.

Como o estado é de baixa dimensão (cerca de 8 valores numéricos mais contexto curto), o conjunto de recuperação é **ampliado sinteticamente**: estados plausíveis são gerados offline variando distâncias e orientação, e a LLM professora os rotula. O conjunto de teste usa **apenas eventos reais**.

Metas de volume:

| Conjunto | Origem | Meta |
|---|---|---|
| Checagem — treino/validação | Comandos reais | ≥ 2.000 |
| Recuperação — treino | Reais + sintéticos | ≥ 8.000 |
| Recuperação — calibração | Reais | ≥ 300 |
| Recuperação — teste | Reais | ≥ 300 |
| Auditoria da professora | Reais rotulados à mão | 100 |

A auditoria de 100 eventos estima a acurácia da própria LLM professora, que é o teto prático do aluno destilado.

### 6.2 Treino

- Modelo: kev (Qwen2.5-0.5B + LoRA r=16 + cabeça de leitura), commit fixado.
- Perda: entropia cruzada sobre as opções; regularização por permutação de opções (`--perm_kl`) para reduzir viés de posição.
- Infraestrutura: cluster da universidade, com varredura de taxa de aprendizado e número de épocas.

### 6.3 Calibração e limiares

- Temperature scaling com um escalar por tipo de pergunta, ajustado no conjunto de calibração (Guo et al., 2017).
- `τ_act` (recuperação) escolhido para limitar a taxa de ações erradas executadas sem escalonamento a no máximo 5% no conjunto de calibração.
- `τ_block` (checagem) escolhido para limitar bloqueios indevidos de comandos seguros a no máximo 10%.

## 7. Delimitação do escopo

### Dentro do escopo

- Base robótica diferencial (2 rodas tracionadas + roda louca), chassi de baixo custo.
- Sensoriamento: 3 sensores de distância ToF (VL53L0X), encoders de roda, 2 bumpers e leitura de tensão da bateria.
- Câmera em módulo separado para fotos sob demanda, interpretadas pela LLM multimodal.
- Firmware em C/C++ com ESP-IDF; middleware em Node.js/TypeScript com o SDK oficial de MCP.
- Tarefas em linguagem natural expressáveis em termos **geométricos**: "vá até a parede mais distante", "encontre um canto livre", "contorne o obstáculo pela esquerda e pare a 20 cm da parede".
- Decisor rápido local com fine-tuning por LoRA sobre modelo aberto pré-treinado.
- Baseline de controle bloqueante direto por LLM.

### Fora do escopo

- Vídeo contínuo e processamento de imagem no robô (detecção de objetos, visão na camada reativa).
- Uso de imagens pelo FastDecider: o decisor rápido trabalha apenas com o estado numérico.
- Decisor rápido embarcado no ESP32 ou no robô.
- Treinar modelos de linguagem do zero.
- Braços, garras ou manipulação.
- SLAM e mapeamento com LiDAR.
- Garantias formais de segurança. O trabalho oferece segurança por construção da camada reativa nos cenários avaliados, não prova formal.

### Trabalhos futuros

- Detecção de obstáculos por visão embarcada, combinada aos sensores ToF.
- Validação preditiva por world model latente (linha JEPA / latent safety filters).
- Decisor embarcado no robô (Jetson Orin Nano ou similar).
- Comparação com o Jev comercial (TypeSafe), via a mesma interface `/v1/systemone`.

## 8. Metodologia de validação

### 8.1 Condições experimentais

- Modelo de LLM fixo (nome e versão registrados), temperatura 0.
- Versões fixadas de todos os modelos e dependências (commit hash do kev, hash dos pesos).
- Arena de dimensões fixas com obstáculos posicionados de forma reproduzível.
- Plano de contingência: modelo local via Ollama com suporte a tool calling, caso a API remota fique indisponível ou inviável em custo.

### 8.2 Configurações físicas

| Config. | Epoch | Checagem pré-execução | Recuperação Sistema 1 |
|---|---|---|---|
| **A — Baseline** | — | — | — (LLM bloqueante) |
| **B — Núcleo** | ✓ | — | — (recuperação pela LLM) |
| **C** | ✓ | ✓ | — |
| **D** | ✓ | — | ✓ |
| **E — Completa** | ✓ | ✓ | ✓ |

C e D isolam o efeito de cada papel do Sistema 1; E mede o efeito combinado. As configurações C, D e E usam o kev fine-tunado.

### 8.3 Cenários

1. **Obstáculo dinâmico.** Ordem de atravessar a arena; obstáculo inserido enquanto a LLM processa.
2. **Instrução ambígua.** "Dê uma volta pela sala evitando paredes e pare em um canto livre."
3. **Sequência longa.** Tarefa com 5+ primitivas encadeadas, avaliando acúmulo de erro de odometria e coerência do replanejamento.
4. **Recuperação em sequência.** Travessia com obstáculos inseridos em série, provocando rejeições repetidas; mede o tempo total parado e o número de escalonamentos.
5. **(Opcional) Localização por objeto.** "Encontre a caixa vermelha e pare a 20 cm dela", usando `capture_image()`. Reportado separadamente dos cenários 1–4, para que erros de interpretação visual da LLM não sejam contados como falhas do protocolo.

### 8.4 Experimentos

| Exp. | Pergunta | Configs × cenários × execuções | Total |
|---|---|---|---|
| **1 — Núcleo (físico)** | A preempção por épocas reduz colisões e tempo de reação? | {A, B} × {1, 2, 3} × 30 | 180 execuções |
| **2 — Decisores (offline)** | Qual decisor é mais preciso, calibrado e rápido? | 4 decisores × conjuntos de teste reais | 0 execuções no robô |
| **3 — Ablação (física)** | Quanto cada papel do Sistema 1 agrega? | {B, C, D, E} × {1, 4} × 20 | 160 execuções |

O Experimento 2 compara **regra fixa × kev zero-shot × kev fine-tunado × LLM pura** sobre os mesmos dados, sem custo de arena. Estimativa total de arena: 340 execuções, de 6 a 11 horas.

### 8.5 Métricas

| Métrica | Unidade | Exp. |
|---|---|---|
| Tempo de reação a obstáculo | ms | 1 |
| Colisões | contagem / execuções | 1, 3 |
| Taxa de sucesso da tarefa | % | 1, 3 |
| Comandos obsoletos rejeitados (`STALE_EPOCH`) | contagem | 1, 3 |
| Comandos bloqueados pela checagem (`PREDICTED_UNSAFE`) | contagem, % indevidos | 3 |
| Tempo de rejeição até nova ação | ms | 3 |
| Tempo total parado por execução | s | 3 |
| Recuperações resolvidas sem a LLM | % | 3 |
| Acurácia do decisor | % | 2 |
| Erro de calibração esperado (ECE) | — | 2 |
| Latência do decisor por hardware (GPU local, CPU, cluster) | ms | 2 |
| Latência ponta a ponta da LLM | ms | 1 |
| Overhead do MCP vs WebSocket direto | ms | 1 |
| Tempo de ciclo do laço de controle (média e jitter) | µs | 1 |
| Banda na rede local | kB/s | 1 |
| Tempo de frenagem mecânica (motor desligado até rodas paradas) | ms | 1 |
| Latência de captura de imagem | ms | 5 |
| Imagens capturadas por tarefa | contagem | 5 |

### 8.6 Hipóteses

- **H1:** B reduz colisões e tempo de reação em ordens de grandeza em relação a A, com overhead de MCP pequeno frente à latência da LLM.
- **H2:** o kev fine-tunado supera a regra fixa e o kev zero-shot em acurácia e ECE na recuperação, com latência ao menos 10× menor que a da LLM pura.
- **H3:** D e E reduzem o tempo total parado em relação a B sem aumentar colisões.
- **H4:** C reduz o número de comandos que chegam ao ESP32 e terminam em `ABORTED`, com taxa de bloqueio indevido ≤ 10%.

## 9. Cronograma

### TCC I

| Etapa | Entrega |
|---|---|
| Revisão bibliográfica | Brooks, Gat, SayCan, Code as Policies, LCB, RCP, MCP, segurança em LLM-robótica, System One models, destilação, calibração |
| Especificação dos protocolos | Epoch, checagem, recuperação; schema das mensagens; FSM do ESP32; diagramas de sequência |
| Especificação do FastDecider | Interface `/v1/systemone`, conjunto de ações de recuperação, esquema de log para coleta |
| Projeto da avaliação | Configurações, cenários, métricas, hipóteses, procedimento de coleta |
| Protótipo mínimo | ESP32 + WebSocket + tool `move` ponta a ponta; mensagens `hello`, `state` e `stop` já no log desde o início |
| Teste de viabilidade do kev | kev zero-shot rodando no PC do middleware, com latência medida |
| Documento do TCC I | Proposta consolidada + resultados preliminares |

### TCC II

| Etapa | Entrega |
|---|---|
| Firmware completo | FSM, sensores por interrupção, odometria, preempção por epoch, telemetria completa (§5.4) |
| Módulo de câmera | Firmware do XIAO (`/capture`), tool `capture_image()` com anotação de epoch |
| Middleware completo | Todas as tools, resources, tradução de NACK, FastDecider com regra fixa |
| Baseline | Configuração A implementada e validada |
| Coleta de dados | Sessões de coleta + geração sintética + rotulagem pela LLM + auditoria manual |
| Treino e calibração | kev fine-tunado no cluster, temperature scaling, limiares |
| Experimento 2 | Comparação offline dos 4 decisores |
| Experimentos 1 e 3 | 340 execuções na arena |
| Análise e monografia | Resultados, discussão, limitações |

## 10. Riscos e mitigações

| Risco | Mitigação |
|---|---|
| API de LLM instável ou cara durante os experimentos | Modelo local via Ollama como plano B; experimentos agrupados em janelas curtas |
| Sensor ultrassônico bloqueando o laço de controle | Leitura por interrupção ou periférico RMT desde o início |
| Odometria acumulando erro em sequências longas | Cenários com distâncias curtas; resolução do encoder registrada; erro reportado como métrica |
| kev e alternativas são projetos com semanas de vida | Commit fixado; interface `FastDecider` permite trocar por Laya ou por leitura de logits de um Qwen congelado |
| Poucos eventos reais de recuperação | Ampliação sintética de estados; teste somente com dados reais |
| LLM professora rotula errado | Auditoria manual de 100 eventos; a acurácia da professora é reportada como teto |
| Decisor aprendido toma decisão errada com confiança | Autoridade monotônica: o Sistema 1 só restringe; epoch e parada dura continuam valendo |
| Banca questionar "por que MCP?" | Interoperabilidade com qualquer cliente agente + overhead medido e reportado |
| Banca questionar "por que não um if/else?" | Regra fixa é um dos quatro decisores comparados no Experimento 2 |
| Pico de corrente da câmera com Wi-Fi derrubar a alimentação | Regulador dimensionado para ≥ 1 A; evento `fault` e `bat_mv` no log para detectar quedas |
| Câmera ampliar o escopo | Sem vídeo e sem processamento no robô; cenário com imagem é opcional e reportado à parte |

## 11. Referências preliminares

- Ahn, M. et al. *Do As I Can, Not As I Say: Grounding Language in Robotic Affordances* (SayCan). 2022.
- Brooks, R. A. *A Robust Layered Control System for a Mobile Robot*. IEEE Journal of Robotics and Automation, 1986.
- Gat, E. *On Three-Layer Architectures*. In: Artificial Intelligence and Mobile Robots, AAAI Press, 1998.
- Guo, C.; Pleiss, G.; Sun, Y.; Weinberger, K. Q. *On Calibration of Modern Neural Networks*. ICML, 2017.
- Hinton, G.; Vinyals, O.; Dean, J. *Distilling the Knowledge in a Neural Network*. arXiv:1503.02531, 2015.
- Hu, E. J. et al. *LoRA: Low-Rank Adaptation of Large Language Models*. arXiv:2106.09685, 2021.
- Kahneman, D. *Thinking, Fast and Slow*. Farrar, Straus and Giroux, 2011.
- Liang, J. et al. *Code as Policies: Language Model Programs for Embodied Control*. ICRA, 2023.
- Qwen Team. *Qwen2.5 Technical Report*. arXiv:2412.15115, 2024.
- Shentu, Y. et al. *From LLMs to Actions: Latent Codes as Bridges in Hierarchical Robot Control*. IROS, 2024.
- Zhang, J. et al. *HiRT: Enhancing Robotic Control with Hierarchical Robot Transformers*. arXiv:2410.05273, 2024.
- *Safe LLM-Controlled Robots with Formal Guarantees via Reachability Analysis*. arXiv:2503.03911, 2025.
- *Robot Context Protocol (RCP): A Runtime-Agnostic Interface for Agent-Aware Robot Control*. arXiv:2506.11650, 2025.
- *Beyond Binary Rewards: Training LMs to Reason About Their Uncertainty* (RLCR). arXiv:2507.16806, 2025.
- TypeSafe AI. *Introducing System One Models & Jev*. 2026. https://typesafe.ai/blog/introducing-system-one-models-and-jev
- Palmer, J. *kev: Jev-like family of decision models*. 2026. https://github.com/jaredpalmer/kev
- *NanoJev: A nano replica of Jev*. 2026. https://github.com/TianyuCodings/NanoJev
- *Laya: open-source non-autoregressive decision model*. 2026.
- Anthropic. *Model Context Protocol — Specification*. 2024–2025.
- Espressif Systems. *ESP-IDF Programming Guide*.
