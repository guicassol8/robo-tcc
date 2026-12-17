/* Gerado por protocol/gen.py a partir de protocol/schema. Não edite à mão. */
#pragma once

#include <stdbool.h>
#include <stdint.h>

#define PROTO_VERSION 1

typedef enum {
    PROTO_FSM_STATE_IDLE,
    PROTO_FSM_STATE_EXEC,
    PROTO_FSM_STATE_BLOCKED,
    PROTO_FSM_STATE_ESTOP,
    PROTO_FSM_STATE__COUNT
} proto_fsm_state_t;

static const char *const proto_fsm_state_str[PROTO_FSM_STATE__COUNT] = {
    "IDLE",
    "EXEC",
    "BLOCKED",
    "ESTOP",
};

typedef enum {
    PROTO_REASON_STALE_EPOCH,
    PROTO_REASON_BUSY,
    PROTO_REASON_OBSTACLE_FRONT,
    PROTO_REASON_OBSTACLE_LEFT,
    PROTO_REASON_OBSTACLE_RIGHT,
    PROTO_REASON_ODOM_LOST,
    PROTO_REASON_CMD_TIMEOUT,
    PROTO_REASON_ESTOP,
    PROTO_REASON_BUMPER,
    PROTO_REASON_INVALID,
    PROTO_REASON__COUNT
} proto_reason_t;

static const char *const proto_reason_str[PROTO_REASON__COUNT] = {
    "STALE_EPOCH",
    "BUSY",
    "OBSTACLE_FRONT",
    "OBSTACLE_LEFT",
    "OBSTACLE_RIGHT",
    "ODOM_LOST",
    "CMD_TIMEOUT",
    "ESTOP",
    "BUMPER",
    "INVALID",
};

typedef enum {
    PROTO_ORIGIN_LLM,
    PROTO_ORIGIN_FAST_DECIDER,
    PROTO_ORIGIN_MANUAL,
    PROTO_ORIGIN__COUNT
} proto_origin_t;

static const char *const proto_origin_str[PROTO_ORIGIN__COUNT] = {
    "llm",
    "fast_decider",
    "manual",
};

typedef enum {
    PROTO_ACTION_MOVE,
    PROTO_ACTION_TURN,
    PROTO_ACTION_STOP,
    PROTO_ACTION__COUNT
} proto_action_t;

static const char *const proto_action_str[PROTO_ACTION__COUNT] = {
    "move",
    "turn",
    "stop",
};

typedef enum {
    PROTO_SIDE_LEFT,
    PROTO_SIDE_RIGHT,
    PROTO_SIDE__COUNT
} proto_side_t;

static const char *const proto_side_str[PROTO_SIDE__COUNT] = {
    "left",
    "right",
};

typedef enum {
    PROTO_FAULT_CODE_TOF_I2C_TIMEOUT,
    PROTO_FAULT_CODE_ENCODER_STALL,
    PROTO_FAULT_CODE_BROWNOUT,
    PROTO_FAULT_CODE_WATCHDOG,
    PROTO_FAULT_CODE__COUNT
} proto_fault_code_t;

static const char *const proto_fault_code_str[PROTO_FAULT_CODE__COUNT] = {
    "TOF_I2C_TIMEOUT",
    "ENCODER_STALL",
    "BROWNOUT",
    "WATCHDOG",
};

typedef enum {
    PROTO_SENSOR_FRONT,
    PROTO_SENSOR_LEFT,
    PROTO_SENSOR_RIGHT,
    PROTO_SENSOR_ENCODER_LEFT,
    PROTO_SENSOR_ENCODER_RIGHT,
    PROTO_SENSOR_BATTERY,
    PROTO_SENSOR_NONE,
    PROTO_SENSOR__COUNT
} proto_sensor_t;

static const char *const proto_sensor_str[PROTO_SENSOR__COUNT] = {
    "front",
    "left",
    "right",
    "encoder_left",
    "encoder_right",
    "battery",
    "none",
};

typedef enum {
    PROTO_MSG_ABORTED,
    PROTO_MSG_ACK,
    PROTO_MSG_CMD,
    PROTO_MSG_CONTACT,
    PROTO_MSG_FAULT,
    PROTO_MSG_HELLO,
    PROTO_MSG_NACK,
    PROTO_MSG_PING,
    PROTO_MSG_PONG,
    PROTO_MSG_STATE,
    PROTO_MSG_STOP,
    PROTO_MSG__COUNT
} proto_msg_type_t;

static const char *const proto_msg_type_str[PROTO_MSG__COUNT] = {
    "aborted",
    "ack",
    "cmd",
    "contact",
    "fault",
    "hello",
    "nack",
    "ping",
    "pong",
    "state",
    "stop",
};

typedef struct {
    float dist_cm;
    float deg;
} proto_cmd_params_t;

typedef struct {
    float wheel_d_mm;
    float track_mm;
    uint32_t ticks_per_rev;
    float stop_cm;
    uint32_t loop_hz;
    uint32_t state_hz;
} proto_hello_params_t;

typedef struct {
    float front;
    float left;
    float right;
} proto_dist_cm_t;

typedef struct {
    float x_cm;
    float y_cm;
    float theta_deg;
} proto_odom_t;

typedef struct {
    int32_t left;
    int32_t right;
} proto_enc_t;

typedef struct {
    float left;
    float right;
    float target;
} proto_vel_cms_t;

typedef struct {
    bool left;
    bool right;
} proto_bumper_t;

typedef struct {
    uint32_t avg;
    uint32_t max;
} proto_loop_us_t;

/* robot->host: Comando interrompido durante a execução */
typedef struct {
    uint64_t t_us;
    char id[16];
    uint32_t epoch;
    proto_reason_t reason;
    float done_cm;
    float done_deg;
} proto_aborted_t;

/* robot->host: Comando aceito */
typedef struct {
    uint64_t t_us;
    char id[16];
    uint32_t epoch;
} proto_ack_t;

/* host->robot: Comando para a camada reativa */
typedef struct {
    char id[16];
    uint32_t observed_epoch;
    proto_origin_t origin;
    proto_action_t action;
    proto_cmd_params_t params;
} proto_cmd_t;

/* robot->host: Bumper acionado (colisão) */
typedef struct {
    uint64_t t_us;
    proto_side_t side;
    uint32_t epoch;
    proto_fsm_state_t fsm;
} proto_contact_t;

/* robot->host: Erro de hardware */
typedef struct {
    uint64_t t_us;
    proto_fault_code_t code;
    proto_sensor_t sensor;
} proto_fault_t;

/* robot->host: Enviado no boot e a cada reconexão */
typedef struct {
    uint64_t t_us;
    char fw[32];
    proto_hello_params_t params;
} proto_hello_t;

/* host->robot: Medição de latência e sincronização de relógio */
typedef struct {
    uint32_t seq;
} proto_ping_t;

/* robot->host: Resposta a ping */
typedef struct {
    uint64_t t_us;
    uint32_t seq;
} proto_pong_t;

/* robot->host: Estado completo, 20 Hz */
typedef struct {
    uint64_t t_us;
    uint32_t epoch;
    proto_fsm_state_t fsm;
    char cmd[16];
    proto_dist_cm_t dist_cm;
    proto_odom_t odom;
    proto_enc_t enc;
    proto_vel_cms_t vel_cms;
    proto_bumper_t bumper;
    uint32_t bat_mv;
    proto_loop_us_t loop_us;
} proto_state_t;

/* robot->host: Toda parada por evento de segurança; mede reação e frenagem */
typedef struct {
    uint32_t epoch;
    proto_reason_t reason;
    float trigger_cm;
    uint64_t t_detect_us;
    uint64_t t_motor_off_us;
    uint64_t t_wheels_still_us;
} proto_stop_t;

/* robot->host: Comando rejeitado */
typedef struct {
    uint64_t t_us;
    char id[16];
    proto_reason_t reason;
    uint32_t expected;
    uint32_t received;
    proto_state_t state;
} proto_nack_t;
