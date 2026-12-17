# Fluxo de trabalho

Como uma tarefa nasce, anda e termina. Vale para o dono e para os agentes. Adaptado do
`template-ai-first`, sem worktree por issue nem lote paralelo: aqui é um dono só e um
agente por vez.

## Ciclo de uma issue

| passo | quem | skill |
|---|---|---|
| registrar uma ideia ou um bug | agente, depois do OK do dono | `/criar-issue` |
| escolher a próxima | agente | `/proxima-task` |
| implementar numa branch e abrir o PR | agente | `/implementar` |
| revisar em contexto limpo | subagente `revisor` | chamado pelo `/implementar` |
| testar na bancada | dono | lista no PR |
| mergear | dono | nunca o agente |

## Issues

### Labels

A lista que existe no GitHub sai de `tools/gh-labels.sh`. Label nova entra na tabela e no script.

| grupo | labels | regra |
|---|---|---|
| área | `firmware`, `middleware`, `protocol`, `cad`, `hardware`, `camera`, `experiments`, `docs`, `harness` | as pastas que a mudança toca |
| prioridade | `p0-critica`, `p1-alta`, `p2-media`, `p3-baixa` | exatamente uma |
| natureza | `bug`, `enhancement`, `documentation`, `infra`, `pesquisa` | ao menos uma |
| tamanho | `tam-p`, `tam-m`, `tam-g` | uma, posta quando a issue é planejada |
| hardware | `bancada`, `espera-hardware` | ver "Bancada" abaixo |
| dono | `dono` | tarefa manual do dono (compra, medida, impressão, arena); agente não pega |
| decisão | `decisao` | o dono precisa escolher antes de alguém implementar |
| estrutura | `epic` | só no agrupador; as filhas entram como sub-issue |

- `p0-critica` trava o robô ou corrompe dado de experimento; `p1-alta` está no caminho da fase atual; `p2-media` é real mas pode esperar; `p3-baixa` é higiene.
- `pesquisa` é estudo ou prova de viabilidade: a entrega é uma nota em `docs/`, um ADR ou números medidos, não código de produção.
- A fase do roadmap é o **milestone** da issue (`Fase 1 · Locomoção`), não uma label.

### Corpo

```
## Contexto
<por que importa e onde vive hoje, com arquivo:linha>

## Problema
<o que está errado ou faltando; decisões já fechadas>

## Critério de aceite
- [ ] <item que o agente verifica sozinho: comando, teste, check>

## Bancada                   (só com a label bancada)
- [ ] <o que o dono mede, com instrumento e valor esperado ± tolerância>

## Decisões em aberto        (só com a label decisao)
1. <pergunta> a) ... b) ... (recomendado) c) ...

## Notas de implementação    (opcional)
<pegadinha conhecida, arquivo a tocar, ADR relacionado>
```

Título: frase direta, sem prefixo de área (a label já diz). Escrita em português.

### Épicos e dependências

- Épico: issue com `epic`, corpo curto (objetivo e escopo); filhas por `gh issue create --parent <n>`.
- Dependência: `--blocked-by <n>`. Se o flag falhar, comente `Depende de #N` e avise.

## Bancada

O agente não tem o robô. Nada que dependa de hardware real é dado como pronto por ele.

- `bancada`: o código dá para fazer e verificar em parte (build, teste de host), mas o
  critério final é uma medida no robô. O PR traz `Parte de #N` (não `Closes`) e a lista
  "Testar na bancada"; o dono fecha a issue depois de medir.
- `espera-hardware`: não dá nem para começar sem uma peça ou a impressora. Fica fora da
  fila até o dono tirar a label.
- Em PR, relatório ou commit, nunca escreva que algo "funciona" no hardware. Escreva
  `Bancada: NÃO TESTADO` até o dono registrar o resultado.

## Escolher a próxima: regra de READY

Uma issue está READY quando:
1. está aberta, tem prioridade e não é `epic`;
2. não tem `decisao`, `espera-hardware` nem `dono`;
3. todo `blockedBy` está fechado;
4. não tem PR aberto nem branch remota `task/<n>-*`.

Entre as READY: o milestone mais cedo, depois a prioridade, depois quem desbloqueia mais, depois o menor tamanho.

## Perguntas ao dono

- Todas de uma vez, numeradas, com opções `a) b) c)`, a recomendada marcada `(recomendado)` e uma linha de porquê.
- Pergunte antes de: mudar o protocolo de forma incompatível, adicionar dependência, contrariar um ADR, afrouxar um check, inventar uma medida, mudar a pinagem, e qualquer escolha que mude o que o TCC mede.
- Decida sozinho o que é reversível e não toca nada disso, e liste essas decisões no PR.

## Branches, commits e PRs

- Uma branch por issue: `task/<n>-<slug>`, a partir da `main` atualizada. Nada é empurrado direto na `main`.
- Commits no formato do `AGENTS.md`, conferidos pelo `.githooks/commit-msg`.
- PR com o modelo de `.github/pull_request_template.md`. O corpo é um contrato: o revisor confere cada afirmação.
- Merge só com o OK explícito do dono para aquele PR. Merge commit, sem squash, para o histórico mostrar cada passo.

## Evolução do harness

Mudança em `AGENTS.md`, skills, hooks ou CI nasce de um problema real (uma issue, um PR
que deu errado) e cita a origem: `(#12, 2026-12-20)`. Prefira o artefato mais barato que
resolve: um check ou teste, depois um hook, depois uma linha em skill, por último uma
linha no `AGENTS.md`. Remover regra que não serve mais também conta.
