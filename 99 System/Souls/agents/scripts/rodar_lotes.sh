#!/usr/bin/env bash
# Roda etapas de roadmap em sequência, cada uma numa sessão nova e não interativa do orquestrador
# (claude -p --agent orquestrador). Uma sessão nova por etapa evita reler o contexto das etapas anteriores
# (DESIGN-economia.md).
#
# Uso: rodar_lotes.sh [opções] REPO ROADMAP[:N] [ROADMAP[:N] ...]
#   REPO      raiz do repositório (o checkout da branch principal)
#   ROADMAP   caminho do roadmap relativo à raiz; N = máximo de sessões nele (padrão 1)
# Opções:
#   --ate "AAAA-MM-DD HH:MM"  não abre sessão nova depois desse horário (linha de corte)
#   --principal NOME          branch principal (padrão: main)
#   --modelo M                modelo da sessão principal (padrão: o do settings)
#   --permissoes MODO         --permission-mode do claude (padrão: auto)
#   --pausa-cota MIN          espera ao bater no limite de uso antes de tentar de novo (padrão: 30)
#   --logs DIR                pasta dos logs (padrão: ~/.local/state/souls-lotes)
#
# Cada sessão lê o "Prompt de execução" do roadmap no momento em que começa (da branch roadmap/<slug>, se ela
# tem trabalho não integrado; senão, da principal), executa
# no máximo 1 etapa e termina com a linha "LOTE: <estado> <etapa>". Depois da sessão:
#   concluida  -> próxima sessão no mesmo roadmap, até N;
#   sem-etapa  -> passa ao próximo roadmap;
#   revisao    -> a etapa concluída tem "Revisão humana: sim": encerra tudo para o usuário revisar;
#   bloqueada, parado, linha ausente sem merge novo na principal, ou erro -> encerra tudo;
#   limite de uso -> espera --pausa-cota e repete a sessão, sem contar para N.
set -uo pipefail

ATE="" PRINCIPAL="main" MODELO="" PERMISSOES="auto" PAUSA_MIN=30 LOGS="${HOME}/.local/state/souls-lotes"
CLAUDE_BIN="${CLAUDE_BIN:-claude}"
PAUSA_S="${SOULS_LOTES_PAUSA_S:-}"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --ate) ATE="$2"; shift 2 ;;
    --principal) PRINCIPAL="$2"; shift 2 ;;
    --modelo) MODELO="$2"; shift 2 ;;
    --permissoes) PERMISSOES="$2"; shift 2 ;;
    --pausa-cota) PAUSA_MIN="$2"; shift 2 ;;
    --logs) LOGS="$2"; shift 2 ;;
    -h|--help) sed -n '2,23p' "$0"; exit 0 ;;
    --*) echo "opção desconhecida: $1" >&2; exit 2 ;;
    *) break ;;
  esac
done
[[ $# -ge 2 ]] || { echo "uso: $0 [opções] REPO ROADMAP[:N] [...]" >&2; exit 2; }
REPO="$(cd "$1" && pwd)" || exit 2; shift
PAUSA_S="${PAUSA_S:-$((PAUSA_MIN * 60))}"
LIMITE_EPOCH=""
if [[ -n "$ATE" ]]; then LIMITE_EPOCH="$(date -d "$ATE" +%s)" || { echo "--ate inválido: $ATE" >&2; exit 2; }; fi
mkdir -p "$LOGS"

# Um laço por repositório de cada vez.
exec 9>"$LOGS/.$(basename "$REPO").lock"
flock -n 9 || { echo "já há um rodar_lotes.sh neste repositório" >&2; exit 3; }

log() { echo "[$(date '+%F %T')] $*"; }

NOTA='Modo não interativo: esta sessão foi aberta por rodar_lotes.sh com claude -p, e não há usuário para responder. Não use AskUserQuestion e não faça a entrevista de abertura do lote. Toda pergunta ao usuário vai ao handoff, já em forma de entrevista com opção recomendada; se a etapa não anda sem a resposta, ela fica #bloqueada e você segue para a próxima elegível ou encerra o lote, conforme o protocolo. Execute no máximo 1 etapa nesta sessão, mesmo que o prompt dê limite maior. A última linha da sua resposta final é exatamente "LOTE: <estado> <etapa>", com estado concluida (fechou e integrou uma etapa), revisao (fechou e integrou uma etapa com "Revisão humana: sim", que para o lote para o usuário revisar), sem-etapa (não havia etapa elegível; só integrou, se havia o que integrar), bloqueada (a etapa ficou #bloqueada) ou parado (parou por outro motivo); etapa é o ID ou "-".'

# A branch do roadmap (roadmap/<slug>) com trabalho não integrado tem o estado que vale (protocolo do roadmap).
ref_do_roadmap() {
  local b="roadmap/$(basename "$1" .md | sed 's/^roadmap-//')"
  if git -C "$REPO" rev-parse -q --verify "refs/heads/$b" >/dev/null \
     && [[ -n "$(git -C "$REPO" rev-list "$PRINCIPAL..$b" 2>/dev/null | head -1)" ]]; then echo "$b"; else echo "$PRINCIPAL"; fi
}

prompt_do_roadmap() {
  git -C "$REPO" show "$2:$1" 2>/dev/null | awk '
    /^## Prompt de execução/ {p=1; next}
    p && /^## / {exit}
    p && /^```/ {if (dentro) exit; dentro=1; next}
    p && dentro {print}'
}

for item in "$@"; do
  ROADMAP="${item%%:*}"; N=1
  [[ "$item" == *:* ]] && N="${item##*:}"
  feitas=0
  while (( feitas < N )); do
    if [[ -n "$LIMITE_EPOCH" ]] && (( $(date +%s) >= LIMITE_EPOCH )); then
      log "linha de corte ($ATE) atingida: nenhuma sessão nova"; exit 0
    fi
    REF="$(ref_do_roadmap "$ROADMAP")"
    PROMPT="$(prompt_do_roadmap "$ROADMAP" "$REF")"
    [[ -n "$PROMPT" ]] || { log "sem \"Prompt de execução\" em $REF:$ROADMAP"; exit 4; }
    EXTRA=""
    if [[ "$REF" != "$PRINCIPAL" ]]; then
      EXTRA=$'\n\n'"A branch $REF tem trabalho ainda não integrado na $PRINCIPAL: o estado do roadmap que vale é o dela (git show $REF:$ROADMAP), não o da $PRINCIPAL. Continue nela, como o protocolo manda."
    fi
    ANTES="$(git -C "$REPO" rev-parse "$PRINCIPAL")"
    SAIDA="$LOGS/$(basename "$REPO")-$(basename "$ROADMAP" .md)-$(date +%Y%m%d-%H%M%S).log"
    ARGS=(-p "$PROMPT"$'\n\n'"$NOTA$EXTRA" --agent orquestrador --permission-mode "$PERMISSOES")
    [[ -n "$MODELO" ]] && ARGS+=(--model "$MODELO")
    log "sessão $((feitas + 1))/$N: $ROADMAP (log: $SAIDA)"
    (cd "$REPO" && "$CLAUDE_BIN" "${ARGS[@]}") >"$SAIDA" 2>&1
    rc=$?
    ESTADO="$(grep -oE '^LOTE: [a-z-]+' "$SAIDA" | tail -1 | cut -d' ' -f2)"
    DEPOIS="$(git -C "$REPO" rev-parse "$PRINCIPAL")"
    if [[ -z "$ESTADO" ]] && grep -qiE '(usage|rate) limit|limit reached|hit your limit|resets? (at|in) ' "$SAIDA"; then
      log "limite de uso: espero ${PAUSA_S}s e repito a sessão"; sleep "$PAUSA_S"; continue
    fi
    if (( rc != 0 )); then log "claude saiu com código $rc: encerro (ver $SAIDA)"; exit 5; fi
    feitas=$((feitas + 1))
    case "$ESTADO" in
      concluida) log "etapa concluída e integrada ($(tail -1 "$SAIDA"))" ;;
      sem-etapa) log "sem etapa elegível em $ROADMAP: sigo para o próximo roadmap"; break ;;
      revisao) log "etapa concluída com revisão humana: encerro para você revisar ($(tail -1 "$SAIDA"))"; exit 7 ;;
      bloqueada|parado) log "lote $ESTADO: encerro para você decidir ($(tail -1 "$SAIDA"))"; exit 6 ;;
      *)
        if [[ "$ANTES" == "$DEPOIS" ]]; then log "sem linha LOTE e sem merge novo na $PRINCIPAL: encerro (ver $SAIDA)"; exit 6; fi
        log "sem linha LOTE, mas a $PRINCIPAL andou ($ANTES -> $DEPOIS): sigo" ;;
    esac
  done
done
log "fim: todos os roadmaps percorridos"
