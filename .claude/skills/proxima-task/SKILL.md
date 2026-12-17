---
name: proxima-task
description: 'Escolhe a próxima issue READY pela regra do docs/fluxo.md e explica por quê, sem implementar. Use quando o dono perguntar "o que faço agora", "próxima task", "o que está pronto para pegar".'
allowed-tools:
  - Bash(gh issue *)
  - Bash(gh pr *)
  - Bash(gh api *)
  - Bash(git ls-remote *)
  - Read
---

Regra completa em `docs/fluxo.md`, "Escolher a próxima".

1. Abertas, sem `epic`, `decisao`, `espera-hardware` nem `dono`:
   `gh issue list --state open --limit 200 --json number,title,labels,milestone`
2. Para cada candidata, bloqueios ainda abertos (o `totalCount` conta os fechados também):
   `gh api graphql -f query='{repository(owner:"{owner}",name:"{repo}"){issue(number:N){blockedBy(first:20){nodes{number state}}}}}'`
3. Em andamento: `gh pr list --state open --json number,body,headRefName` e
   `git ls-remote --heads origin 'task/*'`.
4. Ordene: milestone mais cedo, prioridade, quantas issues ela desbloqueia, menor tamanho.

Entrega: a escolhida com o motivo em uma linha, as duas seguintes, e as que estão travadas
por `decisao` (para o dono decidir). Última linha: "Para começar, rode `/implementar #<n>`."
