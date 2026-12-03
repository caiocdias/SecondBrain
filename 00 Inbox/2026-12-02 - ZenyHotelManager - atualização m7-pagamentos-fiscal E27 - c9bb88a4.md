---
type: capture
status: inbox
created: 2026-12-02
capture_id: c9bb88a4-4ed5-47b9-b445-b86a9bd26c58
---
# ZenyHotelManager - atualização m7-pagamentos-fiscal E27

## Contexto

Fechamento da E27 do M7 ("Caução no check-in e no check-out, e caução Pix", módulos `frontdesk` e `billing`), `#concluida` em 2026-12-02. Complementa [[2026-12-01 - ZenyHotelManager - atualização m7-pagamentos-fiscal E04 - bba6ffb5]] (caução integrada na conta, da qual a E27 depende; capture_id `bba6ffb5-c887-4211-933a-57cfce417288`). Não repete o que ela diz.

## Conteúdo capturado

Texto extraído do bloco "Evidências e handoff" da E27 em `docs/roadmaps/roadmap-m7-pagamentos-fiscal.md` e da subseção "Caução na recepção (M7 E27)" da `docs/ARCHITECTURE.md` (§12.2, com o que ela cita na §7), lidos na `main`.

### 1. Nota "ZenyHotelManager - Hospedagem e recepção", complementa (seção nova "Caução na recepção (M7 E27)")

- **Caução no check-in (D1).** `POST /reservations/{id}/check-in` e o walk-in ganham `deposit` opcional: `{method: CARD | PIX, amount, card?: {mode: TEF | SMART_POS, terminal?}, expiresInMinutes?}`. `card` obrigatório no cartão e proibido no Pix; `terminal` obrigatório no Smart POS e proibido no TEF (`@NoCardNumber`); `expiresInMinutes` de 1 a 60 (Pix: padrão 30). `deposit` junto com a caução manual `preAuthorization` no mesmo pedido: `400 VALIDATION_FAILED` em `deposit`.
  - Cartão (TEF ou Smart POS): pela pré-autorização integrada da E04 (`BillingApi.requestCardAuthorization`, sem turno). Pix: pelo pedido de recebimento Pix comum da E15 (`BillingApi.requestPixDeposit`), que exige turno aberto; sem turno, `422 CASHIER_SHIFT_REQUIRED` e o check-in inteiro é desfeito.
  - Com `deposit`, o check-in exige também `billing.payments.receive` (`403` antes de qualquer escrita).
  - O envio (order Smart POS, cobrança Pix) é do controller, depois da transação. A resposta traz só ids: `deposit: {method, folioId, cardAuthorizationRequestId?, receiptRequestId?}`; o cliente lê o recurso do `billing`.
- **Acerto da caução (D2), passo explícito antes do check-out.** `POST /api/v1/reservations/{id}/deposit-settlement` (`settleStayDeposit`, `@Idempotent`, corpo opcional `{lateCheckOutFee?}`; permissões `frontdesk.stays.checkout` e `billing.payments.receive`). O check-out segue de transação única (§6.1); não espera nem encadeia captura assíncrona. Numa transação, o acerto: lança as cobranças da noite da chegada e o late; captura das cauções por cartão só o saldo devido de cada conta, limitado ao ainda pré-autorizado; libera a sobra (Smart POS pelo servidor; TEF só listada, liberada no terminal pelo cliente); devolve `refundSuggestions` do excedente Pix e `remaining` com o crédito que elas não cobrem. Rota real é `/reservations/{id}` (o `StaysController` é mapeado em `/reservations`).
  - Com caução a capturar ou ainda `PENDING`, o turno de quem acerta é travado antes de qualquer lançamento (turno nunca depois da conta); sem turno, `409` mesmo assim (custo (h) da ARCHITECTURE).
- **`409 DEPOSIT_SETTLEMENT_IN_PROGRESS`** (com `cardAuthorizationRequestIds`, `receiptRequestIds`, `refundRequestIds`; o `frontdesk` desfaz tudo, inclusive os lançamentos): caução `PENDING`; captura com cobrança pendente ou recebimento "a alocar"; liberação Smart POS pedida e não concluída (inclusive com envio `FAILED`/`DISMISSED`); todo pedido de recebimento da conta, de qualquer forma (caução Pix e também recebimento comum por cartão, que cobraria em dobro), pendente ou "a alocar"; pedido de reembolso `AWAITING_REFUND` ou `UNALLOCATED`.
- **Captura que não se completa (D3).** O acerto só enfileira: captura recusada, vencida ou segura deixa o pedido `AWAITING_PAYMENT` com o `chargeStatus` do motivo, e o check-out segue recusado por `409 FOLIO_BALANCE_NOT_ZERO` ou `409 FOLIO_HAS_ACTIVE_PRE_AUTHORIZATION`. Captura em estado final não segura o acerto; repetir recalcula. Caminho do operador: receber o saldo por outro meio ou liberar a caução.
- **Caução Pix e devolução (D5/C1).** A caução Pix é recebimento Pix comum na conta. Na conta credora, `refundSuggestions` traz, de cada recebimento Pix integrado (intenção fora do `MANUAL`), do mais antigo ao mais novo, o menor entre o excesso restante e o reembolsável. O acerto não pede reembolso: o cliente pede cada sugestão por `POST /folios/{folioId}/refund-requests` (E17), com aprovação, limite, trilha e envio. Até a devolução confirmada, o check-out é recusado pelo saldo e o acerto pelo reembolso em andamento.
- **Late com chave (D4).** Acerto e check-out lançam o late com a chave `frontdesk:late-check-out:<reservationId>` (`NewPosting.sourceReference`), por um só componente (`CheckOutPostings`). Vale sobre o que resta do lançamento da chave (`BillingApi.lateCheckOutRemaining`): sem lançamento, lança; resta o mesmo valor do `lateCheckOutFee`, nada novo e a política não é reconferida; outro valor, `409 LATE_CHECK_OUT_ALREADY_POSTED` com `postedFee` e nada muda (também quando um acerto concorrente lançou outro valor entre a leitura e o lançamento). Depois de estornado, um late de outro valor só entra pelo `billing`.
- **Custos aceitos.** O acerto é passo explícito do cliente e as devoluções Pix são pedidas por ele; o hóspede que desiste do check-out fica com o late e as cobranças da noite lançados (o operador estorna); a caução TEF é liberada no terminal pelo cliente; o desfazer check-in não libera nem estorna a caução integrada ou o Pix pedidos no check-in; o extrato da conta segue só com as cauções manuais; ordem das travas reserva → turno → conta → UH no check-in com Pix e no acerto. Alternativas descartadas: check-out assíncrono (`202` e listener), check-out que espera a captura, calcular o devido sem lançar, cálculo no `frontdesk` sobre operações finas, e reembolso automático dentro do acerto.

### 2. Nota "ZenyHotelManager - Módulo billing (caixa, pagamentos, caução e encerramento)", complementa

- `FolioDepositSettlementRules` (puro, `billing/domain`) e `FolioDepositSettlementService` no `billing`. `BillingApi.settleFolioDeposits` trava a conta (serializa dois acertos) e decide o dinheiro; o cálculo é uma operação por conta, na ordem do `balanceOf`. `@Audited` no acerto, ação `billing.folio.deposit-settlement`.
- Novas operações da `BillingApi`: `requestCardAuthorization`, `requestPixDeposit` (recusa validade fora de 1 a 60 min), `sendDeposit`, `sendFolioDepositSettlement`, `lateCheckOutRemaining`, e as variantes `…Authorized` (sem permissão na `BillingApi`; a permissão fica no controller do `frontdesk`). Nenhuma aresta nova entre módulos (`frontdesk` → `billing` já existia).
- A liberação Smart POS com envio `FAILED`/`DISMISSED` segura o acerto e o encerramento da conta (D7b da E04) até `retry` ou conciliação (E05).
- Nenhuma migração na etapa; a maior da branch segue `billing/V2026_12_01_1600`.

### 3. Nota "ZenyHotelManager - Estado por marco", complementa (subseção M7)

- E27 `#concluida` em 2026-12-02, 14º lote do M7 (cadeia automática, uma etapa). Revisão de arquitetura bloqueada na rodada 0 com 1 Crítico (C1: devolução Pix automática no acerto não funciona, pois o token de aprovação vale para um recebimento e um valor, §8.2), corrigido; 8 Importantes e 7 Menores aplicados. Revisão final aprovada com ressalvas: 0 Crítico, 1 Importante corrigido (I1: recebimento por cartão comum pendente não segurava o acerto, cobrança em dobro; `c70fe8b`) e 9 Menores (M6 e M9 só registrados).
- Gate `./gradlew build` verde em `e2b9678`: 6331 testes, 0 falhas; `check-api-breaking.sh main` sem `ERR` em `/api/v1`; `osv-scanner` sem issues (504 pacotes); sem migração.
- Integrada na `main` por merge local `28e69a9`; push pendente do usuário (21 commits à frente de `origin/main`).
- M7: 28 etapas, 19 `#concluida` (com a E27), 3 `#bloqueada` (E09 a E11) e 6 `#pendente` (E28, E05, E06, E07, E08, E12). Próxima elegível: E28 (renovação da caução no fechamento do dia).
- Decisões tomadas pela opção recomendada e revisáveis: D1 (caução no check-in exige também `billing.payments.receive`; Pix de 1 a 60 min com turno aberto), D2 (acerto como passo explícito antes do check-out), D4 (late com chave), D5/C1 (o acerto só sugere devoluções Pix). Decisão de arquitetura em aberto, não tomada: devolução Pix automática no acerto, que exigiria um token de aprovação válido para vários reembolsos (mudaria a ARCHITECTURE §8.2).
- Notas para E28: a caução integrada da recepção é a mesma da E04 (`billing.card_authorization_request`); o acerto não renova nada. Para E05: pré-autorizações `PENDING` seguras e pedidos de recebimento ou reembolso "a alocar" seguram o acerto.
- Testes: testador de etapa com 8 ataques e as duas listas-guarda, sem defeito; não atacou acerto × `card-result` da caução, acerto × pagamento (depois achado pela revisão, I1), walk-in com PAN em `deposit.card.terminal` pela API (coberto pela guarda de arquitetura) nem a trilha `frontdesk.stay` com `depositMethod`.

### 4. Aviso ao front desktop

Contrato novo em `api/openapi.yaml`, sem breaking change: `deposit` no check-in e no walk-in; `POST /reservations/{id}/deposit-settlement` (com `refundSuggestions` e `remaining`); `409 DEPOSIT_SETTLEMENT_IN_PROGRESS` e `409 LATE_CHECK_OUT_ALREADY_POSTED`. O fluxo de saída passa a ser acerto da caução e, depois, check-out; as devoluções Pix sugeridas são pedidas no `refund-requests` da E17.

## Origem

- Projeto: ZenyHotelManager, repositório `/home/caio/repos/ZenyHotelManager`, branch `main` (etapa executada na `roadmap/m7-pagamentos-fiscal`).
- Arquivos: `docs/roadmaps/roadmap-m7-pagamentos-fiscal.md` (seção E27, linhas ~1605 a 1676) e `docs/ARCHITECTURE.md` (§12.2, subseção "Caução na recepção (M7 E27)", a partir da linha ~713).
- Commits da etapa: `45e2058..e2b9678` mais o de fechamento; merge `28e69a9` na `main`. Plano: `docs/superpowers/plans/2026-12-01-m7-pagamentos-fiscal-e27.md`.

## Por que registrar

Para o curador integrar nas notas indicadas e para que a E28, a E05 e o front desktop partam do estado certo da caução na recepção.

## Limitações e incertezas

- Texto condensado do roadmap e da ARCHITECTURE da `main`; não li código, testes nem o contrato. Se a implementação divergir, valem a ARCHITECTURE e o código da `main`.
- A contagem de etapas do M7 (item 3) foi corrigida pelo orquestrador depois de uma divergência no pedido original; conferir no índice do roadmap.
- Os arquivos do repositório não foram copiados para o vault.

## Possíveis conexões

[[ZenyHotelManager]], [[ZenyHotelManager - Estado por marco]], [[ZenyHotelManager - Hospedagem e recepção]], [[ZenyHotelManager - Módulo billing (caixa, pagamentos, caução e encerramento)]]
