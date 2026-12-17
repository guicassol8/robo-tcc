#pragma once

#include <stdint.h>

#include "protocol.h"

/* Núcleo determinístico da preempção. Sem FreeRTOS, sem hardware:
 * compila no host e é testado por firmware/test_host (make fw-test). */

typedef struct {
    uint32_t world_epoch;
    proto_fsm_state_t fsm;
} epoch_state_t;

typedef enum {
    EPOCH_ACCEPT = 0,
    EPOCH_REJECT_STALE,
    EPOCH_REJECT_BUSY,
} epoch_verdict_t;

void epoch_init(epoch_state_t *s);

/* Incrementa o epoch. Chamar em todo evento de segurança local:
 * obstáculo abaixo do limiar, perda de odometria, timeout, ESTOP, bumper. */
uint32_t epoch_bump(epoch_state_t *s);

/* Regra de aceitação: epoch observado igual ao atual e FSM em IDLE ou EXEC.
 * stop é sempre aceito, independente do epoch. */
epoch_verdict_t epoch_check(const epoch_state_t *s, const proto_cmd_t *cmd);

proto_reason_t epoch_verdict_reason(epoch_verdict_t v);
