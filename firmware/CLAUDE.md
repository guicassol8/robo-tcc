# firmware/

Camada reativa do robô. ESP-IDF **v6.0**, ESP32-S3, FreeRTOS, C.

## Estrutura

- `main/main.c`: cria `control_task` (core 1, alta prioridade, 100 Hz) e `comms_task` (core 0).
- `components/epoch/`: regra de aceitação e incremento do epoch. **Puro C, sem FreeRTOS**, testado no host por `test_host/` (`make fw-test`).
- `components/protocol/include/protocol.h`: gerado por `make protocol`. Não edite.
- `components/board/include/board_pins.h`: gerado por `make pins` a partir de `hardware/pinout.yaml`. Não edite.

## Fases (uma por vez, na ordem)

1. **Locomoção:** LEDC no DRV8833, PCNT em quadratura nos encoders, PID de velocidade. Pronto quando: andar 100 cm com erro < 2 cm em 10 tentativas (o dono mede).
2. **Percepção:** 3 VL53L0X no mesmo I²C com troca de endereço via XSHUT, bumpers com pull-up, ADC da bateria. Leituras sem bloquear o laço.
3. **Reflexo:** FSM IDLE/EXEC/BLOCKED/ESTOP no core 1, parada local, `epoch_bump` em todo evento de segurança, evento `stop` com os 3 instantes.
4. **Rede:** Wi-Fi + WebSocket no core 0, `cmd`/`ack`/`nack`, `state` a 20 Hz, `hello`, `ping`/`pong`.
5. **Log:** todas as mensagens de `protocol/schema`, `fault` para erros de hardware.

## Regras

- Nada de `printf`, Wi-Fi, alocação dinâmica ou JSON na `control_task`. Comunicação entre cores por fila FreeRTOS ou estrutura com mutex/atômico.
- Leitura de sensor nunca bloqueia: ToF em modo contínuo lido por polling não bloqueante ou interrupção; encoders por PCNT.
- Toda regra de decisão (epoch, limiares, FSM) vai em componente puro C com teste no host antes de ir para o laço.
- Timestamps de `stop`: `esp_timer_get_time()` no momento da leitura abaixo do limiar, no corte do PWM e quando os encoders zeram.
- Pinos só via `PIN_*` de `board_pins.h`. Mudar pino = editar `hardware/pinout.yaml` e rodar `make pins`.
- O dono testa na placa. Você não tem acesso ao hardware: liste o que precisa ser verificado na bancada ao final de cada fase.

## MCP

Com o ESP-IDF instalado pelo EIM, o servidor MCP oficial (`.mcp.json` → `esp-idf`) compila, grava e checa status.
Se ele não achar o projeto, rode o Claude Code de dentro de `firmware/`.
