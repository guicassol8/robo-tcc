#!/usr/bin/env bash
# Casos do commit-msg. Roda no make check (harness-test).
set -u
hook="$(dirname "$0")/commit-msg"
tmp="$(mktemp)"; trap 'rm -f "$tmp"' EXIT
falhas=0; total=0
caso() { # caso <passa|reprova> <mensagem>
  total=$((total + 1))
  printf '%s\n' "$2" >"$tmp"
  if bash "$hook" "$tmp" >/dev/null 2>&1; then r=passa; else r=reprova; fi
  [ "$r" = "$1" ] || { falhas=$((falhas + 1)); echo "FALHA: esperado $1, veio $r: $2"; }
}
caso passa   'cad: adiciona suporte da câmera'
caso passa   'firmware: liga a PSRAM octal da N8R8'
caso passa   'harness: AGENTS.md vira o arquivo principal'
caso passa   'Merge pull request #3 from guicassol8/task/3-x'
caso reprova 'Adiciona suporte da câmera'
caso reprova 'cad: Adiciona suporte da câmera'
caso reprova 'cad: adiciona suporte da câmera.'
caso reprova 'feat(cad): adiciona suporte'
caso reprova 'backend: area que não existe'
caso reprova 'firmware: Ótimo começo'
caso passa   'docs: ADR 0017 registra a placa'
caso reprova "docs: $(printf 'x%.0s' {1..70})"
echo "commit-msg: $((total - falhas))/$total casos ok"
[ "$falhas" -eq 0 ]
