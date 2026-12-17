---
name: implementar
description: 'Implementa uma issue numa branch própria e abre o PR com o modelo do repo, passando pela revisão do subagente revisor. Use quando o dono disser "implementa a #N", "pega a #N", "/implementar #N".'
argument-hint: "#<número da issue>"
---

Leia `docs/fluxo.md` ("Bancada", "Perguntas ao dono", "Branches, commits e PRs"), o `AGENTS.md`
da pasta que a issue toca e a skill de domínio que couber (`protocol-change`, `cad-change`,
`firmware-phase`, `run-experiment`).

## 1. Entender
- `gh issue view <n> --comments`. Issue com `decisao` ou `espera-hardware`: pare e diga por quê.
- Liste as perguntas reais (formato do `docs/fluxo.md`) **antes** de escrever código. Sem
  pergunta, siga.

## 2. Branch
`git switch main && git pull --ff-only && git switch -c task/<n>-<slug>`.

## 3. Fazer
- Teste primeiro quando der: teste de host (`make fw-test`), vitest, check do CAD.
- Commits pequenos no formato do `AGENTS.md`. Os hooks rodam `make check` no commit e o
  build do firmware no push. Hook reprovou: conserte o código, nunca o hook.

## 4. Revisar
Chame o subagente `revisor` com o número da issue e o nome da branch. Corrija o que ele
apontar como defeito; o que for opinião, liste no PR.

## 5. PR
`git push -u origin task/<n>-<slug>` e
`gh pr create --title "<frase>" --body-file - <<'CORPO' ... CORPO` com o modelo de
`.github/pull_request_template.md`. Issue com `bancada`: `Parte de #<n>`; senão `Closes #<n>`.

## Entrega
URL do PR, o que não foi verificado e a lista de bancada. Não mergeie.
