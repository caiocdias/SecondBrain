---
type: knowledge
status: processed
created: 2026-11-27
projects:
  - "[[ZenyHotelManager]]"
sources:
  - "[[2026-11-20 - ZenyHotelManager - atualização m6-operacao-fechamento E09 - af56646e]]"
---
# ZenyHotelManager - Módulo reporting

Referência técnica do projeto [[ZenyHotelManager]]. Módulo `reporting`: painel do dia, relatórios operacionais de governança e manutenção, relatório de pendências do fechamento e exportação CSV/XLSX. Estado: M6 E09 concluída, na branch `roadmap/m6-operacao-fechamento`, ainda fora da `main`. O snapshot `DailyStatistics` e o arquivo dos PDFs da data (`archiveDayReports`, `ReportingApi`) são da E23, e o fechamento os chama na E13. *Nota do curador:* a E23 foi concluída em 2026-11-20 (seção "`ReportingApi`: snapshot diário e arquivo dos PDFs (M6 E23)").

As seções de "Camada e dependências" a "Decisões da E09" são o texto proposto pela captura da E09 (resumo do agente a partir da seção "E09" do roadmap e do handoff dela; código e números do gate não foram reconferidos por ele). As views lidas estão em [[ZenyHotelManager - Schemas, migrações e views de relatório]]; o estado e o gate, em [[ZenyHotelManager - Estado por marco]] ("M6 E09"). As notas do curador estão marcadas como tal.

---

## Camada e dependências

- Pacote `com.zeny.hotel.reporting`, com dependências `shared` e `hotel`. A aresta `reporting → hotel` foi acrescentada à tabela da ARCHITECTURE §3.1 na mesma mudança. As arestas `reporting → printing` e `reporting → files` ficam para a E23. *(Acrescentadas pela E23: seção "`ReportingApi`: snapshot diário e arquivo dos PDFs (M6 E23)".)*
- O `reporting` consulta só views `report_*` publicadas pelos módulos donos (ARCHITECTURE §11), nunca tabelas internas nem classes de outros módulos. Regra ArchUnit própria confere isso, além do `ModularityTest`.
- Prova "só as views": `ReportingViewsOnlyTest` roda, por `SET ROLE`, todo método da porta de consulta com um papel que só tem `SELECT` nas views (padrão do `ChecklistReportsTest`). Os testes fazem `RESET ROLE` em `finally`.
- Período em datas é convertido no fuso do hotel.

## Permissões

Uma por assunto:

- `reporting.dashboard.read`: Gerente, Recepcionista, Governanta.
- `reporting.housekeeping.read`: Gerente, Governanta.
- `reporting.maintenance.read`: Gerente, Manutenção.
- `reporting.pending.read`: Gerente, Financeiro, Recepcionista.

## Relatórios

Cada um com JSON, `…/csv` e `…/xlsx`; 12 rotas em `/api/v1/reports/*`.

- `GET /api/v1/reports/day-panel?days=`: chegadas e saídas pela lista de "vendida" (inclui `CHECKED_OUT`); hospedados sem day use; ocupação de hoje e dos próximos dias pela regra da H9 (cortesia conta na ocupação e não no ADR; uso da casa não conta em nenhum), `null` sem capacidade ou acima de 999,9999%; UHs de hoje por status; OOO só de UH ativa.
- `GET /api/v1/reports/housekeeping?from=&to=`: por camareira, "UHs" = tarefas de UH concluídas e "créditos" = todas as tarefas; tempo médio por tipo de limpeza × tipo de UH por `worked_seconds` (considera pausas); taxa de reprovação `null` quando não há inspeção; tarefas voluntárias à parte.
- `GET /api/v1/reports/maintenance?from=&to=`: filtro pelo `opened_at`; OS por status e categoria; "concluídas" = as `DONE` abertas no período; tempo médio e custos dessas. Usa enums locais de status e categoria da OS, guardados por teste contra os CHECKs do banco; status ou categoria desconhecidos são ignorados no `byStatus` (o contrato não diz isso).
- `GET /api/v1/reports/end-of-day-pending`: contas abertas com saldo de reservas `CHECKED_OUT` (postings − payments, todas as contas da reserva), caixas `OPEN` e FNRH `PENDING`/`FAILED`/`INVALID`. Sem nome de hóspede.
- Nenhum relatório operacional de governança ou manutenção expõe dado pessoal de hóspede nem texto livre.

## Exportação

Rota própria por formato (precedente da ARCHITECTURE §7 "Documentos impressos"; não `?format=`).

- CSV: UTF-8 com BOM, separador `;`, decimal `,` (pt-BR), RFC 4180, neutralização de fórmula (`=`, `+`, `-`, `@` etc.) só em texto, sem estragar números negativos.
- XLSX (fastexcel): células tipadas; datas gravadas como texto ISO.
- `Cache-Control: no-store`; erros em problem+json.
- `ReportTable` é a estrutura comum que os relatórios montam e que os exportadores consomem (`ReportTable` e `ReportExport` ficam prontos para reuso pela E23).

## Testes

- Painel e agregados por diferença (antes e depois da semeadura), porque o banco de testes é compartilhado; dias dos testes em faixas de ano disjuntas por classe.
- `DayPanelApiTest`, `DayPanelServiceTest`, `HousekeepingReportApiTest`, `MaintenanceReportApiTest`, `EndOfDayPendingApiTest`, `ReportExportTest`, `ReportExportFormatTest`, `ReportTableTest`, `ReportingPermissionsTest`, `ReportingAttackTest` (401 nas 12 rotas, 403 cruzado, datas, texto livre fora dos arquivos, `=HYPERLINK` neutralizado, CHECKs, guarda dos enums locais) e `ReportingViewsOnlyTest`.
- Instabilidades conhecidas: `AssignmentPlanEarlyArrivalTest` e `HousekeepingOccurrenceListenerTest` falham ocasionalmente por estado do banco compartilhado. Um ponto de caixa de teste com nome `=HYPERLINK(...)` fica no banco compartilhado.

## Decisões da E09

Tomadas pelo orquestrador pela opção recomendada, sob autorização do usuário, **revisáveis**, sem confirmação do usuário:

- Exportação por rota própria por formato (o roadmap previa `?format=`).
- Permissões de relatório separadas por assunto; pendências também na Recepcionista.
- "UHs" conta só tarefa de UH; "créditos" conta todas; "concluídas" da manutenção são as `DONE` abertas no período.
- Datas como texto no XLSX.

Avisar o front desktop: rotas novas `/api/v1/reports/*` (painel, governança, manutenção, pendências), cada uma com JSON e arquivos `…/csv` e `…/xlsx`; permissões novas `reporting.dashboard.read`, `reporting.housekeeping.read`, `reporting.maintenance.read` e `reporting.pending.read`.

*Nota do curador (conferência por `git` em 2026-11-27, só leitura, no fechamento `a02cd7a`):* `ReportingModule.kt` tem `allowedDependencies = ["shared", "hotel"]`; as quatro permissões estão em `ReportingPermissions.kt`; `ReportsController.kt` mapeia `/reports` com `/day-panel`, `/housekeeping`, `/maintenance` e `/end-of-day-pending`, e `ReportExportsController.kt` as oito rotas `…/csv` e `…/xlsx` (12 no total); existem `ReportTable.kt`, `ReportExport.kt`, `JdbcReportingQueries.kt` e os testes citados, mais `HousekeepingReportServiceTest`, `MaintenanceReportServiceTest` e `ReportingContractTest`, não citados. Regras de cálculo, neutralização e ArchUnit não conferidas.

## `ReportingApi`: snapshot diário e arquivo dos PDFs (M6 E23)

Origem: [[2026-11-20 - ZenyHotelManager - atualização m6-operacao-fechamento E23 - c0ccfce5]] (item 1; resumo do agente a partir do handoff da E23 no roadmap; a divergência entre handoff e código não foi verificada por ele; em divergência, vale o código). **Complementa** as seções da E09. Decisões da E23 e notas para a E13 em [[ZenyHotelManager - Estado por marco]] ("M6 E23"); gravação pelo servidor em [[ZenyHotelManager - Módulo files]].

**`ReportingApi`** (raiz do módulo `reporting`, sem permissão; fachada `ReportingApiService` com `TransactionTemplate`, porque escrita de sistema não leva `@Audited`; precedente: `PrintingApiService`).

- `snapshotDailyStatistics(date)`:
  - roda na transação de quem chama, em READ COMMITTED;
  - grava `reporting.daily_statistics` com `ON CONFLICT DO NOTHING` e releitura: uma linha por data, sem recálculo (idempotente);
  - contagens disjuntas `sold AND NOT day_use` por `NORMAL`, `COURTESY` e `HOUSE_USE`;
  - disponíveis = `total − out_of_order`;
  - chegadas e saídas como no painel; no-shows; cancelamentos por `cancelled_at` no fuso do hotel;
  - receitas por `revenue_group`, sem `pass_through` e sem `TAXES`;
  - ocupação = (vendidas + cortesia) ÷ disponíveis, pela regra única `Occupancy`, compartilhada com o painel (regra Q-15: cortesia entra na ocupação, uso da casa não);
  - ADR e RevPAR saem da receita `ROOM` dos lançamentos (inclui day use), arredondamento `HALF_EVEN`, só no `Money`; o ADR fica um pouco acima da diária média.
- `archiveDayReports(date)`:
  - `REQUIRES_NEW` por tipo de relatório, com trava consultiva por (data, tipo) antes de conferir se já existe;
  - o snapshot da data precisa estar confirmado (commitado) antes. O KDoc explica a autoespera e o `55P03` (`lock_timeout`);
  - gera o PDF `reporting.day-report` (resumo, painel das UHs e pendências do momento, sem nome de hóspede), renderizado pelo `printing`;
  - grava por `FilesApi.store` como anexo sensível, com o id da linha do índice como dono;
  - registra o índice `reporting.archived_report`. Uma vez por data e tipo.

**Tabelas** (primeira migração do schema `reporting`; default de privilégios só `SELECT, INSERT`; tabelas só de inserção):

- `reporting.daily_statistics`: um snapshot por data;
- `reporting.archived_report`: índice dos PDFs arquivados; `fileId` é `UUID` (sem aresta para `files` no nível de tipos do chamador, como `endofday`).

**Finalidade, permissão e endpoint:**

- finalidade de arquivo `reporting.day-report`: PDF, 5 MB, sensível, `serverOnly`; download exige `reporting.archive.read`;
- permissão nova `reporting.archive.read` (modelos Gerente e Financeiro);
- `GET /api/v1/reports/archive?date=`: devolve tipo, id do anexo e criado em (sem URLs). O download sai pela URL do `files`, com trilha.

**Arestas de dependência:** `reporting → printing` e `reporting → files`, só pela raiz (API) de cada módulo; conferidas pelo `ModularityTest` e pelo ArchUnit. Já constavam da ARCHITECTURE §3.1. Teste `ReportingViewsOnlyTest` e ArchUnit garantem que o `reporting` não lê tabela interna de outros módulos (só views).

Testes de referência: `DailyStatisticsSnapshotTest`, `DailyStatisticsCalculatorTest`, `DayReportsArchiveTest`, `ReportingViewsOnlyTest`, `ReportingWebAuthorizationTest`, `DailyStatisticsAttackTest`.

Menores da revisão final, para o handoff: o `shouldNotContain "Ataque"` genérico no `DailyStatisticsAttackTest`; os dados que esse teste deixa no banco compartilhado (conta aberta com saldo, lançamento ROOM na data corrente).

*Nota do curador (conferência por `git` em 2026-11-27, só leitura, no fechamento `e1cc451`):* `ReportingModule.kt` tem `allowedDependencies = ["shared", "hotel", "printing", "files"]`; `ReportingApi.kt` declara `fun snapshotDailyStatistics(date: LocalDate): DailyStatisticsSnapshot` (linha 69) e `fun archiveDayReports(date: LocalDate): List<ArchivedReport>` (linha 87); existem `application/ReportingApiService.kt`, `application/DayReportsArchive.kt`, `domain/DailyStatisticsCalculator.kt`, as migrações `reporting/V2026_11_20_1000__grant_reporting_to_app_role.sql`, `1001__create_daily_statistics.sql` e `1002__create_archived_report.sql`, `reporting.day-report` em `ReportingFilePurposes.kt`, `reporting.archive.read` em `ReportingPermissions.kt`, `@GetMapping("/archive")` no `ReportsController.kt` e os testes citados (`ReportingWebAuthorizationTest` fica no pacote `architecture`). Fórmulas e travas não conferidas.

## Pendências do fechamento pela `ReportingApi` (M6 E13)

Origem: [[2026-11-20 - ZenyHotelManager - atualização m6-operacao-fechamento E13 - a78fbc91]] (item 2; resumo do agente extraído do handoff da E13; em divergência, vale o código). **Complementa** a seção da E23. Quem chama é a etapa `end-of-day-pending` (950) de [[ZenyHotelManager - Módulo endofday]].

- `ReportingApi.endOfDayPendingItems()`, na raiz do `reporting`, devolve a lista de itens pendentes do fechamento. É uma terceira operação ao lado de `snapshotDailyStatistics` e `archiveDayReports`.
- Tipos `EndOfDayPendingKind` (`FOLIO_OPEN_BALANCE`, `CASHIER_SHIFT_OPEN`, `FNRH_SUBMISSION_PENDING`) e `EndOfDayPendingItem`.
- Não confere permissão (como as outras operações da `ReportingApi`); lê pela mesma consulta do relatório de pendências da E09 (permissão `reporting.pending.read` no endpoint).
- O `detail` do item não traz saldo, nome de ponto de caixa nem `lastFailure`: só número, código e status.
- Testes: `EndOfDayPendingItemsTest`, `EndOfDayPendingIssuesTest`, `EndOfDayPendingFormatTest`.

*Nota do curador (conferência por `git` em 2026-11-27, só leitura, no `42f4392`):* `ReportingApi.kt` declara `enum class EndOfDayPendingKind` (linha 57, com os três valores) e `fun endOfDayPendingItems(): List<EndOfDayPendingItem>` (linha 119); os três testes existem (`EndOfDayPendingItemsTest` no pacote `reporting`, os outros dois no `endofday`).

---

## Proveniência

- 2026-11-27 — [[2026-11-20 - ZenyHotelManager - atualização m6-operacao-fechamento E09 - af56646e]] (capture_id: af56646e-fe52-47db-9e35-be806e26ba13): nota criada com o módulo `reporting` da M6 E09 (item 1 da captura: camada e dependências, permissões, relatórios, exportação, testes, decisões) e o aviso ao front (item 5); nota do curador com a conferência por `git`.
- 2026-11-27 — [[2026-11-20 - ZenyHotelManager - atualização m6-operacao-fechamento E23 - c0ccfce5]] (capture_id: c0ccfce5-c596-43e6-bc0d-49719675555a): `ReportingApi` (`snapshotDailyStatistics`, `archiveDayReports`), tabelas do schema `reporting`, finalidade `reporting.day-report`, permissão `reporting.archive.read`, `GET /api/v1/reports/archive`, arestas e testes (item 1 da captura), na seção nova "`ReportingApi`: snapshot diário e arquivo dos PDFs (M6 E23)"; marcas do curador na linha de estado e nas arestas; nota do curador com a conferência por `git`.
- 2026-11-27 — [[2026-11-20 - ZenyHotelManager - atualização m6-operacao-fechamento E13 - a78fbc91]] (capture_id: a78fbc91-6fbf-434d-bf66-d5733e25d205): `ReportingApi.endOfDayPendingItems()`, `EndOfDayPendingKind` e `EndOfDayPendingItem` (item 2 da captura), na seção nova "Pendências do fechamento pela `ReportingApi` (M6 E13)"; nota do curador com a conferência por `git`.
