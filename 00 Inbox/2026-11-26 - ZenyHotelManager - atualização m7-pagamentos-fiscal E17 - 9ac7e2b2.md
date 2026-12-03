---
type: capture
status: inbox
created: 2026-11-26
capture_id: 9ac7e2b2-ad06-47c8-9dcf-066917b686a0
---
# ZenyHotelManager - atualização m7-pagamentos-fiscal E17

## Contexto

Resumo do agente: fechamento da E17 do M7 ("Reembolso integrado na conta", `billing` e `reporting`). Está `#concluida` em 2026-11-26, no quarto lote do M7, na branch `roadmap/m7-pagamentos-fiscal` (commit de fechamento `63dbaaa`, "Fecha a E17 do M7: reembolso integrado na conta concluído"), ainda não integrada na `main` (o merge local vem no fim do lote; push é do usuário). Complementa a captura `2026-11-26 ... E16 - d130648d`, cujas "Notas para as próximas etapas" a E17 cumpre (o `billing` chama `requestRefund`/`sendRefund`, escuta `PaymentRefunded` e `PaymentRefundFailed` e casa pelo `refundId`). A E17 nasceu da divisão da E16 (H12). Esta captura traz o texto novo ou alterado de cada nota afetada e diz se substitui ou complementa.

## Conteúdo capturado

### 1. `ZenyHotelManager - Módulo billing (caixa, pagamentos, caução e encerramento)`: seção nova "Reembolso integrado na conta (M7 E17)" (complementa; **não substitui** o item "Reembolso" do texto literal, que continua valendo para o `/refund` manual)

Fontes: plano `docs/superpowers/plans/2026-11-26-m7-pagamentos-fiscal-e17.md` (D1 a D8), handoff da E17 no roadmap e migrações (lidas). Tudo no `billing`; nenhuma aresta de módulo nova (`billing → payments` e `reporting → billing` já existiam).

**Pedido de reembolso integrado (`billing.refund_request`, `billing/domain/RefundRequest.kt`)**

- Uma linha por pedido de devolução, pelo provedor, de um recebimento que entrou por ele (hoje só o Pix do `FAKE_PSP`). `billing.payment` continua só inserido (RN-03): a **linha de reembolso só nasce da devolução confirmada**. O pedido é mutável só pelas transições, nunca apagado (trigger `refund_request_never_deleted`), irmão do `receipt_request` da E15.
- Colunas: `id`; `folio_id`; `payment_id` (o recebimento original, FK composta `(payment_id, folio_id)`); `method` e `deposit` (copiados do original, para a linha de reembolso repetir a forma e a marca, como o `check_payment_refund` exige; `CHECK method IN ('PIX')`); `amount` (`> 0` e `<= 1000000`); `reason` (texto livre, 1 a 200, normalizado; vai à linha de reembolso, **nunca** à trilha, à view `report_*`, ao log nem à resposta); `refund_id` (a devolução do `payments`, opaca, `UNIQUE`, sem FK entre schemas); `requested_shift_id`, `requested_by`, `requested_at`; `approval_id` e `approved_by` (ambos ou nenhum); `status`; `settled_at` (o `refundedAt`/`failedAt` do evento); `failure_code` (só em `FAILED`, `[A-Z][A-Z0-9_]{0,39}`); `refund_payment_id` (a linha de reembolso, só em `RECORDED`, `UNIQUE`, FK composta); `version`.
- **`RefundRequestState`** (em `billing/Payments.kt`; o `payments` já tem `RefundRequestStatus` com outro sentido, a situação do envio ao provedor): `AWAITING_REFUND` (devolução pedida, sem resultado), `UNALLOCATED` (confirmada e sem turno aberto ou sem conta aberta: espera a alocação), `RECORDED` (virou a linha de reembolso) e `FAILED` (o provedor recusou; nada devolvido). Transições: `AWAITING_REFUND → RECORDED | UNALLOCATED | FAILED` e `UNALLOCATED → RECORDED`, garantidas por `CHECK` de coerência (`refund_request_status_ck`) e pelo trigger `refund_request_update_check` (dados do pedido nunca mudam, versão só avança, `settled_at` não é reescrito). Índices: `(folio_id, id)`, `(payment_id)` (soma dos em andamento) e parcial `WHERE status = 'UNALLOCATED'`.
- Espelhos do `payments` em `billing/Payments.kt`, no molde de `ReceiptChargeStatus`/`ReceiptChargeSending`: `RefundProviderStatus` (`REQUESTED`, `SUCCEEDED`, `FAILED`) e `RefundSending` (`PENDING`, `SENT`, `FAILED`, `DISMISSED`), amarrados aos enums do `payments` por `RefundRequestEnumMirrorTest`.

**Rota (`billing/web/RefundRequestsController.kt`, base `/api/v1/folios/{folioId}/refund-requests`)**

- `POST /folios/{folioId}/refund-requests` (`@Idempotent`, `Idempotency-Key` obrigatória; corpo `paymentId`, `amount`, `reason`, os três `required`, motivo `@NotBlank` até 200; header `X-Approval-Token`; `201`; entrada estrita: campo desconhecido, `amount` com mais de 2 casas ou não positivo e `paymentId` não UUID dão `400`).
- `GET …/refund-requests?status=&cursor=&limit=` (status fora do enum `400`, cursor ilegível `400 INVALID_CURSOR`) e `GET …/refund-requests/{refundRequestId}` (`billing.folios.read`; pedido de outra conta `404 REFUND_REQUEST_NOT_FOUND`).
- `POST …/refund-requests/{refundRequestId}/allocate` (`@Idempotent`, ver abaixo).
- Resposta (`RefundRequestView`): `id`, `folioId`, `paymentId`, `method`, `amount`, `deposit`, `status` (`x-extensible-enum`), `requestedBy`, `requestedAt`, `approvalId`, `approvedBy`, `settledAt`, `failureCode`, `refundPaymentId` e `provider` (`refundStatus` e `sending`, ambos `x-extensible-enum`, lidos da `PaymentsApi.refund`); **sem o motivo** e sem dado do provedor. A lista lê a `PaymentsApi.refund` linha a linha (N+1 aceito, nota para a E05).
- Alternativas descartadas para o contrato: o mesmo `POST …/payments/{paymentId}/refund` devolvendo `201` (manual) ou `202` (integrado) (resposta polimórfica, ruim para o SDK); rota aninhada `…/payments/{p}/refund-requests` (dividiria o recurso em duas bases).

**Pedir (`RefundRequestService.request`, `@Transactional`, `@Audited billing.refund-request.request`)**

Ordem: `billing.folios.read`; valor e motivo (`PaymentDraft.requireAmount`, `Payment.reason`); turno aberto do próprio usuário (`422 CASHIER_SHIFT_REQUIRED`); conta travada e aberta (`409 FOLIO_CLOSED`); recebimento da conta (inexistente **ou de outra conta** → `400 UNKNOWN_PAYMENT` com o campo `paymentId`; o de outra conta é tratado como inexistente para não revelar recebimento alheio, e isso contraria de propósito o `422` da regra "Erros" da ARCHITECTURE §7, H16 do M6); a intenção do recebimento pela `PaymentsApi.intent`: provedor `MANUAL` → `422 REFUND_REQUEST_NOT_INTEGRATED` (use o reembolso manual); reembolsável = `PaymentRefunds` (domínio) com os pedidos `AWAITING_REFUND` e `UNALLOCATED` do mesmo recebimento somados ao reembolsado (parâmetro `pending`, padrão zero; `RefundRequestStore.pendingAmountOf(paymentId, excluding)`): `422 PAYMENT_NOT_REFUNDABLE` para um reembolso, `422 REFUND_EXCEEDS_REFUNDABLE` acima; só então a aprovação.

- **Step-up e limite:** o mesmo `SensitiveAction` do `/refund` manual (`billing.payment.refund`, `billing.payments.refund`, `billing.payment:<id>`, limite `maxAmount` sobre o **cumulativo, contando os pedidos em andamento**). Sem a permissão ou acima do limite: `403 APPROVAL_REQUIRED`. As regras do `billing` vêm antes da aprovação; a conexão do provedor só a `PaymentsApi` sabe, então com aprovação e provedor desligado o operador recebe `422 PAYMENT_REFUND_PROVIDER_NOT_CONFIGURED` depois de o superior aprovar; nada é gravado (a transação volta; o plano pedia ao desenvolvedor conferir se o consumo do token volta junto, o handoff não relata o resultado: ver "Limitações").
- Depois, `PaymentsApi.requestRefund(intentId, amount)` na transação (as recusas dela sobem ao operador sem gravar nada) e o pedido `AWAITING_REFUND`. **Nenhuma linha em `billing.payment` nasce aqui.**
- **Enviar (`RefundRequestSending.send`, sem transação):** `PaymentsApi.sendRefund(refundId)` só **depois** que a transação de `request` retorna (nunca num `afterCommit`) e relê; nenhuma exceção escapa (log só com `ExceptionClasses.chain`): provedor fora do ar dá `201` com `provider.sending = PENDING`, sem `500`, e o `Idempotency-Key` não é liberada (ARCHITECTURE §7, caso de uso com mais de uma transação). Molde: `ReceiptRequestCharges`.
- **Trilha:** `billing.refund-request.request` (solicitante e aprovador, sem o motivo) mais as duas do `payments` aninhadas (`payments.refund.request` e `payments.refund.order`): três entradas por pedido, cada uma da sua entidade; custo aceito.

**Resultado (`RefundRequestListeners`, `@ApplicationModuleListener`; `RefundRequestService.confirm` e `fail`, `@Audited`, `@Transactional`)**

- Os ouvintes ignoram `targetType != billing.folio` e casam o pedido pelo `refund_id` (nunca pelo índice da intenção: a linha de reembolso tem `payment_intent_id` nulo, `payment_kind_ck`; a idempotência vem da trava e da situação do pedido).
- **`PaymentRefunded` → `confirm`:** pedido travado pelo `refundId`; ausente → falha (anomalia visível no outbox, como na E15); fora de `AWAITING_REFUND` → nada (reentrega; **exceção da correção `3a3540b`:** o pedido já `FAILED` é anomalia visível, não silêncio); valor diferente do pedido → falha sem registrar. **Turno pela H4:** o guardado no pedido se ainda `OPEN`; senão o turno aberto de quem pediu; senão "a alocar" (ambos travados; turno fechado nunca muda). Com turno e conta aberta, a linha `REFUND` nasce por `PaymentRefunds.refund` (forma, depósito e motivo do pedido, aprovação do pedido, carimbo com `postedBy = requested_by`, pela data operacional via `BillingOperations.stamp` → `HotelApi.lockBusinessDate()`) com o reembolsável calculado **sem o próprio pedido** (`pendingAmountOf(paymentId, excluding = pedido)`, senão um pedido do valor total se recusaria a si mesmo) e o pedido fica `RECORDED` com `refundPaymentId`; senão `UNALLOCATED` com `settled_at`. A conta encerrada também deixa `UNALLOCATED`.
- **`PaymentRefundFailed` → `fail`:** pedido travado; `AWAITING_REFUND` → `FAILED` com o `failure_code` do evento (hoje `PROVIDER_NOT_DONE` pela consulta) e `settled_at`; nenhuma linha na conta; o valor **volta ao reembolsável** (um novo pedido do mesmo valor passa). Já `FAILED` → nada; outra situação (por exemplo `RECORDED`) → falha (anomalia).
- Ordem das travas em todo caminho: pedido, turno, conta, data operacional; no pedir, que ainda não tem pedido: turno, conta, depois a intenção e a devolução no `payments`.

**Alocar (`allocate`, `POST …/{id}/allocate`, `@Audited billing.refund-request.allocate`)**

- Permissão `billing.payments.refund` (quem pode reembolsar aloca o reembolso já aprovado; sem novo step-up, a aprovação é a do pedido). Alternativa descartada: `billing.payments.receive`, como a alocação do recebimento (daria a quem só recebe o poder de lançar uma saída de dinheiro).
- Só `UNALLOCATED` (`409 REFUND_REQUEST_NOT_UNALLOCATED`); turno aberto de quem aloca (`422 CASHIER_SHIFT_REQUIRED`) e conta aberta (`409 FOLIO_CLOSED`); a linha nasce no turno e em nome de quem aloca, com a data corrente e o reembolsável sem o próprio pedido; o pedido fica `RECORDED`. Id do caminho não UUID → `400`.
- **Recebimento ainda "a alocar" (E15) não é reembolsável direto:** não há `billing.payment` para reembolsar; o operador aloca o recebimento antes e depois pede o reembolso (resolve a nota da E15). Alternativa descartada: reembolsar o pedido de recebimento "a alocar" (criaria reembolso sem recebimento na conta).

**`refundableAmount` e o `/refund` manual**

- **`PaymentView.refundable` (`refundableAmount` no contrato) passa a descontar os pedidos `AWAITING_REFUND` e `UNALLOCATED`** (a consulta de `JdbcPaymentLedger` soma os em andamento; `PaymentRow` traz o valor); `refundedAmount` continua só as linhas registradas. É mudança de sentido, documentada na descrição do `PaymentResponse` no contrato (correção `3a3540b`). **Substitui** a definição "reembolsável = pago − reembolsos anteriores" do item "Reembolso" do texto literal, no que toca à leitura do recebimento.
- **`POST …/payments/{paymentId}/refund` (manual) não muda de comportamento** (ruling do I5): segue aceito em qualquer recebimento, inclusive integrado, e só passa a contar os pedidos em andamento no reembolsável (`422 REFUND_EXCEEDS_REFUNDABLE` se registrado + em andamento passar do pago; o que cabe passa, como hoje). O recebimento `MANUAL` segue o reembolso manual como antes (`PaymentsApiTest` sem edição).
- **Decisão do usuário pendente (vai à entrevista do fim do lote):** o que fazer com o `/refund` manual em recebimento integrado. Alternativas: bloquear sempre com `422` (recomendada pelo `revisor-arquitetura`); ou aceitá-lo só quando o `payments` prova que não devolve (`PAYMENT_REFUND_NOT_SUPPORTED` ou `PAYMENT_REFUND_PROVIDER_NOT_CONFIGURED`) e sem pedido em andamento. Risco enquanto não se decide: um reembolso manual de um Pix integrado devolve dinheiro "no papel" sem passar pelo provedor (mas não passa do total pago, pela soma com os em andamento).

**Códigos de erro novos** (`billing/BillingErrorCodes.kt`): `UNKNOWN_PAYMENT` (`400`, campo `paymentId`), `REFUND_REQUEST_NOT_INTEGRATED` (`422`), `REFUND_REQUEST_NOT_FOUND` (`404`), `REFUND_REQUEST_NOT_UNALLOCATED` (`409`). Reaproveitados: `APPROVAL_REQUIRED`, `PAYMENT_NOT_REFUNDABLE`, `REFUND_EXCEEDS_REFUNDABLE`, `CASHIER_SHIFT_REQUIRED`, `FOLIO_CLOSED`, `INVALID_CURSOR` e, do `payments`, `PAYMENT_REFUND_PROVIDER_NOT_CONFIGURED`, `PAYMENT_REFUND_NOT_SUPPORTED`.

**Trilha:** `billing.refund-request.request` e `billing.refund-request.allocate` (entidade `billing.refund-request`; retrato sem o motivo, H10, e sem referência do provedor); a confirmação grava a linha de reembolso e a transição do pedido.

**Custos aceitos (ARCHITECTURE §12.2):** pedido com o pedido ao provedor `FAILED`/`DISMISSED` fica `AWAITING_REFUND` (valor retido) até `retry`/`dismiss` no `payments`; trilha tripla por pedido; N+1 da lista; recebimento "a alocar" precisa ser alocado antes; o banco não amarra `method`/`deposit` do pedido ao recebimento nem `refund_payment_id` ao `refund_of_id`, e a soma registrado + em andamento ≤ pago só existe na aplicação, sob a trava da conta (gatilho sugerido para depois).

**Testes:** `RefundRequestsApiTest`, `RefundRequestAttackTest`, `RefundRequestConfirmationTest`, `RefundRequestAllocationTest`, `RefundRequestConcurrencyTest`, `RefundRequestBusinessDateConcurrencyTest` (`@EndOfDayIntegrationTest`, duas ordens forçadas), `RefundRequestMigrationTest`, `RefundRequestEnumMirrorTest`. O testador de etapa acrescentou 10 testes (limite cumulativo com os em andamento, confirmação e recusa pelo job do `payments` com WireMock, `fail` × `allocate` e `confirm` × `fail` concorrentes, campo desconhecido no corpo, motivo fora da trilha, da leitura, da lista e do log).

### 2. `ZenyHotelManager - Schemas, migrações e views de relatório`: complementa (altera "última migração")

- Duas migrações novas na pasta `billing` (lidas): `V2026_11_26_1000__create_refund_requests.sql` e `V2026_11_26_1100__create_refund_requests_report_view.sql`. **A última migração passa a ser `billing/V2026_11_26_1100`** (a `payments/V2026_11_24_1200` da E16 deixa de ser a última).
- **`billing.refund_request`** (tabela mutável só pelas transições, nunca apagada): colunas, `CHECK`s, FKs, triggers e índices como na seção 1 (`refund_request_pk`, `refund_request_refund_uk`, `refund_request_refund_payment_uk`, `refund_request_status_ck` de coerência situação × campos, `refund_request_approval_ck`, `refund_request_failure_code_ck`; função e trigger `billing.check_refund_request_update`, trigger `refund_request_never_deleted` sobre `billing.refuse_delete`). A lista do `CHECK` de `status` é amarrada a `RefundRequestState` por `RefundRequestMigrationTest`.
- **`billing.report_refund_requests`** (view nova, padrão das `report_*`: uma linha por pedido em qualquer situação, sem filtro; `GRANT SELECT` e `REVOKE` de DML ao papel da aplicação; a view roda com os privilégios do dono): `refund_request_id`, `folio_id`, `payment_id`, `method`, `deposit`, `amount`, `refund_id`, `requested_shift_id`, `requested_by`, `requested_at`, `approval_id`, `approved_by`, `status` (lista que pode crescer), `settled_at`, `failure_code`, `refund_payment_id`. **Ficam fora:** `reason` (texto livre, pode trazer dado de pessoa), `version` e tudo do provedor. Coluna publicada não muda de nome nem de sentido. Complementa a lista de views `report_*` do `billing` (que hoje, no texto literal, é de cinco, mais `report_receipt_requests` da E15).
- Teste da view: `BillingReportViewsTest` ou `RefundRequestReportViewTest` (o plano admite os dois; o handoff não diz qual foi usado).

### 3. `ZenyHotelManager - Módulo reporting` (nota proposta; se ainda não existir, complementa as capturas do M6 que a propõem): pendência do reembolso "a alocar"

Fonte: plano, D7 e Task 3. Segue o molde da pendência `RECEIPT_UNALLOCATED` da E15.

- **`EndOfDayPendingKind.REFUND_UNALLOCATED`** (em `reporting/ReportingApi.kt`): o pedido de reembolso `UNALLOCATED` levanta uma pendência no fechamento do dia, lida da view `billing.report_refund_requests` (nunca da tabela), juntada com `report_folios` para o número da conta. Item `"reembolso <method> a alocar da conta <número>"`, com o id do pedido como referência opaca e só números e códigos (nenhum texto livre). `ReportingApi.endOfDayPendingItems()` o devolve; some depois da alocação. Código em `ReportingApiService`, `EndOfDayPendingService`, `ReportingQueries`/`JdbcReportingQueries`.
- **Campo `refundRequests`** em `GET /api/v1/reports/end-of-day-pending` (`EndOfDayPending.refundRequests`, último parâmetro com padrão vazio; **aditivo**, sem breaking change): só id, número da conta, forma e valor. Também no **`day-report`** (`DayReportModel.kt`).
- **Exportação** `GET /api/v1/reports/end-of-day-pending/csv` e `/xlsx`: ganha a aba **"Reembolsos a alocar"** (`ReportDocuments.kt`), como a dos recebimentos; o PDF do fechamento foi endurecido pelo testador. A aresta `endofday → reporting` não mudou.
- O fechamento do dia com as etapas reais levanta a pendência na etapa 950 e a linha do `day-report` (`EndOfDayUnallocatedRefundTest`, `@EndOfDayIntegrationTest`; os testes que a afirmam filtram pelas próprias referências).
- **Trava da data (RF-FEC-05):** a confirmação concorrente ao avanço da data operacional nunca registra o reembolso numa data já fechada (`RefundRequestBusinessDateConcurrencyTest`).
- Testes: `UnallocatedRefundRequestPendingTest`, `UnallocatedRefundExportTest`, `EndOfDayUnallocatedRefundTest`; três testes de contrato existentes foram atualizados de forma aditiva (`9ee4f2e`).

### 4. `ZenyHotelManager - Estado por marco` e hub `ZenyHotelManager` (seção Estado): complementa a linha do M7 (substitui a "próxima elegível" da captura da E16)

- M7 (pagamentos integrados e fiscal), 17 etapas: **E13, E01, E14, E02, E15, E16 e E17 `#concluida`** (E17 em 2026-11-26). **E16 e E17 só na branch `roadmap/m7-pagamentos-fiscal` até o merge do lote**; as anteriores seguem como as capturas delas dizem.
- **Próxima elegível: E03** (cartão integrado e tokenização; depende de E01 e E14; no roadmap já aparece `#em-andamento`, ver "Limitações"). A E04 depende de E02, E03, E15, E16 e E17. Demais: E04, E05, E06, E07, E08 e E12 `#pendente`; E09, E10 e E11 `#bloqueada` (Q-05, Q-13, Q-02/Q-03).
- Gate no `bd01c4d`: `./gradlew build` BUILD SUCCESSFUL in 25m 48s, 5348 testes, 0 falhas (no `02f4714`: 30m 20s, 5337). `check-api-breaking.sh` sem `ERR`. `check_test_integrity.py --base 7f0e555` sem apontamento. `osv-scanner` 2.7.1 (`-L` nos dois lockfiles): 431 + 74 pacotes, 0 Critical, 0 High, 2 Medium e 3 Low, anteriores ao M7 (H8 b); lockfiles sem mudança.
- O contrato `api/openapi.yaml` **mudou** (rota `/folios/{folioId}/refund-requests`, DTOs, `refundRequests` em `end-of-day-pending`, descrição do `refundableAmount`), de forma aditiva.
- Revisões (do handoff): arquitetura do plano aprovada com notas na rodada 2 (`revisor-arquitetura`, opus; rodada 0 bloqueou com 5 Importantes e a rodada 1 com 2, criados pela correção); as 3 fatias aprovadas na primeira pelo `revisor-seguranca` (sonnet), sem Crítico nem Importante; revisão final (`7f0e555..02f4714`, opus) aprovada com ressalvas, 0 Crítico, 0 Importante, dois Menores corrigidos em `3a3540b`; re-revisão escopada (`02f4714..bd01c4d`) sem quebra nova.
- Merge na `main` ainda pendente quando esta captura foi escrita.

### 5. Decisões para o usuário (tomadas pela opção recomendada e revisáveis) e notas para as próximas etapas

Decisões (do handoff):

- **`/refund` manual em recebimento integrado:** pendente do usuário (ver seção 1); a E17 não mudou o comportamento.
- Contrato novo `/folios/{folioId}/refund-requests`, com `paymentId` no corpo (alternativas descartadas na seção 1); `paymentId` de outra conta → `400 UNKNOWN_PAYMENT`; alocação com `billing.payments.refund` e sem novo step-up; recebimento "a alocar" não reembolsável direto; `refundableAmount` com o sentido novo; trilha tripla aceita.

Notas para as próximas etapas (do plano e do handoff):

- **E03:** `refund_request_method_ck CHECK (method IN ('PIX'))`: um segundo método integrado pede migração; o estorno de cartão é outro contrato.
- **E04:** a caução por Pix (cobrança seguida de devolução do excedente) pode usar o pedido de reembolso integrado.
- **E05:** pedidos `AWAITING_REFUND` parados (pedido ao provedor `FAILED`/`DISMISSED`) e divergências de devolução entram na conciliação; N+1 da lista de pedidos.
- **E12:** aviso em tempo real quando um pedido vira `UNALLOCATED` ou `FAILED`; pendência do fechamento para `AWAITING_REFUND` antigo.
- Defesa em profundidade que ficou para depois (acima). Menores que ficaram: o começo do `request` repete o do `/refund` manual; `@field:Schema` redundante em `refundableAmount`; comentário desatualizado em `RefundRequestAttackTest`; `makeDue` sem `WHERE` em `payments.refund_check` no teste; fixtures de `INSERT` cru repetidas em três testes; `refundRequests` vazio sem teste.
- Não atacado pelo testador: a anomalia pelo caminho assíncrono do Modulith (o ouvinte foi chamado direto); o `catch` de `RefundRequestSending` não é alcançável com o provedor fora do ar (o `payments` trata o `503`).

## Origem

- Repositório: ZenyHotelManager (`/home/caio/repos/ZenyHotelManager`, worktree `.worktrees/m7-pagamentos-fiscal`), branch `roadmap/m7-pagamentos-fiscal`, commit de fechamento `63dbaaa`, ainda não integrado na `main`.
- Commits da E17 (do handoff, `7f0e555..bd01c4d` mais o fechamento): roadmap e plano `b23809b`, `b5782a2`, `7e5436e`, `37fdf2c`, `af267e6`, `2f7e781`; Task 1 `6567b69`, `dbbd505`; Task 2 `034a9c4`; Task 3 `6d5d15d`, `9ee4f2e`, `02f4714`; fim da etapa `a1bae20`, `bd01c4d` (testador) e `3a3540b` (correção da revisão final); fechamento `63dbaaa`. O git log recente mostra também `3a3540b`, `bd01c4d`, `a1bae20` e `02f4714`, coerentes com a lista.
- **Lido diretamente pelo escriba nesta sessão:** `docs/roadmaps/roadmap-m7-pagamentos-fiscal.md` (seção E17 inteira, com "Evidências e handoff", e as seções E03 a E05 do roadmap); `docs/superpowers/plans/2026-11-26-m7-pagamentos-fiscal-e17.md` (inteiro); as duas migrações `billing/V2026_11_26_1000` e `V2026_11_26_1100` (inteiras); do vault, a captura da E16 (formato), `Estado por marco` (até a linha 100) e `Módulo billing (caixa, pagamentos, caução e encerramento)` (até a linha 80).
- **Vem do handoff e do plano (não conferido no código):** números de gate, lista de commits, resultados de revisão, nomes de testes, de classes e de arquivos, comportamento do código e a correção `3a3540b`. A subseção "Reembolso integrado na conta (M7 E17)" da ARCHITECTURE §12.2 **não foi aberta**; a permissão do pedido de reembolso (commit `02f4714`) é a do plano (D2: `billing.payments.refund`).

## Por que registrar

A E04, a E05, a E12 e a E03 herdam o pedido de reembolso integrado, a regra do turno da H4 aplicada ao reembolso, o "a alocar" do reembolso, a pendência `REFUND_UNALLOCATED` e o sentido novo do `refundableAmount`. O curador precisa integrá-los às notas de `billing`, schemas e `reporting`, e atualizar o estado do M7 (E17 concluída, só na branch). A decisão do usuário sobre o `/refund` manual em recebimento integrado fica registrada como pendente.

## Limitações e incertezas

- O merge na `main` não tinha ocorrido quando esta captura foi escrita; push é do usuário.
- O escriba não reexecutou testes, build nem gates, e não leu o código, os testes nem a ARCHITECTURE; o que se diz deles vem do handoff, do plano e das migrações, conforme "Origem". Onde plano e código podem divergir (por exemplo, nomes de métodos, o teste da view, a permissão exata registrada na ARCHITECTURE `02f4714`), vale o código.
- Não foi conferido se o consumo do token de aprovação volta com a transação quando o provedor está desligado (o plano pediu ao desenvolvedor relatar; o handoff não diz).
- A nota `ZenyHotelManager - Módulo reporting` não existe em `20 Knowledge/` (nem foi procurada nas capturas do M6 pelo escriba): a seção 3 é texto proposto para complementar essa nota ou as capturas do M6. Na seção 4, o roadmap mostra a E03 como `#em-andamento` (visto ao ler o roadmap); o pedido de origem diz "próxima elegível E03", o que concorda.
- As notas `Schemas, migrações e views de relatório` e `Eventos e jobs` não foram abertas nesta sessão; onde a seção 2 se integra é decisão do curador. A seção da E17 em `Eventos e jobs` não foi escrita: os eventos `PaymentRefunded` e `PaymentRefundFailed` ganharam ouvintes no `billing` (ficam agora gravados no outbox; os da E16 diziam "ainda sem ouvinte"), o que o curador deve refletir lá.
- Decisões marcadas como tomadas pela opção recomendada foram delegadas pelo usuário ao orquestrador e são revisáveis.
- Nenhum segredo é registrado aqui.

## Possíveis conexões

[[ZenyHotelManager - Estado por marco]], [[ZenyHotelManager]], [[ZenyHotelManager - Módulo billing (caixa, pagamentos, caução e encerramento)]], [[ZenyHotelManager - Schemas, migrações e views de relatório]], [[ZenyHotelManager - Eventos e jobs]], [[ZenyHotelManager - Auditoria]], [[ZenyHotelManager - Segurança, autenticação e autorização]], [[ZenyHotelManager - Convenções de API]], [[ZenyHotelManager - Testes de integração]]. Capturas relacionadas: `2026-11-26 - ZenyHotelManager - atualização m7-pagamentos-fiscal E16 - d130648d` (capture_id `d130648d-1106-45f5-bb6e-1575db96f3f0`), `2026-11-24 - ZenyHotelManager - atualização m7-pagamentos-fiscal E15 - bb77521a` e `2026-11-26 - ZenyHotelManager - atualização m7-pagamentos-fiscal fim do lote E15 (E16 em andamento) - 22f73763`.
