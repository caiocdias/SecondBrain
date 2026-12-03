#!/usr/bin/env bash
# Roda etapas de roadmap em sequência, cada uma numa sessão nova e não interativa do Claude Code
# (claude -p "/dev:etapa <roadmap>"), para o contexto não atravessar etapas.
#
# Uso: rodar_lotes.sh [opções] REPO ITEM [ITEM ...]
#   REPO      raiz do repositório (o checkout da branch principal)
#   ITEM      ROADMAP[:N]: caminho do roadmap relativo à raiz, N = máximo de sessões nele (padrão 1);
#             roadmap que ainda não existe é pulado.
#             arquiteto:PROMPT: uma sessão de desenho (Opus high) com o prompt do arquivo PROMPT (relativo à raiz,
#             lido da principal), que decide pela opção recomendada e commita os documentos na principal; serve, por
#             exemplo, para gerar as etapas que os itens seguintes executam.
# Modelo: a etapa com "Risco crítico: sim" (ou, sem o campo, com palavras-chave de autenticação, autorização ou
# valor monetário; ver trecho_roadmap.py --risco) roda em --model opus --effort high; as demais em
# --model sonnet --effort medium. --modelo fixa o modelo de todas, com effort medium.
# Opções:
#   --ate "AAAA-MM-DD HH:MM"  não abre sessão nova depois desse horário (linha de corte)
#   --limite "AAAA-MM-DD HH:MM"  prazo final: a sessão ainda aberta nesse horário é interrompida (a etapa dela fica
#                             na branch, fora da principal, e a próxima sessão a retoma) e o laço encerra
#   --principal NOME          branch principal (padrão: main)
#   --modelo M                modelo de todas as sessões de etapa (padrão: pelo risco da etapa)
#   --permissoes MODO         --permission-mode do claude (padrão: auto)
#   --pausa-cota MIN          espera ao bater no limite de uso antes de tentar de novo (padrão: 30)
#   --logs DIR                pasta dos logs (padrão: ~/.local/state/dev-lotes)
#   --revisao-nao-para        etapa concluída com "Revisão humana: sim" não encerra: vai para
#                             LOGS/REVISOES-PENDENTES.md, para o usuário revisar antes de implantar
#   --instrucoes ARQUIVO      texto do usuário acrescentado ao prompt de cada sessão de etapa
#                             (autorizações, notas do ambiente); relido a cada sessão, então pode ser editado
#                             com o laço rodando
#
# Roda no Linux e no Git Bash do Windows (sem flock, a trava é uma pasta com o PID).
#
# Parada sem cortar etapa: rodar_lotes.sh --parar [REPO] cria LOGS/PARAR (todos os laços) ou
# LOGS/PARAR-<nome do REPO> (só o desse repositório). O laço termina a sessão em andamento e encerra antes de
# abrir a próxima. Vale só o arquivo criado depois do início do laço, então relançar não exige apagá-lo.
#
# Cada sessão de etapa recebe "/dev:etapa <roadmap>"; o estado do roadmap que vale é o da branch roadmap/<slug>, se
# ela tem trabalho não integrado, senão o da principal. A sessão executa 1 etapa e termina com a linha
# "LOTE: <estado> <etapa>". Depois da sessão:
#   concluida  -> próxima sessão no mesmo roadmap, até N;
#   sem-etapa  -> passa ao próximo roadmap;
#   revisao    -> a etapa concluída tem "Revisão humana: sim": encerra tudo para o usuário revisar;
#   bloqueada, parado, linha ausente sem merge novo na principal, ou erro -> encerra tudo;
#   limite de uso -> espera --pausa-cota e repete a sessão, sem contar para N.
set -uo pipefail

ATE="" LIMITE="" PRINCIPAL="main" MODELO="" PERMISSOES="auto" PAUSA_MIN=30 LOGS="${HOME}/.local/state/dev-lotes" REVISAO_PARA=1 PARAR=0 INSTRUCOES=""
INICIO_EPOCH="$(date +%s)"
CLAUDE_BIN="${CLAUDE_BIN:-claude}"
PAUSA_S="${LOTES_PAUSA_S:-}"
TRECHO="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/trecho_roadmap.py"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --ate) ATE="$2"; shift 2 ;;
    --limite) LIMITE="$2"; shift 2 ;;
    --principal) PRINCIPAL="$2"; shift 2 ;;
    --modelo) MODELO="$2"; shift 2 ;;
    --permissoes) PERMISSOES="$2"; shift 2 ;;
    --pausa-cota) PAUSA_MIN="$2"; shift 2 ;;
    --logs) LOGS="$2"; shift 2 ;;
    --revisao-nao-para) REVISAO_PARA=0; shift ;;
    --parar) PARAR=1; shift ;;
    --instrucoes) INSTRUCOES="$2"; shift 2 ;;
    -h|--help) sed -n '2,/^set -uo/p' "$0" | sed '$d'; exit 0 ;;
    --*) echo "opção desconhecida: $1" >&2; exit 2 ;;
    *) break ;;
  esac
done
if (( PARAR )); then
  mkdir -p "$LOGS"
  ARQ="$LOGS/PARAR"; [[ $# -ge 1 ]] && ARQ="$LOGS/PARAR-$(basename "$(cd "$1" && pwd)")"
  touch "$ARQ" && echo "pedido de parada em $ARQ: o laço encerra quando a sessão atual terminar"; exit 0
fi
[[ $# -ge 2 ]] || { echo "uso: $0 [opções] REPO ROADMAP[:N] [...]" >&2; exit 2; }
REPO="$(cd "$1" && pwd)" || exit 2; shift
PAUSA_S="${PAUSA_S:-$((PAUSA_MIN * 60))}"
if [[ -n "$INSTRUCOES" ]]; then
  [[ -r "$INSTRUCOES" ]] || { echo "--instrucoes: não consigo ler $INSTRUCOES" >&2; exit 2; }
  INSTRUCOES="$(cd "$(dirname "$INSTRUCOES")" && pwd)/$(basename "$INSTRUCOES")"
fi
LIMITE_EPOCH=""
if [[ -n "$ATE" ]]; then LIMITE_EPOCH="$(date -d "$ATE" +%s)" || { echo "--ate inválido: $ATE" >&2; exit 2; }; fi
PRAZO_EPOCH=""
if [[ -n "$LIMITE" ]]; then PRAZO_EPOCH="$(date -d "$LIMITE" +%s)" || { echo "--limite inválido: $LIMITE" >&2; exit 2; }; fi
mkdir -p "$LOGS"

# Um laço por repositório de cada vez.
if [[ -z "${LOTES_SEM_FLOCK:-}" ]] && command -v flock >/dev/null; then
  exec 9>"$LOGS/.$(basename "$REPO").lock"
  flock -n 9 || { echo "já há um rodar_lotes.sh neste repositório" >&2; exit 3; }
else
  TRAVA="$LOGS/.$(basename "$REPO").lockdir"
  if ! mkdir "$TRAVA" 2>/dev/null; then
    DONO="$(cat "$TRAVA/pid" 2>/dev/null)"
    if [[ -n "$DONO" ]] && kill -0 "$DONO" 2>/dev/null; then echo "já há um rodar_lotes.sh neste repositório" >&2; exit 3; fi
    rm -rf "$TRAVA"; mkdir "$TRAVA" || exit 3   # trava de um laço que morreu sem limpar
  fi
  echo $$ > "$TRAVA/pid"
  trap 'rm -rf "$TRAVA"' EXIT
  trap 'exit 130' INT TERM HUP
fi

log() { echo "[$(date '+%F %T')] $*"; }

# Depois de interromper uma sessão: encerra o cliente do Gradle que ela deixou rodando no repositório (a ferramenta
# de shell pode abri-lo fora do grupo de processos que o timeout mata). Só no Linux, pelo /proc.
matar_restos() {
  [[ "$(uname -s)" == Linux ]] || return 0
  local d alvo
  for d in /proc/[0-9]*; do
    alvo="$(readlink "$d/cwd" 2>/dev/null)" || continue
    [[ "$alvo" == "$REPO" || "$alvo" == "$REPO"/* ]] || continue
    tr '\0' ' ' < "$d/cmdline" 2>/dev/null | grep -q 'GradleWrapperMain' && kill -TERM "${d#/proc/}" 2>/dev/null
  done
}

# Pedido de parada (--parar) feito depois do início deste laço.
parada_pedida() {
  local f
  for f in "$LOGS/PARAR" "$LOGS/PARAR-$(basename "$REPO")"; do
    [[ -e "$f" ]] && (( $(stat -c %Y "$f") >= INICIO_EPOCH )) && return 0
  done
  return 1
}

NOTA='Modo não interativo: esta sessão foi aberta por rodar_lotes.sh com claude -p, e não há usuário para responder. Não use AskUserQuestion. Toda pergunta ao usuário vai ao handoff, já em forma de entrevista com opção recomendada; se a etapa não anda sem a resposta, ela fica #bloqueada. Execute no máximo 1 etapa nesta sessão. A última linha da sua resposta final é exatamente "LOTE: <estado> <etapa>", com estado concluida (fechou e integrou uma etapa), revisao (fechou e integrou uma etapa com "Revisão humana: sim", que para o lote para o usuário revisar), sem-etapa (não havia etapa elegível; só integrou, se havia o que integrar), bloqueada (a etapa ficou #bloqueada) ou parado (parou por outro motivo); etapa é o ID ou "-".'

# A branch do roadmap (roadmap/<slug>) com trabalho não integrado tem o estado que vale.
ref_do_roadmap() {
  local b="roadmap/$(basename "$1" .md | sed 's/^roadmap-//')"
  if git -C "$REPO" rev-parse -q --verify "refs/heads/$b" >/dev/null \
     && [[ -n "$(git -C "$REPO" rev-list "$PRINCIPAL..$b" 2>/dev/null | head -1)" ]]; then echo "$b"; else echo "$PRINCIPAL"; fi
}

# "opus high" para etapa de risco crítico, "sonnet medium" para as demais (e quando não há etapa elegível).
modelo_da_etapa() {
  local tmp r
  tmp="$(mktemp)"
  git -C "$REPO" show "$2:$1" > "$tmp" 2>/dev/null
  r="$(python3 -I "$TRECHO" "$tmp" --risco 2>/dev/null)"
  rm -f "$tmp"
  if [[ "$r" == sim ]]; then echo "opus high"; else echo "sonnet medium"; fi
}

NOTA_ARQ='Modo não interativo: esta sessão foi aberta por rodar_lotes.sh com claude -p, e não há usuário para responder. Não use AskUserQuestion. Cada decisão que caberia ao usuário você toma pela opção recomendada, depois de pesar prós e contras, e registra como decisão revisável ("Decisões para o usuário") no documento afetado e no histórico do roadmap. O usuário pede, por este prompt, que você commite na branch atual os documentos que produzir, só eles; não faça merge nem push. A última linha da sua resposta final é exatamente "LOTE: <estado> -", com estado concluida (produziu e commitou documentos), sem-etapa (não havia o que fazer) ou parado (parou por outro motivo).'

for item in "$@"; do
  AGENTE=etapa
  if [[ "$item" == arquiteto:* ]]; then AGENTE=arquiteto; item="${item#arquiteto:}"; fi
  ROADMAP="${item%%:*}"; N=1
  [[ "$item" == *:* ]] && N="${item##*:}"
  feitas=0
  while (( feitas < N )); do
    if [[ -n "$LIMITE_EPOCH" ]] && (( $(date +%s) >= LIMITE_EPOCH )); then
      log "linha de corte ($ATE) atingida: nenhuma sessão nova"; exit 0
    fi
    if [[ -n "$PRAZO_EPOCH" ]] && (( $(date +%s) >= PRAZO_EPOCH )); then
      log "limite ($LIMITE) atingido: nenhuma sessão nova"; exit 0
    fi
    if parada_pedida; then log "parada pedida (--parar): nenhuma sessão nova"; exit 0; fi
    EXTRA=""
    if [[ "$AGENTE" == arquiteto ]]; then
      # ROADMAP é o arquivo com o prompt do arquiteto, lido inteiro da principal.
      PROMPT="$(git -C "$REPO" show "$PRINCIPAL:$ROADMAP" 2>/dev/null)"
      [[ -n "$PROMPT" ]] || { log "prompt do arquiteto ausente em $PRINCIPAL:$ROADMAP: pulo"; break; }
      NOTA_SESSAO="$NOTA_ARQ"
      MODELO_EFFORT="opus high"
    else
      REF="$(ref_do_roadmap "$ROADMAP")"
      if ! git -C "$REPO" cat-file -e "$REF:$ROADMAP" 2>/dev/null; then
        log "roadmap ainda não existe em $REF:$ROADMAP: pulo"; break
      fi
      PROMPT="/dev:etapa $ROADMAP"
      if [[ -n "$MODELO" ]]; then MODELO_EFFORT="$MODELO medium"; else MODELO_EFFORT="$(modelo_da_etapa "$ROADMAP" "$REF")"; fi
      if [[ "$REF" != "$PRINCIPAL" ]]; then
        EXTRA=$'\n\n'"A branch $REF tem trabalho ainda não integrado na $PRINCIPAL: o estado do roadmap que vale é o dela (git show $REF:$ROADMAP), não o da $PRINCIPAL. Continue nela."
      fi
      NOTA_SESSAO="$NOTA"
      if [[ -n "$INSTRUCOES" ]]; then
        EXTRA+=$'\n\n'"$(cat "$INSTRUCOES")"
      fi
    fi
    ANTES="$(git -C "$REPO" rev-parse "$PRINCIPAL")"
    SAIDA="$LOGS/$(basename "$REPO")-$AGENTE-$(basename "$ROADMAP" .md)-$(date +%Y%m%d-%H%M%S).log"
    ARGS=(-p --permission-mode "$PERMISSOES" --model "${MODELO_EFFORT% *}" --effort "${MODELO_EFFORT#* }")
    log "sessão $((feitas + 1))/$N: $ROADMAP em $MODELO_EFFORT (log: $SAIDA)"
    # O prompt vai pela entrada padrão: no Git Bash, um argumento pode ser convertido como caminho, e
    # MSYS_NO_PATHCONV não serve, porque chegaria aos hooks e quebraria os caminhos deles.
    PRAZO_CMD=()
    [[ -n "$PRAZO_EPOCH" ]] && PRAZO_CMD=(timeout -k 60 "$((PRAZO_EPOCH - $(date +%s)))")
    printf '%s\n\n%s%s' "$PROMPT" "$NOTA_SESSAO" "$EXTRA" | (cd "$REPO" && "${PRAZO_CMD[@]}" "$CLAUDE_BIN" "${ARGS[@]}") >"$SAIDA" 2>&1
    rc=$?
    if [[ -n "$PRAZO_EPOCH" ]] && (( rc == 124 || rc == 137 )); then
      matar_restos
      log "limite ($LIMITE) atingido: sessão interrompida; o trabalho dela fica na branch, fora da $PRINCIPAL (ver $SAIDA)"
      exit 0
    fi
    ESTADO="$(grep -oE '^LOTE: [a-z-]+' "$SAIDA" | tail -1 | cut -d' ' -f2)"
    DEPOIS="$(git -C "$REPO" rev-parse "$PRINCIPAL")"
    if [[ -z "$ESTADO" ]] && grep -qiE '(usage|rate) limit|limit reached|hit your limit|resets? (at|in) ' "$SAIDA"; then
      log "limite de uso: espero ${PAUSA_S}s e repito a sessão"; sleep "$PAUSA_S"; continue
    fi
    if (( rc != 0 )); then log "claude saiu com código $rc: encerro (ver $SAIDA)"; exit 5; fi
    if [[ "$AGENTE" == arquiteto && -n "$(git -C "$REPO" status --porcelain --untracked-files=no)" ]]; then
      log "o arquiteto deixou mudança sem commit na principal: encerro (ver $SAIDA)"; exit 6
    fi
    feitas=$((feitas + 1))
    case "$ESTADO" in
      concluida)
        log "$AGENTE concluiu ($(tail -1 "$SAIDA"))"
        [[ "$AGENTE" == arquiteto ]] && break ;;
      sem-etapa) log "nada a fazer em $ROADMAP: sigo para o próximo item"; break ;;
      revisao)
        if (( REVISAO_PARA )); then log "etapa concluída com revisão humana: encerro para você revisar ($(tail -1 "$SAIDA"))"; exit 7; fi
        echo "- [ ] $(date '+%F %T') · $(basename "$REPO") · $ROADMAP · $(tail -1 "$SAIDA" | sed 's/^LOTE: revisao //') · log: $SAIDA" >> "$LOGS/REVISOES-PENDENTES.md"
        log "etapa com revisão humana anotada em $LOGS/REVISOES-PENDENTES.md: sigo" ;;
      bloqueada|parado) log "lote $ESTADO: encerro para você decidir ($(tail -1 "$SAIDA"))"; exit 6 ;;
      *)
        if [[ "$ANTES" == "$DEPOIS" ]]; then log "sem linha LOTE e sem merge novo na $PRINCIPAL: encerro (ver $SAIDA)"; exit 6; fi
        log "sem linha LOTE, mas a $PRINCIPAL andou ($ANTES -> $DEPOIS): sigo" ;;
    esac
  done
done
log "fim: todos os roadmaps percorridos"
