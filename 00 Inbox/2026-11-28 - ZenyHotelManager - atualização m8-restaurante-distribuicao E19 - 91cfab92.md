---
type: capture
status: inbox
created: 2026-11-28
capture_id: 91cfab92-311a-4425-8352-92caac6ae82c
projects:
  - "[[ZenyHotelManager]]"
---
# ZenyHotelManager - atualização m8-restaurante-distribuicao E19

## Conteúdo capturado

Resumo do agente (fonte: insumo do orquestrador `.superpowers/sdd/2026-11-28-m8-restaurante-distribuicao-e19/captura-insumo.md`). A E19 do M8 (pendências da FNRH agrupadas com a integração desligada) fechou em 2026-11-28 na branch `roadmap/m8-restaurante-distribuicao`, commits `1bce4ed` (plano), `b78a3a5` (Task 1), `9dc845c` (Task 2) e `dc29219` (correção da revisão final); merge local na `main` no fechamento do lote (o SHA do merge vai no handoff do roadmap; não pushado). Gate `./gradlew build` verde no `dc29219`: 5695 testes, 0 falhas; `api/openapi.yaml` sem mudança. Esta captura complementa as de E10 ([[2026-11-28 - ZenyHotelManager - atualização m8-restaurante-distribuicao E10 - 330fe325]]) e E11 ([[2026-11-28 - ZenyHotelManager - atualização m8-restaurante-distribuicao E11 - b0bc7da6]]) e não as substitui.

### 1. Nota `ZenyHotelManager - Módulo reporting` (complementa a seção "Pendências do fechamento pela `ReportingApi` (M6 E13)")

- `ReportingApi.endOfDayPendingItems()` agrupa as submissões FNRH pendentes (`PENDING`, `FAILED`, `INVALID`) quando a FNRH está sem integração configurada: um único `EndOfDayPendingItem(FNRH_SUBMISSION_PENDING, EndOfDayPendingItem.FNRH_NOT_CONFIGURED_REFERENCE, detail)`, com `FNRH_NOT_CONFIGURED_REFERENCE = 00000000-0000-0000-0000-00000000e019` (referência estável, a mesma em todo fechamento) e `detail = "FNRH sem integração configurada: <total> submissões (PENDING n, FAILED n, INVALID n)"` (status em ordem fixa, os de contagem zero omitidos; só contagem e status, RN-13). Sem submissões, nenhum item FNRH. Com a integração configurada, continua um item por submissão (referência = id da reserva, `"FNRH <operation> <status>"`). O agrupamento fica só no `ReportingApiService`; o relatório `GET /api/v1/reports/end-of-day-pending` (`EndOfDayPendingService.pending()`) continua listando cada submissão.
- A porta `ReportingQueries` ganhou `fnrhIntegrationConfigured(): Boolean` (lê só `fnrh.report_integration_status`; sem linha, `false`). `ReportingViewsOnlyTest` inclui a view nova.
- Testes novos: `EndOfDayFnrhGroupingTest` (unitário, com `FakeReportingQueries.fnrhIntegrationConfigured`) e `FnrhIntegrationStatusViewTest`.
- Correção da nota: `EndOfDayPendingKind` continua com cinco valores (`FOLIO_OPEN_BALANCE`, `CASHIER_SHIFT_OPEN`, `FNRH_SUBMISSION_PENDING`, `RECEIPT_UNALLOCATED`, `REFUND_UNALLOCATED`); a nota lista só três.

### 2. Nota `ZenyHotelManager - Módulo endofday` (complementa "Decisões do usuário sobre o fechamento (H24...)" e "Pendências")

- A decisão H24 c do M6 (agrupar a FNRH sem integração) foi cumprida na M8 E19. A etapa `end-of-day-pending` (950) não mudou de lógica.
- `EndOfDayIssues.notifyGrouped`: com uma única pendência do tipo cuja referência é `FNRH_NOT_CONFIGURED_REFERENCE`, o aviso sai `"FNRH_SUBMISSION_PENDING: FNRH sem integração configurada"` em vez do UUID; os demais avisos não mudam (uma pendência: a referência; mais: `"<n> pendência(s)"`).
- Teste novo `EndOfDayFnrhGroupedPendingTest` (`@EndOfDayIntegrationTest`): dois fechamentos desligados com uma pendência agrupada e a mesma referência, um fechamento ligado com uma pendência por submissão, o aviso e o relatório HTTP listando cada submissão. Os testes `EndOfDayPendingItemsTest`, `EndOfDayPendingIssuesTest` e `EndOfDayPendingFormatTest` passaram a ligar a FNRH (`iam.enableFnrh()` com o WireMock `FnrhTestServer`, restaurando com `resetFnrhSettings()` em `finally`) para continuar provando o formato por submissão.
- Aresta `endofday -> reporting` inalterada (as três operações da `ReportingApi`); o `endofday` usa também a constante `EndOfDayPendingItem.FNRH_NOT_CONFIGURED_REFERENCE` da raiz do `reporting`.

### 3. Nota `ZenyHotelManager - Módulo fnrh` (complementa "Job, métrica e view")

- View nova `fnrh.report_integration_status` (M8 E19), parte da API do módulo: uma linha, coluna `configured boolean` = `enabled AND username, password, default_cpf não nulos` (a mesma regra de `SettingsFnrhConnectionSource.current()`). Ficam fora: usuário, senha, CPF, ambiente e versão. Só `SELECT` para o papel da aplicação. Contrato testado em `FnrhReportViewsTest`.

### 4. Nota `ZenyHotelManager - Schemas, migrações e views de relatório` (complementa)

- Migração `fnrh/V2026_11_27_1800__create_fnrh_report_integration_status.sql` (só `CREATE VIEW` mais GRANT/REVOKE). O timestamp `2026_11_27_1800`, anterior à data da etapa, é deliberado: fica depois das migrações da branch estacionada do M7 (até `V2026_11_27_1700`, em `roadmap/m7-pagamentos-fiscal`), para a integração futura do M7 não ficar fora de ordem no Flyway em banco de produção. É a última migração da `main`. A branch do M7, ao ganhar migração nova, precisa de timestamp posterior a `V2026_11_27_1800`.
- Views do `fnrh`: `report_submissions` e `report_integration_status`.

### 5. Nota `ZenyHotelManager - Estado por marco` e o hub (seção Estado) (complementa)

- M8 E19 `#concluida` em 2026-11-28. Recorte de inauguração de 03/12: E10, E11 e E19 concluídas; o recorte está completo.
- Revisão final (`revisor-seguranca`, opus): aprovado com ressalvas, 0 Crítico, 0 Importante, 6 Menores; os cinco de código foram corrigidos no `dc29219` (o sexto é esta captura). Revisão de arquitetura dispensada (view aditiva no padrão `report_*`).
- Teste intermitente conhecido (anterior à etapa, do M7): `payments.PaymentRequestAlertsTest` ("when the alert fails the FAILED and the attempt stay saved and the log has only the exception class") falha quando o UUID aleatório do pedido tem dígitos que o `CardNumberLogMasking` toma por número de cartão (ex.: `01a22187-6956-7658-9544-...` virou `01a*****-****-7658-****-...`); passou na repetição do gate.

## Contexto

Fechamento da etapa E19 do M8 do ZenyHotelManager, executada pelo orquestrador em lote, conforme a regra do projeto de publicar a captura `ZenyHotelManager - atualização <slug> Eyy` no fim de cada etapa que muda o descrito no brain.

## Origem

- Projeto: ZenyHotelManager, repositório `/home/caio/repos/ZenyHotelManager` (worktree `/home/caio/repos/ZenyHotelManager/.worktrees/m8-restaurante-distribuicao`).
- Branch `roadmap/m8-restaurante-distribuicao`; commits da etapa: `1bce4ed`, `b78a3a5`, `9dc845c`, `dc29219`.
- Insumo: `/home/caio/repos/ZenyHotelManager/.worktrees/m8-restaurante-distribuicao/.superpowers/sdd/2026-11-28-m8-restaurante-distribuicao-e19/captura-insumo.md`.
- Data: 2026-11-28.

## Por que registrar

Os temas reporting, endofday, fnrh, schemas e estado por marco mudam com a E19; o curador consolida quando o usuário processar a Inbox. Sessões seguintes devem ler esta captura antes de mexer nas pendências do fechamento, na FNRH ou em migrações do M7.

## Limitações e incertezas

- O conteúdo vem do insumo do orquestrador; o escriba não releu o código nem as notas de tema, e o curador confere a redação ao integrar.
- O SHA do merge na `main` não estava disponível; consta no handoff do roadmap.
- Nenhum push foi feito.

## Possíveis conexões

[[ZenyHotelManager]], [[ZenyHotelManager - Módulo reporting]], [[ZenyHotelManager - Módulo endofday]], [[ZenyHotelManager - Módulo fnrh]], [[ZenyHotelManager - Schemas, migrações e views de relatório]], [[ZenyHotelManager - Estado por marco]], [[2026-11-28 - ZenyHotelManager - atualização m8-restaurante-distribuicao E11 - b0bc7da6]]
