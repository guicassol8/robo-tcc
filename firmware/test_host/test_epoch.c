#include <stdio.h>
#include <string.h>

#include "epoch.h"

static int failures = 0;

#define CHECK(cond)                                                    \
    do {                                                               \
        if (!(cond)) {                                                 \
            printf("FAIL %s:%d  %s\n", __FILE__, __LINE__, #cond);     \
            failures++;                                                \
        }                                                              \
    } while (0)

static proto_cmd_t cmd(proto_action_t action, uint32_t observed)
{
    proto_cmd_t c;
    memset(&c, 0, sizeof c);
    strcpy(c.id, "c1");
    c.action = action;
    c.observed_epoch = observed;
    c.origin = PROTO_ORIGIN_LLM;
    return c;
}

int main(void)
{
    epoch_state_t s;
    epoch_init(&s);

    proto_cmd_t move0 = cmd(PROTO_ACTION_MOVE, 0);
    CHECK(epoch_check(&s, &move0) == EPOCH_ACCEPT);

    epoch_bump(&s);
    CHECK(s.world_epoch == 1);
    CHECK(epoch_check(&s, &move0) == EPOCH_REJECT_STALE);
    CHECK(epoch_verdict_reason(EPOCH_REJECT_STALE) == PROTO_REASON_STALE_EPOCH);

    proto_cmd_t move1 = cmd(PROTO_ACTION_MOVE, 1);
    CHECK(epoch_check(&s, &move1) == EPOCH_ACCEPT);

    s.fsm = PROTO_FSM_STATE_BLOCKED;
    CHECK(epoch_check(&s, &move1) == EPOCH_REJECT_BUSY);

    proto_cmd_t stop_old = cmd(PROTO_ACTION_STOP, 0);
    CHECK(epoch_check(&s, &stop_old) == EPOCH_ACCEPT);

    s.fsm = PROTO_FSM_STATE_EXEC;
    proto_cmd_t turn1 = cmd(PROTO_ACTION_TURN, 1);
    CHECK(epoch_check(&s, &turn1) == EPOCH_ACCEPT);

    s.world_epoch = 0xFFFFFFFFu;
    epoch_bump(&s);
    CHECK(s.world_epoch == 0);

    if (failures) {
        printf("%d falha(s)\n", failures);
        return 1;
    }
    printf("test_epoch: ok\n");
    return 0;
}
