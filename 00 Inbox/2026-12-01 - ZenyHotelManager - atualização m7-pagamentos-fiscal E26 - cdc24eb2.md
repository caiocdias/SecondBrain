---
type: capture
status: inbox
created: 2026-12-01
capture_id: cdc24eb2-bcd4-40d4-a0ec-b6542f75dbf3
---
# ZenyHotelManager - atualização m7-pagamentos-fiscal E26

## Contexto

Fechamento da E26 do M7 ("Captura e liberação da pré-autorização no Smart POS"), `#concluida` em 2026-12-01 no décimo segundo lote. A E26 nasceu da divisão da E23 (H20). Complementa [[2026-12-01 - ZenyHotelManager - atualização m7-pagamentos-fiscal E23 - a5238f8a]] (pré-autorização Smart POS; indicava a E26 como próxima), [[2026-11-29 - ZenyHotelManager - atualização m7-pagamentos-fiscal E19 - 4b4db7e8]] (captura e pré-autorização TEF) e [[2026-12-01 - ZenyHotelManager - atualização m7-pagamentos-fiscal E25 - 2208e974]] (estorno TEF). Não repete o que elas dizem.

## Conteúdo capturado

Resumo do agente a partir do pedido do orquestrador e do plano da etapa (`docs/superpowers/plans/2026-12-01-m7-pagamentos-fiscal-e26.md`, decisões D1 a D8 e revisão de arquitetura). Não reli o código, a ARCHITECTURE §12.2 nem a matriz da porta.

### 1. Nota "ZenyHotelManager - Estado por marco", complementa

- M7 E26 `#concluida` em 2026-12-01 (12º lote). Revisão final (`revisor-seguranca`): aprovado com ressalvas, 0 Crítico, 1 Importante (I1, cadência da verificação) e 5 Menores, todos corrigidos. Testador de etapa: 6 testes de ataque, 0 defeitos.
- A exceção temporária à §12 aberta na E23 (pedidos com dono pré-autorização fora da listagem) está encerrada.
- Próxima elegível indicada pelo orquestrador: E04 (caução). Não confirmei pelo índice do roadmap; o curador ou o orquestrador conferem em `docs/roadmaps/roadmap-m7-pagamentos-fiscal.md`. E04 e E10 dependem da E26 (H20).
- A maior migração da `main` passa a ser `V2026_12_01_1500__add_terminal_capture_requests.sql` (substitui `V2026_12_01_1400` da E23), sujeita a renumeração no fechamento se a `main` ganhar outra mais nova.

### 2. Nota "ZenyHotelManager - Módulo billing (caixa, pagamentos, caução e encerramento)", seção do `payments`, complementa (e corrige dois pontos da E23)

Porta `TerminalProvider` (D1, D2):

- `captureOperation(TerminalOperationCapture(orderId, captureId, amount, correlationRef)): TerminalCaptureResult`, com `Captured(status)` ou `NotCapturable`. Chave idempotente = `captureId`. A order capturada é `APPROVED`, `capture = MANUAL`, `amount` = o pré-autorizado e `payment.amount` = o capturado; o invariante de `TerminalOperationStatus` exige `payment.amount <= amount`. Resposta que não é a captura pedida = `UNKNOWN_OUTCOME`; `409` do adquirente = `NotCapturable`, nunca sucesso.
- Fio do `FAKE_PSP`: `POST /v1/orders/{id}/capture` com `X-Idempotency-Key` = `captureId`, corpo com o valor capturado, padrão das Orders online. Aceita captura parcial. A API Orders do Point não documenta captura (conferido em 2026-12-01); a E10 confere no adquirente real. O cancelamento da order `action_required`/`waiting_capture` devolve `canceled`. A matriz `docs/payments/provider-port-matrix.md` ganhou duas linhas (captura e cancelamento da order autorizada).

Pedido ao provedor (D3):

- Operação `CAPTURE_TERMINAL_AUTHORIZATION`, com dono a intenção de captura (`payment_intent_id`; `card_authorization_id` nulo), um por intenção (índice único parcial), referência idempotente `[a-z]{32}` que é também a `provider_reference` da intenção. `TerminalCaptureRequestHandler`: `NotCapturable` com a order já capturada por nós = enviado; sem a nossa captura = `FAILED` definitivo com código local `TERMINAL_ORDER_NOT_CAPTURABLE`. `reconcile`: capturada com o valor da intenção = `Found`; `AUTHORIZED` = `NotFound` (reenvio com a mesma chave) só se a captura ainda cabe; o resto, `Ambiguous`.
- A captura só sai se ainda cabe (intenção `PENDING` antes do `expiresAt`, pré-autorização `AUTHORIZED`, não segura, sem liberação pedida): `retry` de `FAILED` ou job depois do vencimento nunca capturam.
- Rollback: a `api` anterior falha no `valueOf` da operação nova (job e listagem) e não faz andar as intenções de captura Smart POS pendentes; voltar com um desses pedidos aberto exige antes encerrá-lo.

Captura e liberação no `payments` (D4 a D6):

- `startCardCapture` aceita pré-autorização `SMART_POS` (`CardIntentView.mode = SMART_POS`), pelo provedor da pré-autorização (o do pedido de início, não a seleção atual), sem provedor/conexão = `422 PAYMENT_CARD_PROVIDER_NOT_CONFIGURED`. Recusas: `PAYMENT_INTENT_INVALID`, `CARD_AUTHORIZATION_EXPIRED`, `CARD_AUTHORIZATION_NOT_ACTIVE` (fora de `AUTHORIZED` ou segura), `CARD_RELEASE_IN_PROGRESS` (novo, 409), `CARD_CAPTURE_IN_PROGRESS`, `CARD_CAPTURE_EXCEEDS_AUTHORIZED`. `sendCardCapture(intentId)` roda fora de transação. Uma captura por pré-autorização. Isto substitui a afirmação da D11 da E23 de que `startCardCapture` dá `MODE_NOT_SUPPORTED` no Smart POS (o TEF segue igual).
- Confirmação só pela consulta (polling e webhook, `TerminalAuthorizationChecks`): order `APPROVED`/`MANUAL` que casa (nossa referência, terminal, `amount`, id do pagamento da pré-autorização, `payment.amount` = valor da intenção) chama `CardPayments.recordProviderCapture`: transação `CAPTURE` com `source = PROVIDER`, `PaymentSucceeded` do capturado, pré-autorização `CAPTURED` com a sobra liberada (capturado + liberado = pré-autorizado; 499,99 de 500,00 libera 0,01). Idempotente pelo id do pagamento e `kind = CAPTURE`.
- O aviso do webhook e o polling (`dueIds`) passam a pegar também a `AUTHORIZED` com captura pendente ou liberação pedida. Com o polling desligado, a captura pendente é pega depois de `expiresAt + expiry-grace`.
- Divergências: order `APPROVED` que não casa = pré-autorização segura `MISMATCH`, sem pagamento; order `CANCELED`/`DECLINED` com captura pendente = intenção `FAILED` e segura `UNKNOWN_STATE`; pedido `SENT` com a order ainda `AUTHORIZED` depois da validade mais a margem = `UNKNOWN_STATE`; captura achada com a intenção já final = transação `DISCREPANCY` e `CARD_APPROVED_AFTER_FINAL` (E03), sem pagamento nem evento. A intenção de captura só vence com prova (pedido nunca saiu, ou order ainda `AUTHORIZED` com pedido `FAILED`/`DISMISSED`); vencida, a pré-autorização segue `AUTHORIZED` e aceita nova captura.
- Cadência da verificação contada a partir da intenção de captura ou do pedido de liberação (correção I1 da revisão final).
- Liberação sem captura: `releaseCardAuthorization` (transacional) e `sendCardAuthorizationRelease` (fora de transação) gravam o pedido `CANCEL_TERMINAL_AUTHORIZATION` (um por pré-autorização). Order `canceled` que casa = `RELEASED` com liberado = pré-autorizado e capturado zero, sem `PaymentSucceeded`. Idempotente só com a pré-autorização `AUTHORIZED`/`RELEASED`; TEF = `422 CARD_AUTHORIZATION_MODE_NOT_SUPPORTED`; captura pendente = `409 CARD_CAPTURE_IN_PROGRESS`; a `AUTHORIZED` vencida pela validade é liberável. Cancelamento `SENT` com a order ainda `AUTHORIZED` depois de `sent_at + intent-validity + expiry-grace` = segura `UNKNOWN_STATE` (a E10 confere). Order `APPROVED` (capturada por fora) = `MISMATCH`. `CardAuthorizationTerminalView` ganha `releaseStatus` (nulo sem liberação pedida; só com a pré-autorização `AUTHORIZED` ou `RELEASED`). Liberação pedida bloqueia a captura mesmo com o pedido `DISMISSED`.
- `refundSupport` da captura Smart POS = `NOT_SUPPORTED` por ramo explícito em `PaymentRefundOrders.support`. Custo aceito (registrado na §12.2): o `billing` aceita o reembolso manual dela sem estorno no cartão até haver estorno pela order (E04 ou E10). A captura TEF segue `SUPPORTED` (E25).
- Custos aceitos adicionais: a intenção `PENDING` e a order reservada permanecem enquanto a pré-autorização está segura, até a E05; captura feita por fora sem intenção nossa não é vista (a verificação não roda na `AUTHORIZED` sem pedido).

### 3. Nota "ZenyHotelManager - Convenções de API", complementa

Endpoints novos sob `payments.integration.manage`, mesmas regras e trilha dos da E14 (`FAILED` -> `PENDING`/`DISMISSED`, senão `409 PAYMENT_REQUEST_INVALID_TRANSITION`):

- `GET /api/v1/card-authorization-provider-requests` (filtro `status`, cursor do mais antigo ao mais novo), `POST …/{id}/retry` e `POST …/{id}/dismiss`. Resposta `CardAuthorizationProviderRequestResponse`: `id`, `operation` (`x-extensible-enum`: `START_TERMINAL_AUTHORIZATION`, `CANCEL_TERMINAL_AUTHORIZATION`), `provider`, `authorizationId` (obrigatório), `status`, `attempts`, `nextAttemptAt`, `inFlight`, `lastFailure`, `createdAt`, `updatedAt`, `sentAt`; sem referência idempotente nem id remoto. Id de pedido com dono intenção nesses endpoints = `404 PAYMENT_REQUEST_NOT_FOUND`; os endpoints antigos não mudam e a listagem antiga mostra a operação nova de captura. Erro novo: `CARD_RELEASE_IN_PROGRESS` (409). Contrato sem breaking change (conforme o plano; a evidência do gate fica com o handoff do roadmap).

### 4. Nota "ZenyHotelManager - Schemas, migrações e views de relatório", complementa

Migração `V2026_12_01_1500__add_terminal_capture_requests.sql` (pasta `payments`): operação nova no `provider_request_operation_ck`, `provider_request_owner_operation_ck` mantido (só as duas da pré-autorização exigem esse dono), alargando o `CHECK` de `card_transaction` se ele recusar `CAPTURE` com `source = PROVIDER`. Custo de rollback acima.

### 5. Nota "ZenyHotelManager - Eventos e jobs", complementa

O job do terminal (verificação por polling) e o webhook do terminal passam a atender também a captura pendente e a liberação pedida da pré-autorização Smart POS; o job dos pedidos repete `sendCardCapture` e o envio da liberação.

### 6. Dívida e notas para as próximas etapas

- E04 e E10 partem desta etapa. E10 confere no adquirente real: captura parcial e fio da captura, eco de `capture_mode`, cancelamento da order `action_required`/`waiting_capture` e o `409` do cancelamento.
- Estorno da captura Smart POS pela order fica para a E04 ou a E10 (hoje `NOT_SUPPORTED`).
- Conciliação das pré-autorizações seguras (`MISMATCH`, `UNKNOWN_STATE`) fica com a E05.

## Origem

- Projeto: ZenyHotelManager, repositório `/home/caio/repos/ZenyHotelManager` (worktree `/home/caio/repos/ZenyHotelManager/.worktrees/m7-pagamentos-fiscal`), branch `roadmap/m7-pagamentos-fiscal`, HEAD `e6543d9` no momento da captura.
- Commits finais da E26: `b80e483`, `ba6443c`, `fec7cc3`, `5f2faf0`, `e6543d9`.
- Texto técnico: `docs/ARCHITECTURE.md` §12.2 "Captura e liberação Smart POS (M7 E26)"; `docs/payments/provider-port-matrix.md`; plano `docs/superpowers/plans/2026-12-01-m7-pagamentos-fiscal-e26.md`; roadmap `docs/roadmaps/roadmap-m7-pagamentos-fiscal.md`.

## Por que registrar

Para o curador integrar nas notas indicadas e para que a E04, a E05 e a E10 partam do estado certo da captura e da liberação no Smart POS.

## Limitações e incertezas

- O texto vem do pedido do orquestrador e do plano; não li a ARCHITECTURE final, a matriz, a migração nem o código. Se a implementação divergiu do plano, vale a ARCHITECTURE da branch.
- Não registrei números do gate (testes, tempo, `osv-scanner`, `oasdiff`): não vieram no pedido.
- Afirmações sobre a API Orders do Mercado Pago Point vêm do plano (conferência de 2026-12-01); não verificadas aqui.
- Os arquivos do worktree são locais e não foram copiados para o vault.

## Possíveis conexões

[[ZenyHotelManager]], [[ZenyHotelManager - Estado por marco]], [[ZenyHotelManager - Módulo billing (caixa, pagamentos, caução e encerramento)]], [[ZenyHotelManager - Convenções de API]], [[ZenyHotelManager - Schemas, migrações e views de relatório]], [[ZenyHotelManager - Eventos e jobs]]
