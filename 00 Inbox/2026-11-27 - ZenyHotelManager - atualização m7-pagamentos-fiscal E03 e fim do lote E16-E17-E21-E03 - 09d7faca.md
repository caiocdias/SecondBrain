---
type: capture
status: inbox
created: 2026-11-27
capture_id: 09d7faca-193b-42be-9578-5a1d424a52ec
---
# ZenyHotelManager - atualização m7-pagamentos-fiscal E03 e fim do lote E16-E17-E21-E03

## Contexto

Resumo do agente: fechamento da E03 do M7 ("Cartão TEF", `payments`, `billing` e `reporting` só pela leitura de pendências já existente) e fim do quarto lote do M7, com E16, E17, E21 e E03 `#concluida`. A E03 está `#concluida` em 2026-11-27, na branch `roadmap/m7-pagamentos-fiscal` (commit de fechamento `a7c0689`, "Fecha a E03 do M7: cartão TEF concluído"). O lote é integrado na `main` por **merge local no fim do lote**, logo depois desta captura (o SHA do merge o orquestrador informa no relatório final; esta captura não o traz); o push é do usuário. Até esse merge, E16, E17, E21 e E03 só existem na branch.

Esta captura traz o texto novo ou alterado de cada nota afetada e diz se substitui ou complementa. Complementa as capturas `2026-11-27 ... E21 - 2a13f27f`, `2026-11-26 ... E17 - 9ac7e2b2` e `2026-11-26 ... E16 - d130648d`. **Substitui, na captura da E21 (seção 5), a situação da E03** ("`#em-andamento`, plano em revisão, rodada 2 por fazer") e a "próxima elegível" (que era a E03). Também **resolve** o item "`/refund` manual em recebimento integrado", que a captura da E17 dava como pendente do usuário (H14 c, abaixo).

## Conteúdo capturado

### 1. `ZenyHotelManager - Módulo billing (caixa, pagamentos, caução e encerramento)`: seção nova "Cartão TEF (M7 E03)" (complementa; substitui só o que está indicado em 1.3)

Fontes: ARCHITECTURE §12.2 ("Cartão TEF (M7 E03)"), handoff da E03 e hipóteses H13, H14 e H15 do roadmap, plano `docs/superpowers/plans/2026-11-26-m7-pagamentos-fiscal-e03.md` (não relido nesta sessão; vale o que a ARCHITECTURE e o handoff dizem) e as três migrações (lidas).

#### 1.1 Parte `payments`

- **O cartão TEF é recebimento reportado pelo cliente.** O servidor não fala com o terminal, não recebe número de cartão nem CVV (RNF-10) e guarda só terminal, adquirente, NSU, autorização, bandeira e 4 últimos dígitos.
- **Provedor `TEF` (H14 b).** Próprio e **não integrado**: sem credencial, sem pedido ao provedor, ligado por `zeny.payments.tef.enabled`, como o `MANUAL`. A rede/adquirente que o TEF devolveu fica gravada na transação de cartão (anulável), para a E05 conciliar o "não verificado" pela fonte do adquirente. Descartado: o código do adquirente como `mode`.
- **`payments.card_transaction`** (migração `V2026_11_27_1000`), uma linha por venda reportada, **append-only** (trigger `card_transaction_immutable` com `payments.refuse_change()`; `REVOKE UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER` do papel da aplicação). Colunas: `id`, `intent_id` (FK para `payment_intent`), `mode`, `kind`, `source`, `terminal_id`, `acquirer?`, `nsu?`, `authorization_code?`, `brand?`, `last4?`, `amount`, `result`, `outcome`, `decline_code?`, `reported_by?`, `reported_at`. **Nenhuma coluna `pan`, `card_number` ou `cvv`** (inspeção obrigatória feita por `CardTransactionMigrationTest`, que lê o texto dos `.sql`).
  - `mode` nasce só com `TEF`, `kind` só com `SALE` e `source` só com `CLIENT_REPORT`; as etapas E18 e E19 trocam o `CHECK` para acrescentar os valores delas (Smart POS, pré-autorização, captura, cancelamento) sem migração incompatível. O índice único inclui o `kind`.
  - `result` é `APPROVED` ou `DECLINED`; `outcome` é o que o reporte fez: `RECORDED` (confirmou a intenção), `DISCREPANCY` (aprovado depois de a intenção ter ficado final) ou `DECLINED`. `CHECK` de coerência: aprovado tem NSU, nunca código de recusa e é `RECORDED` ou `DISCREPANCY`; recusado é sempre `DECLINED` (NSU opcional).
  - Formatos herdados do M3: NSU e autorização com até 20 letras e dígitos e **no máximo 12 dígitos**; bandeira só letras e espaços; `last4` exatamente 4 dígitos. **`terminal_id` (até 32, `[A-Z0-9_-]`) e `acquirer` (até 30, `[A-Z0-9_]`) também aceitam no máximo 12 dígitos no total, com qualquer separador**: mais que isso é `400 CARD_NUMBER_NOT_ACCEPTED` no campo, sem eco, no domínio (`CardReport`) e no `CHECK` (correção da revisão final: um PAN com CVV colado ou em grupos chegaria à tabela *append-only*).
  - Índices: único `(terminal_id, nsu, kind)` onde `nsu` não é nulo (a idempotência do reporte; a corrida entre dois reportes do mesmo par termina nele; NSU em terminais diferentes são transações diferentes); único parcial `(intent_id) WHERE outcome = 'RECORDED'` (uma transação `RECORDED` por intenção: é por ela que o `billing` registra o pagamento); `(intent_id, reported_at)`.
- **API (`PaymentsApi`, sem conferir permissão; o `billing` confere):**
  - `startCardIntent` cria a intenção `PENDING` com validade de 1 a 60 minutos.
  - `reportCardResult` grava a transação, normaliza terminal e NSU para a idempotência e devolve `RECORDED`, `DISCREPANCY` ou `DECLINED`. Em duas fases (H14 a): o aprovado numa intenção `PENDING` confirma a intenção (`PaymentSucceeded` pelo outbox, `providerReference` nulo); a recusa a falha com `TEF_DECLINED`; o aprovado numa intenção **já final** (`EXPIRED`, `FAILED` ou `SUCCEEDED` por outro NSU) grava a divergência e **nunca** devolve `409`, para não perder a venda sem rastro. O mesmo par terminal + NSU de novo devolve o mesmo `outcome` (replay).
  - `refundSupport` diz se o `payments` devolve por aquela intenção: `NOT_SUPPORTED` (o TEF, até a E19 fazer o estorno de cartão virar `SUPPORTED`), `PROVIDER_NOT_CONFIGURED` (provedor desligado) ou o suporte real.
  - O TEF **não** passa pela porta genérica de provedor (correção da Task 1).
- **Divergência `CARD_APPROVED_AFTER_FINAL`** (migração `V2026_11_27_1100`): vai para `payments.confirmation_discrepancy`, a mesma tabela das divergências de confirmação, com a transação em `card_transaction_id`. Uma por transação (índice único parcial), o reporte repetido devolve a mesma. Detalhes na seção 3.
- **Job `payments-tef-expiry`** (detalhes na seção 2): vence sem consulta a intenção TEF `PENDING` passada da validade.
- **Eventos:** o `PaymentSucceeded` do TEF sai como o do Pix, com o `providerReference` nulo; o `billing` o escuta pelo `PaymentSucceededListener` de sempre.

#### 1.2 Parte `billing`

- **Pedido de recebimento por cartão.** O pedido da E15 (`billing.receipt_request`) passa a aceitar `CREDIT_CARD` e `DEBIT_CARD` além de `PIX` (`CHECK` de `method` alargado em `V2026_11_27_1200`; **nenhuma coluna nova**, nenhuma linha muda; o terminal, o adquirente e a verificação vêm da transação de cartão do `payments`). `POST /folios/{folioId}/receipt-requests` com `card: {mode: TEF}` cria a intenção TEF e **não** envia cobrança Pix. O modo do pedido ainda sem venda é sempre `TEF` (a E18 grava o modo escolhido).
- **`POST …/receipt-requests/{id}/card-result`** (`billing.payments.receive`, `Idempotency-Key`). Corpo **estrito**: `terminalId`, `acquirer?`, `nsu?`, `authorizationCode?`, `brand?`, `last4?`, `amount`, `approved`, `declineCode?`; todo texto com `@NoCardNumber` (E21). Chama sempre `PaymentsApi.reportCardResult` (correção `729cef7`: delega sempre ao `payments`) e devolve o `outcome`.
  - Não depende da conta nem do turno (a regra H4 leva a "a alocar"); só o pedido de cartão o aceita (`409 RECEIPT_REQUEST_NOT_CARD`).
  - **A situação do pedido não é conferida:** o `payments` decide o replay (mesmo `outcome`, mesmo com o pedido já registrado), a `DISCREPANCY` (NSU novo aprovado numa intenção já final) ou o `409 CARD_REPORT_CONFLICT`. Um `409 NOT_AWAITING` antes disso quebraria a idempotência (achado da revisão da Task 3).
  - Qualquer operador com `billing.payments.receive` reporta, não só quem pediu (a trilha registra quem reportou).
- **Registro na conta.** O `PaymentSucceededListener` registra o pagamento pela regra H4 (turno de quem pediu, ou "a alocar") com as referências da transação `RECORDED` (`ReceiptRequest.draft(references)`).
- **`UNVERIFIED`.** O pedido e o pagamento mostram `card: {mode, terminalId, acquirer, verification}` com `verification = UNVERIFIED` (reportado pelo cliente, ainda não conciliado; nulo no pedido antes de haver venda gravada). A E05 passa o pagamento a verificado quando concilia pela fonte do `acquirer` gravado.
- **Contrato de duas fases, por `code` (H14 a, detalhado pelo orquestrador; escrito no OpenAPI).** O cliente só confirma a venda no terminal depois da resposta.

  | Resposta | O cliente faz |
  |---|---|
  | `200 RECORDED` | confirma no terminal |
  | `200 DISCREPANCY` | desfaz se ainda puder (a divergência fica para a conciliação) |
  | `200 DECLINED` | nada a confirmar |
  | `422 CARD_AMOUNT_MISMATCH`, `400 VALIDATION_FAILED`, `400 PAYMENT_INTENT_INVALID`, `400 CARD_NUMBER_NOT_ACCEPTED` | nada foi gravado: desfaz |
  | `409 CARD_REPORT_CONFLICT` | **não desfaz** (o par terminal + NSU já está gravado): repete o reporte original ou escala |
  | `409 CONCURRENT_UPDATE` | repete o mesmo reporte (a mesma `Idempotency-Key` serve) |
  | `5xx` ou timeout | repete o mesmo reporte com `Idempotency-Key` **nova** (o `5xx` fica guardado sob a chave; NSU e terminal tornam a repetição segura) |
  | `403` | não confirma; pede a um operador com `billing.payments.receive` que repita o mesmo reporte, ou escala (a venda pode já estar gravada; a repetição de um operador sem permissão, ou depois de revogada, também dá `403`) |
  | `404` | desfaz (determinístico: o pedido não é desta conta) |
  | `409 RECEIPT_REQUEST_NOT_CARD` | não confirma e escala |
  | código ou `outcome` desconhecido | não confirma; repete ou escala |

- **Reembolso manual de recebimento integrado (H14 c).** `PaymentService.refund` (o `POST …/payments/{paymentId}/refund`) de um recebimento cuja intenção **não** é `MANUAL` só passa se o `payments` provar que não devolve por ela (`PaymentsApi.refundSupport`: `NOT_SUPPORTED` ou `PROVIDER_NOT_CONFIGURED`) **e** sem pedido de reembolso integrado em andamento; senão `422 REFUND_REQUIRES_PROVIDER`, apontando para `/refund-requests`. A conferência vem depois de achar o recebimento e **antes do reembolsável, do limite e da aprovação**. Efeito: o limite cumulativo do manual que conta os pedidos em andamento (da E17) deixou de ser alcançável. **Muda o comportamento publicado do `/refund`** e **resolve a pendência da captura da E17**. Alternativas descartadas pelo usuário: bloquear sempre (deixaria o TEF sem reembolso até a E19); manter como estava.
- **Tipos de domínio de cartão** chamam `CardNumbers.looksLikeCardNumber` no `init` (nota da E21).

#### 1.3 O que esta seção substitui ou complementa

- **Complementa** a seção "Reembolso integrado na conta (M7 E17)" (captura da E17) e o item "Reembolso" do texto literal.
- **Substitui**, na nota do `billing`, qualquer menção de que o pedido de recebimento aceita só `PIX` (agora `PIX`, `CREDIT_CARD` e `DEBIT_CARD`) e de que o `/refund` manual é aceito em recebimento integrado (agora só sob a regra H14 c).
- **Custos aceitos** (ARCHITECTURE §12.2):
  - (a) o aprovado que chega entre `expiresAt` e a próxima rodada do job (`PT1M`) ainda encontra a intenção `PENDING` e fica `RECORDED`: o pagamento vale, a validade é do job e não do relógio do reporte;
  - (b) qualquer operador com `billing.payments.receive` reporta;
  - (c) o pedido `AWAITING_PAYMENT` cuja intenção foi recusada ou venceu fica assim até a E05 conciliar (a recusa TEF exige um pedido novo para outro cartão);
  - (c2) o aprovado contraditório a uma recusa já gravada do mesmo terminal e NSU é `409 CARD_REPORT_CONFLICT`, sem pagamento nem divergência: escalar; a E05 casa pela fonte do adquirente;
  - (d) o limite cumulativo do `/refund` manual deixou de ser alcançável;
  - (e) o modo do pedido sem venda é sempre `TEF`;
  - o `422 CARD_AMOUNT_MISMATCH` não grava nada.

### 2. `ZenyHotelManager - Eventos e jobs`: complementa (linha nova na tabela de jobs da ARCHITECTURE §13; ao lado de `payments-pix-checks` e `payments-refund-checks`)

Texto novo:

- **Expiração das intenções TEF (`payments-tef-expiry`, M7 E03).** A intenção `PENDING` do provedor `TEF` com a validade passada vence **sem consulta** (o TEF não tem provedor a consultar), as mais vencidas primeiro, até 50 por execução (`zeny.payments.tef.expiry.batch-size`), cada uma isolada (a falha de uma não para as outras). Vence pela **mesma trava de linha que o reporte do terminal toma**, então a corrida reporte × job é decidida pela trava: o aprovado que chega depois vira a divergência `CARD_APPROVED_AFTER_FINAL` (ARCHITECTURE §12.2). Trava ShedLock de até 10 min (`lockAtMostFor`). Frequência padrão: 1 min. A seleção usa o índice parcial `payment_intent_tef_expiry_idx` (`expires_at` onde `provider = 'TEF' AND status = 'PENDING'`). Testes: `TefExpiryJobTest` (independente do banco compartilhado) e `CardResultAttackTest` (a corrida com duas transações reais).

### 3. `ZenyHotelManager - Schemas, migrações e views de relatório`: complementa (schema `payments` e `billing`; **a última migração passa a ser `V2026_11_27_1200`**, na pasta `billing`)

Fontes: as três migrações (lidas) e o handoff.

- **`V2026_11_27_1000__create_card_transactions.sql` (`payments`).** Tabela `payments.card_transaction`, **append-only** como `refund_check`/`confirmation_discrepancy`: trigger de recusa de `UPDATE`/`DELETE` e `REVOKE` dos privilégios de alteração (o `ALTER DEFAULT PRIVILEGES` da pasta dá DML às tabelas novas, e a migração o retira: o papel da aplicação fica só com `SELECT` e `INSERT`). Constraints de formato espelham o M3 e o limite de 12 dígitos (seção 1.1). Sem coluna de PAN.
- **`V2026_11_27_1100__add_card_discrepancies.sql` (`payments`).**
  - `card_transaction` ganha a restrição única `(id, intent_id)` (alvo da FK composta: a transação é sempre da própria intenção).
  - `payments.confirmation_discrepancy` ganha `card_transaction_id` (UUID, nulo, sem valor padrão), e `observed_end_to_end_id` passa a ser **anulável**, mas só no tipo novo (o cartão não tem `endToEndId`).
  - **Tipo novo `CARD_APPROVED_AFTER_FINAL`** no `CHECK` de `kind` (que passa a ter 8 tipos: `AMOUNT_MISMATCH`, `PAID_AFTER_EXPIRY`, `PAID_AFTER_FAILURE`, `DIFFERENT_END_TO_END_ID`, `DUPLICATE_END_TO_END_ID`, `REFUNDED_AFTER_FAILURE`, `NOT_DONE_AFTER_SUCCESS` e o novo). `CHECK`s: `(kind = 'CARD_APPROVED_AFTER_FINAL') = (card_transaction_id IS NOT NULL)` e `observed_end_to_end_id` obrigatório fora do tipo de cartão: o mesmo desenho do `refund_id` da `V2026_11_24_1200`. FK composta `(card_transaction_id, intent_id)` para `card_transaction (id, intent_id)`.
  - Índice único parcial `confirmation_discrepancy_card_uk (card_transaction_id)`: uma divergência por transação.
  - Índice parcial `payment_intent_tef_expiry_idx` para a seleção do job.
  - Como as duas tabelas são append-only e `confirmation_discrepancy` já tinha linhas, a coluna nova é nula e **nenhuma linha é reescrita** (nem passa pelo trigger de `UPDATE`); as linhas antigas satisfazem os `CHECK` novos.
- **`V2026_11_27_1200__allow_card_receipt_requests.sql` (`billing`).** Só o `CHECK` de `billing.receipt_request.method` passa de `('PIX')` para `('PIX', 'CREDIT_CARD', 'DEBIT_CARD')`; nenhuma coluna, nenhuma linha. O `ReceiptRequestMigrationAttackTest` usava `'CASH'` como forma não permitida; o handoff da E15 já previa a troca quando o `CHECK` crescesse.
- **Aviso operacional:** a `V2026_11_27_1000` foi **editada no lugar na branch** (durante a E03, antes de existir em qualquer banco além dos locais). Um banco local que já a aplicou precisa ser recriado (checksum do Flyway); o Testcontainers sobe sempre limpo. Não afeta a `main`, porque a migração chega nela já na forma final.

### 4. `ZenyHotelManager - Estado por marco` e hub `ZenyHotelManager` (seção Estado): complementa a linha do M7 e **substitui** a situação da E03 e a "próxima elegível" da captura da E21

- **M7 (pagamentos integrados e fiscal), 21 etapas.**
  - **`#concluida`:** E13, E01, E14, E02, E15, E16, E17, E21 e **E03** (E03 em 2026-11-27, no quarto lote). O quarto lote fechou com E16, E17, E21 e E03; o merge local na `main` acontece no fim do lote, logo depois desta captura (E16, E17, E21 e E03 só estavam na branch `roadmap/m7-pagamentos-fiscal`).
  - **Próxima elegível:** **E18** (Cartão Smart POS pelo provedor, depende de E03). Pendentes: E19 (depende de E03 e E18), E20 (depende de E03), E04 (depende de E02, E03, E15, E16, E17, E18 e E19), E05 (depende de E02, E03 e E18), E06, E07, E08 e E12. **`#bloqueada`:** E09, E10 e E11, pela Q-05 (a E10 também pela Q-13, a E11 também pelas Q-02 e Q-03).
- **Gate da E03:** `./gradlew build` no `5ee7a73`: BUILD SUCCESSFUL in 23m 16s, 5540 testes, 0 falhas (no `729cef7`: 21m 59s, 5529). `check-api-breaking.sh` sem `ERR`. `check_test_integrity.py --base 179da91` sem apontamento (aviso `SEM_SOUL` no `2afab32`, justificado pela revisão). `osv-scanner` 2.7.1 (`-L` nos dois lockfiles): 431 + 74 pacotes, 0 Critical, 0 High, 2 Medium e 3 Low, anteriores ao M7 (H8 b), lockfiles sem mudança.
- **Revisões da E03:** plano aprovado com notas na rodada 2 (`revisor-arquitetura`, opus); a rodada 0 teve 11 Importantes e a rodada 1 teve 3 (de onde saíram H14, H15, a E20 e a E21). Fatias (`revisor-seguranca`, sonnet): Task 1 limpa depois de 1 rodada (o valor conferido antes do par gravado mandaria desfazer uma venda registrada); Task 2 aprovada na primeira; Task 3 limpa depois de 1 rodada (o `409 NOT_AWAITING` antes da idempotência; corpo do `card-result` frouxo). Revisão final (`179da91..729cef7`, opus): **aprovada com ressalvas**, 0 Crítico, 2 Importantes no contrato de duas fases (o `403` mandava desfazer; aprovado contraditório a uma recusa do mesmo NSU sem rastro) e um defeito de PCI achado pelo testador (PAN com CVV colado aceito em `terminalId`/`acquirer`). Todos corrigidos em duas rodadas; re-revisões escopadas sem quebra nova.
- **Commits** (`179da91..5ee7a73` e o de fechamento `a7c0689`; plano antes, em `5b12cff..f33ff4b` e `88b8b90`): Task 1 `5fafc29`, `07c11d7`; Task 2 `bd7294b`; Task 3 `2afab32`, `a333bb7`, `aa83e9f`, `729cef7`; fim da etapa `7927543`, `0ec7a96`, `fe6478e`, `19438ce`, `5ee7a73` (testador), `a04db6f` e `55320b6` (correções da revisão final). Mais um commit de rodada 2 do testador entre eles, que consta no `git log` (`5ee7a73`).
- **Testes que provam os critérios:** `CardPaymentsTest`, `CardReportConcurrencyTest`, `CardReceiptRequestTest`, `CardResultAttackTest` (reporte idempotente, `UNVERIFIED`, corrida); `CardDiscrepancyTest`, `TefExpiryJobTest` (divergência e expiração); `IntegratedManualRefundTest`, `RefundRequestAttackTest`, `RefundSupportTest` (H14 c); `CardTransactionMigrationTest` (sem colunas de PAN); `PaymentsApiTest` (nenhuma chave de PAN/CVV no contrato).
- **Notas para as próximas etapas** (do handoff):
  - **E18:** `mode = SMART_POS` e a `source` do provedor na `card_transaction`; tirar da descrição de `terminalId`/`acquirer` no `CardResultRequest` do OpenAPI o "no máximo 12 dígitos"; os primeiros dígitos da resposta do adquirente nunca gravados.
  - **E19:** `kind` cresce (o índice único já inclui o `kind`); o estorno de cartão faz o `refundSupport` do TEF virar `SUPPORTED`.
  - **E05:** conciliar o `UNVERIFIED` pela fonte do `acquirer` gravado; as divergências `CARD_APPROVED_AFTER_FINAL`; o aprovado contraditório a uma recusa (c2); o pedido `AWAITING_PAYMENT` de cartão com a intenção vencida; N+1 de `cardTransactions` na listagem de pagamentos.
- **Lote (E16, E17, E21, E03):** as capturas individuais de cada etapa já cobrem E16, E17 e E21; esta cobre a E03 e o fecho do lote. As decisões do lote estão na seção 5.

### 5. Decisões do lote (as que o orquestrador tomou por delegação do usuário; revisáveis; as do próprio usuário estão marcadas)

Fonte: handoffs da E03 e da E21 e a tabela de hipóteses do roadmap (H13, H14, H15).

- **H13 (orquestrador, 2026-11-26):** a E03 foi dividida em três: TEF fica na E03, Smart POS na E18, pré-autorização, captura e cancelamento na E19. Alternativa descartada: dividir por modo (repetiria pré-autorização e cancelamento).
- **H14 (do próprio usuário, 2026-11-26, entrevista com opções recomendadas):** (a) contrato TEF de duas fases com divergência; (b) provedor `TEF` próprio, não integrado, com o adquirente gravado; (c) `/refund` manual de recebimento integrado só quando o provedor não devolve; (d) a tokenização saiu para a E20 (por organização, pelo orquestrador).
- **H15 (orquestrador, 2026-11-26):** a guarda de PAN saiu da E03 para a E21, e a E03 passou a depender dela. Alternativa descartada: uma fatia de mais de 12 arquivos.
- **Erro da guarda de PAN (E21, orquestrador):** `CARD_NUMBER_NOT_ACCEPTED` no nível do problema, com precedência entre as violações de validação (alternativa descartada: `VALIDATION_FAILED` no problema, com o código só no campo). Os testes do M3 mudaram caso a caso pelo Luhn.
- **Contrato do `card-result` por `code` (E03, orquestrador, detalhamento da H14 a):** tabela da seção 1.2. Em particular `409 CARD_REPORT_CONFLICT` **não desfaz**, `403` **não confirma**, `5xx` repete com chave nova, `409 CONCURRENT_UPDATE` repete com a mesma.
- **Custos aceitos da E03:** lista da seção 1.3. **Custos aceitos da E21:** cerca de 1 em 10 sequências de 13 a 19 dígitos que não são cartão é recusada num texto livre (CNPJ sem máscara, telefone com DDI, lista de grupos de 4 dígitos); o PAN com dígitos colados no primeiro ou no último grupo escapa; separadores fora de espaço e hífen não são detectados (a guarda protege de acidente, não de evasão); no texto do `local`, `%xEx`/`%rEx`/`%X` não são mascarados; o PAN truncado abaixo de 13 dígitos no DEBUG do Spring sai em claro (só com esse logger em DEBUG; o `prod` roda em INFO).
- **`terminalId` e `acquirer` com no máximo 12 dígitos no total (E03, orquestrador):** mesma regra do M3 para NSU e autorização, no domínio e no `CHECK`.
- **Pontos da E21 que esperavam a entrevista do fim do lote, decididos por delegação do usuário (handoff da E03):**
  - a recusa de PAN **não** se estende agora ao texto livre de `reservations`, `guests` e da recepção (registrado para o M8: o falso positivo derrubaria check-in; a máscara do log já cobre todos os módulos);
  - a mensagem única de recusa nas credenciais do provedor **fica**;
  - o hash sem chave do `IdempotencyFilter` (SHA-256 do corpo por 24 h, anterior ao M7; o PCI pede hash com chave para PAN) vai para a **M8 E15**;
  - tratar `_`, `.` e `/` como separadores no detector genérico fica para o **M8**.
  - **Isto substitui**, na captura da E21 (seções 2 e 6), os itens "ponto aberto para o usuário" e "para a entrevista do fim do lote".
- **Intervenção humana só para arquitetura:** nenhuma decisão de arquitetura espera o usuário neste fim de lote além das já tomadas na H14 (o orquestrador informa no relatório final as que ainda forem listar).

## Origem

- Repositório: ZenyHotelManager (`/home/caio/repos/ZenyHotelManager`, worktree `.worktrees/m7-pagamentos-fiscal`), branch `roadmap/m7-pagamentos-fiscal`, commit de fechamento da E03 `a7c0689`; merge do lote na `main` ainda por fazer quando esta captura foi escrita.
- **Lido diretamente pelo escriba nesta sessão:** `docs/roadmaps/roadmap-m7-pagamentos-fiscal.md` (cabeçalho, tabela de hipóteses H1 a H15, índice, seções E03, E21 e o "Histórico de revisões", e as seções E18, E20, E19, E04 e E05 para as notas de próxima etapa); `docs/ARCHITECTURE.md` §12.2 (trecho "Cartão TEF (M7 E03)" e anteriores) e §13 (tabela de jobs); as três migrações `V2026_11_27_1000`, `V2026_11_27_1100` (`payments`) e `V2026_11_27_1200` (`billing`); do vault, a captura da E21 (formato), o começo da captura da E17 e o começo de `Estado por marco`; e `git log` (o commit `a7c0689` e os cinco anteriores constam no contexto da sessão).
- **Vem do handoff e da ARCHITECTURE (não conferido no código):** números de gate, lista de commits, resultados de revisão, nomes de testes e de classes, nomes de propriedades de configuração, o comportamento do código.

## Por que registrar

O curador precisa integrar o cartão TEF às notas do `billing`/`payments`, de jobs e de schemas, e atualizar o estado do M7 (E03 concluída, próxima elegível E18). A E18, a E19, a E05, a E20 e a E04 herdam o modelo de `card_transaction`, o contrato de duas fases e a regra do `/refund` manual. As decisões do lote ficam num lugar só, com a revisão pelo usuário possível.

## Limitações e incertezas

- O escriba não reexecutou testes, build nem gates e não leu o código nem os testes; onde o texto aqui divergir do código, vale o código.
- Não li o plano da E03 (`docs/superpowers/plans/2026-11-26-m7-pagamentos-fiscal-e03.md`) nem `docs/SPEC.md`; o que vem do plano está citado pelo handoff e pela ARCHITECTURE.
- Não li as notas atuais de `20 Knowledge/` do `billing`, de `Eventos e jobs` e de `Schemas, migrações e views de relatório` (só `Estado por marco`, no começo): o texto da seção 1 a 3 é proposta de integração, e o curador decide onde e como encaixá-lo no estilo de cada nota.
- O SHA do merge do lote na `main` não existe ainda: o orquestrador o informa no relatório final.
- Na lista de commits, a E03 traz nove commits de "fim da etapa" e correções; `19438ce` e `5ee7a73` são do testador (rodada 2); a ordem exata e a autoria vêm do handoff.
- O commit `2afab32` (testador prévio) tem o `Soul:` fora do bloco de trailers; a autoria está no corpo (nota do handoff).
- Decisões marcadas como do orquestrador foram delegadas pelo usuário e são revisáveis; a H14 é do próprio usuário.
- Nenhum segredo é registrado aqui.

## Possíveis conexões

[[ZenyHotelManager - Estado por marco]], [[ZenyHotelManager]], [[ZenyHotelManager - Módulo billing (caixa, pagamentos, caução e encerramento)]], [[ZenyHotelManager - Eventos e jobs]], [[ZenyHotelManager - Schemas, migrações e views de relatório]], [[ZenyHotelManager - Convenções de API]], [[ZenyHotelManager - Segurança, autenticação e autorização]]. Capturas relacionadas: `2026-11-27 - ZenyHotelManager - atualização m7-pagamentos-fiscal E21 - 2a13f27f` (capture_id `2a13f27f-c73c-4522-9537-a99f91343a72`), `2026-11-26 - ZenyHotelManager - atualização m7-pagamentos-fiscal E17 - 9ac7e2b2` (capture_id `9ac7e2b2-ad06-47c8-9dcf-066917b686a0`) e `2026-11-26 - ZenyHotelManager - atualização m7-pagamentos-fiscal E16 - d130648d`.
