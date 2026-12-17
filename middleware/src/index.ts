import { PROTO_VERSION } from "./protocol/types.js";

export { EpochTracker } from "./epoch.js";
export { validateMessage } from "./protocol/validate.js";

if (import.meta.url === `file://${process.argv[1]}`) {
  console.log(`middleware robo-tcc · protocolo v${PROTO_VERSION} · servidor MCP: fase 4 (ver middleware/CLAUDE.md)`);
}
