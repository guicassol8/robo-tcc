---
name: criar-issue
description: 'Transforma ideias cruas do dono (tarefa, bug, dúvida, item do roadmap) em issues no padrão do repo, com labels, milestone da fase, épico e bloqueios, depois de uma rodada de perguntas. Não planeja nem escreve código. Use quando o dono disser "cria uma issue", "abre issue disso", "registra isso" ou mandar uma lista para virar issues.'
argument-hint: "<uma ideia>  OU  várias, uma por linha"
allowed-tools:
  - Bash(gh issue *)
  - Bash(gh api *)
  - Bash(git log *)
  - Read
  - Grep
  - Glob
---

Leia antes, em `docs/fluxo.md`: "Issues", "Bancada" e "Perguntas ao dono". Não repita aqui o que está lá.

## 1. Leitura mínima
- O `AGENTS.md` da raiz e o da pasta que a ideia toca, `docs/roadmap.md` e os ADRs citados.
- Duplicata: `gh issue list --state all --search "<termos>" --json number,title,state`.
- Épicos abertos: `gh issue list --label epic --state open --json number,title`.

## 2. Perguntas (uma rodada só)
Por ideia: área, prioridade (com a sua recomendação), fase (milestone), se precisa de `bancada`
ou `espera-hardware`, e toda decisão que você teria de supor para escrever um critério de aceite
verificável. No lote, também o agrupamento em épico e as dependências entre os itens.
**Pare e espere as respostas.** Se o dono mandou criar direto ("cria todas", "tudo recomendado"),
pule esta etapa e marque com `decisao` o que ficou em aberto.

## 3. Rascunho
Título, corpo no formato do `docs/fluxo.md`, labels, milestone, épico e bloqueios. No lote, o
mapa na ordem de criação (épico antes da filha, bloqueadora antes da bloqueada). Peça aprovação.

## 4. Criar
```bash
gh issue create --title "<título>" --milestone "<Fase N · Nome>" --label <l1> --label <l2> \
  [--parent <épico>] [--blocked-by <n>] --body-file - <<'CORPO'
<corpo>
CORPO
```
Label que falta: rode `tools/gh-labels.sh`, nunca crie à mão. Comando interrompido pode ter
rodado: confira no remoto antes de repetir.

## Entrega
Tabela `Issue | Título | Milestone | Labels | Bloqueada por` e pare. Não comece a implementar.
