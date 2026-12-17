"""Gera os tipos do protocolo a partir de protocol/schema/*.schema.json.
  firmware/components/protocol/include/protocol.h
  middleware/src/protocol/types.ts
Uso: python protocol/gen.py          (escreve os arquivos)
     python protocol/gen.py --check  (falha se estiverem desatualizados)"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCHEMA = ROOT / "protocol" / "schema"
VERSION_FILE = ROOT / "protocol" / "VERSION"
C_OUT = ROOT / "firmware" / "components" / "protocol" / "include" / "protocol.h"
TS_OUT = ROOT / "middleware" / "src" / "protocol" / "types.ts"
HEADER = "Gerado por protocol/gen.py a partir de protocol/schema. Não edite à mão."


def load():
    common = json.loads((SCHEMA / "common.schema.json").read_text(encoding="utf-8"))
    msgs = {}
    for f in sorted(SCHEMA.glob("*.schema.json")):
        if f.name != "common.schema.json":
            s = json.loads(f.read_text(encoding="utf-8"))
            msgs[s["title"]] = s
    return common["$defs"], msgs


def camel(s):
    return "".join(p.capitalize() for p in s.split("_"))


def resolve(node, defs):
    ref = node.get("$ref", "")
    if ref.startswith("common.schema.json#/$defs/"):
        name = ref.split("/")[-1]
        return name, defs[name]
    if ref.endswith(".schema.json"):
        return ref.removesuffix(".schema.json"), {"x-msg": ref.removesuffix(".schema.json")}
    return None, node


def c_type(node, defs, structs, order):
    name, n = resolve(node, defs)
    if "x-msg" in n:
        return f"proto_{n['x-msg']}_t", None
    if "enum" in n:
        return f"proto_{name}_t", None
    if n.get("type") == "object":
        sname = f"proto_{n['x-name']}_t"
        if sname not in structs:
            structs[sname] = c_fields(n, defs, structs, order)
            order.append(sname)
        return sname, None
    if n.get("type") == "string":
        return "char", n.get("maxLength", 31) + 1
    if n.get("type") == "boolean":
        return "bool", None
    if n.get("type") == "integer":
        return n.get("x-c-type", "int32_t"), None
    return "float", None


def c_fields(obj, defs, structs, order):
    out = []
    for k, v in obj["properties"].items():
        if k == "type":
            continue
        t, arr = c_type(v, defs, structs, order)
        out.append(f"    {t} {k}[{arr}];" if arr else f"    {t} {k};")
    return out


def gen_c(defs, msgs, version):
    lines = [f"/* {HEADER} */", "#pragma once", "", "#include <stdbool.h>", "#include <stdint.h>", "",
             f"#define PROTO_VERSION {version}", ""]
    for name, d in defs.items():
        if "enum" not in d:
            continue
        up = name.upper()
        lines.append(f"typedef enum {{")
        lines += [f"    PROTO_{up}_{v.upper()}," for v in d["enum"]]
        lines += [f"    PROTO_{up}__COUNT", f"}} proto_{name}_t;", "",
                  f"static const char *const proto_{name}_str[PROTO_{up}__COUNT] = {{",
                  *[f'    "{v}",' for v in d["enum"]], "};", ""]
    lines.append("typedef enum {")
    lines += [f"    PROTO_MSG_{m.upper()}," for m in msgs]
    lines += ["    PROTO_MSG__COUNT", "} proto_msg_type_t;", "",
              "static const char *const proto_msg_type_str[PROTO_MSG__COUNT] = {", *[f'    "{m}",' for m in msgs], "};", ""]
    structs, order = {}, []
    msg_structs = {}
    for m in sorted(msgs, key=lambda x: x == "nack"):
        msg_structs[m] = c_fields(msgs[m], defs, structs, order)
    for s in order:
        lines += ["typedef struct {", *structs[s], f"}} {s};", ""]
    for m in sorted(msgs, key=lambda x: x == "nack"):
        lines += [f"/* {msgs[m]['x-direction']}: {msgs[m]['description']} */", "typedef struct {", *msg_structs[m],
                  f"}} proto_{m}_t;", ""]
    return "\n".join(lines).rstrip() + "\n"


def ts_type(node, defs, ifaces):
    name, n = resolve(node, defs)
    if "x-msg" in n:
        return camel(n["x-msg"]) + "Msg"
    if "enum" in n:
        return camel(name)
    if n.get("type") == "object":
        iname = camel(n["x-name"])
        if iname not in ifaces:
            ifaces[iname] = None
            ifaces[iname] = ts_fields(n, defs, ifaces)
        return iname
    return {"string": "string", "boolean": "boolean", "integer": "number", "number": "number"}[n["type"]]


def ts_fields(obj, defs, ifaces):
    out = []
    for k, v in obj["properties"].items():
        t = f'"{v["const"]}"' if "const" in v else ts_type(v, defs, ifaces)
        desc = resolve(v, defs)[1].get("description") or v.get("description")
        if desc:
            out.append(f"  /** {desc} */")
        out.append(f"  {k}: {t};")
    return out


def gen_ts(defs, msgs, version):
    lines = [f"// {HEADER}", "", f"export const PROTO_VERSION = {version};", ""]
    for name, d in defs.items():
        if "enum" in d:
            cname = camel(name)
            vals = ", ".join(f'"{v}"' for v in d["enum"])
            lines += [f"export const {cname}Values = [{vals}] as const;",
                      f"export type {cname} = (typeof {cname}Values)[number];", ""]
    ifaces = {}
    msg_ifaces = {m: ts_fields(msgs[m], defs, ifaces) for m in msgs}
    for iname, body in ifaces.items():
        lines += [f"export interface {iname} {{", *body, "}", ""]
    for m, body in msg_ifaces.items():
        lines += [f"/** {msgs[m]['x-direction']}: {msgs[m]['description']} */", f"export interface {camel(m)}Msg {{", *body, "}", ""]
    r2h = [camel(m) + "Msg" for m in msgs if msgs[m]["x-direction"] == "robot->host"]
    h2r = [camel(m) + "Msg" for m in msgs if msgs[m]["x-direction"] == "host->robot"]
    lines += [f"export type RobotToHost = {' | '.join(r2h)};", f"export type HostToRobot = {' | '.join(h2r)};", "",
              f"export const MessageTypes = [{', '.join(repr(m).replace(chr(39), chr(34)) for m in msgs)}] as const;",
              "export type MessageType = (typeof MessageTypes)[number];"]
    return "\n".join(lines) + "\n"


def main():
    defs, msgs = load()
    version = int(VERSION_FILE.read_text().strip())
    outputs = {C_OUT: gen_c(defs, msgs, version), TS_OUT: gen_ts(defs, msgs, version)}
    stale = [p for p, txt in outputs.items() if not p.exists() or p.read_text(encoding="utf-8") != txt]
    if "--check" in sys.argv:
        for p in stale:
            print(f"desatualizado: {p.relative_to(ROOT)}  (rode: python protocol/gen.py)")
        sys.exit(1 if stale else 0)
    for p, txt in outputs.items():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(txt, encoding="utf-8")
        print(f"gerado: {p.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
