---
type: capture
status: inbox
created: 2026-11-30
capture_id: 8788d322-5051-4b2a-bec1-8a3c722dfd9b
---
# ZenyHotelManager - atualização m7-pagamentos-fiscal E24

## Contexto

Fechamento da E24 do M7 (cancelamento da order e estorno de cartão Smart POS com aprovação), `#concluida` em 2026-11-30 no nono lote (cadeia automática). Complementa as capturas pendentes do M7, em especial [[2026-11-27 - ZenyHotelManager - atualização m7-pagamentos-fiscal E18 - 3f456463]] e [[2026-11-27 - ZenyHotelManager - atualização m7-pagamentos-fiscal E22 - a907df40]] (Smart POS), [[2026-11-26 - ZenyHotelManager - atualização m7-pagamentos-fiscal E16 - d130648d]] e [[2026-11-26 - ZenyHotelManager - atualização m7-pagamentos-fiscal E17 - 9ac7e2b2]] (devolução e reembolso integrado) e [[2026-11-29 - ZenyHotelManager - atualização m7-pagamentos-fiscal E19 - 4b4db7e8]] (TEF e pré-autorização). Não repete o que elas dizem. Onde o texto abaixo contradiz uma delas (por exemplo, "o Smart POS ainda é `NOT_SUPPORTED` no reembolso"), vale o desta captura.

## Conteúdo capturado

Resumo do agente a partir do roadmap `docs/roadmaps/roadmap-m7-pagamentos-fiscal.md` (H19, seções E24 e E25) na branch `roadmap/m7-pagamentos-fiscal`, commit `a2db7f5`, e do pedido do orquestrador.

### 1. Nota "ZenyHotelManager - Módulo billing (caixa, pagamentos, caução e encerramento)" (parte `payments` e parte `billing`), complementa

Lado `payments`:

- Porta `TerminalProvider` ganha `cancelOperation(orderId)` e `refundOperation`; o `FAKE_PSP` implementa as duas. O `refundSupport` do Smart POS passa a `SUPPORTED`.
- Cancelamento da order vencida: no vencimento da intenção Smart POS que já tem order enviada, grava-se o pedido `CANCEL_TERMINAL_OPERATION` (por intenção: `provider_request.payment_intent_id NOT NULL`), enviado depois do commit pelo mesmo mecanismo da E14, com a mesma chave idempotente nas repetições. `409` do provedor não gera alerta; falha definitiva gera alerta. Resultado incerto concilia pela consulta da order. Um aprovado achado depois na order cancelada continua virando divergência (uma vez).
- Estorno Smart POS reaproveita a devolução da E16 (mesma `PaymentsApi.refund`, mesmo envio e verificação com cadência), pela `refundOperation` do terminal. Só total e uma devolução por venda: parcial dá `PAYMENT_REFUND_PARTIAL_NOT_SUPPORTED` no `payments` (e `REFUND_PARTIAL_NOT_SUPPORTED` na conta), antes da aprovação.
- Verificação do estorno pelo `refunds[]` da order. Se o provedor devolve `409` no reembolso, um marcador fica no `remote_ref` do pedido, para a conciliação distinguir esse caso.
- Consulta pós-confirmação: a order `REFUNDED` com devolução nossa dá o estado `REFUNDED`; `REFUNDED` sem devolução nossa segura a intenção na hora como `UNKNOWN_STATE`.
- `chargeStatus = SUCCEEDED` é mantido no pagamento estornado (o estorno é o pedido de reembolso e a linha de reembolso). A descrição de `chargeStatus`/`held` no contrato foi ajustada (nota obrigatória da E22).
- A `TerminalProvider` continua uma porta só para o Smart POS (alternativas descartadas: capacidade própria `CardRefundProvider`; estender `RefundProvider` pelo id da order). Custo (D8): adquirente sem API de reembolso implementaria o `TerminalProvider` pela metade.

Lado `billing`:

- O pedido de reembolso integrado (E17) aceita cartão (`CREDIT_CARD`/`DEBIT_CARD`; `refund_request_method_ck` alargado), com aprovação: sem aprovação `403 APPROVAL_REQUIRED`; com aprovação, auditado com solicitante e aprovador. Aprovação de outro recebimento, aprovador sem permissão e solicitante como aprovador são recusados.
- `REFUND_PARTIAL_NOT_SUPPORTED` vem antes da aprovação. As recusas do provedor (`PAYMENT_REFUND_PROVIDER_NOT_CONFIGURED`, `PAYMENT_REFUND_NOT_SUPPORTED`, também a intenção segura) passam a vir antes da aprovação, e isso vale também para o Pix (muda a ordem de verificação da E17).
- `POST …/refund` manual de recebimento Smart POS passa a `422 REFUND_REQUIRES_PROVIDER` (H14 c, decidida pelo usuário). O TEF segue aceito no `/refund` manual e `PAYMENT_REFUND_NOT_SUPPORTED` no pedido integrado até a E25.

Decisões e custos aceitos (revisáveis, tomados pela opção recomendada):

- Estorno de cartão só total, uma devolução por venda; o parcial espera a E10.
- Estorno recusado pelo adquirente (fora dos 90 dias) fica sem caminho manual na conta (mesmo beco do Pix desde a E17). Proposta: a E04 ou a E05 abre o reembolso manual com prova da recusa.
- Rollback: a versão anterior da `api` não lê `CANCEL_TERMINAL_OPERATION`, `REFUNDED` nem o método de cartão no pedido de reembolso.
- A order achada pela conciliação depois de um vencimento `NotFound` não é cancelada; um reembolso feito fora do servidor é tomado como o nosso na conciliação do pedido; o `404` da order na conciliação do cancelamento é `Ambiguous`.
- Dívida: M-3 (intenção `EXPIRED` aprovada tarde e reembolsada no terminal antes de a verificação ver a aprovação vira `UNKNOWN_OUTCOME`, sem `CARD_APPROVED_AFTER_FINAL`; fica com a E05); M-6 (o `CHECK` de `remote_ref` livre do `REFUND` não recusa PAN no banco, só na aplicação). Não atacado pelo testador: vencimento x aprovação x cancelamento; estorno x verificação pós-confirmação; dois `POST /refund-requests` simultâneos; estorno depois de reembolso manual anterior; token de aprovação expirado ou reusado; corpo malformado no cancelamento.
- Semântica real da API Orders do adquirente (cancelar, reembolsar, `refunds[]`, janela de 90 dias, parcial) não foi conferida na fonte; fica com a E10.

### 2. Nota "ZenyHotelManager - Schemas, migrações e views de relatório", complementa

Migrações novas (só `CHECK` alargados e índice; a versão anterior da `api` não lê as linhas novas):

- `payments/V2026_11_30_1000__add_terminal_cancel_requests.sql`
- `payments/V2026_11_30_1100__allow_terminal_refund_requests.sql`
- `billing/V2026_11_30_1200__allow_card_refund_requests.sql`

A maior migração da branch passa a ser `V2026_11_30_1200` (pasta `billing`). Antes do merge, a regra do roadmap exige versão acima da maior da `main`.

### 3. Nota "ZenyHotelManager - Estado por marco" e hub "ZenyHotelManager" (seção Estado), complementa

- M7 passa a ter 25 etapas. H19 (decisão do orquestrador em 2026-11-30, por delegação do usuário): a E24 foi dividida por modo; a E24 fica com o Smart POS e a nova E25 (estorno de cartão TEF com aprovação, `#pendente`, depende da E24) fica com o TEF reportado pelo cliente em duas fases (H14 a) e a H14 c para o TEF. A E04 e a E10 passam a depender também da E25. Motivo: cerca de cinco fatias, acima do teto de 3. Custo se errada: só organização.
- E24 `#concluida` em 2026-11-30 no nono lote; o gate e o merge na `main` ficam no fechamento do lote (no momento desta captura, a E24 está na branch).
- Gate da E24 no `49ba4f9`: `./gradlew build` BUILD SUCCESSFUL em 24m 22s, 5975 testes, 0 falhas; `check-api-breaking.sh main` sem `ERR`; `osv-scanner` sem problemas.
- Revisão final (`revisor-seguranca`): aprovado com ressalvas, 0 Crítico, 1 Importante e 6 Menores; testador: 13 testes de ataque, nenhum defeito de produção.
- Próxima elegível: E25.

## Origem

- Projeto: ZenyHotelManager, repositório `/home/caio/repos/ZenyHotelManager` (worktree `/home/caio/repos/ZenyHotelManager/.worktrees/m7-pagamentos-fiscal`), branch `roadmap/m7-pagamentos-fiscal`, commit `a2db7f5`.
- Commits da E24: `2b9bdcb`, `a2d4e4a`, `af7f957`, `05fabdd`, `cb4f0d1`, `49ba4f9`, `5321305`, `1628d0c`, `a2db7f5` (fechamento); H19 e plano em `40620b9`, `74db691`, `e5c7c9f`.
- Arquivos: `docs/roadmaps/roadmap-m7-pagamentos-fiscal.md` (linha H19; seções E24 e E25), plano `docs/superpowers/plans/2026-11-30-m7-pagamentos-fiscal-e24.md`; texto técnico detalhado em `docs/ARCHITECTURE.md` §12.2 e `docs/payments/provider-port-matrix.md`.

## Por que registrar

Para o curador integrar nas notas indicadas e para que sessões seguintes (E25, E23, E04, E05, E10) partam do estado certo do estorno de cartão Smart POS.

## Limitações e incertezas

- O texto vem do handoff da E24 e do pedido do orquestrador; o escriba não releu a ARCHITECTURE §12.2 nem a matriz de portas para esta captura. Os nomes de erro e de pedido seguem o handoff.
- O gate do fechamento (e o merge na `main`) não estava concluído quando esta captura foi escrita.
- Ver a semântica real do adquirente na E10.

## Possíveis conexões

[[ZenyHotelManager]], [[ZenyHotelManager - Estado por marco]], [[ZenyHotelManager - Módulo billing (caixa, pagamentos, caução e encerramento)]], [[ZenyHotelManager - Schemas, migrações e views de relatório]]
