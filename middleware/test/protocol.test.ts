import { readFileSync, readdirSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import { MessageTypes } from "../src/protocol/types.js";
import { knownTypes, validateMessage } from "../src/protocol/validate.js";
import { EpochTracker } from "../src/epoch.js";

const EXAMPLES = join(import.meta.dirname, "..", "..", "protocol", "examples");
const load = (name: string) => JSON.parse(readFileSync(join(EXAMPLES, `${name}.json`), "utf-8"));

describe("contrato do protocolo", () => {
  it("tipos gerados batem com os schemas", () => {
    expect([...knownTypes()].sort()).toEqual([...MessageTypes].sort());
  });

  it("todo tipo de mensagem tem exemplo", () => {
    const files = readdirSync(EXAMPLES).map((f) => f.replace(".json", "")).sort();
    expect(files).toEqual([...MessageTypes].sort());
  });

  it.each([...MessageTypes])("exemplo %s é válido", (type) => {
    const r = validateMessage(load(type));
    expect(r.ok ? [] : r.errors).toEqual([]);
  });

  it("rejeita campo extra", () => {
    expect(validateMessage({ ...load("ack"), extra: 1 }).ok).toBe(false);
  });

  it("rejeita motivo fora do enum", () => {
    expect(validateMessage({ ...load("nack"), reason: "WHATEVER" }).ok).toBe(false);
  });

  it("rejeita epoch negativo", () => {
    expect(validateMessage({ ...load("state"), epoch: -1 }).ok).toBe(false);
  });
});

describe("EpochTracker", () => {
  it("carimba o comando com o epoch do último state", () => {
    const t = new EpochTracker();
    t.update(load("state"));
    const cmd = t.command("move", { dist_cm: 80 }, "llm");
    expect(cmd.observed_epoch).toBe(17);
    expect(validateMessage(cmd).ok).toBe(true);
  });

  it("respeita o epoch que o autor observou, mesmo se já ficou velho", () => {
    const t = new EpochTracker();
    t.update({ ...load("state"), epoch: 18 });
    expect(t.command("turn", { deg: 30 }, "llm", 17).observed_epoch).toBe(17);
  });

  it("falha sem state recebido", () => {
    expect(() => new EpochTracker().command("stop", {}, "manual")).toThrow();
  });

  it("detecta epoch regredindo", () => {
    const t = new EpochTracker();
    t.update({ ...load("state"), epoch: 18 });
    expect(() => t.update({ ...load("state"), epoch: 3 })).toThrow(/regrediu/);
  });
});
