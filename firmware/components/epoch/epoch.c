#include "epoch.h"

void epoch_init(epoch_state_t *s)
{
    s->world_epoch = 0;
    s->fsm = PROTO_FSM_STATE_IDLE;
}

uint32_t epoch_bump(epoch_state_t *s)
{
    s->world_epoch += 1;
    return s->world_epoch;
}

epoch_verdict_t epoch_check(const epoch_state_t *s, const proto_cmd_t *cmd)
{
    if (cmd->action == PROTO_ACTION_STOP) {
        return EPOCH_ACCEPT;
    }
    if (cmd->observed_epoch != s->world_epoch) {
        return EPOCH_REJECT_STALE;
    }
    if (s->fsm != PROTO_FSM_STATE_IDLE && s->fsm != PROTO_FSM_STATE_EXEC) {
        return EPOCH_REJECT_BUSY;
    }
    return EPOCH_ACCEPT;
}

proto_reason_t epoch_verdict_reason(epoch_verdict_t v)
{
    switch (v) {
    case EPOCH_REJECT_STALE:
        return PROTO_REASON_STALE_EPOCH;
    case EPOCH_REJECT_BUSY:
        return PROTO_REASON_BUSY;
    default:
        return PROTO_REASON_INVALID;
    }
}
