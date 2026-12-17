import { existsSync, readdirSync, readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { Ajv2020, type ValidateFunction } from "ajv/dist/2020.js";
import type { HostToRobot, MessageType, RobotToHost } from "./types.js";

function findSchemaDir(start: string): string {
  for (let dir = start; dir !== dirname(dir); dir = dirname(dir)) {
    const candidate = join(dir, "protocol", "schema");
    if (existsSync(candidate)) return candidate;
  }
  throw new Error("protocol/schema não encontrado acima de " + start);
}

export const SCHEMA_DIR = process.env.PROTOCOL_SCHEMA_DIR ?? findSchemaDir(dirname(fileURLToPath(import.meta.url)));

const ajv = new Ajv2020({ allErrors: true, strict: false });
const validators = new Map<string, ValidateFunction>();

for (const file of readdirSync(SCHEMA_DIR).filter((f) => f.endsWith(".schema.json"))) {
  ajv.addSchema(JSON.parse(readFileSync(join(SCHEMA_DIR, file), "utf-8")));
}
for (const file of readdirSync(SCHEMA_DIR).filter((f) => f.endsWith(".schema.json") && f !== "common.schema.json")) {
  const schema = JSON.parse(readFileSync(join(SCHEMA_DIR, file), "utf-8"));
  validators.set(schema.title, ajv.getSchema(schema.$id)!);
}

export type Message = RobotToHost | HostToRobot;

export function validateMessage(data: unknown): { ok: true; msg: Message } | { ok: false; errors: string[] } {
  const type = (data as { type?: unknown })?.type;
  const validate = typeof type === "string" ? validators.get(type) : undefined;
  if (!validate) return { ok: false, errors: [`tipo de mensagem desconhecido: ${String(type)}`] };
  if (validate(data)) return { ok: true, msg: data as Message };
  return { ok: false, errors: (validate.errors ?? []).map((e) => `${e.instancePath || "/"} ${e.message}`) };
}

export function knownTypes(): MessageType[] {
  return [...validators.keys()] as MessageType[];
}
