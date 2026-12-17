import type { CmdMsg, CmdParams, Action, Origin, StateMsg } from "./protocol/types.js";

/**
 * Guarda o último epoch visto no robô. O middleware nunca inventa nem
 * incrementa epoch: ele só carimba nos comandos o valor que quem os gerou viu.
 */
export class EpochTracker {
  private last: StateMsg | undefined;
  private seq = 0;

  update(state: StateMsg): void {
    if (this.last && state.epoch < this.last.epoch) {
      throw new Error(`epoch regrediu: ${this.last.epoch} -> ${state.epoch} (reboot do ESP32?)`);
    }
    this.last = state;
  }

  get current(): StateMsg | undefined {
    return this.last;
  }

  command(action: Action, params: Partial<CmdParams>, origin: Origin, observedEpoch?: number): CmdMsg {
    const epoch = observedEpoch ?? this.last?.epoch;
    if (epoch === undefined) throw new Error("nenhum state recebido ainda; não há epoch para carimbar");
    this.seq += 1;
    return {
      type: "cmd",
      id: `c${this.seq}`,
      observed_epoch: epoch,
      origin,
      action,
      params: { dist_cm: params.dist_cm ?? 0, deg: params.deg ?? 0 },
    };
  }
}
