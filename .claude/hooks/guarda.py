#!/usr/bin/env python3
"""PreToolUse do Claude Code: barra o que o AGENTS.md proíbe e pede confirmação no resto.

Por que hook e não só regra de permissão: regra de Bash casa pelo começo do comando
(`git -C x commit --no-verify` passaria), e regra de arquivo não pega `sed -i` em
todas as formas. Baseado no `.claude/hooks/guarda.sh` do template-ai-first, enxuto.

Saída: exit 2 nega (o motivo vai para o Claude); JSON com permissionDecision "ask"
pede confirmação ao dono; exit 0 deixa passar.
Testes: python3 .claude/hooks/test_guarda.py (roda no make check).
"""
import json
import re
import subprocess
import sys

GERADOS = {
    "firmware/components/protocol/include/protocol.h": "make protocol",
    "middleware/src/protocol/types.ts": "make protocol",
    "firmware/components/board/include/board_pins.h": "make pins",
}
# Arquivos do processo: mudam só com o dono olhando.
PROCESSO = (".github/workflows/", ".githooks/", ".claude/settings.json", ".claude/hooks/")
EDICAO = {"Edit", "Write", "MultiEdit", "NotebookEdit"}


def rel(caminho, raiz):
    caminho = caminho.replace("\\", "/")
    if raiz and caminho.startswith(raiz.rstrip("/") + "/"):
        caminho = caminho[len(raiz.rstrip("/")) + 1:]
    return caminho[2:] if caminho.startswith("./") else caminho


def regra_arquivo(caminho):
    """Devolve ("nega"|"pergunta", motivo) ou None para um caminho relativo à raiz."""
    for gerado, cmd in GERADOS.items():
        if caminho.endswith(gerado):
            return "nega", f"{gerado} é gerado: edite a fonte e rode `{cmd}` (AGENTS.md, invariante 6)."
    if caminho.startswith("print/"):
        return "nega", "print/ só recebe arquivos por `make release-print V=vX.Y`."
    if any(caminho.startswith(p) or caminho == p for p in PROCESSO):
        return "pergunta", f"{caminho} é arquivo do processo (CI, hooks, permissões): o dono confirma."
    return None


def tira_heredoc(cmd):
    """Remove o corpo dos heredocs: texto de mensagem não é comando."""
    linhas, fora, fim = [], [], None
    for linha in cmd.split("\n"):
        if fim is not None:
            if linha.strip() == fim:
                fim = None
            continue
        fora.append(linha)
        m = re.search(r"<<-?\s*['\"]?(\w+)['\"]?", linha)
        if m:
            fim = m.group(1)
    return "\n".join(fora)


def segmentos(cmd):
    cmd = tira_heredoc(cmd)
    # Texto entre aspas também não é comando (mensagem de commit, corpo de PR).
    cmd = re.sub(r"'[^']*'", "''", cmd)
    cmd = re.sub(r'"(?:\\.|[^"\\])*"', '""', cmd)
    return [s.strip() for s in re.split(r"&&|\|\||;|\||\n", cmd) if s.strip()]


def branch_atual(cwd):
    try:
        return subprocess.run(["git", "-C", cwd or ".", "rev-parse", "--abbrev-ref", "HEAD"],
                              capture_output=True, text=True, timeout=5).stdout.strip()
    except Exception:
        return ""


def regra_bash(cmd, cwd):
    texto = tira_heredoc(cmd)
    segs = segmentos(cmd)
    for s in segs:
        git = re.match(r"git(\s+-C\s+\S+)?\s+(\S+)(.*)", s)
        if git:
            sub, resto = git.group(2), git.group(3)
            sem_hook = re.search(r"(^|\s)--no-verify(\s|$)", resto) or (
                sub == "commit" and re.search(r"(^|\s)-[a-zA-Z]*n[a-zA-Z]*(\s|$)", resto))
            if sub in ("commit", "push", "merge", "rebase") and sem_hook:
                return "nega", "--no-verify é proibido: hook que falha é defeito a corrigir (AGENTS.md)."
            if sub == "push" and re.search(r"(^|\s)(-f|--force|--force-with-lease)(\S*)(\s|$)|\s\+\S", resto):
                return "nega", "force push é proibido (AGENTS.md)."
            if sub == "config" and "core.hooksPath" in resto and ".githooks" not in resto:
                return "nega", "o core.hooksPath fica em .githooks (make setup)."
            if sub == "push":
                alvo_main = re.search(r"(^|\s|:)main(\s|$)", resto)
                sem_alvo = len(resto.split()) <= 1 and branch_atual(cwd) == "main"
                if alvo_main or sem_alvo:
                    return "pergunta", "push na main: trabalho entra por PR (docs/fluxo.md). O dono confirma."
        if re.match(r"gh\s+pr\s+merge", s):
            return "pergunta", "merge de PR só com o OK do dono para aquele PR."
        if re.match(r"gh\s+repo\s+(create|delete|edit|rename|archive)", s):
            return "pergunta", "mudança no repositório do GitHub: o dono confirma."
        if re.match(r"gh\s+api\b.*(-X|--method)\s*(DELETE|PUT)\b.*(rulesets|branches/.*/protection)", s):
            return "pergunta", "regra de branch no GitHub: o dono confirma."
    # Escrita em arquivo gerado por shell (sed -i, >, tee, cp, mv), fora do gerador.
    for gerado, cmd_gen in GERADOS.items():
        nome = gerado.rsplit("/", 1)[1]
        if nome in texto and re.search(r"sed\s+-i|>\s*\S*" + re.escape(nome) + r"|\btee\b|\bcp\b|\bmv\b", texto):
            return "nega", f"{gerado} é gerado: edite a fonte e rode `{cmd_gen}`."
    return None


def decide(pedido):
    ferramenta = pedido.get("tool_name", "")
    entrada = pedido.get("tool_input", {}) or {}
    cwd = pedido.get("cwd", "")
    raiz = subprocess.run(["git", "-C", cwd or ".", "rev-parse", "--show-toplevel"],
                          capture_output=True, text=True).stdout.strip() if cwd else ""
    if ferramenta in EDICAO:
        caminho = entrada.get("file_path") or entrada.get("notebook_path") or ""
        return regra_arquivo(rel(caminho, raiz))
    if ferramenta == "Bash":
        return regra_bash(entrada.get("command", ""), cwd)
    return None


def main():
    try:
        pedido = json.load(sys.stdin)
    except Exception:
        return 0
    r = decide(pedido)
    if not r:
        return 0
    tipo, motivo = r
    if tipo == "nega":
        print(f"guarda: {motivo}", file=sys.stderr)
        return 2
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse",
                                             "permissionDecision": "ask",
                                             "permissionDecisionReason": f"guarda: {motivo}"}}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
