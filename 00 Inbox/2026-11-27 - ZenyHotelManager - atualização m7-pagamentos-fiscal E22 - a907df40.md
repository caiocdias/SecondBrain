---
type: capture
status: inbox
created: 2026-11-27
capture_id: a907df40-a208-48e8-a7a7-ffe74ae22120
---
# ZenyHotelManager - atualização m7-pagamentos-fiscal E22

## Contexto

Resumo do agente: fechamento da E22 do M7 ("Smart POS: webhook do terminal e recebimento na conta", módulos `payments` e `billing`), `#concluida` em 2026-11-27, quinto lote do M7, na branch `roadmap/m7-pagamentos-fiscal` (commit de fechamento `7fc7486`, "Fecha a E22 do M7: Smart POS na conta e webhook do terminal concluídos"). O lote é integrado na `main` por merge local no fim do lote, depois desta captura (o SHA do merge o orquestrador informa no relatório final; esta captura não o traz); o push é do usuário. Até esse merge, a E22 só existe na branch.

Esta captura traz o texto novo ou alterado de cada nota afetada e diz se substitui ou complementa. **Complementa** `2026-11-27 ... atualização m7-pagamentos-fiscal E18 - 3f456463` (capture_id `3f456463-b8a5-4cda-bf64-666798a87963`), que por sua vez complementa `09d7faca`. **Substitui**, na captura da E18:

- a "próxima elegível" (era a E22; agora é a **E20**);
- o custo aceito (g) da E18 (zona de hold do `UNKNOWN_STATE` que podia ser pulada) e a descrição da zona (agora a partir de `fim − 2 × 30 min`);
- o custo aceito (d) da E18 (pedido esgotado com a busca ambígua deixava a intenção sem fim; agora segura com `ORDER_NOT_RECORDED`);
- a frase "o `billing.CardMode` ainda não tem `SMART_POS`" (agora tem).

Substitui também, na nota do `billing`, o item (e) dos custos da E03 ("o modo do pedido ainda sem venda é sempre `TEF`"): deixou de valer.

## Conteúdo capturado

### 1. `ZenyHotelManager - Módulo billing (caixa, pagamentos, caução e encerramento)`: seções novas "Webhook do terminal e terminais Smart POS (M7 E22)" e "Smart POS na conta (M7 E22)" (complementam "Cartão Smart POS (M7 E18)"); ajustes na "Cartão TEF (M7 E03)"

Fonte: ARCHITECTURE §12.2 (lida: as subseções "Cartão TEF (M7 E03)", "Cartão Smart POS (M7 E18)", "Webhook do terminal e terminais Smart POS (M7 E22)" e "Smart POS na conta (M7 E22)") e o handoff da E22 no roadmap.

#### Webhook do terminal (`payments`)

- **Endpoint (D1).** `POST /api/v1/payments/webhooks/{code}/terminal` (`receiveTerminalWebhook`), no **mesmo realm `payments-webhook`** e com o **mesmo segredo** do webhook do Pix (`paymentsWebhookToken`): `401` sem segredo válido, `403` com o segredo de outro provedor, pela mesma conferência do Pix (função comum `requireWebhookOwner`). Sem efeito nos dois casos.
- **Corpo só aviso.** `{"type":…,"action":…,"data":{"id":"ORD…"}}`; só o `data.id` é lido, como texto estrito (`StrictJsonString`, `^[A-Za-z0-9]{1,40}$`; número, booleano, objeto ou lista é `400`). Id fora do formato de order (`^ORD[0-9A-Z]{1,32}$`) é ignorado; `data` ou `data.id` ausente ou nulo é ignorado com `204` (para o provedor não desativar o webhook, como o item Pix sem `txid`). Limite de 16 KiB (`413`) é o do `PixWebhookBodyLimit`, que vale para os dois controllers do realm. O corpo nunca vai a log nem trilha.
- **Só um gatilho.** `TerminalWebhooks.receive` (sem transação) confere a credencial, marca numa transação própria a verificação das intenções do provedor cujo pedido gravou a order (`TerminalOperationStore.markRequested`) e, depois que ela retorna, despacha cada intenção marcada ao executor `paymentsPixChecksExecutor` com um **conjunto em voo próprio** (aviso repetido enquanto a verificação está na fila ou no ar não enfileira outra). Executor cheio: a intenção fica marcada e o job `payments-terminal-checks` a atende. Só a consulta da order (`TerminalOperationChecks`) confirma; o aviso de operação já confirmada dentro da janela consulta de novo e nada confirma outra vez.
- **Custo aceito.** `markRequested` casa só pelo `remote_ref` gravado: o aviso de uma order cuja resposta de criação se perdeu é ignorado com `204`; quem a acha é a conciliação do pedido (E14) pela busca por referência.
- **Terminais para o cliente (D5).** `PaymentsApi.cardTerminals()` lista os apelidos de `zeny.payments.smart-pos.terminals` (`CardTerminalView(terminal)`, nunca o id remoto), vazia sem provedor de cartão escolhido ou sem conexão. O `billing` a serve em **`GET /api/v1/card-terminals`** (`listCardTerminals`, permissão `billing.payments.receive`, `CardTerminalsController` próprio): lista de objetos `CardTerminalResponse { terminal }` (objeto para poder crescer, como a lista de impressoras), só dos terminais Smart POS (os do TEF não são cadastrados), vazia sem provedor com conexão. *Alternativa descartada:* servir no `payments.web` com permissão nova de `payments` (daria à recepção uma permissão a mais).

#### Resíduos da E18 corrigidos na verificação (substituem os custos (d) e (g) da E18)

- **Zona do `UNKNOWN_STATE` numa intenção concluída:** a intenção vencida ou confirmada fica segura quando uma consulta cai nos últimos 60 min (`fim − 2 × 30 min`) da `late-notice-window` do vencimento ou da confirmação, não mais só nos últimos 30; com o job rodando, pelo menos uma consulta cai na zona, mesmo com a cadência atrasada pelo próprio job. *Custo aceito, novo:* só o job parado nesses 60 min deixa a intenção ser largada sem ficar segura (só com os avisos de log anteriores).
- **Pedido esgotado com busca ambígua:** pedido marcado `FAILED` ou `DISMISSED` cuja busca acha duas orders, ou uma que não casa, agora também segura a intenção com `ORDER_NOT_RECORDED` (antes `StillPending` sem fim). Os outros casos (conciliação tomada por outra execução, sem prova, provedor sem conexão) seguem esperando a verificação seguinte; a busca que não se entende segue a regra da resposta desconhecida (segura só depois da validade mais a janela).

#### Smart POS na conta (`billing`)

- **Pedido de recebimento (D3).** `POST /folios/{folioId}/receipt-requests` com `CREDIT_CARD`/`DEBIT_CARD` e `card: {mode: SMART_POS, terminal}` (`billing.CardMode.SMART_POS`). `terminal` (`@NoCardNumber`, `^[A-Z0-9_-]{1,32}$`) é obrigatório no `SMART_POS` e proibido no `TEF`: `400 VALIDATION_FAILED` em `card.terminal`, antes de qualquer trava. `ReceiptRequestService.request` repassa modo e apelido a `PaymentsApi.startCardIntent`: `422 PAYMENT_CARD_PROVIDER_NOT_CONFIGURED` sobe como está; **`400 CARD_TERMINAL_UNKNOWN`** sobe com o campo do corpo, **`card.terminal`**; nada gravado nos recusados. (Decisão: `400`, não `422`, pela regra "Erros" da §7: referência inexistente no corpo; alternativa descartada: `422` como exceção nova.) Depois que a transação retorna, `ReceiptRequestCharges.send` envia a order (`sendTerminalOperation`) do pedido cuja intenção tem operação de terminal, com o tratamento do Pix: nenhuma exceção escapa e a resposta sai `201` com o pedido relido (`card.requestStatus = PENDING` se o envio falhou; o job da E14 envia depois), sem `500` guardado pela `Idempotency-Key`.
- **`card-result` só do TEF.** Num pedido cuja intenção tem operação de terminal, `POST …/card-result` é **`409 RECEIPT_REQUEST_NOT_TEF`**, sem chamar o `payments` (cliente: não confirmar e escalar; consta no contrato de duas fases do TEF).
- **Leitura (D4).** `CardResponse` ganha:
  - `chargeStatus` (`ReceiptChargeStatus`, `x-extensible-enum`, como no Pix): a situação da intenção, **também no TEF**, para a recepção saber se espera ou abre outro pedido. Recusa (`SMART_POS_DECLINED`), cancelamento ou vencimento no terminal deixam o pedido `AWAITING_PAYMENT` (regra da E15);
  - no Smart POS, `mode = SMART_POS`, `terminalId` = o apelido (já antes da venda, pela `terminalOperation`), `acquirer` = o código do provedor depois da venda e **`verification = PROVIDER_CONFIRMED`** (valor novo do `x-extensible-enum`: confirmado pela consulta ao adquirente; a E05 acrescenta o conferido do TEF);
  - **só na leitura do pedido de recebimento** (nulos no `PaymentResponse`, que compartilha o `CardResponse`, e no TEF): `requestStatus` (situação do envio da order, `ReceiptChargeSending`, o nome do Pix) e `held` (a intenção segura), com o sentido por combinação com `chargeStatus`: `PENDING` + `held` → não cobrar de novo, esperar a conciliação; `EXPIRED`/`FAILED` + `held` → o dinheiro pode ter saído, novo pedido só depois de conferir; `SUCCEEDED` + `held` → o pagamento vale e a conciliação confere o que o adquirente mostrou depois;
  - no pagamento, `chargeStatus` é sempre `SUCCEEDED` (a venda `RECORDED` confirmou a intenção).
- **Registro na conta.** Continua pelo `PaymentSucceededListener` (H4), disparado pelo webhook do terminal ou pelo job, **uma única vez** (trava da intenção e índice da venda por pagamento do provedor): webhook e polling simultâneos dão um pagamento e um `PaymentSucceeded`. Referências da venda `RECORDED` (autorização, bandeira, 4 últimos; NSU nulo).
- **Custos aceitos (E22).** (a) N+1: a leitura de um pedido de cartão faz três chamadas ao `payments` (intenção, operação de terminal, transações de cartão), por linha nas listas de pedidos; a lista de pagamentos segue com uma; fica para a E05. (b) O aviso de order cuja resposta de criação se perdeu é ignorado com `204`. (c) O executor de verificações é dividido com o Pix (seção 2). (d) `chargeStatus = SUCCEEDED` fixo no pagamento registrado (rever na E19 se o estorno criar estado depois de `SUCCEEDED`).
- **Item (e) dos custos da E03 deixa de valer:** o modo do pedido ainda sem venda sai da operação de terminal (`SMART_POS` se a intenção tem uma, senão `TEF`), sem coluna nova no `billing`.
- **Na "Cartão TEF (M7 E03)":** o `card` do pedido e do pagamento passa a trazer `chargeStatus` também no TEF; o `409 RECEIPT_REQUEST_NOT_TEF` entra no contrato de duas fases; o contrato de duas fases e o `refundSupport` do TEF não mudam. O trecho "o `billing.CardMode` ainda não tem `SMART_POS`" da captura da E18 deixou de valer.

### 2. `ZenyHotelManager - Eventos e jobs`: complementa (ARCHITECTURE §13)

Texto novo (parágrafo antes da tabela de jobs): os webhooks dos provedores de pagamento (Pix, M7 E02, e terminal, M7 E22) disparam as verificações no executor `paymentsPixChecksExecutor` (`defaultCandidate = false`, 2 threads, fila de 50), **compartilhado pelos dois**; o que não couber fica marcado para os jobs `payments-pix-checks` e `payments-terminal-checks`. Cada webhook tem o seu conjunto em voo. *Custo aceito:* uma rajada de avisos do terminal empurra o Pix para o job, e o inverso. A linha de `payments-terminal-checks` (captura da E18) não muda.

### 3. `ZenyHotelManager - Convenções de API` e `ZenyHotelManager - Segurança, autenticação e autorização`: complementam

- Segundo endpoint no realm `payments-webhook`: `POST /api/v1/payments/webhooks/{code}/terminal`, com o mesmo segredo por provedor (`paymentsWebhookToken`, hash), os mesmos `401`/`403` e o mesmo limite de 16 KiB / `413` do webhook Pix. **Sem exceção nova no `ApiSecurityTest`**: ele só ganhou o controller novo no conjunto do mesmo realm.
- Convenções: `400 CARD_TERMINAL_UNKNOWN` (e não `422`, regra da §7, referência inexistente no corpo, campo `card.terminal`); `409 RECEIPT_REQUEST_NOT_TEF`; `x-extensible-enum` em `ReceiptChargeStatus` e `ReceiptChargeSending` e valor novo `PROVIDER_CONFIRMED` na verificação do cartão; a guarda de PAN do contrato aceita a chave `cardterminalresponse` (lista fechada do `PaymentsApiTest`).

### 4. `ZenyHotelManager - Estado por marco` e hub `ZenyHotelManager` (seção Estado): complementam a linha do M7 e **substituem** a "próxima elegível" da captura da E18

- **M7 (pagamentos integrados e fiscal), 22 etapas.**
  - **`#concluida`:** E13, E01, E14, E02, E15, E16, E17, E21, E03, E18 e **E22** (E22 em 2026-11-27, no quinto lote; só na branch `roadmap/m7-pagamentos-fiscal` até o merge do fim do lote, que acontece depois desta captura).
  - **Próxima elegível: E20** (token de cartão para garantia; depende da E03).
  - **`#pendente`:** E20, E19 (depende de E03, E18 e E22), E04, E05, E06, E07, E08 e E12.
  - **`#bloqueada`:** E09, E10 e E11, pela Q-05 (a E10 tem também a Q-13 e depende da E22; a E11, as Q-02 e Q-03).
- **Gate da E22:** `./gradlew build` no `662c4f1`: BUILD SUCCESSFUL in 29m 14s, 5679 testes, 0 falhas (no `6f9f1c2`: 26m 18s, 5672). `check-api-breaking.sh` sem `ERR`. `check_test_integrity.py --base 0b356a0` sem apontamento. `osv-scanner` 2.7.1 (`-L` nos dois lockfiles): 431 + 74 pacotes, 0 Critical, 0 High, 2 Medium e 3 Low, anteriores ao M7 (H8 b), lockfiles sem mudança.
- **Revisões da E22.** Plano (2 fatias) aprovado com notas na rodada 1 (`revisor-arquitetura`, opus); a rodada 0 bloqueou com 4 Importantes de contrato, corrigidos pelas opções recomendadas (`chargeStatus` na leitura; `held` com o sentido por combinação; `/card-terminals` em controller próprio com lista de objetos; `400` no lugar de `422`). Fatias (`revisor-seguranca`, opus): Task 1 e Task 2 aprovadas na primeira (Task 2 com o ajuste do testador, julgado justificado). Revisão final (`0b356a0..6f9f1c2`, opus): aprovada com ressalvas, 0 Crítico, 0 Importante; o Menor que contradizia a §12.2 do TEF foi corrigido antes do merge. Testador de etapa: 7 testes, nenhum defeito de produção. Re-revisão escopada (`6f9f1c2..662c4f1`): aprovada com ressalvas, Menores só de teste.
- **Commits** (`0b356a0..662c4f1` e o de fechamento `7fc7486`; plano antes, em `0896e6d..0b356a0`): Task 1 `bf89ace`, `bd084ae`, `cb0202b`, `4ec07af`; Task 2 `bc63877`, `51fc2b8`, `ae55ab1`, `6f9f1c2`; fim da etapa `24b5fed`, `467086a`, `662c4f1`.
- **Testes que provam os critérios** (do handoff): `SmartPosReceiptWebhookTest`, `SmartPosReceiptPollingTest`, `SmartPosReceiptGapsTest` (resultado por webhook e por polling, um pagamento no turno da H4); `SmartPosConfirmationConcurrencyTest`, `TerminalWebhookConcurrencyTest` (um pagamento e um `PaymentSucceeded`); `TerminalWebhookAttackTest`, `TerminalWebhookTest`, `TerminalWebhooksDispatchTest`, `TerminalWebhooksOrderingTest`, `ApiSecurityTest` (`401`, `403`, sem efeito); `SmartPosReceiptRequestTest`, `CardTerminalsApiTest` (pedido, leitura, `card-result`).

### 5. Notas para as próximas etapas (do handoff; dão conteúdo às notas de estado e do `billing`)

- **E19 (obrigatória):** a descrição de `chargeStatus`/`held` no contrato precisa dizer que, no Smart POS, até a E19 cancelar a order vencida, `EXPIRED` sem `held` não autoriza cobrar de novo sem conferir o terminal (revisão final da E22); cancelar a order no vencimento; o estorno faz o `refundSupport` do Smart POS virar `SUPPORTED`; rever o `chargeStatus = SUCCEEDED` fixo do pagamento.
- **E05:** as intenções seguras (`MISMATCH`, `UNKNOWN_STATE`, `ORDER_NOT_RECORDED`); condicionar o `UPDATE` do `hold` ao pedido esgotado (`TerminalOperationPersistence.hold`), para fechar a janela entre a releitura e a trava; o N+1 das listas; `PROVIDER_CONFIRMED` × `UNVERIFIED` × conferido.
- **E10:** o esquema de autenticação e o formato reais do webhook do adquirente (o Mercado Pago assina por cabeçalho); o `data.id` com cara de PAN dá `400` (o provedor pode desativar o webhook).
- `cardOf` dá `500` se a intenção de um pedido sumir (ela nunca é apagada; mesmo padrão do `RefundRequestService`).
- **Lacunas de teste que ficaram:** o aviso repetido de intenção confirmada pelo webhook contando consultas; o pedido pendente cuja busca acha uma order que não casa; o `retry` por SQL com atraso de 1,2 s no `TerminalOperationExpiryTest`; o `withClue` do `PaymentsApiTest`; e as herdadas da E18 (apelido repontado, atomicidade da criação, isolamento do `checkDue`).

### 6. Decisões da etapa (revisáveis, tomadas pelas opções recomendadas)

- **Contrato do cartão na conta:** `chargeStatus` em todo `card` (também no TEF); `requestStatus` e `held` só no pedido de recebimento do Smart POS, com o sentido de `held` por combinação (seção 1).
- **`GET /api/v1/card-terminals` no `billing`** com `billing.payments.receive` (alternativa descartada: no `payments.web` com permissão nova).
- **`400 CARD_TERMINAL_UNKNOWN`** (alternativa descartada: manter `422` como exceção nova à §7).
- **`card-result` só do TEF:** `409 RECEIPT_REQUEST_NOT_TEF` no pedido Smart POS.
- Nenhuma decisão de arquitetura espera o usuário neste ponto; a H17 (divisão da E18) segue como registrada na captura da E18.

## Origem

- Repositório: ZenyHotelManager (`/home/caio/repos/ZenyHotelManager`, worktree `.worktrees/m7-pagamentos-fiscal`), branch `roadmap/m7-pagamentos-fiscal`, commit de fechamento da E22 `7fc7486`; merge do lote na `main` ainda por fazer quando esta captura foi escrita.
- **Lido diretamente pelo escriba nesta sessão:** `docs/roadmaps/roadmap-m7-pagamentos-fiscal.md` (cabeçalho, hipóteses H1 a H17, índice, handoffs da E18 e da E22 e a seção da E22); `docs/ARCHITECTURE.md` §12.2 (as subseções do TEF, do Smart POS da E18, do webhook do terminal e do Smart POS na conta, e as anteriores) e §13 (parágrafo do executor e tabela de jobs); do vault, a captura `3f456463` (formato) e o contrato de agente externo.
- **Vem do handoff e da ARCHITECTURE (não conferido no código):** números de gate, lista de commits, resultados de revisão, nomes de testes e de classes, nomes de propriedades e o comportamento do código.

## Por que registrar

O curador precisa integrar o Smart POS na conta e o webhook do terminal às notas do `billing`/`payments`, de eventos e jobs, de convenções de API e de segurança, e atualizar o estado do M7 (E22 concluída, próxima elegível E20). A E19, a E05, a E04 e a E10 herdam o contrato do cartão (`chargeStatus`, `held`, `PROVIDER_CONFIRMED`), as intenções seguras e o webhook do terminal.

## Limitações e incertezas

- O escriba não reexecutou testes, build nem gates e não leu o código nem os testes; onde o texto aqui divergir do código, vale o código.
- **Não li** o plano da E22 (`docs/superpowers/plans/2026-11-27-m7-pagamentos-fiscal-e22.md`) nem as notas da E10 em `docs/payments/provider-port-matrix.md` (não houve diff do E22 a conferir ali); o que vem deles está citado pelo handoff e pela ARCHITECTURE. Também não li `docs/SPEC.md`.
- Não li as notas atuais de `20 Knowledge/`: o texto das seções 1 a 3 é proposta de integração, e o curador decide onde e como encaixá-lo no estilo de cada nota.
- O SHA do merge do lote na `main` não existe ainda: o orquestrador o informa no relatório final.
- Decisões marcadas como tomadas pela opção recomendada foram delegadas pelo usuário e são revisáveis.
- Nenhum segredo é registrado aqui.

## Possíveis conexões

[[ZenyHotelManager - Estado por marco]], [[ZenyHotelManager]], [[ZenyHotelManager - Módulo billing (caixa, pagamentos, caução e encerramento)]], [[ZenyHotelManager - Eventos e jobs]], [[ZenyHotelManager - Convenções de API]], [[ZenyHotelManager - Segurança, autenticação e autorização]]. Captura relacionada: `2026-11-27 - ZenyHotelManager - atualização m7-pagamentos-fiscal E18 - 3f456463` (capture_id `3f456463-b8a5-4cda-bf64-666798a87963`).
