#!/usr/bin/env python3
"""Impede que as instruções dos agentes apodreçam (make docs-check, roda no make check).

1. Teto de linhas: instrução longa é ignorada aos pedaços. Passou do teto, corte ou
   mova o detalhe para uma skill, um doc ou um ADR.
2. Todo caminho citado entre crases existe (relativo à raiz ou à pasta do arquivo).
3. Todo `make <alvo>` citado existe no Makefile.
4. As labels da tabela do docs/fluxo.md são as mesmas do tools/gh-labels.sh.
"""
import glob
import os
import re
import subprocess
import sys

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

TETOS = {
    "AGENTS.md": 150,
    "*/AGENTS.md": 100,
    ".claude/skills/*/SKILL.md": 120,
    ".claude/agents/*.md": 60,
    "docs/fluxo.md": 200,
    ".github/pull_request_template.md": 40,
}
EXT = (".md", ".py", ".ts", ".c", ".h", ".yaml", ".yml", ".json", ".sh", ".txt", ".jsonl", ".png", ".stl")


def arquivos():
    vistos = []
    for padrao, teto in TETOS.items():
        for f in sorted(glob.glob(os.path.join(RAIZ, padrao))):
            if f not in [v for v, _ in vistos]:
                vistos.append((f, teto))
    return vistos


def alvos_make():
    texto = open(os.path.join(RAIZ, "Makefile"), encoding="utf-8").read()
    return set(re.findall(r"^([a-z][\w-]*):", texto, re.M))


def parece_caminho(tok):
    if any(c in tok for c in " <>*{}$|") or "://" in tok or tok.startswith(("/", "~", "-", "#", "@")):
        return False
    if "=" in tok or ":" in tok:
        return False
    return "/" in tok or tok.endswith(EXT)


def indice():
    """Arquivos e pastas versionados, para aceitar nome solto (`protocol.h`) ou sufixo (`parts/`)."""
    saida = subprocess.run(["git", "-C", RAIZ, "ls-files", "--cached", "--others", "--exclude-standard"],
                           capture_output=True, text=True).stdout.split()
    tudo = set(saida)
    for f in saida:
        partes = f.split("/")
        tudo.update("/".join(partes[:i]) for i in range(1, len(partes)))
    ignorados = {l.strip().rstrip("/") for l in open(os.path.join(RAIZ, ".gitignore"), encoding="utf-8")
                 if l.strip() and not l.startswith("#")}
    return tudo, ignorados


def existe(tok, base, tudo, ignorados):
    limpo = tok.rstrip("/").split("#")[0]
    if os.path.exists(os.path.join(RAIZ, limpo)) or os.path.exists(os.path.join(base, limpo)):
        return True
    if limpo in ignorados or any(t == limpo or t.endswith("/" + limpo) for t in tudo):
        return True
    return False


def labels():
    fluxo = open(os.path.join(RAIZ, "docs/fluxo.md"), encoding="utf-8").read()
    tabela = fluxo.split("### Labels", 1)[1].split("###", 1)[0]
    no_doc = set()
    for linha in tabela.splitlines():
        if linha.startswith("|") and linha.count("|") >= 4:
            no_doc.update(re.findall(r"`([a-z0-9-]+)`", linha.split("|")[2]))
    script = subprocess.run(["bash", os.path.join(RAIZ, "tools/gh-labels.sh"), "--lista"],
                            capture_output=True, text=True).stdout.split()
    return ([f"docs/fluxo.md: label `{l}` não está no tools/gh-labels.sh" for l in sorted(no_doc - set(script))]
            + [f"tools/gh-labels.sh: label `{l}` não está no docs/fluxo.md" for l in sorted(set(script) - no_doc)])


def main():
    erros = []
    alvos = alvos_make()
    tudo, ignorados = indice()
    for f, teto in arquivos():
        rel = os.path.relpath(f, RAIZ)
        linhas = open(f, encoding="utf-8").read().splitlines()
        if len(linhas) > teto:
            erros.append(f"{rel}: {len(linhas)} linhas, teto {teto}")
        texto = "\n".join(linhas)
        for tok in re.findall(r"`([^`\n]+)`", texto):
            for alvo in re.findall(r"(?:^|\s)make\s+(?:-s\s+)?([a-z][\w-]*)", tok):
                if alvo not in alvos:
                    erros.append(f"{rel}: `make {alvo}` não existe no Makefile")
            if parece_caminho(tok):
                if not existe(tok, os.path.dirname(f), tudo, ignorados):
                    erros.append(f"{rel}: caminho `{tok}` não existe")
        for bloco in re.findall(r"```.*?```", texto, re.S):
            for alvo in re.findall(r"^\s*make\s+([a-z][\w-]*)", bloco, re.M):
                if alvo not in alvos:
                    erros.append(f"{rel}: `make {alvo}` não existe no Makefile")
    erros += labels()
    for e in erros:
        print(f"docs-check: {e}")
    print(f"docs-check: {len(arquivos())} arquivos, {len(erros)} problemas")
    return 1 if erros else 0


if __name__ == "__main__":
    sys.exit(main())
