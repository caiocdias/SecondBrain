---
type: capture
status: inbox
created: 2026-11-29
capture_id: 43ca3a02-bfe7-479d-a38d-827493162172
---
# ZenyHotelManager - atualização m7-pagamentos-fiscal E20 concluída

## Contexto

Complemento da captura [[2026-11-29 - ZenyHotelManager - atualização m7-pagamentos-fiscal E20 - 76fb98a9]], que traz o conteúdo técnico da E20 (token de cartão para garantia, RF-PAG-04) e o estado `#bloqueada`, com tudo "na branch, fora da `main`". Esta captura muda só o estado e a ressalva de integração: a E20 está `#concluida` e na `main`. Não repete o conteúdo técnico. Onde a captura anterior diz "na branch, fora da `main` até o gate verde", leia "na `main`".

## Conteúdo capturado

Resumo do agente a partir do pedido do orquestrador (sétimo lote, cadeia automática).

### 1. Notas "ZenyHotelManager - Estado por marco" e hub "ZenyHotelManager" (seção Estado), complementa

- M7 E20 passou de `#bloqueada` a `#concluida` em 2026-11-29.
- O bloqueio era só o gate final caído por ambiente: container do Testcontainers recusando conexão e OOM do executor de testes, com outra sessão rodando Gradle ao mesmo tempo.
- Ação de desbloqueio: o mesmo gate, sem mudar código, com o Docker Desktop iniciado (estava parado) e a máquina sem outro Gradle. Resultado no `ed112b7` (código igual ao `70a73de`): `./gradlew build` BUILD SUCCESSFUL em 29m 15s, 5857 testes, 0 falhas; `check-api-breaking.sh` sem ERR; integridade dos testes com exit 0. Sem ajuste de build (heap do `Test` segue em 2g; a mitigação de 3g proposta antes não foi necessária).
- Integrada na `main` no merge local `1ee60bd` ("merge: E20 do M7"). Não enviada ao origin; o push é do usuário.
- Estado do M7 agora: 12 etapas `#concluida` (E13, E01, E14, E02, E15, E16, E17, E21, E03, E18, E22, E20); E09, E10 e E11 `#bloqueada` pela Q-05; pendentes E19, E04, E05, E06, E07, E08 e E12.
- Próxima elegível: E19 (pré-autorização, captura e cancelamento de cartão).

### 2. Notas "ZenyHotelManager - Módulo billing (caixa, pagamentos, caução e encerramento)" (parte `payments`) e "ZenyHotelManager - Schemas, migrações e views de relatório", complementa

- O que a captura 76fb98a9 descreve da E20 agora está na `main`: token de cartão no `payments`, migrações `payments/V2026_11_29_1000__create_card_tokens.sql` e `V2026_11_29_1100__require_no_end_actor_on_active_card_tokens.sql`, endpoint `POST/GET /reservations/{id}/card-tokens` e arestas `payments → hotel` e `reservations → payments`.
- A maior migração da `main` passa a ser `V2026_11_29_1100` (pasta `payments`).

### 3. Nota "ZenyHotelManager - Docker, observabilidade e CI" (gates nesta máquina), complementa

- Antes do gate, conferir que o Docker Desktop está rodando (`docker info`). Sem `/mnt/wsl/docker-desktop`, o `docker` do WSL não existe.
- A falha do gate com outra sessão rodando Gradle ao mesmo tempo se repetiu e passou com a máquina livre.

## Origem

- Projeto: ZenyHotelManager, repositório `/home/caio/repos/ZenyHotelManager`, branch `roadmap/m7-pagamentos-fiscal`.
- Commits: `70a73de` (código da E20), `ed112b7` (retomada e gate verde), `5d4fd64` (conclusão da E20), merge `1ee60bd` na `main`.
- Fonte: pedido do orquestrador ao escriba em 2026-11-29; dados repassados no pedido, não reconferidos no repositório pelo escriba.

## Por que registrar

Para que sessões seguintes não tratem a E20 como bloqueada nem fora da `main`, e para o curador integrar o estado novo nas notas indicadas.

## Limitações e incertezas

- Números do gate (29m 15s, 5857 testes) e os commits vêm do pedido do orquestrador.
- A pergunta aberta sobre o hash de idempotência (captura 76fb98a9) segue sem decisão do usuário.

## Possíveis conexões

[[ZenyHotelManager]], [[ZenyHotelManager - Estado por marco]], [[ZenyHotelManager - Módulo billing (caixa, pagamentos, caução e encerramento)]], [[ZenyHotelManager - Schemas, migrações e views de relatório]], [[ZenyHotelManager - Docker, observabilidade e CI]]
