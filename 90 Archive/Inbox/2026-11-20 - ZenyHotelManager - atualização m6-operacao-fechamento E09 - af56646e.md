---
type: capture
status: archived
created: 2026-11-20
capture_id: af56646e-fe52-47db-9e35-be806e26ba13
---
# ZenyHotelManager - atualização m6-operacao-fechamento E09

## Contexto

Fechamento da etapa E09 (relatórios operacionais e painel do dia) do roadmap M6 do ZenyHotelManager. Resumo do agente a partir da seção "E09" do roadmap e do handoff dela; código e números do gate não foram reconferidos pelo escriba. A etapa está `#concluida` na branch `roadmap/m6-operacao-fechamento`, **sem merge na `main`**.

Esta captura traz o texto novo ou alterado de cada nota afetada. Notas afetadas: (1) nota nova "ZenyHotelManager - Módulo reporting"; (2) "ZenyHotelManager - Schemas, migrações e views de relatório"; (3) "ZenyHotelManager - Ambiente, banco, chaves e build"; (4) "ZenyHotelManager - Estado por marco" e o hub "ZenyHotelManager"; (5) aviso ao front desktop.

## Conteúdo capturado

### 1. Nota NOVA "ZenyHotelManager - Módulo reporting" (modelo de formato: "ZenyHotelManager - Módulo housekeeping")

Referência técnica do projeto ZenyHotelManager. Módulo `reporting`: painel do dia, relatórios operacionais de governança e manutenção, relatório de pendências do fechamento e exportação CSV/XLSX. Estado: M6 E09 concluída, na branch `roadmap/m6-operacao-fechamento`, ainda fora da `main`. O snapshot `DailyStatistics` e o arquivo dos PDFs da data (`archiveDayReports`, `ReportingApi`) são da E23, e o fechamento os chama na E13.

**Camada e dependências**

- Pacote `com.zeny.hotel.reporting`, com dependências `shared` e `hotel`. A aresta `reporting → hotel` foi acrescentada à tabela da ARCHITECTURE §3.1 na mesma mudança. As arestas `reporting → printing` e `reporting → files` ficam para a E23.
- O `reporting` consulta só views `report_*` publicadas pelos módulos donos (ARCHITECTURE §11), nunca tabelas internas nem classes de outros módulos. Regra ArchUnit própria confere isso, além do `ModularityTest`.
- Prova "só as views": `ReportingViewsOnlyTest` roda, por `SET ROLE`, todo método da porta de consulta com um papel que só tem `SELECT` nas views (padrão do `ChecklistReportsTest`). Os testes fazem `RESET ROLE` em `finally`.
- Período em datas é convertido no fuso do hotel.

**Permissões** (uma por assunto)

- `reporting.dashboard.read`: Gerente, Recepcionista, Governanta.
- `reporting.housekeeping.read`: Gerente, Governanta.
- `reporting.maintenance.read`: Gerente, Manutenção.
- `reporting.pending.read`: Gerente, Financeiro, Recepcionista.

**Relatórios** (cada um com JSON, `…/csv` e `…/xlsx`; 12 rotas em `/api/v1/reports/*`)

- `GET /api/v1/reports/day-panel?days=`: chegadas e saídas pela lista de "vendida" (inclui `CHECKED_OUT`); hospedados sem day use; ocupação de hoje e dos próximos dias pela regra da H9 (cortesia conta na ocupação e não no ADR; uso da casa não conta em nenhum), `null` sem capacidade ou acima de 999,9999%; UHs de hoje por status; OOO só de UH ativa.
- `GET /api/v1/reports/housekeeping?from=&to=`: por camareira, "UHs" = tarefas de UH concluídas e "créditos" = todas as tarefas; tempo médio por tipo de limpeza × tipo de UH por `worked_seconds` (considera pausas); taxa de reprovação `null` quando não há inspeção; tarefas voluntárias à parte.
- `GET /api/v1/reports/maintenance?from=&to=`: filtro pelo `opened_at`; OS por status e categoria; "concluídas" = as `DONE` abertas no período; tempo médio e custos dessas. Usa enums locais de status e categoria da OS, guardados por teste contra os CHECKs do banco; status ou categoria desconhecidos são ignorados no `byStatus` (o contrato não diz isso).
- `GET /api/v1/reports/end-of-day-pending`: contas abertas com saldo de reservas `CHECKED_OUT` (postings − payments, todas as contas da reserva), caixas `OPEN` e FNRH `PENDING`/`FAILED`/`INVALID`. Sem nome de hóspede.
- Nenhum relatório operacional de governança ou manutenção expõe dado pessoal de hóspede nem texto livre.

**Exportação** (rota própria por formato, precedente da ARCHITECTURE §7 "Documentos impressos"; não `?format=`)

- CSV: UTF-8 com BOM, separador `;`, decimal `,` (pt-BR), RFC 4180, neutralização de fórmula (`=`, `+`, `-`, `@` etc.) só em texto, sem estragar números negativos.
- XLSX (fastexcel): células tipadas; datas gravadas como texto ISO.
- `Cache-Control: no-store`; erros em problem+json.
- `ReportTable` é a estrutura comum que os relatórios montam e que os exportadores consomem (`ReportTable` e `ReportExport` ficam prontos para reuso pela E23).

**Testes**

- Painel e agregados por diferença (antes e depois da semeadura), porque o banco de testes é compartilhado; dias dos testes em faixas de ano disjuntas por classe.
- `DayPanelApiTest`, `DayPanelServiceTest`, `HousekeepingReportApiTest`, `MaintenanceReportApiTest`, `EndOfDayPendingApiTest`, `ReportExportTest`, `ReportExportFormatTest`, `ReportTableTest`, `ReportingPermissionsTest`, `ReportingAttackTest` (401 nas 12 rotas, 403 cruzado, datas, texto livre fora dos arquivos, `=HYPERLINK` neutralizado, CHECKs, guarda dos enums locais) e `ReportingViewsOnlyTest`.
- Instabilidades conhecidas: `AssignmentPlanEarlyArrivalTest` e `HousekeepingOccurrenceListenerTest` falham ocasionalmente por estado do banco compartilhado. Um ponto de caixa de teste com nome `=HYPERLINK(...)` fica no banco compartilhado.

**Decisões** (tomadas pelo orquestrador pela opção recomendada, sob autorização do usuário, **revisáveis**, sem confirmação do usuário)

- Exportação por rota própria por formato (o roadmap previa `?format=`).
- Permissões de relatório separadas por assunto; pendências também na Recepcionista.
- "UHs" conta só tarefa de UH; "créditos" conta todas; "concluídas" da manutenção são as `DONE` abertas no período.
- Datas como texto no XLSX.

### 2. "ZenyHotelManager - Schemas, migrações e views de relatório" (complemento)

- A lista "Publicadas" ganha, todas só sobre o próprio schema, sem texto livre, com `GRANT SELECT`/`REVOKE` por view: `rooms.report_room_status`, `rooms.report_out_of_order`, `housekeeping.report_tasks` (com `finished_at` e `worked_seconds`), `housekeeping.report_inspections` e `maintenance.report_work_orders`. (Antes, o `rooms` não publicava view.)
- CHECK do formato do número da OS no `maintenance`: migração `V2026_11_19_2100`, corrigida para o ano de 2000 a 9999 em `V2026_11_19_2101`; é a mesma regra do `DocumentNumber`. Motivo: testes gravavam OS por SQL com número fora do formato e a listagem de OS dava 500.

### 3. "ZenyHotelManager - Ambiente, banco, chaves e build" (complemento)

- Biblioteca XLSX: `org.dhatim:fastexcel` 0.20.2 pelo catálogo `gradle/libs.versions.toml`; o `fastexcel-reader` só entra nos testes (para reler os arquivos exportados).
- `gradle.lockfile` com 431 pacotes (e `buildscript-gradle.lockfile` com 74). `osv-scanner`: 0 Critical e 0 High; 2 Medium e 3 Low anteriores à etapa.

### 4. "ZenyHotelManager - Estado por marco" e o hub "ZenyHotelManager"

- M6: E22, E07, E08 e E09 `#concluida` na branch `roadmap/m6-operacao-fechamento`, sem merge na `main`. Total: 20 de 23 etapas concluídas; pendentes E23, E13 e E12.
- Hub: acrescentar à lista de módulos "ZenyHotelManager - Módulo reporting: painel do dia, relatórios de governança e manutenção, pendências do fechamento, exportação CSV/XLSX (M6 E09)".
- Evidências da E09 (do handoff): gate final em `8411ffd`, `BUILD SUCCESSFUL`, 4836 testes, 0 falhas; `check_test_integrity.py --base e9f5df2` exit 0; `check-api-breaking.sh` sem `ERR`; revisão final `revisor-seguranca` aprovada com ressalvas, sem Crítico nem Importante no código. Commits de `e956a91` a `8411ffd`, mais o fechamento `a02cd7a`.

### 5. Aviso ao front desktop

- Rotas novas `/api/v1/reports/*` (painel, governança, manutenção, pendências), cada uma com JSON e arquivos `…/csv` e `…/xlsx`.
- Permissões novas: `reporting.dashboard.read`, `reporting.housekeeping.read`, `reporting.maintenance.read` e `reporting.pending.read`.

## Origem

- Projeto ZenyHotelManager, branch `roadmap/m6-operacao-fechamento`, commit `a02cd7a`, sem merge na `main`.
- Roadmap (seção "E09", com o handoff): `/home/caio/repos/ZenyHotelManager/.worktrees/m6-operacao-fechamento/docs/roadmaps/roadmap-m6-operacao-fechamento.md`.
- Plano: `/home/caio/repos/ZenyHotelManager/.worktrees/m6-operacao-fechamento/docs/superpowers/plans/2026-11-19-m6-operacao-fechamento-e09.md` (não lido pelo escriba; os dados vêm do handoff e do pedido do orquestrador).

## Limitações e incertezas

- Nomes de arquivos e classes além dos citados no handoff não foram conferidos no código.
- Os itens 4 e 5 (estado e aviso) seguem o pedido do orquestrador; a contagem 20 de 23 não foi reconferida pelo escriba.
- Os caminhos locais dependem da worktree, que desaparece após o merge.

## Possíveis conexões

[[ZenyHotelManager]], [[ZenyHotelManager - Módulo housekeeping]], [[ZenyHotelManager - Schemas, migrações e views de relatório]], [[ZenyHotelManager - Ambiente, banco, chaves e build]], [[ZenyHotelManager - Estado por marco]]. Capturas relacionadas: E07 e E08 do mesmo marco (2026-11-19).
