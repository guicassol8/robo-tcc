#!/usr/bin/env bash
# Cria ou atualiza no GitHub as labels e os milestones que o docs/fluxo.md usa.
#   tools/gh-labels.sh           aplica no repositório do checkout
#   tools/gh-labels.sh --lista   só imprime os nomes das labels
set -euo pipefail

# nome|cor|descrição
LABELS=(
  'firmware|1d76db|toca firmware/ (ESP32-S3)'
  'middleware|0e8a16|toca middleware/ (Node + MCP + FastDecider)'
  'protocol|5319e7|toca protocol/ (schemas e geradores)'
  'cad|c5def5|toca cad/ ou print/'
  'hardware|bfd4f2|toca hardware/ (componentes, pinagem)'
  'camera|d4c5f9|toca camera/ (XIAO ESP32S3 Sense)'
  'experiments|fef2c0|toca experiments/ ou tools/analyze_log.py'
  'docs|0075ca|proposta, ADR, roadmap, monografia'
  'harness|6f42c1|processo: AGENTS.md, .claude/, .githooks/, CI'
  'p0-critica|b60205|trava o robô ou corrompe dado de experimento'
  'p1-alta|d93f0b|no caminho da fase atual'
  'p2-media|fbca04|real, mas pode esperar'
  'p3-baixa|c2e0c6|higiene'
  'bug|d73a4a|comportamento errado'
  'enhancement|a2eeef|comportamento novo'
  'documentation|0075ca|só texto'
  'infra|ededed|CI, build, ambiente'
  'pesquisa|f9d0c4|estudo ou prova de viabilidade; entrega nota, ADR ou números'
  'tam-p|ededed|1 a 3 arquivos, sem contrato'
  'tam-m|ededed|um módulo ou um fluxo'
  'tam-g|ededed|protocolo, várias pastas ou fase inteira'
  'bancada|fbca04|o critério final é uma medida no robô; o dono fecha'
  'espera-hardware|cfd3d7|não dá para começar sem peça ou impressora'
  'decisao|ff7b72|o dono escolhe antes de implementar'
  'dono|0e8a16|tarefa manual do dono: compra, medida, impressão; agente não pega'
  'epic|3e4b9e|agrupador: as filhas entram como sub-issue'
)

MILESTONES=(
  'Fase 0 · Setup'
  'Fase 1 · Locomoção'
  'Fase 2 · Percepção'
  'Fase 3 · Reflexo'
  'Fase 4 · Rede'
  'Fase 5 · Log + MCP'
  'Fase 6 · Sistema 1'
  'Fase 7 · Câmera'
  'Fase 8 · Experimentos'
)

if [ "${1:-}" = --lista ]; then
  for l in "${LABELS[@]}"; do printf '%s\n' "${l%%|*}"; done
  exit 0
fi

for l in "${LABELS[@]}"; do
  IFS='|' read -r nome cor desc <<<"$l"
  gh label create "$nome" --color "$cor" --description "$desc" --force >/dev/null
done
echo "labels: ${#LABELS[@]} aplicadas"

existentes="$(gh api 'repos/{owner}/{repo}/milestones?state=all&per_page=100' --jq '.[].title')"
for m in "${MILESTONES[@]}"; do
  grep -qxF "$m" <<<"$existentes" || gh api 'repos/{owner}/{repo}/milestones' -f title="$m" >/dev/null
done
echo "milestones: ${#MILESTONES[@]} conferidos"
