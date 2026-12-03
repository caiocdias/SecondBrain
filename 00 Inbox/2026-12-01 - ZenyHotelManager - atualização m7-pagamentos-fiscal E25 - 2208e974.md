---
type: capture
status: inbox
created: 2026-12-01
capture_id: 2208e974-5bc7-4976-a539-76cd433c15f6
---
# ZenyHotelManager - atualização m7-pagamentos-fiscal E25

## Contexto

Fechamento da E25 do M7 (estorno de cartão TEF com aprovação), `#concluida` em 2026-12-01 no décimo lote (cadeia automática). Complementa [[2026-11-30 - ZenyHotelManager - atualização m7-pagamentos-fiscal E24 - 8788d322]] (estorno Smart POS, método de cartão no pedido de reembolso, H19 que criou a E25), [[2026-11-29 - ZenyHotelManager - atualização m7-pagamentos-fiscal E19 - 4b4db7e8]] (TEF e pré-autorização) e [[2026-11-26 - ZenyHotelManager - atualização m7-pagamentos-fiscal E17 - 9ac7e2b2]] (reembolso integrado). Não repete o que elas dizem. Onde o texto abaixo contradiz a E24 (por exemplo, "o TEF segue aceito no `/refund` manual e `PAYMENT_REFUND_NOT_SUPPORTED` no pedido integrado até a E25"), vale o desta captura.

## Conteúdo capturado

Resumo do agente a partir do "Evidências e handoff" da E25 em `docs/roadmaps/roadmap-m7-pagamentos-fiscal.md` e do pedido do orquestrador.

### 1. Nota "ZenyHotelManager - Módulo billing (caixa, pagamentos, caução e encerramento)" (partes `payments` e `billing`), complementa; substitui a frase da E24 sobre o TEF no `/refund` manual e no pedido integrado

Lado `payments`:

- Estorno da venda TEF (e da captura TEF da E19) pela conta, como devolução sem pedido ao provedor: tabela `payments.tef_refund`, com prazo igual a `zeny.payments.tef.intent-validity` (mesma chave, sem chave própria). O envio é `RefundSending.CLIENT_REPORT`; `RefundRequestStatus` ganha o estado correspondente; `RefundView.expiresAt` expõe o prazo. O `refundSupport` do TEF passa a `SUPPORTED` (TEF desligado: `PROVIDER_NOT_CONFIGURED`).
- Reporte do cliente em duas fases: `PaymentsApi.reportCardRefundResult`, gravado em `payments.tef_refund_report` (*append-only*). Idempotente por terminal+NSU, e o NSU é o do estorno, não o da venda (um terminal+NSU é uma operação só, E19). O par é único entre `card_transaction`, `card_authorization_report` e `tef_refund_report`: par já gravado como venda, captura, pré-autorização ou liberação dá `409 CARD_REPORT_CONFLICT`, nos dois sentidos. Replay devolve o mesmo `outcome`, sem segundo `PaymentRefunded` nem segunda linha.
- Aprovado tardio (depois de o estorno vencer): vira `DISCREPANCY` com a divergência `REFUNDED_AFTER_FAILURE`, sem linha de reembolso na conta. Barra novo estorno da mesma venda (`PAYMENT_REFUND_NOT_SUPPORTED`; `refundSupport` da intenção vira `NOT_SUPPORTED`), o que libera o `/refund` manual para registrar o dinheiro que já saiu. Corrigido na revisão final (`e49c6a2`): antes, o reembolsável voltava e um segundo estorno passaria.
- Vencimento pelo job `payments-tef-expiry`: código `TEF_REFUND_EXPIRED`, recusa `TEF_REFUND_DECLINED`, trilha `payments.refund.expire`. Recusa no terminal encerra a devolução; tentar de novo é pedido novo com nova aprovação.
- Trilha do reporte só no `payments`: `payments.refund.card-report`, com quem reportou (o `billing` não grava entrada própria; o plano previa `billing.refund-request.card-result`).

Lado `billing`:

- O pedido de reembolso integrado (E17/E24) aceita o estorno TEF com aprovação: sem aprovação `403 APPROVAL_REQUIRED`; com aprovação, `201` com `provider.sending = CLIENT_REPORT` e `provider.expiresAt`, auditado com solicitante e aprovador. Parcial: `422 REFUND_PARTIAL_NOT_SUPPORTED` antes da aprovação. Só total.
- Novo endpoint `POST /api/v1/folios/{folioId}/refund-requests/{refundRequestId}/card-result` (`reportRefundCardResult`, `@Idempotent`). Permissão: `billing.payments.refund` ou quem pediu aquele estorno (a aprovação do pedido já cobriu a ação). Pedido que não é TEF: `409 REFUND_REQUEST_NOT_TEF`. A ordem 404/403 foi acertada para não servir de oráculo (M1 da revisão).
- `POST …/refund` manual de recebimento TEF passa a `422 REFUND_REQUIRES_PROVIDER` (H14 c para o TEF); continua aceito com o TEF desligado ou depois do aprovado tardio.

Decisões e custos aceitos (opção recomendada, revisáveis):

- Estorno TEF como devolução sem pedido ao provedor, com tabelas próprias; alternativas descartadas na ARCHITECTURE §12.2 (coluna em `payments.refund`; `card_transaction` com `kind = REFUND`; chave própria do prazo). Custo: duas tabelas *append-only* em produção.
- Permissão do `card-result`: `billing.payments.refund` ou quem pediu o estorno; descartadas só `refund` e `receive`. Custo: o solicitante sem a permissão reporta o resultado.
- Aprovado tardio barra novo estorno. Custo: um estorno legítimo depois dele exige o `/refund` manual.
- Se o TEF escolhido reusar o NSU da venda, todo estorno dá `409 CARD_REPORT_CONFLICT` até a E10.
- Rollback da `api` não vence nem lê o estorno TEF; o aprovado na janela até a rodada do job fica `RECORDED`; o segundo aprovado por outro NSU fica só como reporte `DISCREPANCY`; a corrida do par entre as três tabelas fica para a E05; o estorno recusado não tem caminho manual (como Pix e Smart POS); o recebimento TEF reembolsado à mão antes da E25 só é protegido pelo "só total" e pelo reembolsável do `billing`.
- Risco: o estorno reportado pelo cliente não é verificável pelo servidor ("não verificado" e conciliação, E05).
- Dívida: M2 (ver item 4); M3 (o despacho TEF de `requestRefund`/`sendRefund`/`refund` ficou no `PaymentIntentService` em vez de `PaymentRefundOrders`). Não atacado pelo testador: estorno da captura TEF da E19 pela conta ponta a ponta (a captura do `billing` ainda cria intenção `MANUAL`; o `payments` cobre em `TefRefundOrdersTest`; caminho completo na E04).

### 2. Nota "ZenyHotelManager - Schemas, migrações e views de relatório", complementa

Migrações novas, aditivas (sem coluna de PAN; as duas tabelas são *append-only*):

- `payments/V2026_12_01_1000__create_tef_refunds.sql`
- `payments/V2026_12_01_1100__create_tef_refund_reports.sql`

A maior migração da `main` passa a ser `V2026_12_01_1100` (pasta `payments`), pois a E24 já está integrada. Substitui a indicação da captura da E24 ("a maior é `V2026_11_30_1200`").

### 3. Nota "ZenyHotelManager - Estado por marco" e hub (seção Estado), complementa

- M7: a E24 foi integrada na `main` em 2026-12-01 (`64ed501`), depois de o gate do fechamento ter sido interrompido no lote anterior (limite padrão de 10 min do Bash em segundo plano: gates precisam de `timeout` explícito).
- E25 `#concluida` em 2026-12-01. Gate `./gradlew build` no `e49c6a2`: BUILD SUCCESSFUL, 6053 testes, 0 falhas, 0 ignorados (`0f5e136`: 6040 testes); `check-api-breaking.sh main` sem `ERR`; `osv-scanner` sem problemas.
- Revisão de arquitetura: aprovado com notas, 0 Crítico. Revisão final (`revisor-seguranca`): aprovado com ressalvas, 0 Crítico, 2 Importantes (corrigidos), 6 Menores. Testador: 9 testes de ataque (`TefRefundAttackTest`), nenhum defeito de produção.
- Contagem: 15 etapas `#concluida`, 7 `#pendente`, 3 `#bloqueada`. Próxima elegível: E23 (pré-autorização e captura no Smart POS). Notas para as próximas: E04 estorna a caução TEF capturada pelo pedido integrado (só total); E05 trata os reportes `DISCREPANCY` de `tef_refund_report`, a corrida do par e o estorno recusado sem caminho manual; E10 confere se o TEF dá NSU novo ao estorno.

### 4. Nota "ZenyHotelManager - Testes de integração", complementa

Novo `TefSwitchTestSupport`: troca `zeny.payments.tef.enabled` por reflexão num campo `final` do contexto compartilhado. É dívida M2 do M2 da E25: frágil diante da JEP 500 e de leitura assíncrona; a correção é um interruptor de teste ou um contexto próprio.

## Origem

- Projeto: ZenyHotelManager, repositório `/home/caio/repos/ZenyHotelManager` (worktree `/home/caio/repos/ZenyHotelManager/.worktrees/m7-pagamentos-fiscal`), branch `roadmap/m7-pagamentos-fiscal`, HEAD `3fda010` (conclusão da E25).
- Commits da E25: `c6d77dd`, `8ddb89a`, `49febaf`, `0f5e136`, `f9e2c01`, `e49c6a2`, `e49c6a2..3fda010` (fechamento); tag e plano em `4350180`, `ee89ef8`.
- Arquivos: `docs/roadmaps/roadmap-m7-pagamentos-fiscal.md` (seção E25); plano `docs/superpowers/plans/2026-12-01-m7-pagamentos-fiscal-e25.md`; cópia da seção final em `.superpowers/sdd/2026-12-01-m7-pagamentos-fiscal-e25/etapa-final.md`; texto técnico em `docs/ARCHITECTURE.md` §12.2 ("Estorno TEF (M7 E25)").

## Por que registrar

Para o curador integrar nas notas indicadas e para que as próximas etapas (E23, E04, E05, E10) partam do estado certo do estorno TEF.

## Limitações e incertezas

- O texto vem do handoff da E25 e do pedido do orquestrador. O escriba não conseguiu reler a seção "Estorno TEF (M7 E25)" da ARCHITECTURE §12.2: a ferramenta de busca no arquivo foi bloqueada pelo hook, e o arquivo não foi lido por inteiro. Nomes de erro, tabelas e rotas seguem o handoff e o pedido.
- Os arquivos do worktree e do diretório `.superpowers/sdd/` são locais e não foram copiados para o vault.

## Possíveis conexões

[[ZenyHotelManager]], [[ZenyHotelManager - Estado por marco]], [[ZenyHotelManager - Módulo billing (caixa, pagamentos, caução e encerramento)]], [[ZenyHotelManager - Schemas, migrações e views de relatório]], [[ZenyHotelManager - Testes de integração]]
