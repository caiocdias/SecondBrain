---
type: capture
status: inbox
created: 2026-12-03
capture_id: 48caa0e5-ebe4-45ba-9139-33a1e33c48b2
---
# ZenyHotelManager - atualização m7-pagamentos-fiscal E28

## Contexto

Fechamento da E28 do M7 ("Renovação da caução no fechamento do dia", módulos `endofday`, `billing` e `payments`), `#concluida` em 2026-12-03. Complementa [[2026-12-02 - ZenyHotelManager - atualização m7-pagamentos-fiscal E27 - c9bb88a4]] (caução na recepção; capture_id `c9bb88a4-4ed5-47b9-b445-b86a9bd26c58`) e [[2026-12-01 - ZenyHotelManager - atualização m7-pagamentos-fiscal E04 - bba6ffb5]] (caução integrada na conta). Não repete o que elas dizem.

## Conteúdo capturado

Texto extraído da seção "E28 — Renovação da caução no fechamento do dia" de `docs/roadmaps/roadmap-m7-pagamentos-fiscal.md` (critérios ajustados e "Evidências e handoff") e da `docs/ARCHITECTURE.md` (§12.2, bullet "Renovação no TEF", e §13, linha da renovação de pré-autorizações), lidos no worktree `roadmap/m7-pagamentos-fiscal`.

### 1. Nota "ZenyHotelManager - Módulo endofday", complementa (etapa 600)

- A etapa 600 `card-pre-authorizations` (`CardPreAuthorizationsStep`, nome publicado que nunca muda) deixou de ser sempre `NOT_APPLICABLE`: **aponta e avisa** as cauções a vencer. **O servidor não renova pré-autorização** (TEF, Smart POS e caução manual exigem o cartão no terminal ou o operador; renovar seria uma pré-autorização nova reportada pelo cliente mais a liberação da antiga).
- Janela: `[agora, max(EndOfDaySchedule.dueAt(businessDate + 1), agora) + warning-horizon)`. O vencimento é o `dueAt` de `businessDate + 1`, com o horário do fechamento e o fuso do hotel. Propriedade `zeny.endofday.card-pre-authorizations.warning-horizon`, padrão `P1D`, de `PT0S` a `P30D` (cada caução é avisada em dois fechamentos seguidos; a sobreposição entre execuções é o horizonte, sem buraco).
- Uma pendência por caução, com estes `kind`s:
  - `CARD_PRE_AUTHORIZATION_EXPIRING`: caução manual não vencida;
  - `CARD_AUTHORIZATION_EXPIRING`: integrada `AUTHORIZED` sem liberação pedida, TEF ou Smart POS;
  - `CARD_AUTHORIZATION_EXPIRED_HOLDING`: Smart POS vencida que ainda segura valor;
  - `CARD_AUTHORIZATIONS_TRUNCATED`: uma leitura atingiu o corte de 1000.
- Referência = id opaco; mensagem só com conta (id), modo, situação e validade, sem dado de cartão. `DONE` com pendência, `NOT_APPLICABLE` sem. A etapa só lê; a falha da leitura falha a etapa e a retomada a repete. Aviso agrupado por `notifications.end-of-day-pending`; a falha da própria etapa já gera pendência e aviso pelo motor.
- Retomada após falha não aponta de novo para a mesma data. Nenhuma aresta nova entre módulos (`ModularityTest` verde).

### 2. Nota "ZenyHotelManager - Módulo billing (caixa, pagamentos, caução e encerramento)", complementa

- `BillingApi.cardAuthorizationRequestsExpiring(from, to)`, que devolve `IntegratedDepositExpiry` (só tipos do `billing`).
- No `payments`: `PaymentsApi.cardAuthorizationsToReview(from, to, limit)`, que lê as gravadas `AUTHORIZED` com `valid_until < to` e (`valid_until >= from` ou Smart POS), até 1000. A TEF vencida segue gravada `AUTHORIZED` (lida `EXPIRED`); o limite inferior evita que ela ocupe o corte.
- Nenhuma migração; a maior da branch segue `billing/V2026_12_01_1600`.

### 3. Nota "ZenyHotelManager - Estado por marco", complementa (subseção M7)

- E28 `#concluida` em 2026-12-03, 15º lote do M7 (cadeia automática, uma etapa), com dívida. Revisão de arquitetura dispensada (a §12.2 já decidia listar e alertar; sem contrato público, migração, aresta nem peça de runtime nova), com a dispensa conferida pela revisora final. Revisão final (`revisor-seguranca`): bloqueada com 1 Crítico (C1: a janela terminava no início de `businessDate + 1` mais o horizonte e deixava de fora as cauções que vencem entre 00:00 e o horário do fechamento), corrigido ancorando a janela no próximo fechamento; re-revisão aprovada com ressalvas (0 Crítico, 1 Importante e 1 Menor como dívida).
- Gate `./gradlew build` verde em `130508f`: 6360 testes, 0 falhas; `check-api-breaking.sh main`: sem mudanças; `osv-scanner` sem issues (504 pacotes); sem migração.
- M7: 28 etapas, 20 `#concluida` (com a E28), 3 `#bloqueada` (E09 a E11) e 5 `#pendente` (E05, E06, E07, E08, E12). **Próxima elegível: E05 (conciliação).**
- **Dívida:** (a) um teste do testador (`RoomsAndPreAuthorizationStepsAttackTest`, ~linhas 310-321) ainda calcula o fim da janela pela fórmula antiga (início de `today + 1` mais `P1D`) e pode falhar de forma intermitente; correção: usar o `dueAt` e o `max(agora)` da etapa. (b) O corte da leitura integrada vale antes dos filtros do `billing`, então 1000 lidas e menos sobreviventes não sinalizam `CARD_AUTHORIZATIONS_TRUNCATED`; `READ_LIMIT` duplica os dois `MAX_EXPIRING`; correção: o `billing` informa o corte (risco baixo para 30 UHs).
- **Decisão revisável (tomada pela opção recomendada):** a etapa aponta, não renova. A SPEC RF-CTA-08 ("renovação no fechamento do dia") e RF-FEC-02 (passo 6) ainda dizem "renovar"; proposta: ajustar para "controle de validade, com aviso das cauções a renovar no fechamento do dia". Descartadas: renovar a manual estendendo a validade (o servidor não sabe se o adquirente estendeu) e `notifications.integration-failure` por caução (não há integração que falhou). Horizonte `P1D` a rever na E10 com a validade real do adquirente (`pre-authorization-validity`); a renovação de verdade, se o adquirente permitir estender, entra lá.
- Para a E05: a Smart POS vencida que segura valor aparece todo dia como `CARD_AUTHORIZATION_EXPIRED_HOLDING` até a liberação ou a conciliação.
- Testes: testador de etapa com 3 testes novos (situações nunca apontadas, TEF vencida acumulada não empurra a viva do corte, pendência e aviso sem dado do cartão), sem defeito de produção; não atacou captura manual pela API, boot com horizonte inválido nem concorrência. A verificação mecânica apontou duas alterações em testes do testador, ambas justificadas (contrato antigo da 600 afirmava `NOT_APPLICABLE`; teste de janela pedido pelo C1).

## Origem

- Projeto: ZenyHotelManager, repositório `/home/caio/repos/ZenyHotelManager`, branch `roadmap/m7-pagamentos-fiscal` (worktree `.worktrees/m7-pagamentos-fiscal`).
- Arquivos: `docs/roadmaps/roadmap-m7-pagamentos-fiscal.md` (seção E28, "Evidências e handoff") e `docs/ARCHITECTURE.md` (§12.2 e §13).
- Commits da etapa: `48eab02..130508f` mais o de fechamento. Plano: `docs/superpowers/plans/2026-12-02-m7-pagamentos-fiscal-e28.md`.

## Por que registrar

Para o curador integrar nas notas indicadas e para que a E05, a E10 e a revisão da SPEC partam do estado certo da etapa 600 do fechamento.

## Limitações e incertezas

- Texto condensado do roadmap, mais o que o orquestrador informou sobre a ARCHITECTURE §12.2 e §13; não li a ARCHITECTURE diretamente, nem código, testes ou contrato. Se divergir, valem a ARCHITECTURE e o código.
- A contagem de etapas do M7 (20 concluídas, 5 pendentes) foi derivada da captura da E27 menos a E28; conferir no índice do roadmap.
- Não havia captura equivalente da E28 na Inbox. Os arquivos do repositório não foram copiados para o vault.

## Possíveis conexões

[[ZenyHotelManager]], [[ZenyHotelManager - Estado por marco]], [[ZenyHotelManager - Módulo endofday]], [[ZenyHotelManager - Módulo billing (caixa, pagamentos, caução e encerramento)]]
