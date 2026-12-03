---
type: capture
status: inbox
created: 2026-11-27
capture_id: 3f456463-b8a5-4cda-bf64-666798a87963
---
# ZenyHotelManager - atualização m7-pagamentos-fiscal E18

## Contexto

Resumo do agente: fechamento da E18 do M7 ("Cartão Smart POS pelo provedor", módulo `payments`), `#concluida` em 2026-11-27, quinto lote do M7, na branch `roadmap/m7-pagamentos-fiscal` (commit de fechamento `b4382b3`, "Fecha a E18 do M7: cartão Smart POS no payments concluído"). O lote é integrado na `main` por merge local no fim do lote, depois desta captura (o SHA do merge o orquestrador informa no relatório final; esta captura não o traz); o push é do usuário. Até esse merge, a E18 só existe na branch.

Esta captura traz o texto novo ou alterado de cada nota afetada e diz se substitui ou complementa. Complementa `2026-11-27 ... E03 e fim do lote E16-E17-E21-E03 - 09d7faca` (capture_id `09d7faca-193b-42be-9578-5a1d424a52ec`). **Substitui**, nela, a "próxima elegível" (era a E18; agora é a E22) e a nota "E18: `mode = SMART_POS` e a `source` do provedor na `card_transaction`" (feita). Também **substitui**, na nota do `billing`, o item (e) dos custos da E03 ("o modo do pedido ainda sem venda é sempre `TEF`") só no que toca ao `payments`: o `billing.CardMode` ainda não tem `SMART_POS`, e isso é da E22.

## Conteúdo capturado

### 1. `ZenyHotelManager - Módulo billing (caixa, pagamentos, caução e encerramento)` (parte `payments`): seção nova "Cartão Smart POS (M7 E18)" (complementa a "Cartão TEF (M7 E03)")

Fontes: ARCHITECTURE §12.2 "Cartão Smart POS (M7 E18)", handoff da E18 e hipótese H17 do roadmap, `docs/payments/provider-port-matrix.md`, as migrações `V2026_11_27_1300`, `V2026_11_27_1400` e `V2026_11_27_1500` (lidas). O plano `docs/superpowers/plans/2026-11-27-m7-pagamentos-fiscal-e18.md` **não foi lido**; vale o que a ARCHITECTURE e o handoff dizem.

O cartão no terminal Smart POS é uma venda **pedida pelo servidor** ao terminal pela API em nuvem do adquirente, atrás da porta `TerminalProvider`, e **confirmada só pela consulta** ao provedor. Tudo no `payments`. O webhook do terminal e o recebimento na conta ficaram na E22 (H17).

- **Porta e provedor falso (D8 da E01 estendida).** `TerminalProvider` (`startOperation`, `operation`, `operationsByReference`) é capacidade nova, implementada pelo `FAKE_PSP` no molde da API Orders do Mercado Pago Point (exemplo de API pública; o adquirente real é a Q-13, conferido na E10): `POST /v1/orders` com `X-Idempotency-Key` e `external_reference` iguais à referência do servidor (`[a-z]{32}`), `type: point`, `config.point.terminal_id` e o valor em texto; `GET /v1/orders/{id}`; busca `GET /v1/orders?external_reference=`. `PaymentProviders.terminals(code)` acha o adaptador **pelo provedor da intenção**, nunca pela seleção `zeny.payments.card-provider` (que vale só para operações novas; RF-PAG-06).
- **Mapeamento fechado, pela situação da order:** `created`/`at_terminal` = `PENDING`; `processed` com exatamente um pagamento `processed` = `APPROVED` (tentativas `rejected`/`failed` anteriores não contam; qualquer outra situação de pagamento é `UNKNOWN_OUTCOME`); `failed` = `DECLINED`; `canceled`/`expired` = `CANCELED`; qualquer outra (inclusive `refunded` e `action_required`) = `UNKNOWN_OUTCOME`. Também `UNKNOWN_OUTCOME`: campo fora do formato, id com cara de PAN, `processed` sem pagamento `processed`. O valor é o `amount`, nunca o `paid_amount`. Bandeira, 4 últimos e autorização saem normalizados para os formatos do M3 (fora deles, nulos, sem derrubar a confirmação). **`card.first_digits` e qualquer outro campo nunca são lidos** (RNF-10); nenhum texto do provedor vai a log, trilha, evento ou tabela.
- **Terminais por apelido (D1).** `zeny.payments.smart-pos.terminals` mapeia o apelido (`^[A-Z0-9_-]{1,32}$`, no máximo 12 dígitos; é o que vai a `card_transaction.terminal_id`) ao id do terminal no adquirente (`^[A-Za-z0-9_-]{1,64}$`), validado no boot. O id remoto é resolvido **na criação da intenção** e gravado em `payments.terminal_operation.terminal_ref`: envio e verificação usam esse, mesmo com a configuração repontada depois. Alternativa descartada: o cliente mandar o id remoto (alargaria a coluna e afrouxaria a regra dos 12 dígitos da tabela *append-only*).
- **Intenção e pedido (D2, D4).** `PaymentsApi.startCardIntent` com `mode = SMART_POS` e o apelido cria, na transação de quem chama (`TerminalOperations.start` recusa rodar fora de uma), a intenção `PENDING` do provedor de `zeny.payments.card-provider` (sem conexão: `422 PAYMENT_CARD_PROVIDER_NOT_CONFIGURED`; apelido desconhecido: `422 CARD_TERMINAL_UNKNOWN`), com a referência do servidor como `providerReference`, validade de 1 a 60 min (padrão `PT5M`), a linha `terminal_operation` e **um único** pedido `START_TERMINAL_OPERATION` (índice único por intenção). `sendTerminalOperation` envia depois que a transação retorna. O id da order (`^ORD[0-9A-Z]{1,32}$`) é o `remote_ref` do pedido (CHECK alargado, ver seção 3).
- **Conciliação de escrita incerta (E14 aplicada ao terminal).** Busca as orders da referência: exatamente uma que casa grava `SENT`; nenhuma reenvia com a mesma referência, só com a intenção ainda pendente e não vencida; duas, ou uma que não casa, não reenviam nada. O reenvio de pedido marcado cuja intenção venceu ou fechou depois da busca é `UNKNOWN_OUTCOME` e mantém a marca.
- **Confirmação só pela consulta (D5).** `TerminalOperationChecks.check` (fora de transação) consulta a order gravada e só a aceita se casa: id gravado, a nossa referência, o terminal gravado e o valor da intenção na order e no pagamento. Aprovada, com a intenção travada (a mesma trava do TEF e da expiração): intenção `PENDING` leva a uma venda em `payments.card_transaction` (`SMART_POS`, `SALE`, `PROVIDER`, o apelido, o código do provedor em `acquirer`, `provider_payment_id`, bandeira/4 últimos/autorização normalizados, `RECORDED`, sem `reported_by`), a intenção `SUCCEEDED` (referência do servidor mantida; instante da aprovação limitado a `[criação, agora]`) e um `PaymentSucceeded`. Intenção já final (`EXPIRED`, `FAILED` ou `SUCCEEDED` por outro pagamento da mesma order) leva à venda `DISCREPANCY` e à divergência `CARD_APPROVED_AFTER_FINAL` (a da E03), uma por pagamento. Recusada ou cancelada com a intenção `PENDING` leva a `FAILED` com `SMART_POS_DECLINED` ou `SMART_POS_CANCELED`, sem venda.
- **Intenção segura (D5).** Fica fora da verificação automática, sem vencer, à espera da conciliação (E05), como a intenção segurada por divergência do Pix. Motivo em `terminal_operation.held_reason`, três valores, `held = true` na leitura:
  - `MISMATCH`: a order não casa (outra referência, outro terminal, outro valor); observação definitiva, nada gravado na intenção nem na venda;
  - `UNKNOWN_STATE`: resposta que não se entende; a intenção segue consultada na cadência máxima (30 min), sem vencer, e só fica segura ao fim da janela (pendente: validade mais `late-notice-window`; vencida ou confirmada: quando uma consulta cai nos últimos 30 min da `late-notice-window` do vencimento ou da confirmação);
  - `ORDER_NOT_RECORDED`: o pedido marcado esgotou as tentativas ou foi dispensado (`FAILED` ou `DISMISSED` com a marca) e a busca achou a order; a conciliação só toma pedido pendente, então a verificação segura a intenção, qualquer que seja a situação da order (um `retry` antes disso a grava normalmente). Este terceiro motivo veio da revisão final.
  - A falha de transporte só anda a cadência.
- **Expiração e aprovado tardio, com o polling ligado ou não (D6).** Vencida além de `zeny.payments.smart-pos.expiry-grace` (`PT2M`): pedido `SENT` com a order pendente vence com `expire(NotPaid)` (a order segue viva no terminal até a E19 cancelá-la); pedido nunca marcado nem enviado vence com `NeverSent`, sem consulta; marcado e nunca `SENT` (com a marca no ambiente atual) busca a order pela referência (nenhuma: `NotFound`; uma que casa: gravada pela conciliação e aplicada como a consulta; duas ou uma que não casa: espera). A intenção `EXPIRED` com a última order vista não final segue consultada pelo job dentro da `late-notice-window` (`P1D`), com ou sem aviso: o aprovado vira divergência. A intenção `SUCCEEDED` com a order enviada também segue consultada (cadência de 30 min, dentro da janela da confirmação) só para achar outro pagamento aprovado na mesma order (vira `CARD_APPROVED_AFTER_FINAL` uma vez, sem segundo evento); a intenção nunca muda. Nenhum aprovado tardio depende do webhook (RNF-02).
- **Cadência (D8).** `terminal_operation` guarda `next_check_at`, `checks`, `requested_at` (o aviso do webhook da E22), a última situação vista (`last_state`, `last_final`) e `held_reason`. Próxima verificação em `max(30 s, min(idade / 10, 30 min))`. `TerminalOperationStore.markRequested(provedor, order, agora)` marca para já a intenção `PENDING`, ou `EXPIRED`/`SUCCEEDED` dentro da janela, e não segura: é o que o webhook da E22 chama.
- **Devolução (D9).** `refundSupport` de uma intenção Smart POS é `NOT_SUPPORTED` até a E19 (estorno de cartão): o reembolso manual da regra H14 c passa. A E19 faz virar `SUPPORTED`.
- **Custos aceitos** (ARCHITECTURE §12.2):
  - (a) a intenção segura fica `PENDING` até a E05;
  - (b) a situação desconhecida é consultada a cada 30 min por até a validade mais 1 dia antes de segurar;
  - (c) a order pendente de uma intenção vencida segue viva no terminal até a E19 cancelá-la (um aprovado nela vira divergência, nunca pagamento);
  - (d) pedido esgotado ou dispensado com a order achada segura a intenção (`ORDER_NOT_RECORDED`) e um aprovado posterior só aparece na E05;
  - (e) a trava do job (`PT10M`) pode vencer numa rodada lenta e outra instância roda junto: só repete consultas (idempotente);
  - (f) a intenção confirmada é consultada a cada 30 min por 1 dia (~48 consultas por venda), inclusive com `polling-enabled=false`; a cota do adquirente fica para a E10;
  - (g) a zona de hold do `UNKNOWN_STATE` numa intenção concluída pode ser pulada por uma cadência (~1 a 2% dos casos, ou sempre que o job parar nesses 30 min), com a correção na E22;
  - (h) `paid_amount` maior que `amount` confirma pelo `amount`.
- **Alternativa descartada na divisão (H17):** uma fatia de 14 ou 15 arquivos como exceção.

### 2. `ZenyHotelManager - Eventos e jobs`: complementa (linha nova da tabela de jobs, ARCHITECTURE §13, depois de `payments-tef-expiry`)

Texto novo:

- **Verificação das operações de terminal Smart POS (`payments-terminal-checks`, M7 E18).** Escolhe as devidas pela cadência de cada operação (30 s a 30 min), as mais atrasadas primeiro, até 50 por execução (`zeny.payments.smart-pos.checks.batch-size`), cada uma isolada, **nunca as seguras**. Com o polling desligado (`zeny.payments.smart-pos.polling-enabled`), só as avisadas, as vencidas, as do aprovado tardio e as confirmadas dentro da janela. Confirma, recusa, vence com prova, segura a order que não casa e acha o aprovado tardio da intenção vencida e outro pagamento aprovado na order da intenção confirmada (esta na cadência de 30 min), dentro da `late-notice-window` (ARCHITECTURE §12.2). Trava ShedLock de até 10 min (`lockAtMostFor`). Frequência padrão: 30 s. Testes: `TerminalChecksJobTest`, `TerminalChecksStageGapsTest` (duas verificações concorrentes), `TerminalOperationExpiryTest`, `TerminalRiskAttacksTest` (corrida verificação x expiração).

### 3. `ZenyHotelManager - Schemas, migrações e views de relatório`: complementa (schema `payments`; **a última migração passa a ser `V2026_11_27_1500`**, na pasta `payments`)

Fontes: as três migrações (lidas).

- **`V2026_11_27_1300__create_terminal_operations.sql`.**
  - Tabela `payments.terminal_operation`, uma por intenção (PK = FK da intenção). Colunas: `intent_id`, `terminal_alias` (`^[A-Z0-9_-]{1,32}$`, no máximo 12 dígitos), `terminal_ref` (`^[A-Za-z0-9_-]{1,64}$`), `next_check_at`, `checks`, `requested_at?`, `last_state?` (`PENDING`, `APPROVED`, `DECLINED`, `CANCELED`), `last_final?` (nulo se e só se `last_state` nulo), `held_reason?`, `created_at`. Sem número de cartão. Nunca apagada (trigger `terminal_operation_never_deleted`, `payments.refuse_delete()`).
  - Trigger `terminal_operation_update_checked`: `intent_id`, `terminal_alias`, `terminal_ref` e `created_at` nunca mudam.
  - Índice `terminal_operation_next_idx (next_check_at)` para a seleção do job.
  - Índice único `provider_request_terminal_uk (payment_intent_id) WHERE operation = 'START_TERMINAL_OPERATION'`: um pedido de terminal por intenção.
  - `remote_ref` de `payments.provider_request` **e** de `payments.integration_call` (append-only) ganha o formato `^ORD[0-9A-Z]{1,32}$`, trocando o `CHECK` nas duas na mesma versão.
- **`V2026_11_27_1400__allow_smart_pos_card_transactions.sql`.**
  - `payments.card_transaction` (append-only) ganha `provider_payment_id` (`^[A-Z0-9]{1,40}$`, nulo, sem valor padrão), `mode IN ('TEF','SMART_POS')` e `source IN ('CLIENT_REPORT','PROVIDER')`.
  - Coerência por modo: TEF = `CLIENT_REPORT` sem `provider_payment_id`; Smart POS = `PROVIDER` sem NSU. O `CHECK` de coerência do resultado passa a exigir NSU no TEF aprovado e `provider_payment_id` no Smart POS aprovado.
  - Índice único `card_transaction_provider_payment_uk (provider_payment_id, kind)` onde não é nulo: o mesmo pagamento no mesmo tipo é uma transação só.
  - **Nenhuma linha reescrita** (coluna nula; toda linha existente é TEF e satisfaz os `CHECK`); trigger e `REVOKE` da `V2026_11_27_1000` seguem. Provado por `SmartPosCardTransactionMigrationTest` e `SmartPosMigrationOverExistingRowsTest`.
- **`V2026_11_27_1500__hold_terminal_order_not_recorded.sql`.** Só o `CHECK` `terminal_operation_held_ck` ganha `ORDER_NOT_RECORDED` (antes só `MISMATCH` e `UNKNOWN_STATE`); nenhuma linha muda.

### 4. `ZenyHotelManager - Ambiente, banco, chaves e build`: complementa (propriedades `zeny.payments.smart-pos.*`)

- Propriedades: `terminals` (mapa apelido para id do terminal no adquirente, validado no boot), `expiry-grace` (`PT2M`), `polling-enabled` (padrão `true`), `checks.batch-size` (50), e a validade da intenção (padrão `PT5M`, de 1 a 60 min). A seleção do provedor é `zeny.payments.card-provider`.
- **Armadilha de ambiente:** um apelido vindo por **variável de ambiente chega em minúsculo** (o Spring normaliza a chave do mapa) e **derruba o boot** (falha fechada, porque o apelido exige `[A-Z0-9_-]`). Configure os terminais por arquivo de configuração ou por `SPRING_APPLICATION_JSON`.

### 5. `ZenyHotelManager - Testes de integração`: complementa

- O `FakePspGatewayEdgeTest` (E01) tinha prazo de 2 s sensível ao DNS lento do WSL desta máquina e falhou no gate da E18. O testador o corrigiu para 30 s, **com a mesma asserção**, em vez de a etapa ficar `#bloqueada` por falha de ambiente. Nota geral já conhecida pelo M7: gates de 21 a 54 min nesta máquina; um Gradle ou `docker build` por vez e o resolvedor ajustado só no processo (`LOCALDOMAIN=" " RES_OPTIONS="timeout:1 attempts:1"`, `--no-daemon`).

### 6. `ZenyHotelManager - Estado por marco` e hub `ZenyHotelManager` (seção Estado): complementa a linha do M7 e **substitui** a "próxima elegível" da captura da E03

- **M7 (pagamentos integrados e fiscal), 22 etapas** (a E22 é nova, H17).
  - **`#concluida`:** E13, E01, E14, E02, E15, E16, E17, E21, E03 e **E18** (E18 em 2026-11-27, no quinto lote; só na branch `roadmap/m7-pagamentos-fiscal` até o merge do fim do lote, que acontece depois desta captura).
  - **Próxima elegível: E22** (Smart POS: webhook do terminal e recebimento na conta; depende da E18). No arquivo do roadmap, quando o escriba o leu, a E22 já constava `#em-andamento` (índice e título), com o handoff vazio.
  - Pendentes: E20 (depende de E03), E19 (agora depende de E03, E18 **e E22**), E04 (depende de E02, E03, E15, E16, E17, E18, E19 **e E22**), E05 (E02, E03, E18 **e E22**), E06, E07, E08 e E12. **`#bloqueada`:** E09, E10 e E11, pela Q-05 (a E10, que agora depende também da E22, tem também a Q-13; a E11, as Q-02 e Q-03).
- **E22 (nova, H17).** `payments`: `POST /api/v1/payments/webhooks/{code}/terminal` no realm `payments-webhook`, com o segredo do provedor, o limite de corpo e a marca de verificação da E18 (`markRequested`), despachado ao executor de verificações. `billing`: pedido de recebimento por cartão com `card: { mode: SMART_POS, terminal }`, envio da operação depois da transação, `card-result` recusado num pedido Smart POS, leitura com modo, terminal e verificação pelo provedor. Contrato para os clientes (descoberta dos apelidos, situação do envio) e ARCHITECTURE §12.2. Critérios: pedido enviado ao terminal com resultado por webhook e, em outro teste, por polling, um único pagamento no turno da H4; webhook e polling simultâneos geram um único `PaymentSucceeded`; webhook sem autenticação `401`, de outro provedor `403`, sem exceção nova no `ApiSecurityTest`.
- **Gate da E18:** `./gradlew build` no `bae9a6f`: BUILD SUCCESSFUL in 29m 20s, 5637 testes, 0 falhas (no `6af2aeb`: 5621 testes, 1 falha de ambiente no `FakePspGatewayEdgeTest`, corrigida pelo testador). `check-api-breaking.sh` sem mudança. `check_test_integrity.py --base 3bb83e4` sem apontamento. `osv-scanner` 2.7.1 (`-L` nos dois lockfiles): 431 + 74 pacotes, 0 Critical, 0 High, 2 Medium e 3 Low, anteriores ao M7 (H8 b), lockfiles sem mudança.
- **Revisões da E18.** Plano aprovado com notas na rodada 2 (`revisor-arquitetura`, opus); a rodada 0 bloqueou com 7 Importantes e a rodada 1 teve 2 (de onde saiu a divisão da H17). Fatias (`revisor-seguranca`): Task 1 (sonnet) e Task 2 (opus) aprovadas na primeira; Task 3 (opus) limpa depois de 2 rodadas. Revisão final (`3bb83e4..6af2aeb`, opus): **bloqueada** pelo gate vermelho e por 2 Importantes (pedido `DISMISSED` com a marca deixava a venda aprovada invisível; resposta desconhecida em intenção concluída nunca ficava visível), corrigidos numa rodada; testador de etapa com 13 testes e redespachado uma vez para os itens de `Riscos:` (PAN, migração sobre linhas existentes, corrida verificação x expiração, valor monetário). Re-revisão escopada (`6af2aeb..bae9a6f`): pronta para merge com ressalvas, sem Crítico nem Importante.
- **Commits** (`3bb83e4..bae9a6f` e o de fechamento `b4382b3`; plano antes, em `70a9407..3bb83e4`): Task 1 `68fc0f8`; Task 2 `82ec013`, `91f3e35`, `0a6014a`, `9e36f64`, `f6c6180`; Task 3 `3c1be4c`, `d5689cb`, `91f5002`, `88f0ab4`, `6af2aeb`; fim da etapa `513314d`, `a94b443`, `177aeda`, `c7cd6d7`, `bae9a6f`.
- **Testes que provam os critérios** (do handoff): `TerminalChecksJobTest`, `TerminalOperationSendTest`, `TerminalOperationReconciliationTest`, `TerminalChecksStageGapsTest` (confirmado uma única vez); `TerminalOperationMismatchTest`, `TerminalRiskAttacksTest`, `FakePspTerminalWireTest` (resposta que não casa não confirma); `TerminalOperationExpiryTest`, `TerminalRiskAttacksTest` (aprovado tardio, polling ligado e desligado); `FakePspTerminalWireTest`, `TerminalRiskAttacksTest` e as quatro migrações de teste (PAN, migração sobre linhas existentes).
- **Notas para as próximas etapas** (do handoff):
  - **E22:** corrigir a zona do `UNKNOWN_STATE` (começar em `fim - 2 x 30 min` ou limitar a próxima consulta ao início da zona) e o custo aceito (g); segurar também o pedido esgotado cuja busca acha duas orders ou uma que não casa (hoje `StillPending` sem fim); o sentido de `held` numa intenção concluída no contrato dos clientes; `CardVerification.PROVIDER_CONFIRMED`; `markRequested` já marca `PENDING`, `EXPIRED` e `SUCCEEDED` dentro da janela; o conjunto em voo e o executor de verificações compartilhados com o Pix; descoberta dos apelidos e situação do envio no contrato; `billing.CardMode` ainda sem `SMART_POS`. Lacunas de teste: o apelido repontado ou removido (o teste atual passa por construção), a atomicidade da criação, o isolamento do `checkDue` (falta ponto de injeção).
  - **E19:** cancelar a order no vencimento da intenção; `kind` cresce (o índice do Smart POS já inclui o `kind`); o estorno de cartão faz o `refundSupport` do Smart POS virar `SUPPORTED`; a devolução de cartão é pelo id da order e a API documenta só o reembolso total (o parcial pode ser recusado).
  - **E05:** casar o Smart POS pelo `provider_payment_id`, pela order e pelo `terminal_ref`; resolver as intenções seguras pelos três motivos.
  - **E10:** a busca por `external_reference`, o `X-Idempotency-Key` repetido, o mapeamento das situações, vários pagamentos numa order, `amount` x `paid_amount`, `date_approved` com offset (o falso só lê `Z`), o limite de dígitos dos ids e a cota do adquirente (notas na matriz da porta).

### 7. Decisões do lote (revisáveis; as do usuário estão marcadas)

- **H16 (do próprio usuário, 2026-11-27, entrevista de abertura do quinto lote, opção recomendada):** na E20, o token de cartão fica no `payments` com dono `RESERVATION` + id, e a reserva o associa por um endpoint do `reservations.web` (`POST /reservations/{id}/card-tokens`), que confere a reserva e a permissão e chama a `PaymentsApi`. Aresta nova **`reservations -> payments`** (camada inferior, acíclica, permitida pela regra por camadas), a acrescentar na E20 à tabela da ARCHITECTURE §3.1, ao `ReservationsModule` e ao `ModularityTest`; a ligação com a garantia (`GuaranteeMethod`) fica no `reservations` (E04 ou M8). Alternativas descartadas: dono opaco num endpoint do `payments.web` (o `payments` não confere a reserva nem a permissão); passar pela `BillingApi` com o token dono da conta (o `billing` viraria repasse de algo que não é lançamento financeiro). Se errada, a aresta sai e o endpoint muda de módulo, sem mudar o formato do token.
- **H17 (orquestrador, 2026-11-27, por delegação do usuário):** a E18 foi dividida; a E22 criada (detalhada na seção 6). Alternativa descartada: uma fatia de 14 ou 15 arquivos como exceção. Só muda a organização.
- **Terminais por apelido na configuração** (orquestrador, na E18; seção 1). Alternativa descartada: o cliente mandar o id do adquirente.
- **Falha de ambiente no gate** resolvida pelo testador sem mudar a asserção (seção 5), em vez de bloquear a etapa.
- **Intervenção humana só para arquitetura:** nenhuma decisão de arquitetura espera o usuário neste ponto além das já registradas (H16 já decidida).

## Origem

- Repositório: ZenyHotelManager (`/home/caio/repos/ZenyHotelManager`, worktree `.worktrees/m7-pagamentos-fiscal`), branch `roadmap/m7-pagamentos-fiscal`, commit de fechamento da E18 `b4382b3`; merge do lote na `main` ainda por fazer quando esta captura foi escrita.
- **Lido diretamente pelo escriba nesta sessão:** `docs/roadmaps/roadmap-m7-pagamentos-fiscal.md` (cabeçalho, tabela de hipóteses H1 a H17, índice, e as seções E18 e E22 com o handoff); `docs/ARCHITECTURE.md` §12.2 (trecho "Cartão Smart POS (M7 E18)" e os anteriores) e §13 (tabela de jobs); `docs/payments/provider-port-matrix.md`; as migrações `V2026_11_27_1300`, `V2026_11_27_1400` e `V2026_11_27_1500` (`payments`); do vault, a captura `09d7faca` (formato) e o contrato de agente externo.
- **Vem do handoff e da ARCHITECTURE (não conferido no código):** números de gate, lista de commits, resultados de revisão, nomes de testes e de classes, nomes de propriedades de configuração e o comportamento do código. A armadilha do apelido em minúsculo por variável de ambiente e a correção do `FakePspGatewayEdgeTest` (2 s para 30 s) vêm do pedido do orquestrador e do handoff.

## Por que registrar

O curador precisa integrar o cartão Smart POS às notas do `billing`/`payments`, de jobs, de schemas, de ambiente e de testes, e atualizar o estado do M7 (E18 concluída, E22 nova, próxima elegível E22). A E22, a E19, a E05 e a E10 herdam o modelo de `terminal_operation`, a intenção segura com três motivos e a venda `SMART_POS` na `card_transaction`.

## Limitações e incertezas

- O escriba não reexecutou testes, build nem gates e não leu o código nem os testes; onde o texto aqui divergir do código, vale o código.
- Não li o plano da E18 (`docs/superpowers/plans/2026-11-27-m7-pagamentos-fiscal-e18.md`) nem `docs/SPEC.md`; o que vem do plano está citado pelo handoff e pela ARCHITECTURE.
- Não li as notas atuais de `20 Knowledge/` do `billing`, de `Eventos e jobs`, de `Schemas, migrações e views de relatório`, de `Ambiente, banco, chaves e build` nem de `Testes de integração`: o texto das seções 1 a 5 é proposta de integração, e o curador decide onde e como encaixá-lo no estilo de cada nota.
- O SHA do merge do lote na `main` não existe ainda: o orquestrador o informa no relatório final.
- A situação da E22 no arquivo do roadmap (`#em-andamento`, handoff vazio) é a de quando o escriba o leu; o pedido a descreveu como "nova, próxima elegível". Vale o estado real da branch.
- Decisões marcadas como do orquestrador foram delegadas pelo usuário e são revisáveis; a H16 é do próprio usuário.
- Nenhum segredo é registrado aqui.

## Possíveis conexões

[[ZenyHotelManager - Estado por marco]], [[ZenyHotelManager]], [[ZenyHotelManager - Módulo billing (caixa, pagamentos, caução e encerramento)]], [[ZenyHotelManager - Eventos e jobs]], [[ZenyHotelManager - Schemas, migrações e views de relatório]], [[ZenyHotelManager - Ambiente, banco, chaves e build]], [[ZenyHotelManager - Testes de integração]]. Captura relacionada: `2026-11-27 - ZenyHotelManager - atualização m7-pagamentos-fiscal E03 e fim do lote E16-E17-E21-E03 - 09d7faca` (capture_id `09d7faca-193b-42be-9578-5a1d424a52ec`).
