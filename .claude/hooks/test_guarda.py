#!/usr/bin/env python3
"""Casos da guarda. Roda no make check (harness-test). Um caso por comportamento."""
import json
import os
import subprocess
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, "..", ".."))
GUARDA = os.path.join(AQUI, "guarda.py")


def roda(ferramenta, entrada):
    pedido = {"tool_name": ferramenta, "tool_input": entrada, "cwd": RAIZ}
    p = subprocess.run([sys.executable, GUARDA], input=json.dumps(pedido),
                       capture_output=True, text=True)
    if p.returncode == 2:
        return "nega"
    if p.returncode == 0 and '"ask"' in p.stdout:
        return "pergunta"
    if p.returncode == 0:
        return "passa"
    return f"erro {p.returncode}: {p.stderr}"


def ed(caminho):
    return ("Edit", {"file_path": os.path.join(RAIZ, caminho)})


def sh(cmd):
    return ("Bash", {"command": cmd})


CASOS = [
    # arquivos gerados e print/
    (ed("firmware/components/protocol/include/protocol.h"), "nega"),
    (ed("middleware/src/protocol/types.ts"), "nega"),
    (ed("firmware/components/board/include/board_pins.h"), "nega"),
    (ed("print/v0.1/print_base.stl"), "nega"),
    (("Write", {"file_path": "print/v0.2/README.md"}), "nega"),
    # fontes dos gerados passam
    (ed("protocol/schema/cmd.schema.json"), "passa"),
    (ed("hardware/pinout.yaml"), "passa"),
    (ed("middleware/src/epoch.ts"), "passa"),
    # arquivos do processo pedem confirmação
    (ed(".github/workflows/ci.yml"), "pergunta"),
    (ed(".githooks/pre-commit"), "pergunta"),
    (ed(".claude/settings.json"), "pergunta"),
    (ed(".claude/hooks/guarda.py"), "pergunta"),
    (ed(".github/pull_request_template.md"), "passa"),
    (ed(".claude/skills/implementar/SKILL.md"), "passa"),
    # git
    (sh("git commit --no-verify -m 'x'"), "nega"),
    (sh("git commit -n -m 'x'"), "nega"),
    (sh("git -C /tmp/x commit -anm 'x'"), "nega"),
    (sh("git push --no-verify origin task/3-x"), "nega"),
    (sh("git push -f origin task/3-x"), "nega"),
    (sh("git push --force-with-lease"), "nega"),
    (sh("git push origin +task/3-x"), "nega"),
    (sh("git config core.hooksPath /dev/null"), "nega"),
    (sh("git config core.hooksPath .githooks"), "passa"),
    (sh("git push origin main"), "pergunta"),
    (sh("git push -u origin task/3-ajusta-flash"), "passa"),
    (sh("git commit --amend -m 'firmware: ajusta flash'"), "passa"),
    (sh("git commit -am 'docs: corrige'"), "passa"),
    # texto de mensagem não é comando
    (sh("git commit -m 'harness: proíbe --no-verify e git push -f'"), "passa"),
    (sh("gh issue create --body-file - <<'EOF'\nnunca rode git push --force nem gh pr merge\nEOF"), "passa"),
    # GitHub
    (sh("gh pr merge 12 --merge"), "pergunta"),
    (sh("gh repo edit --visibility private"), "pergunta"),
    (sh("gh pr create --fill"), "passa"),
    # gerado por shell
    (sh("sed -i 's/a/b/' firmware/components/protocol/include/protocol.h"), "nega"),
    (sh("echo x > middleware/src/protocol/types.ts"), "nega"),
    (sh("make protocol && git diff --stat -- firmware/components/protocol/include/protocol.h"), "passa"),
    (sh("cat firmware/components/board/include/board_pins.h"), "passa"),
    # o resto passa
    (sh("make check"), "passa"),
    (("Read", {"file_path": "AGENTS.md"}), "passa"),
]


def main():
    falhas = 0
    for (ferramenta, entrada), esperado in CASOS:
        obtido = roda(ferramenta, entrada)
        if obtido != esperado:
            falhas += 1
            print(f"FALHA  {ferramenta} {entrada}: esperado {esperado}, veio {obtido}")
    print(f"guarda: {len(CASOS) - falhas}/{len(CASOS)} casos ok")
    return 1 if falhas else 0


if __name__ == "__main__":
    sys.exit(main())
