---
type: capture
status: inbox
created: 2026-12-01
capture_id: bba6ffb5-c887-4211-933a-57cfce417288
---
# ZenyHotelManager - atualização m7-pagamentos-fiscal E04

## Contexto

Fechamento da E04 do M7 ("Caução por cartão integrada na conta", no `billing`), `#concluida` em 2026-12-01. A E04 foi dividida na H21 (ver seção 2). Complementa [[2026-12-01 - ZenyHotelManager - atualização m7-pagamentos-fiscal E26 - cdc24eb2]] (captura e liberação Smart POS, da qual a E04 depende) e [[2026-12-01 - ZenyHotelManager - atualização m7-pagamentos-fiscal E25 - 2208e974]] (estorno TEF). Não repete o que elas dizem.

## Conteúdo capturado

Texto repassado pelo orquestrador (arquivo `brain-material.md` da etapa). Não reli código nem ARCHITECTURE.

### 1. Nota "ZenyHotelManager - Módulo billing (caixa, pagamentos, caução e encerramento)", complementa (seção nova "Caução integrada na conta (M7 E04)")

- Recurso novo `/api/v1/folios/{folioId}/card-authorization-requests` (pedido de caução integrada): tabela `billing.card_authorization_request` (migração `billing/V2026_12_01_1600__create_card_authorization_requests.sql`), imutável (gatilhos + REVOKE UPDATE/DELETE/TRUNCATE do app_role; registrada em `BillingTablesConfiguration.billingAppendOnlyTables`), só liga a conta à pré-autorização do `payments` (`card_authorization_id` único); situação, validade, valores capturado/liberado e dados do cartão são sempre lidos do `payments` (nunca espelhados). Finalidade `billing.folio-pre-authorization`.
- Endpoints:
  - `POST` (pede; `billing.payments.receive`, `Idempotency-Key`, conta aberta, sem turno; corpo `amount`, `card {mode TEF|SMART_POS, terminal?}`, `expiresInMinutes?` 1-60; Smart POS enviado ao terminal depois da transação).
  - `GET` lista paginada por cursor e `GET {id}` (`billing.folios.read`; outra conta -> `404 CARD_AUTHORIZATION_REQUEST_NOT_FOUND`).
  - `POST {id}/card-result` e `POST {id}/release-result` (reportes TEF em duas fases, H14 a; Smart POS -> `409 CARD_AUTHORIZATION_REQUEST_NOT_TEF`).
  - `POST {id}/capture` (turno aberto, conta aberta; cria a intenção de captura pelo `startCardCapture` com a finalidade `billing.folio-capture` e um pedido de recebimento `CREDIT_CARD`; o capturado é registrado pelo `PaymentSucceededListener` no turno da H4 ou "a alocar"; o TEF reporta a captura no `card-result` do pedido de recebimento).
  - `POST {id}/release` (Smart POS; TEF -> `422 CARD_AUTHORIZATION_MODE_NOT_SUPPORTED`).
  - A resposta nunca traz o id da pré-autorização do `payments`, a referência idempotente nem o id da order.
- Pedido de recebimento: o modo do cartão e o `409 RECEIPT_REQUEST_NOT_TEF` passaram a sair da intenção (provedor `TEF` ou não), não da existência de operação de terminal; `ReceiptRequestCharges.send` só envia com operação de terminal; no pedido de captura Smart POS, `card.requestStatus`/`held` vêm nulos (o envio e a retenção aparecem no pedido de caução). O pagamento capturado não leva `preAuthorizationId` (que é só da caução manual).
- Encerramento da conta (`closeFolio`, componente `ActiveCardAuthorizationRequests`): além das cauções manuais, recusa com o mesmo `409 FOLIO_HAS_ACTIVE_PRE_AUTHORIZATION` e a propriedade aditiva `cardAuthorizationRequestIds` (só quando há) a conta com caução integrada `PENDING` (qualquer janela), `AUTHORIZED`, ou, no Smart POS, vencida pela validade sem liberação pedida (a order ainda reserva o valor). No TEF a vencida segue sem bloquear (regra do M3).
- Reembolso do capturado: sem código novo. TEF capturado -> pedido de reembolso integrado da E25 (aprovação; a linha nasce no `card-result` do estorno). Smart POS capturado -> `/refund` manual pela H14 c (aprovação), sem estorno no cartão até a E10.
- Custos aceitos: duas cauções na conta (manual e integrada) em recursos separados até a E27; extrato só com as manuais; captura recusada deixa o pedido de recebimento antigo `AWAITING_PAYMENT`; `PENDING` Smart POS segura bloqueia o encerramento até a conciliação (E05); rollback da api deixa a tabela sem leitor.

### 2. Nota "ZenyHotelManager - Estado por marco", complementa (M7)

- H21 (2026-12-01, orquestrador por delegação): a E04 foi dividida; E04 = caução por cartão integrada na conta (`billing`); etapas novas E27 (caução no check-in e no check-out, e caução Pix; depende da E04) e E28 (renovação da caução no fechamento do dia, etapa 600; depende da E04); o gate E12 passa a depender delas. M7 com 28 etapas.
- E04 `#concluida` em 2026-12-01: revisão de arquitetura aprovada com notas (rodada 0), revisão final sem Crítico (2 Importantes corrigidos/cobertos), testador de etapa com 12 testes verdes sem defeito; gate `./gradlew build` com 6270 testes, 0 falhas; sem breaking change. Maior migração da branch: `billing/V2026_12_01_1600`.
- Próximas elegíveis do M7: E05 (conciliação), E06 (núcleo fiscal), E27, E28.

## Origem

- Projeto: ZenyHotelManager, repositório `/home/caio/repos/ZenyHotelManager` (worktree `/home/caio/repos/ZenyHotelManager/.worktrees/m7-pagamentos-fiscal`), branch `roadmap/m7-pagamentos-fiscal`.
- Commits da E04: `86b450d..6f43552` (merge na `main` no fim do lote).
- Material de origem: `.superpowers/sdd/2026-12-01-m7-pagamentos-fiscal-e04/brain-material.md` no worktree.

## Por que registrar

Para o curador integrar nas notas indicadas e para que a E05, a E10, a E27 e a E28 partam do estado certo da caução integrada na conta.

## Limitações e incertezas

- O texto vem do material do orquestrador; não li código, ARCHITECTURE nem migração. Se a implementação divergiu, vale a ARCHITECTURE da branch.
- Os arquivos do worktree são locais e não foram copiados para o vault.

## Possíveis conexões

[[ZenyHotelManager]], [[ZenyHotelManager - Estado por marco]], [[ZenyHotelManager - Módulo billing (caixa, pagamentos, caução e encerramento)]]
