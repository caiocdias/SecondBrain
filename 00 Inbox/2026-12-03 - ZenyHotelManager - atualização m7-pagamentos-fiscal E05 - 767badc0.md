---
type: capture
status: inbox
created: 2026-12-03
capture_id: 767badc0-a9a9-4ab7-a171-a7ba7cb90273
---
# ZenyHotelManager - atualização m7-pagamentos-fiscal E05

## Contexto

Fechamento da E05 do M7 ("Conciliação de pagamentos", módulo `payments`, RF-PAG-05), `#concluida` em 2026-12-03. Complementa [[2026-12-03 - ZenyHotelManager - atualização m7-pagamentos-fiscal E28 - 48caa0e5]] (que apontava a E05 como próxima elegível) e as capturas anteriores do M7 sobre o `payments`. Não repete o que elas dizem.

## Conteúdo capturado

Texto fornecido pelo orquestrador a partir do código, da ARCHITECTURE §12.2 (subseção "Conciliação (M7 E05)"), do plano da etapa e do roadmap (H22, seções E05 e E29).

### 1. Nota "ZenyHotelManager - Módulo billing (caixa, pagamentos, caução e encerramento)", parte do módulo `payments`, complementa com a conciliação

- **Fontes das transações:** a porta `TransactionSource.transactions(from, to, correlationRef)` é implementada pelo `FAKE_PSP`. Pix vem por `GET /pix` paginado; cartão vem pela pesquisa de pagamentos aprovados no período, inclusive `refunded` e `charged_back`, com o valor original. Teto de 50 páginas por fonte e prazo total `read-deadline` de PT60S. A alternativa é o extrato CSV (corpo `text/csv` lido em memória, até 1 MB e 5 000 linhas, nunca multipart). Os formatos são configuráveis em `zeny.payments.reconciliation.statement-formats`, com o formato `default`. A guarda de PAN se aplica a toda célula: a linha que falha recusa o arquivo inteiro, e a resposta traz só o número da linha e um motivo fixo.
- **Tipo normalizado:** `ProviderTransaction(kind PIX|CARD, reference, amount, occurredAt, ourReference, terminal, authorization)`.
- **Casamento:** Pix pelo endToEndId da intenção `SUCCEEDED`, com o txid em `ourReference`. Smart POS pelo `provider_payment_id` da `card_transaction` `RECORDED`, que aceita 13 dígitos ou mais e é protegido pelo Luhn. TEF só por extrato: NSU com até 12 dígitos e adquirente igual ao da execução ou nulo, com desempate por terminal e depois por autorização. Casamento ambíguo falha fechado.
- **Resultados:** `MATCHED`, `AMOUNT_MISMATCH`, `PAYMENT_WITHOUT_TRANSACTION`, `TRANSACTION_WITHOUT_PAYMENT` e `TEF_UNVERIFIED_UNMATCHED`.
- **Período e janela:** o período é dado em datas, no fuso do hotel, até 31 dias, e a janela tem de estar fechada. `edge-tolerance` (PT15M) estende a busca. O par pertence à janela estrita do instante do nosso lado (ruling); no Smart POS, esse instante é o `reported_at`.
- **Venda TEF conferida:** é a venda com item `MATCHED`. `CardTransactionView.reconciledAt` mostra isso, e `CardVerification.RECONCILED` aparece no `billing`. A venda conferida não volta como divergência, e a venda sem adquirente só vira divergência com `includeUnassigned`.
- **Decisão D11:** "pagamento registrado" é a intenção `SUCCEEDED`, não o `billing.payment`, porque a aresta `payments -> billing` é proibida. Custo aceito: um evento abandonado no outbox, ou recusado pelo `billing`, sai `MATCHED`.
- **Resolução manual:** é ciência com motivo (3 a 500 caracteres, aparado, sem PAN), auditada, e não altera intenção, venda nem pagamento. A `divergence_key` v1 é única: do nosso lado, `v1:<result>:<id>`; do lado do provedor, `v1:<result>:<provider>:<acquirer|->:<kind>:<reference>:<data local>`. A divergência já resolvida aparece resolvida nas execuções seguintes.

### 2. Nota "ZenyHotelManager - Schemas, migrações e views de relatório"

- Migração `payments/V2026_12_03_1000__create_reconciliations.sql`, só aditiva: `payments.reconciliation_run`, `reconciliation_item` e `reconciliation_resolution`, as três *append-only* e registradas em `AppendOnlyTables`. É a maior migração da branch.

### 3. Nota "ZenyHotelManager - Segurança, autenticação e autorização"

- Permissão nova `payments.reconciliation.manage`: escopo `ALL`, modelos Gerente e Financeiro, não sensível.
- Endpoints em `/api/v1/payments/reconciliations`:
  - `POST` (pela porta);
  - `POST /statements` (`text/csv`);
  - `GET`, com cursor;
  - `GET /{runId}`;
  - `GET /{runId}/items`, com cursor;
  - `POST /items/{itemId}/resolution`.
- Erros:
  - `RECONCILIATION_SOURCE_UNAVAILABLE` (422);
  - `RECONCILIATION_SOURCE_FAILED` (502, sem gravar nada);
  - `RECONCILIATION_STATEMENT_INVALID` (400);
  - `RECONCILIATION_ITEM_NOT_DIVERGENT` (422);
  - `RECONCILIATION_DIVERGENCE_ALREADY_RESOLVED` (409);
  - `RECONCILIATION_NOT_FOUND` (404).
- Sem `Idempotency-Key`: a execução só lê e grava um resultado interno.

### 4. Nota "ZenyHotelManager - Eventos e jobs"

- Job `payments-reconciliation-daily`: ShedLock, gatilho a cada PT15M, desligado por padrão (`zeny.payments.reconciliation.daily.enabled`). A partir da hora local do hotel (`daily.time` 06:30), concilia `currentBusinessDate - 1` de cada provedor integrado com conexão e recupera até 7 datas puladas por rodada.
- Alerta `notifications.integration-failure` a quem tem `payments.reconciliation.manage`, só com contagens. Falha inesperada de uma data alerta uma vez e para aquele provedor na rodada.

### 5. Nota "ZenyHotelManager - Estado por marco" (subseção M7)

- O M7 passa a ter 29 etapas: a H22 dividiu a E05 e criou a E29 (resolução das intenções seguras e das divergências herdadas, que depende da E05; o gate E12 passa a depender dela).
- Estado: 21 `#concluida` (com a E05), 3 `#bloqueada` (E09 a E11) e 5 `#pendente` (E06, E07, E08, E29, E12).
- Próxima elegível: E06 (núcleo fiscal).
- Gate da E05: `fd91d12`, 6456 testes, 0 falhas.
- Integrada na `main` por merge local no fim do lote; o push é do usuário.

### 6. Dívida e notas para a E29 (na nota de estado ou na do módulo)

- Estender o `CardNumberGuardArchitectureTest` aos `@RequestParam` (falta `@NoCardNumber` em `format`).
- A E29 trata a intenção `SUCCEEDED` sem pagamento no `billing`.
- A resolução da E05 não encerra intenção segura.

## Origem

- Projeto: ZenyHotelManager, repositório `/home/caio/repos/ZenyHotelManager`, branch `roadmap/m7-pagamentos-fiscal` (worktree `.worktrees/m7-pagamentos-fiscal`).
- Arquivos: `docs/ARCHITECTURE.md` (§12.2, "Conciliação (M7 E05)"), `docs/superpowers/plans/2026-12-03-m7-pagamentos-fiscal-e05.md` e `docs/roadmaps/roadmap-m7-pagamentos-fiscal.md` (H22, E05 e E29).
- Gate: commit `fd91d12`.

## Por que registrar

Para o curador integrar o texto nas notas indicadas e para que a E06 e a E29 partam do estado certo da conciliação.

## Limitações e incertezas

- Conteúdo repassado pelo orquestrador; não li a ARCHITECTURE, o plano, o roadmap nem o código. Se divergir, valem a ARCHITECTURE e o código.
- Não havia captura equivalente da E05 na Inbox (conferido pela lista de capturas pendentes). Os arquivos do repositório não foram copiados para o vault.

## Possíveis conexões

[[ZenyHotelManager]], [[ZenyHotelManager - Estado por marco]], [[ZenyHotelManager - Módulo billing (caixa, pagamentos, caução e encerramento)]], [[ZenyHotelManager - Schemas, migrações e views de relatório]], [[ZenyHotelManager - Segurança, autenticação e autorização]], [[ZenyHotelManager - Eventos e jobs]]
