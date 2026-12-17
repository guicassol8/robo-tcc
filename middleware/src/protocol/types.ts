// Gerado por protocol/gen.py a partir de protocol/schema. Não edite à mão.

export const PROTO_VERSION = 1;

export const FsmStateValues = ["IDLE", "EXEC", "BLOCKED", "ESTOP"] as const;
export type FsmState = (typeof FsmStateValues)[number];

export const ReasonValues = ["STALE_EPOCH", "BUSY", "OBSTACLE_FRONT", "OBSTACLE_LEFT", "OBSTACLE_RIGHT", "ODOM_LOST", "CMD_TIMEOUT", "ESTOP", "BUMPER", "INVALID"] as const;
export type Reason = (typeof ReasonValues)[number];

export const OriginValues = ["llm", "fast_decider", "manual"] as const;
export type Origin = (typeof OriginValues)[number];

export const ActionValues = ["move", "turn", "stop"] as const;
export type Action = (typeof ActionValues)[number];

export const SideValues = ["left", "right"] as const;
export type Side = (typeof SideValues)[number];

export const FaultCodeValues = ["TOF_I2C_TIMEOUT", "ENCODER_STALL", "BROWNOUT", "WATCHDOG"] as const;
export type FaultCode = (typeof FaultCodeValues)[number];

export const SensorValues = ["front", "left", "right", "encoder_left", "encoder_right", "battery", "none"] as const;
export type Sensor = (typeof SensorValues)[number];

export interface CmdParams {
  dist_cm: number;
  deg: number;
}

export interface HelloParams {
  wheel_d_mm: number;
  track_mm: number;
  ticks_per_rev: number;
  stop_cm: number;
  loop_hz: number;
  state_hz: number;
}

export interface DistCm {
  front: number;
  left: number;
  right: number;
}

export interface Odom {
  x_cm: number;
  y_cm: number;
  theta_deg: number;
}

export interface Enc {
  left: number;
  right: number;
}

export interface VelCms {
  left: number;
  right: number;
  target: number;
}

export interface Bumper {
  left: boolean;
  right: boolean;
}

export interface LoopUs {
  avg: number;
  max: number;
}

/** robot->host: Comando interrompido durante a execução */
export interface AbortedMsg {
  type: "aborted";
  /** Relógio do ESP32 em µs desde o boot */
  t_us: number;
  /** Id do comando, gerado pelo middleware */
  id: string;
  /** world_epoch: contador monotônico mantido só pelo ESP32 */
  epoch: number;
  /** Motivo de rejeição, aborto ou parada */
  reason: Reason;
  done_cm: number;
  done_deg: number;
}

/** robot->host: Comando aceito */
export interface AckMsg {
  type: "ack";
  /** Relógio do ESP32 em µs desde o boot */
  t_us: number;
  /** Id do comando, gerado pelo middleware */
  id: string;
  /** world_epoch: contador monotônico mantido só pelo ESP32 */
  epoch: number;
}

/** host->robot: Comando para a camada reativa */
export interface CmdMsg {
  type: "cmd";
  /** Id do comando, gerado pelo middleware */
  id: string;
  /** world_epoch: contador monotônico mantido só pelo ESP32 */
  observed_epoch: number;
  /** Camada que gerou o comando */
  origin: Origin;
  action: Action;
  /** move usa dist_cm, turn usa deg, stop ignora ambos (envie 0) */
  params: CmdParams;
}

/** robot->host: Bumper acionado (colisão) */
export interface ContactMsg {
  type: "contact";
  /** Relógio do ESP32 em µs desde o boot */
  t_us: number;
  side: Side;
  /** world_epoch: contador monotônico mantido só pelo ESP32 */
  epoch: number;
  /** Estado da FSM da camada reativa */
  fsm: FsmState;
}

/** robot->host: Erro de hardware */
export interface FaultMsg {
  type: "fault";
  /** Relógio do ESP32 em µs desde o boot */
  t_us: number;
  code: FaultCode;
  sensor: Sensor;
}

/** robot->host: Enviado no boot e a cada reconexão */
export interface HelloMsg {
  type: "hello";
  /** Relógio do ESP32 em µs desde o boot */
  t_us: number;
  fw: string;
  params: HelloParams;
}

/** robot->host: Comando rejeitado */
export interface NackMsg {
  type: "nack";
  /** Relógio do ESP32 em µs desde o boot */
  t_us: number;
  /** Id do comando, gerado pelo middleware */
  id: string;
  /** Motivo de rejeição, aborto ou parada */
  reason: Reason;
  /** world_epoch: contador monotônico mantido só pelo ESP32 */
  expected: number;
  /** world_epoch: contador monotônico mantido só pelo ESP32 */
  received: number;
  state: StateMsg;
}

/** host->robot: Medição de latência e sincronização de relógio */
export interface PingMsg {
  type: "ping";
  seq: number;
}

/** robot->host: Resposta a ping */
export interface PongMsg {
  type: "pong";
  /** Relógio do ESP32 em µs desde o boot */
  t_us: number;
  seq: number;
}

/** robot->host: Estado completo, 20 Hz */
export interface StateMsg {
  type: "state";
  /** Relógio do ESP32 em µs desde o boot */
  t_us: number;
  /** world_epoch: contador monotônico mantido só pelo ESP32 */
  epoch: number;
  /** Estado da FSM da camada reativa */
  fsm: FsmState;
  /** Id do comando em execução, vazio se nenhum */
  cmd: string;
  /** Distâncias dos 3 ToF em cm */
  dist_cm: DistCm;
  odom: Odom;
  /** Contagem bruta dos encoders */
  enc: Enc;
  vel_cms: VelCms;
  bumper: Bumper;
  bat_mv: number;
  /** Tempo do laço de controle no core 1 desde o último state */
  loop_us: LoopUs;
}

/** robot->host: Toda parada por evento de segurança; mede reação e frenagem */
export interface StopMsg {
  type: "stop";
  /** world_epoch: contador monotônico mantido só pelo ESP32 */
  epoch: number;
  /** Motivo de rejeição, aborto ou parada */
  reason: Reason;
  trigger_cm: number;
  /** Relógio do ESP32 em µs desde o boot */
  t_detect_us: number;
  /** Relógio do ESP32 em µs desde o boot */
  t_motor_off_us: number;
  /** Relógio do ESP32 em µs desde o boot */
  t_wheels_still_us: number;
}

export type RobotToHost = AbortedMsg | AckMsg | ContactMsg | FaultMsg | HelloMsg | NackMsg | PongMsg | StateMsg | StopMsg;
export type HostToRobot = CmdMsg | PingMsg;

export const MessageTypes = ["aborted", "ack", "cmd", "contact", "fault", "hello", "nack", "ping", "pong", "state", "stop"] as const;
export type MessageType = (typeof MessageTypes)[number];
