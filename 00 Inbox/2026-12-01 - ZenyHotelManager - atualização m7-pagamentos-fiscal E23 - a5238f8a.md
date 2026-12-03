---
type: capture
status: inbox
created: 2026-12-01
capture_id: a5238f8a-297b-4b44-aab2-64e779f4f2f7
---
# ZenyHotelManager - atualização m7-pagamentos-fiscal E23

## Contexto

Fechamento da E23 do M7 ("Pré-autorização no Smart POS"), `#concluida` em 2026-12-01 no décimo primeiro lote (cadeia automática, sessão não interativa), integrada na `main` por merge local. Complementa [[2026-12-01 - ZenyHotelManager - atualização m7-pagamentos-fiscal E25 - 2208e974]] (estorno TEF; indicava a E23 como próxima elegível), [[2026-11-29 - ZenyHotelManager - atualização m7-pagamentos-fiscal E19 - 4b4db7e8]] (TEF e pré-autorização), [[2026-11-27 - ZenyHotelManager - atualização m7-pagamentos-fiscal E22 - a907df40]] (webhook do terminal) e [[2026-11-27 - ZenyHotelManager - atualização m7-pagamentos-fiscal E18 - 3f456463]] (verificação da venda). Não repete o que elas dizem.

## Conteúdo capturado

Resumo do agente a partir do pedido do orquestrador (handoff da E23); nada foi relido no repositório.

### 1. Nota "ZenyHotelManager - Estado por marco", complementa

- M7 E23 `#concluida` em 2026-12-01.
- H20 (decidida pelo orquestrador por delegação do usuário): a E23 foi dividida. A etapa nova E26 "Captura e liberação da pré-autorização no Smart POS" fica com a captura total/parcial, a liberação sem captura e a exposição HTTP dos pedidos ao provedor com dono pré-autorização (listagem própria com retry/dismiss). E04 e E10 passam a depender da E26. O M7 tem 26 etapas. Próxima elegível: E26.

### 2. Nota "ZenyHotelManager - Módulo billing (caixa, pagamentos, caução e encerramento)", seção do módulo `payments`, complementa

Porta `TerminalProvider`:

- `TerminalCaptureMode { AUTOMATIC, MANUAL }` em `NewTerminalOperation.capture` e em `TerminalOperationStatus.capture`. Estado novo `TerminalOperationState.AUTHORIZED` (só com MANUAL, com pagamento, não final: `final == state !in {PENDING, AUTHORIZED}`).
- Adaptador sem captura manual recusa MANUAL antes do HTTP (`CAPABILITY_MISSING`).
- FAKE_PSP: `capture_mode: "manual"` no pedido; order `action_required`/`waiting_capture` com capture_mode manual = AUTHORIZED; o resto ambíguo = UNKNOWN_OUTCOME; `first_digits` nunca é lido.
- A API Orders do Mercado Pago Point não documenta pré-autorização nem captura manual (conferido em 2026-12-01): o falso segue as Orders online e a E10 confere.
- A verificação da venda (E18) segura como MISMATCH a order MANUAL ou AUTHORIZED.

Pedido ao provedor (E14):

- `provider_request.card_authorization_id` (dono pré-autorização); `payment_intent_id` passa a anulável; CHECK de exatamente um dono e de operação × dono. Operações novas `START_TERMINAL_AUTHORIZATION` e `CANCEL_TERMINAL_AUTHORIZATION` (uma de cada por pré-autorização).
- Pedidos com dono pré-autorização ficam fora de `GET /api/v1/payment-provider-requests`; `retry`/`dismiss` deles dão 404. É exceção temporária à §12, encerrada na E26.

Pré-autorização Smart POS:

- `PaymentsApi.startCardAuthorization` aceita SMART_POS com `CardAuthorizationRequest.terminal` (apelido); `sendCardAuthorization` roda fora de transação; `cardAuthorizationTerminal` devolve `CardAuthorizationTerminalView(authorizationId, terminal, requestStatus, held)`.
- Tabela `payments.terminal_authorization` (cadência, `held_reason` MISMATCH/UNKNOWN_STATE/ORDER_NOT_RECORDED); `card_authorization.provider_payment_id`; NSU exigido só no TEF.
- Chave `zeny.payments.smart-pos.pre-authorization-validity` (P1D a P30D, padrão P7D), contada do `approvedAt` limitado a [criação, agora].
- `reportCardAuthorizationResult`, `reportCardAuthorizationRelease` e `startCardCapture` no Smart POS dão 422 `CARD_AUTHORIZATION_MODE_NOT_SUPPORTED` (antes do `PAYMENT_TEF_NOT_ENABLED`). O job `payments-tef-expiry` vence só o TEF.

Verificação pela consulta (`TerminalAuthorizationChecks`, polling pelo job do terminal e webhook do terminal da E22):

- Resultado AUTHORIZED ou DECLINED (order canceled/expired também DECLINED).
- Pendente vencida com prova grava EXPIRED e o `CANCEL_TERMINAL_AUTHORIZATION` (enviado depois do commit e pelo job). Conciliação: CANCELED = Found; PENDING/AUTHORIZED = reenvio com a mesma chave; o resto = Ambiguous.
- Aprovação achada depois do vencimento: uma linha `card_authorization_report` com outcome DISCREPANCY e `source = PROVIDER` (coluna nova), e o cancelamento da order enfileirado (correção da revisão final).
- O job do terminal isola as passagens de venda e de pré-autorização.

Migrações (pasta `payments`): `V2026_12_01_1200__allow_card_authorization_provider_requests.sql`, `V2026_12_01_1300__create_terminal_authorizations.sql`, `V2026_12_01_1400__add_provider_card_authorization_reports.sql`. Rollback: a versão anterior não lê pedidos sem intenção nem a `terminal_authorization`; nada as cria em produção antes da E04. A maior migração da `main` passa a ser `V2026_12_01_1400` (substitui a indicação da captura da E25, `V2026_12_01_1100`).

### 3. Nota "ZenyHotelManager - Schemas, migrações e views de relatório", complementa

As três migrações acima e a coluna `source` em `card_authorization_report`.

### 4. Nota "ZenyHotelManager - Eventos e jobs", complementa

O job do terminal (`TerminalChecksJob`) atende também as pré-autorizações Smart POS, com as duas passagens (venda e pré-autorização) isoladas. Texto técnico: ARCHITECTURE §12.2 "Pré-autorização Smart POS (M7 E23)" e §13.

### 5. Dívida e notas para as próximas etapas

- M3: a divergência PROVIDER não guarda o id do pagamento; a E05 chega à order pelo `remote_ref` do pedido de início.
- Lacuna do `check_test_integrity.py`: não apontou a remoção de um teste.
- E10 confere o eco de `capture_mode` e o cancelamento de order `action_required` no adquirente real.
- E26 encerra a exceção dos pedidos com dono pré-autorização (listagem, retry/dismiss).

### Evidência

Gate `./gradlew build` no `9e9839e`: BUILD SUCCESSFUL em 33m 42s, 6141 testes, 0 falhas. `osv-scanner` 2.7.1 (430 + 74 pacotes): No issues found. `oasdiff` sem mudança. Revisão final (`revisor-seguranca`, opus): aprovado com ressalvas, 0 Crítico, 1 Importante (corrigido) e 5 Menores (3 corrigidos, 2 na dívida).

## Origem

- Projeto: ZenyHotelManager, repositório `/home/caio/repos/ZenyHotelManager` (worktree `/home/caio/repos/ZenyHotelManager/.worktrees/m7-pagamentos-fiscal`), branch `roadmap/m7-pagamentos-fiscal`, HEAD `9e9839e`.
- Commits recentes da E23: `226fa67`, `84440e4`, `694c0eb`, `3c48c86`, `9e9839e`.
- Texto técnico: `docs/ARCHITECTURE.md` §12.2 e §13; roadmap em `docs/roadmaps/roadmap-m7-pagamentos-fiscal.md`.

## Por que registrar

Para o curador integrar nas notas indicadas e para que a E26, a E04, a E05 e a E10 partam do estado certo da pré-autorização no Smart POS.

## Limitações e incertezas

- O texto vem do pedido do orquestrador; o escriba não releu o código, a ARCHITECTURE nem o roadmap. Nomes de tabelas, chaves, erros e migrações seguem o pedido.
- A afirmação sobre a API Orders do Mercado Pago Point vem do orquestrador (conferência de 2026-12-01); não foi verificada aqui.
- Os arquivos do worktree são locais e não foram copiados para o vault.

## Possíveis conexões

[[ZenyHotelManager]], [[ZenyHotelManager - Estado por marco]], [[ZenyHotelManager - Módulo billing (caixa, pagamentos, caução e encerramento)]], [[ZenyHotelManager - Schemas, migrações e views de relatório]], [[ZenyHotelManager - Eventos e jobs]]
