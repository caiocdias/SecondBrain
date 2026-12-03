---
type: capture
status: inbox
created: 2026-11-24
capture_id: bb77521a-400f-4ec5-9c9a-cf25520363a0
---
# ZenyHotelManager - atualização m7-pagamentos-fiscal E15

## Contexto

Resumo do agente: fechamento da E15 do M7 ("Pix na conta: recebimento no turno"). Está `#concluida` em 2026-11-24, no terceiro lote do M7, na branch `roadmap/m7-pagamentos-fiscal` (commit de fechamento `d224c37`, "Fecha a E15 do M7: recebimento Pix na conta concluído"; código em `a3640a5..6c3d355`), ainda não integrada na `main` (o merge local vem no fim do lote; push é do usuário). Complementa as capturas `2026-11-21 ... E13`, `2026-11-23 ... E01 - 1985b140`, `2026-11-23 ... E14 - e9a1a4e4` e `2026-11-23 ... E02 - b393d9ac` (e o fim do lote `b6d03f8c`). Na abertura da etapa, a E15 original foi dividida (H11): a devolução integrada virou a E16 (nova, `#pendente`) e a cobrança com vencimento (`cobv`) foi adiada para a E09. Esta captura traz o texto novo ou alterado de cada nota afetada e diz se substitui ou complementa.

## Conteúdo capturado

### 1. `ZenyHotelManager - Estado por marco` e hub `ZenyHotelManager` (seção Estado): complementa a linha do M7 (substitui a contagem de etapas)

- M7 (pagamentos integrados e fiscal) passa a ter **16 etapas** (E16 nova). **E13, E01, E14, E02 e E15 `#concluida`** (E15 em 2026-11-24). Demais: E16, E03, E04, E05, E06, E07, E08 e E12 `#pendente`; E09, E10 e E11 `#bloqueada` (Q-05, Q-13, Q-02/Q-03).
- **Próxima elegível: E16** (devolução Pix integrada; depende da E15), depois **E03** (cartão; depende de E01 e E14). **E04 passa a depender de E02, E03, E15 e E16.** E05 depende de E02 e E03; E06 de E02.
- Gate no `6c3d355`: `./gradlew build` BUILD SUCCESSFUL in 21m 34s, 5248 testes, 0 falhas (no `91dc02c`: 21m 37s, 5232). `check-api-breaking.sh` sem `ERR`. `check_test_integrity.py --base a3640a5` sem apontamento. `osv-scanner` 2.7.1: 431 + 74 pacotes, 0 Critical, 0 High, 2 Medium e 3 Low, todos anteriores ao M7 (H8 b, M8 E17); lockfiles sem mudança.
- Merge na `main` ainda pendente quando esta captura foi escrita.

### 2. `ZenyHotelManager - Módulo billing (caixa, pagamentos, caução e encerramento)`: seção nova "Recebimento integrado na conta (pedido de recebimento)" (complementa; não substitui nada)

Fonte: ARCHITECTURE §12.2, subseção "Recebimento integrado na conta (M7 E15)" (lida diretamente) e plano D1 a D8.

**Pedido de recebimento neutro (D1)**

- `billing.receipt_request` (domínio `ReceiptRequest`, id `ReceiptRequestId`): linha de fluxo mutável como o turno de caixa, nunca apagada, só a situação muda. `billing.payment` segue só inserido e só existe confirmado (RN-03).
- Colunas: conta, forma (`method`, hoje só `PIX`), `payment_intent_id` (único, opaco, sem chave entre schemas), valor, sinal (`deposit`), turno pedido (`requested_shift_id`), operador e instante de quem pediu, situação, `confirmed_at` (o `succeededAt` do evento), `payment_id` (só em `RECORDED`) e versão; `CHECK`s amarram a situação às colunas.
- Situações: `AWAITING_PAYMENT`, `UNALLOCATED`, `RECORDED`. Transições: `AWAITING_PAYMENT → RECORDED | UNALLOCATED` e `UNALLOCATED → RECORDED`. Cobrança vencida ou recusada **não** muda o pedido (não há evento de vencimento): a leitura mostra a situação da intenção.
- Só dados que o `billing` conhece ficam na tabela; `txid`, copia-e-cola, vencimento e `held` vêm de `PaymentsApi.pixCharge`.
- Alternativas descartadas: pedido específico do Pix (`pix_receipt`, `/pix-receipts`, `PIX_RECEIPT_UNALLOCATED`); guardar o pedido no `payments`; criar o `Payment` já no `POST`. O Smart POS da E03 acrescenta a forma ao `CHECK` de `method` e o próprio subobjeto, sem tabela, view, pendência nem rota novas.

**API (D3)** em `billing/web/ReceiptRequestsController`:

- `POST /api/v1/folios/{folioId}/receipt-requests` (`Idempotency-Key`, `201`; corpo `{method, amount, deposit, expiresInMinutes?}`, validade de 1 a 10080 min, padrão 30; `billing.payments.receive`).
- `GET /api/v1/folios/{folioId}/receipt-requests` (cursor, filtro `status`) e `GET …/{id}` (`billing.folios.read`).
- `POST …/{id}/allocate` (`Idempotency-Key`, `200`; `billing.payments.receive`).
- Resposta `ReceiptRequestResponse`: `id`, `folioId`, `method`, `amount`, `deposit`, `status`, `requestedBy`, `requestedAt`, `confirmedAt`, `paymentId` e o subobjeto `pix` (`txid`, `copyAndPaste`, `expiresAt`, `chargeStatus`, `requestStatus`, `held`). `method`, `status`, `chargeStatus` e `requestStatus` são `x-extensible-enum`.
- Erros: `422 CASHIER_SHIFT_REQUIRED`, `409 FOLIO_CLOSED`, `422 PAYMENT_PIX_NOT_CONFIGURED`, `422 RECEIPT_REQUEST_METHOD_NOT_SUPPORTED`, `404 RECEIPT_REQUEST_NOT_FOUND` (inclusive pedido de outra conta), `409 RECEIPT_REQUEST_NOT_UNALLOCATED`, `400 INVALID_CURSOR`.
- O copia-e-cola só sai na resposta com a intenção `PENDING` **e** não segurada por divergência (`held = false`); nunca em log, trilha, exceção nem `toString`.

**Pedir a cobrança (D2)**: duas operações públicas chamadas pelo controller. `ReceiptRequestService.request` (`@Transactional`, `@Audited billing.receipt-request.request`) exige o turno aberto do usuário e a conta aberta, chama `PaymentsApi.startPixCharge` (finalidade `billing.folio-payment` ou `billing.folio-deposit`, destino `billing.folio`) e grava o pedido. Depois que ela retorna, `ReceiptRequestCharges.send` (sem transação) chama `sendPixCharge` e relê o pedido; qualquer exceção do envio é capturada e vai ao log só com a classe: a resposta sai `201` sem copia-e-cola e o job da E14 envia depois (nenhum `500` fica guardado pela `Idempotency-Key`).

**Registro pelo `PaymentSucceeded` (D4) e regra do turno (H4)**: o `PaymentSucceededListener` (assíncrono, transação própria, ator sistema, idempotente pela intenção) chama `ReceiptRequestService.confirm` (`@Audited billing.receipt-request.confirm`). Confere que o valor do evento é o do pedido (diferente: falha, sem registrar); escolhe o turno com a linha travada (o `requested_shift_id` se ainda aberto, senão o turno aberto de quem pediu); registra o `Payment` em nome de quem pediu por `INSERT … ON CONFLICT (payment_intent_id) WHERE payment_intent_id IS NOT NULL DO NOTHING` (`PaymentLedger.addIfAbsent`), com o `deposit` do pedido, e marca `RECORDED`. Sem turno aberto, **ou com a conta encerrada**, o pedido vira `UNALLOCATED` com `confirmed_at`. Turno fechado nunca muda (`cashier_shift_id` segue `NOT NULL`). Intenção da conta sem pagamento **e sem pedido** continua falhando (anomalia visível no outbox); intenção com pagamento já registrado e sem pedido (`MANUAL`) é ignorada. `addIfAbsent` devolvendo `false` com o pedido ainda não `RECORDED` é anomalia: falha sem marcar `RECORDED`. O `billing` só tira o pedido de `AWAITING_PAYMENT` por `PaymentSucceeded` (o `payments` não chama o `billing`, §3.1). Isto **substitui** o comportamento anterior do listener para intenção da conta (falhar de propósito, H1).

**"A alocar" e alocação (D5, D6)**: o pedido `UNALLOCATED` é a intenção paga cujo pagamento ainda está fora da conta. Aparece na lista `GET …/receipt-requests?status=UNALLOCATED` da conta e nas pendências do fechamento; **não** entra no saldo (`FolioResponse` não mudou: o saldo só conta pagamento registrado, RN-03). A alocação (`@Audited billing.receipt-request.allocate`) trava o pedido, o turno aberto de quem aloca (`CASHIER_SHIFT_REQUIRED`) e a conta (`409 FOLIO_CLOSED` se encerrada: pede a reabertura), registra o `Payment` no turno e em nome de quem aloca, com a data operacional corrente, e marca `RECORDED`.

**Ordem das travas (igual em todo caminho)**: pedido de recebimento → turno → conta → data operacional (`BillingOperations.stamp()` chama `HotelApi.lockBusinessDate()`, `FOR SHARE`, RF-FEC-05). Efeito: a confirmação concorrente ao fechamento do turno entra no turno antes do fechamento ou fica "a alocar"; a concorrente ao avanço da data carimba a data vigente no commit, nunca uma data já fechada.

**`payments`**: `PixChargeView` ganhou `held: Boolean` (cobrança segurada por divergência `HOLDING_PENDING`, à espera da conciliação da E05; o dinheiro já chegou, e mostrar o QR de novo convidaria a um segundo pagamento), pela mesma leitura que o `PixChargeChecks` usa. Atende a nota da E02 "mostrar ao operador a intenção segurada por divergência".

**Riscos residuais aceitos (ARCHITECTURE §12.2)**: (a) a repetição do `POST` com a mesma `Idempotency-Key` devolve a resposta guardada, inclusive o copia-e-cola, mesmo com a cobrança já paga ou segurada (resposta cifrada em repouso); (b) na alocação, a anomalia "já existe pagamento da intenção sem pedido `RECORDED`" falha com `500`, que a chave guarda (inalcançável pelos caminhos públicos, por causa da trava do pedido). Não há bloqueio do encerramento de conta com cobrança pendente (ponto deixado ao usuário pela revisão final).

### 3. `ZenyHotelManager - Schemas, migrações e views de relatório`: complementa (altera "última migração")

- Migrações novas na pasta `billing`: `V2026_11_24_1000__create_receipt_requests.sql` (tabela `billing.receipt_request`, com `CHECK`s, FKs e trigger de transições) e `V2026_11_24_1100__create_receipt_requests_report_view.sql` (view). **A última migração passa a ser `billing/V2026_11_24_1100`** (a da E02, `payments/V2026_11_23_1350`, deixa de ser a última).
- View `billing.report_receipt_requests`: **uma linha por pedido, sem filtro de situação** (a primeira versão do plano já vinha filtrada e foi corrigida na revisão de arquitetura, pela convenção das views `report_*`). Colunas: `receipt_request_id`, `folio_id`, `method`, `status`, `amount`, `deposit`, `requested_shift_id`, `requested_by`, `requested_at`, `confirmed_at`, `payment_id`, `payment_intent_id` (opaco), cada uma documentada na migração; só `SELECT`, como as demais `report_*`.

### 4. `ZenyHotelManager - Módulo endofday` e nota proposta `ZenyHotelManager - Módulo reporting`: complementa

- `EndOfDayPendingKind.RECEIPT_UNALLOCATED` (novo): referência = id do pedido; `detail` = `"recebimento <forma> a alocar da conta <número>"` (sem valor nem nome, RN-13). `AWAITING_PAYMENT` e `RECORDED` nunca são pendência.
- `ReportingQueries.unallocatedReceiptRequests()` filtra `status = 'UNALLOCATED'` na view e pega o número da conta em `report_folios`. `EndOfDayPending.receiptRequests` (`PendingReceiptRequest`); `GET /api/v1/reports/end-of-day-pending` ganha `receiptRequests` (aditivo). A exportação ganhou uma aba e o PDF do dia uma seção para a pendência.
- A etapa `end-of-day-pending` (950) do fechamento **não mudou** (usa o nome do tipo, sem `when` exaustivo). A aresta `endofday → reporting` **não mudou** (continua com as três operações, H24 a do M6); nenhuma aresta nova de módulo na etapa.

### 5. `ZenyHotelManager - Testes de integração`: complementa

- Vários testes deixam pedidos `UNALLOCATED` no banco compartilhado e no isolado do fechamento: quem afirmar pendências filtra pela própria referência.
- Padrão de prova de concorrência: **ordens forçadas por `pg_blocking_pids`** (`ReceiptRequestBusinessDateConcurrencyTest`, `@EndOfDayIntegrationTest`, duas ordens determinísticas; o teste de corrida em si é só fumaça, as duas ordens é que provam).
- Uma execução de `checkOpenApi lint` falhou no `RyukResourceReaper` (Testcontainers) e passou na repetição.

### 6. `ZenyHotelManager - Ambiente, banco, chaves e build`: complementa

- Dentro de `.worktrees/`, `osv-scanner scan source -r .` **não vê os lockfiles**: usar `-L gradle.lockfile -L buildscript-gradle.lockfile` (431 + 74 pacotes).

### 7. Decisões para o usuário (tomadas pela opção recomendada, revisáveis) e notas para as próximas etapas

Decisões (como no handoff):

- **H11 (a)**, decidida pelo orquestrador em 2026-11-24 por delegação do usuário ("pode substituir a revisão humana pela opção recomendada"; intervenção humana só para arquitetura): E15 dividida, E16 criada. Prós: fatias dentro do teto, revisão por diff menor. Contras: o Pix só fecha ponta a ponta na E16. Custo se errada: só organização.
- **H11 (b)**: `cobv` adiada para a E09; o sinal usa a cobrança imediata (`cob`) com validade de até 7 dias. Prós: nenhum dado pessoal do hóspede vai ao PSP antes de haver fornecedor (a `cobv` pede CPF/CNPJ e nome do devedor, e o dono da conta é opaco no `billing`). Contras: sem vencimento além de 7 dias, multa ou juros. Custo se errada: a E09 implementa a `cobv` (campo novo no `POST`, sem quebra).
- **Pedido de recebimento neutro** (`method`, `/receipt-requests`, subobjeto `pix`, `RECEIPT_UNALLOCATED`) em vez de específico do Pix. Prós: a E03 reusa tabela, regra do turno, view e pendência. Contras: nomes menos diretos; renomear contrato publicado seria *breaking change*.
- "Aparece na conta" pela lista de pedidos, sem total "a alocar" no saldo.
- Conta encerrada na confirmação vira "a alocar"; a alocação pede a conta reaberta.
- Riscos residuais (a) e (b) aceitos (item 2). Task 1 com 13 arquivos de produção (teto de 12) aceita.

Notas para as próximas etapas (do handoff):

- **E16**: o reembolso na conta só nasce com a devolução confirmada, no turno pela H4; decidir como devolver um recebimento ainda "a alocar"; `PAYMENT_REFUND_EXCEEDS_CONFIRMED` ainda cobre "intenção não confirmada" (decidir antes de publicá-lo na API); conferir também no evento a conta e a finalidade contra o pedido (Menor 2 da revisão final). Escopo da E16 (seção nova do roadmap, `#pendente`): `PaymentsApi.refund` com `enqueueRefund` na mesma transação, verificação da devolução por job (`RefundProvider.refundStatus`, `PaymentRefunds.confirm`/`fail`), divergência em vez de exceção para devolução já em estado final, reembolso do `billing` pelo provedor da intenção com step-up (RF-CTA-15), linha de reembolso nascida da devolução confirmada (`PaymentRefunded`) no turno pela H4, trava da data, regressão do reembolso `MANUAL`.
- **E03**: o Smart POS acrescenta a forma ao `CHECK` de `method` e o próprio subobjeto; trocar o `'CASH'` do `ReceiptRequestMigrationAttackTest` por uma forma permitida, para o teste isolar o trigger.
- **E05**: o `billing` só tira o pedido de `AWAITING_PAYMENT` por `PaymentSucceeded` e recusa evento com valor diferente; ficam para a conciliação a cobrança segurada (`held`) e o `PAID_AFTER_EXPIRY` (pedido `AWAITING_PAYMENT` com o dinheiro recebido, hoje sem pendência no fechamento); tirar o valor padrão `false` de `PixChargeView.held`; N+1 na lista de pedidos (3 consultas por linha).
- **E04**: a caução por Pix que confirma sem turno aberto cai no "a alocar".
- **E12**: não existe aviso em tempo real quando um pedido vira `UNALLOCATED` (hoje só o `RECORDED` muda a conta); decidir se entra.
- **E09**: reabre a `cobv` se o hotel precisar de vencimento além de 7 dias, multa ou juros.
- Não atacado pelo testador: H4 sem outro turno pelo job de polling; anomalia do `addIfAbsent` na alocação; exceção real do `sendPixCharge` pelo HTTP; linha do `day-report.txt`.

## Origem

- Repositório: ZenyHotelManager (`/home/caio/repos/ZenyHotelManager`, worktree `.worktrees/m7-pagamentos-fiscal`), branch `roadmap/m7-pagamentos-fiscal`, commit de fechamento `d224c37`, código em `a3640a5..6c3d355`, ainda não integrado na `main`.
- Commits da E15 (do handoff): roadmap e plano `57e3846`, `ec8795c`, `542486e`, `dbf8aec`; Task 1 `8e13d6d`, `44776c2`; Task 2 `2a9575d`, `dbd3828`; Task 3 `b189ce2`, `2a5011e`, `ecef9a5`, `91dc02c`; fim da etapa `6c3d355` (testador, 16 testes); fechamento `d224c37`.
- **Lido diretamente pelo escriba nesta sessão:**
  - `docs/roadmaps/roadmap-m7-pagamentos-fiscal.md`: a tabela de hipóteses (H1 a H11), o índice de etapas, a seção E15 inteira (incluindo "Evidências e handoff") e a seção E16 até as notas para o plano (o fim da seção E16 não foi lido);
  - `docs/superpowers/plans/2026-11-24-m7-pagamentos-fiscal-e15.md`, linhas 1 a 109 (cabeçalho, Global Constraints, Review Focus, decisões D1 a D8, revisão de arquitetura e a Task 1); as Tasks 2 e 3 do plano **não foram lidas**;
  - `docs/ARCHITECTURE.md`, §12.1, §12.2 inteira (incluindo a subseção "Recebimento integrado na conta (M7 E15)") e §13.
- **Vem do handoff e do pedido do orquestrador (não conferido no código):** números de gate, lista de commits, resultados de revisão, nomes de testes, comportamento do código, conteúdo das migrações (os nomes dos arquivos vêm do pedido; a descrição de `CHECK`s, FKs e trigger vem do plano e do handoff), e a exportação/PDF do dia (aba e seção, do pedido).
- Revisões (do handoff): arquitetura do plano aprovada com notas na rodada 1 (a rodada 0 bloqueou com 3 Importantes); fatias pelo `revisor-seguranca` (Task 1 limpa depois de 1 rodada; Tasks 2 e 3 na primeira); revisão final (`a3640a5..91dc02c`) aprovada com ressalvas, 0 Crítico, 0 Importante; testador de etapa com 16 testes em 6 arquivos, nenhum defeito de produção; re-revisão escopada (`91dc02c..6c3d355`) aprovada com ressalvas, só Menores.

## Por que registrar

A E16, a E03, a E04, a E05 e o gate E12 herdam o pedido de recebimento neutro, a regra do turno (H4) com "a alocar", a ordem das travas e a pendência do fechamento. O curador precisa integrá-los às notas de `billing`, schemas, `endofday`/`reporting` e testes, e atualizar o estado do M7 (16 etapas, E15 concluída, próxima E16).

## Limitações e incertezas

- O merge na `main` ainda não tinha ocorrido quando esta captura foi escrita; push é do usuário.
- O escriba não reexecutou testes, build nem gates, e não leu o código, as migrações nem os testes; o que se diz deles vem do handoff, do plano (D1 a D8) e da ARCHITECTURE §12.2, conforme "Origem". O plano descreve a intenção do projeto; o texto final da ARCHITECTURE (lido) é a referência mais próxima do que foi entregue, e os dois concordam nos pontos acima.
- A seção 2 é texto proposto para uma seção nova da nota de billing; onde integrar fica com o curador. A nota `ZenyHotelManager - Módulo reporting` ainda é só proposta (capturas do M6).
- Decisões marcadas como tomadas pela opção recomendada foram delegadas pelo usuário ao orquestrador e são revisáveis.
- Nenhum segredo é registrado aqui.

## Possíveis conexões

[[ZenyHotelManager - Estado por marco]], [[ZenyHotelManager]], [[ZenyHotelManager - Módulo billing (caixa, pagamentos, caução e encerramento)]], [[ZenyHotelManager - Módulo billing (contas, roteamento e taxa de serviço)]], [[ZenyHotelManager - Schemas, migrações e views de relatório]], [[ZenyHotelManager - Módulo endofday]], [[ZenyHotelManager - Testes de integração]], [[ZenyHotelManager - Ambiente, banco, chaves e build]], [[ZenyHotelManager - Eventos e jobs]], [[ZenyHotelManager - Auditoria]]. Capturas relacionadas: `2026-11-23 - ZenyHotelManager - atualização m7-pagamentos-fiscal E02 - b393d9ac` (capture_id `b393d9ac-5835-48a3-bfdf-40cd83f349d6`).
