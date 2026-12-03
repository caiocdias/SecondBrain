---
type: capture
status: inbox
created: 2026-12-03
capture_id: 942abc38-a271-49ff-93dd-fca936e746f4
---
# ZenyHotelManager - atualização m7-pagamentos-fiscal E29

## Contexto

Fechamento da E29 do M7 ("Intenções seguras de venda", módulo `payments`), `#concluida` em 2026-12-03 com dívida, no décimo sétimo lote (cadeia automática). Complementa [[2026-12-03 - ZenyHotelManager - atualização m7-pagamentos-fiscal E05 - 767badc0]], que deixava para a E29 a resolução das intenções seguras ("a resolução da E05 não encerra intenção segura"), e as capturas anteriores do M7 sobre o `payments`. Não repete o que elas dizem.

## Conteúdo capturado

Texto do orquestrador a partir do roadmap (H23, seções E29 a E33 e handoff da E29) e da ARCHITECTURE §12.2, subseção "Intenção segura de venda (M7 E29)". Onde as capturas anteriores dizem "até a resolução da E29" (ARCHITECTURE linhas ~594 e ~737, sobre a intenção segurada que fica `PENDING` sem vencer), vale agora esta captura: a E29 é quem as resolve.

### 1. Nota "ZenyHotelManager - Módulo billing (caixa, pagamentos, caução e encerramento)", parte do módulo `payments`: complementa com a resolução da intenção segura de venda

Complementa a conciliação da E05. Nenhuma aresta nova de módulo (§3.1 proíbe `payments -> billing`); o `billing` reage ao `PaymentSucceeded` (recebimento no turno da H4 ou "a alocar") e à leitura da situação da intenção. Nada é editado (RN-03): a resolução é uma linha nova, e a intenção só faz a transição `PENDING -> SUCCEEDED | FAILED`.

- **O que é "segura de venda":** intenção `PENDING` de venda (a pré-autorização e a intenção de captura, com a marca em `terminal_authorization`, ficam fora: E30), com a marca do Pix (`AMOUNT_MISMATCH` ou `DUPLICATE_END_TO_END_ID`) ou do Smart POS (`MISMATCH`, `UNKNOWN_STATE` ou `ORDER_NOT_RECORDED`) e sem resolução. Fora disso, as duas ações dão `422 PAYMENT_INTENT_NOT_HELD`.
- **Tabela e migração:** `payments.held_intent_resolution`, *append-only*, `intent_id` único (uma resolução por intenção; a corrida perde no índice e vira `409 PAYMENT_INTENT_ALREADY_RESOLVED`). Colunas: `action` (`CONFIRMED` | `CLOSED`), `hold_reason`, `reconciliation_run_id`, `reconciliation_item_id` (na confirmação, o item da prova; no encerramento, o da transação que carrega dinheiro sem dono, se houver), `reason` (3 a 500), `resolved_by`, `approved_by`, `resolved_at`. Migração aditiva `payments/V2026_12_03_1200__create_held_intent_resolutions.sql`.
- **`held` derivado:** `held` (cobrança Pix; `IntentTerminalOrder.held` e `TerminalOperation.heldReason`, lidos pelo `billing`) cai só com a resolução `CONFIRMED`, ou `CLOSED` sem item de dinheiro sem dono. Na cobrança Pix, `held` vale para a `PENDING` e para todo `FAILED` com divergência que segura e sem resolução limpa. O `CLOSED` com a transação que carrega dinheiro continua `held = true` com a intenção `FAILED`: é o aviso "o dinheiro pode ter saído, um novo pedido só depois de conferir"; não segura o acerto. A verificação automática continua não pegando a intenção segura.
- **Prova só de execução `PROVIDER`:** o extrato CSV (`STATEMENT`) nunca prova dinheiro; provedor sem `TransactionSource` não resolve intenção segura até a E09/E10.
- **Confirmação** (`{reconciliationItemId, reason}`): o item é de execução `PROVIDER`, do provedor da intenção, e satisfaz `paysIntent(item, intent)`: nossa referência igual à da intenção (Pix: `txid`; Smart POS: `external_reference`), valor igual (igualdade de `Money`), tipo da transação certo (`PIX` ou `CARD`) e a `providerReference` não paga outra intenção. Item inexistente: `400 HELD_INTENT_UNKNOWN_RECONCILIATION_ITEM`; não casa: `422 HELD_INTENT_PROOF_MISMATCH`, sem gravar. Efeito: `markSucceeded` com o valor da intenção; `succeededAt` = no Pix, o `providerOccurredAt` do item limitado a `[createdAt, agora]`; no Smart POS, o `approvedAt` da consulta ao adquirente; `PaymentSucceeded` pelo outbox na mesma transação.
- **Encerramento** (`{reconciliationRunId, reason}`): execução `PROVIDER`, do provedor da intenção, com `windowStart <= createdAt` e `expiresAt + max(edge-tolerance, expiry-grace do modo) < windowEnd`. É o complemento exato da confirmação: recusa (`422 HELD_INTENT_PROOF_MISMATCH`) se algum item da execução satisfaz `paysIntent`. A transação com a nossa referência e outro valor, que não paga outra intenção, é o dinheiro sem dono: não impede o encerramento, e o item dela vai à resolução. No Pix `AMOUNT_MISMATCH`, a execução tem de trazer a transação de cada `endToEndId` observado pelas divergências da intenção (senão `422`, porque a listagem do provedor está incompleta). Efeito: `markFailed` com `HELD_INTENT_CLOSED` e `PaymentFailed`. Execução inexistente: `400 HELD_INTENT_UNKNOWN_RECONCILIATION_RUN`.
- **Smart POS, consulta nova ao adquirente** (antes da escrita, depois do `403`): com a order gravada, `TerminalProvider.operation(order)`; sem ela (`ORDER_NOT_RECORDED`), `operationsByReference(external_reference)`. Confirmar exige exatamente uma order que casa (nosso terminal, nossa referência, valor da intenção) com pagamento aprovado cujo id é a `providerReference` do item. Encerrar exige toda order achada final (cancelada, expirada ou recusada) sem pagamento aprovado não devolvido; order pendente, aprovada, reembolsada ou resposta ininteligível: `422 HELD_INTENT_ORDER_NOT_FINAL`; busca sem order nenhuma prova; falha de transporte: `502 HELD_INTENT_CONSULTATION_FAILED` (guardado 24 h pela `Idempotency-Key`; repetir exige chave nova); campo com cara de PAN na resposta: `422` sem eco. O encerramento não grava `CANCEL_TERMINAL_OPERATION`: o operador cancela a order no terminal e tenta de novo.
- **Concorrência:** a intenção é lida `FOR UPDATE`; `409 CONCURRENT_UPDATE` em `40P01`/`55P03`; `409 PAYMENT_INTENT_ALREADY_RESOLVED` se outra resolução ganhou ou o índice único (do `endToEndId` ou de `card_transaction`) perdeu a corrida; `422 PAYMENT_INTENT_NOT_HELD` se a verificação a levou a final. Nada passa pela regra de divergência de `PaymentConfirmations.confirm`.
- **API** (`HeldIntentsController`): `GET /api/v1/payments/held-intents` (cursor, da mais nova à mais antiga), `POST /api/v1/payments/held-intents/{intentId}/confirmation` e `POST …/{intentId}/closure`, os dois com `Idempotency-Key` obrigatória e `X-Approval-Token` opcional. Também `404 PAYMENT_INTENT_NOT_FOUND`.
- **Trilha:** dois `@Audited` (`payments.held-intent.confirm` e `payments.held-intent.close`) com a entrada `payments.held-intent-resolution`: intenção, ação, motivo da segura, id do item ou da execução e o motivo do operador; nunca a referência do provedor, o `endToEndId` nem o copia-e-cola. A aprovação vai pela marca padrão do `requireOrApproval`.
- **Custos aceitos:**
  - o dinheiro do Pix encerrado fica como item da conciliação até a devolução por fora, com a ciência da E05 (não há devolução integrada sem a intenção `SUCCEEDED`);
  - o `502` da consulta fica guardado pela `Idempotency-Key`;
  - a intenção Smart POS não se encerra enquanto o adquirente mantiver a order não final;
  - a `MISMATCH` com pagamento aprovado de outro valor fica sem caminho até a E31;
  - a fase 1 só confere a presença do `X-Approval-Token` (o `shared` não valida sem consumir): quem só tem `payments.reconciliation.manage` e manda token inválido dispara uma consulta ao adquirente antes do `403`;
  - a intenção `ORDER_NOT_RECORDED` confirmada fica sem `orderId` e sem estorno integrado (`PaymentRefundOrders`): sobra o reembolso manual.

### 2. Nota "ZenyHotelManager - Segurança, autenticação e autorização"

- Permissão sensível nova `payments.heldIntents.resolve`: escopo `ALL`, sugerida ao modelo `MANAGER` (Gerente). O camelCase é porque o `PermissionCode` recusa hífen.
- Ordem de checagem: `payments.reconciliation.manage` (senão `403 PERMISSION_DENIED`); sem a permissão sensível e sem `X-Approval-Token`, `403 APPROVAL_REQUIRED` antes de qualquer leitura de prova ou consulta externa; as recusas de regra antes do consumo do token; por fim `requireOrApproval` da ação `payments.held-intent.confirm` ou `payments.held-intent.close`, sobre `payments.payment-intent:<id>`.
- Em produção (ARCHITECTURE §8.2): se o administrador já editou o modelo Gerente, ele não recebe a permissão nova; quem o editou a concede à mão.

### 3. Nota "ZenyHotelManager - Schemas, migrações e views de relatório"

- Migração `payments/V2026_12_03_1200__create_held_intent_resolutions.sql`, só aditiva: `payments.held_intent_resolution`, *append-only* (registrada em `AppendOnlyTables`). É a maior migração da branch (acima da `payments/V2026_12_03_1000` da E05).

### 4. Nota "ZenyHotelManager - Estado por marco" (subseção M7)

- O M7 passa a ter 33 etapas: a H23 (decisão do orquestrador por delegação do usuário, opção recomendada) dividiu a E29 em cinco, E29 a E33. O gate E12 passa a depender também da E30 a E33.
  - E29: intenções seguras de venda `PENDING` (esta captura).
  - E30: pré-autorizações seguras (inclusive captura ou liberação pendente e a Smart POS vencida que segura valor) e a intenção `SUCCEEDED` sem pagamento no `billing` (D11 da E05).
  - E31: divergências gravadas desde a E01 ligadas ao item da conciliação, com resolução, e as intenções seguras depois de finais (inclui a `MISMATCH` Smart POS com pagamento aprovado de outro valor).
  - E32: pedidos parados (`AWAITING_REFUND` com pedido `FAILED`/`DISMISSED`, `AWAITING_PAYMENT` de cartão com intenção vencida, estorno recusado sem caminho manual).
  - E33: corrida do par terminal+NSU entre tabelas, `UPDATE` do `hold` condicionado, N+1 das listas e `PixChargeView.held` sem valor padrão.
- E29 `#concluida` em 2026-12-03, com dívida (itens abaixo). Estado do marco: 22 `#concluida`, 3 `#bloqueada` (E09 a E11) e 8 `#pendente` (E06, E07, E08, E12, E30, E31, E32, E33).
- Próxima elegível: E30.
- Gate da E29: `./gradlew build` em `9603b1e`, 6511 testes, 0 falhas; `check-api-breaking.sh main` sem mudança incompatível; `osv-scanner` sem problemas.
- Integrada na `main` por merge local no fechamento do décimo sétimo lote; o push é do usuário.

### 5. Dívida e notas para a próxima etapa (na nota de estado ou na do módulo)

- Dívida aberta: o custo do token inválido (consulta ao adquirente antes do `403`); a `ORDER_NOT_RECORDED` confirmada sem estorno integrado; a `MISMATCH` Smart POS com pagamento aprovado de outro valor, que fica para a E31.
- E30 reaproveita o mecanismo (`HeldIntentResolutions`, `held_intent_resolution`, `paysIntent`, `HeldIntentActions` para a consulta fora de transação).
- E31: a lista "`FAILED` com `held`" deve excluir as intenções com resolução (o `FAILED` encerrado com dinheiro sem dono continua `held = true` de propósito).
- O que o testador não atacou: webhook Pix real durante a resolução, corrida no índice de `card_transaction`, a mesma `Idempotency-Key` com corpo diferente, a `api` anterior subindo com a migração.

### 6. Decisões revisáveis do usuário (tomadas pela opção recomendada)

- **H23 (divisão):** E29 com as intenções seguras de venda `PENDING`; E30 a E33 com o resto. Motivo: cerca de onze fatias, acima do teto de 3. Alternativa descartada: dividir por camada (`payments` x `billing`).
- **Encerramento do Pix `AMOUNT_MISMATCH`:** a intenção vira `FAILED` (`HELD_INTENT_CLOSED`) e o dinheiro que chegou com outro valor fica como item da conciliação (ligado em `reconciliation_item_id`, `held = true` como aviso), até a devolução por fora e a ciência da E05. Alternativa: devolução integrada pelo e2e (escopo novo, E31).
- **Prova só pela porta:** o extrato CSV não prova dinheiro; provedor sem `TransactionSource` não resolve intenção segura até a E09/E10. (A revisão de arquitetura apontou como Crítico que a prova aceitasse extrato enviado pelo operador.)
- **Encerramento do Pix exige o e2e observado:** uma execução do PSP que não lista a transação do e2e que a divergência registrou não encerra (Importante I1 da revisão final).
- **Permissão nova em produção:** `payments.heldIntents.resolve` sensível, sugerida ao Gerente; o administrador a concede à mão se editou o modelo.

## Origem

- Projeto: ZenyHotelManager, repositório `/home/caio/repos/ZenyHotelManager`, branch `roadmap/m7-pagamentos-fiscal` (worktree `.worktrees/m7-pagamentos-fiscal`).
- Arquivos: `docs/ARCHITECTURE.md` (§12.2, "Intenção segura de venda (M7 E29)"), `docs/roadmaps/roadmap-m7-pagamentos-fiscal.md` (H23, E29 a E33) e `docs/superpowers/plans/2026-12-03-m7-pagamentos-fiscal-e29.md`.
- Commits: `473daee..9603b1e` e o de fechamento `af94fd8`; gate pós-correção em `9603b1e`.

## Por que registrar

Para o curador integrar o texto nas notas indicadas e para que a E30 e a E31 partam do estado certo da resolução das intenções seguras.

## Limitações e incertezas

- Conteúdo lido por mim da ARCHITECTURE (§12.2 e as frases das linhas ~594 e ~737) e do roadmap (H23, handoff da E29, E30 a E33); não li o plano nem o código. Se divergir, valem a ARCHITECTURE e o código.
- Não havia captura equivalente da E29 na Inbox (conferido pela lista de capturas pendentes). Os arquivos do repositório não foram copiados para o vault.
- O estado do marco (22/3/8) é contagem minha a partir da captura da E05 (21 concluídas) mais a E29 e das etapas listadas no roadmap.

## Possíveis conexões

[[ZenyHotelManager]], [[ZenyHotelManager - Estado por marco]], [[ZenyHotelManager - Módulo billing (caixa, pagamentos, caução e encerramento)]], [[ZenyHotelManager - Schemas, migrações e views de relatório]], [[ZenyHotelManager - Segurança, autenticação e autorização]]
