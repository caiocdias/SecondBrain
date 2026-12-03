---
type: capture
status: archived
created: 2026-11-20
capture_id: a78fbc91-6fbf-434d-bf66-d5733e25d205
---
# ZenyHotelManager - atualização m6-operacao-fechamento E13

Captura de fim de etapa: M6 E13 (Snapshot e arquivo do fechamento). Complementa a captura da E23 (`2026-11-20 - ZenyHotelManager - atualização m6-operacao-fechamento E23 - c0ccfce5`), ainda pendente na Inbox, e tem o mesmo critério: cada bloco abaixo diz qual nota afeta e se substitui ou complementa o texto dela.

## Conteúdo capturado

Resumo do agente, extraído do handoff da E13 (fonte em "Origem"). Em divergência com o texto, vale o código da branch.

### 1. Nota `ZenyHotelManager - Módulo endofday` (complementa; a lista de etapas substitui a das "8 etapas")

**Etapas novas**, em `endofday/application/steps/`:

- `daily-statistics` (ordem 800): chama `ReportingApi.snapshotDailyStatistics(date)` na transação da própria etapa.
- `end-of-day-reports` (ordem 900): chama `ReportingApi.archiveDayReports(date)`, que roda `REQUIRES_NEW` por tipo e só enxerga o snapshot já confirmado pela etapa 800 (por isso são etapas separadas, com commit entre elas; na mesma transação o arquivo falha por `lock_timeout` em toda tentativa).
- `end-of-day-pending` (ordem 950): cria uma `EndOfDayIssue` por item de `ReportingApi.endOfDayPendingItems()`. Referência da pendência = id do item. `NOT_APPLICABLE` quando não há itens. A 950 foge do passo de 100 em 100 por decisão (etapa própria para as pendências) e a exceção está registrada no KDoc do contrato de etapa.
- Nenhuma das três captura exceção: falha deixa a execução `FAILED` e retomável, com a data parada (sem avanço).

**Dependência nova:** `endofday -> reporting`, só pela raiz do módulo e só com as três operações (`snapshotDailyStatistics`, `archiveDayReports`, `endOfDayPendingItems`). O `ModularityTest` confere a aresta exata. A ARCHITECTURE §3.1 recebeu a anotação do alcance na linha `endofday`, e a §13 lista as 11 etapas. Não há aresta `endofday -> files`: o `ArchivedReport.fileId` é `UUID`.

**As 11 etapas na ordem** (100 a 1000, com 800, 900 e 950 novas): as oito da E11 nas ordens que a nota já registra, mais `daily-statistics` (800), `end-of-day-reports` (900), `end-of-day-pending` (950); o avanço da data segue sendo a última (1000). As oito anteriores não mudaram.

**Tipos de pendência novos** (nas `EndOfDayIssue` da etapa 950):

- `FOLIO_OPEN_BALANCE`
- `CASHIER_SHIFT_OPEN`
- `FNRH_SUBMISSION_PENDING`

**Formato da mensagem:** `"<kind>: <detail>"`, onde o `detail` leva só número, código e status (sem saldo, sem nome de ponto de caixa, sem `lastFailure`, sem dado pessoal). O formato exato é coberto por `EndOfDayPendingFormatTest`.

**Obrigação herdada, cumprida:** o teste do keep-alive da E10 agora existe: `EndOfDayKeepAliveTest` (keep-alive sob etapa longa). Na rodada 1 do fim da etapa ele deixou de depender da hora: parte de `ClockProvider.now()` (o falso da trava partia de 21:00Z e o `KeepAliveLockProvider` compara com o `ClockProvider` real) e o oráculo foi provado (sem keep-alive fica vermelho).

**Duração medida (risco do render de PDF):** o `run_step` dá 0 ms nos testes porque o relógio dos testes fica parado. Por relógio de parede, numa data sem movimento: `daily-statistics` cerca de 7 ms e `end-of-day-reports` cerca de 40 ms (render de 20 a 30 ms). A duração com movimento real entra no `zeny.endofday.run.duration` da E10.

**Compatibilidade:** fechamentos anteriores à etapa continuam válidos; datas sem snapshot não quebram painel nem relatórios (`EndOfDayPreE13RunTest`, `EndOfDayPreE13VariantsTest`). Datas fechadas antes do deploy ficam sem snapshot e sem PDF, sem recomposição.

**Sem** endpoint novo, migração ou mudança em `api/openapi.yaml`. O `GET .../runs/{id}/issues` passa a devolver também essas pendências (ver decisões).

### 2. Proposta de nota `ZenyHotelManager - Módulo reporting` (complementa a captura da E23)

- `ReportingApi.endOfDayPendingItems()`, na raiz do `reporting`, devolve a lista de itens pendentes do fechamento. É uma terceira operação ao lado de `snapshotDailyStatistics` e `archiveDayReports`.
- Tipos `EndOfDayPendingKind` (`FOLIO_OPEN_BALANCE`, `CASHIER_SHIFT_OPEN`, `FNRH_SUBMISSION_PENDING`) e `EndOfDayPendingItem`.
- Não confere permissão (como as outras operações da `ReportingApi`); lê pela mesma consulta do relatório de pendências da E09 (permissão `reporting.pending.read` no endpoint).
- O `detail` do item não traz saldo, nome de ponto de caixa nem `lastFailure`: só número, código e status.
- Testes: `EndOfDayPendingItemsTest`, `EndOfDayPendingIssuesTest`, `EndOfDayPendingFormatTest`.

### 3. Nota `ZenyHotelManager - Testes de integração` (complementa)

- **Sonda `PrintingRenderProbe`:** usada por `EndOfDayReportsFailureTest` para forçar a falha do render do PDF (data parada, execução retomável por HTTP com aprovação).
- **Efeito sobre os testes do fechamento:** todo fechamento real nos testes passa a renderizar o PDF e a levantar as pendências que outros testes deixaram no banco isolado (contas com saldo, turnos de caixa abertos, submissões FNRH `PENDING`). Os testes devem filtrar por `step_name` ou pelas próprias referências; 15 testes existentes que afirmavam a lista exata de pendências passaram a excluir a etapa 950 ou a olhar só a etapa que testam (`EndOfDayAdvanceStepTest` olha só as pendências da etapa de avanço). Filtros `step_name <> ...` descartam nulos (há guarda).
- **Relógio:** o teste de keep-alive deve partir de `ClockProvider.now()`, nunca de hora fixa.
- **Fragilidade:** `SerproFnrhGatewayAttackTest`, com `readTimeout` de 100 ms ao WireMock local, é frágil sob carga (falhou uma vez no gate de `591a4bf` e passou na repetição).
- Outros Menores: `EndOfDayReportingIdentityTest` não afirma a falha antes do `settle`; `EndOfDayPreE13VariantsTest` não afirma `attempts = 1` das etapas 100 a 300; WARN de fonte do PDFBox nos testes.
- Gates desta máquina: 21 a 30 min ociosa e até 54 min com outra sessão; usar `timeout 3600` e o resolvedor DNS ajustado (`LOCALDOMAIN=" " RES_OPTIONS="timeout:1 attempts:1"`, só no processo do Gradle), conforme a E23.

### 4. Nota `ZenyHotelManager - Estado por marco` (complementa)

- M6 E13 `#concluida` em 2026-11-20, na branch `roadmap/m6-operacao-fechamento` (HEAD `42f4392`), ainda sem merge na `main`.
- Gate em `591a4bf`: `BUILD SUCCESSFUL in 23m 20s`, 4884 testes, 0 falhas (inclui `ModularityTest`, ArchUnit, detekt, ktlint, `checkOpenApi` e `koverVerify`). Em `c1e41f3` (fim da construção): 22m 13s, 4878 testes. Verificação mecânica `check_test_integrity.py --base 3f0ffaa` exit 0; `osv-scanner` sem Critical nem High.
- Revisão de segurança final: aprovada com ressalvas, sem Crítico nem Importante.

**Decisões para o usuário** (tomadas pela opção recomendada, revisáveis):

- **Terceira operação na aresta `endofday -> reporting`** (`endOfDayPendingItems`), contra a letra da nota da E13 ("não amplie além da API de snapshot e arquivo") e a favor do escopo ("pendências da E09 registradas como `EndOfDayIssue`"). O `revisor-arquitetura` julgou que não cabe ao usuário pela §3.1; alternativas descartadas no plano (D3). O `arquiteto` ajusta o texto da nota.
- **Pendências também com `endofday.runs.read`:** o subconjunto (sem saldo, sem nome de ponto de caixa, sem `lastFailure`) do relatório de `reporting.pending.read` sai também em `GET .../runs/{id}/issues`; os modelos de role das duas permissões coincidem.
- **Etapa própria `end-of-day-pending` (950),** fora do passo de 100 em 100, registrada no KDoc do contrato.
- **FNRH sem integração configurada (Q-12):** as submissões ficam `PENDING` para sempre (`NOT_CONFIGURED`), e cada fechamento levanta uma pendência por submissão acumulada, sem limite. É o comportamento pedido, mas vira ruído num hotel sem a FNRH. Recomendado: tratar no M8 (agrupar por tipo com a FNRH desligada) ou na homologação.
- **Datas fechadas antes do deploy** ficam sem snapshot e sem PDF, sem recomposição (D5), para os KPIs do M10.

**Notas para a E12 (gate do marco):**

- O fechamento real tem 11 etapas; o cenário da Fase 1 deve conferir o snapshot, o `DAY_REPORT` e as pendências da data.
- Menores para quem tocar nesses testes: ver "Testes de integração" acima.
- Gates: usar `timeout 3600` e o resolvedor ajustado.

## Contexto

Fim da etapa E13 do roadmap M6 (Operação diária e fechamento), executada pelo orquestrador na branch `roadmap/m6-operacao-fechamento`. Depende da E23 (API de snapshot e arquivo do `reporting`) e da E11 (motor do fechamento).

## Origem

- Projeto: ZenyHotelManager (`/home/caio/repos/ZenyHotelManager`).
- Roadmap: `docs/roadmaps/roadmap-m6-operacao-fechamento.md`, seção "E13 — Snapshot e arquivo do fechamento", subseção "Evidências e handoff", no commit `42f4392` da branch `roadmap/m6-operacao-fechamento` (worktree `/home/caio/repos/ZenyHotelManager/.worktrees/m6-operacao-fechamento`).
- Plano da etapa: `docs/superpowers/plans/2026-11-20-m6-operacao-fechamento-e13.md` (não consultado nesta captura).
- Commits da etapa: `aa1bd81` (plano) e `3f0ffaa` (início) até `591a4bf`; Task 1 `30cd5b3`; Task 2 `bede8c6` e `7cb12be`; testador `ac6528e` e `c8baa81`; rodada 1 `591a4bf`.

## Por que registrar

O curador integra o texto nas notas de tema e no Estado do hub quando a Inbox for processada; as notas hoje descrevem só 8 etapas do fechamento.

## Limitações e incertezas

- O texto vem do handoff; o código não foi relido, e os nomes de teste e de classe são os do handoff. Em divergência, vale o código.
- O commit `42f4392` ainda não tem merge na `main`; o estado pode mudar se o lote for retrabalhado.
- A lista das "oito etapas anteriores" e suas ordens não foram reproduzidas aqui; o curador deve confirmá-las na nota `Módulo endofday` e na ARCHITECTURE §13 da branch.
- Os temas "duração" e "gate" refletem a máquina do usuário sob carga variável.

## Possíveis conexões

- [[ZenyHotelManager - Módulo endofday]]
- [[ZenyHotelManager - Testes de integração]]
- [[ZenyHotelManager - Estado por marco]]
- [[ZenyHotelManager]]
- Captura pendente: [[2026-11-20 - ZenyHotelManager - atualização m6-operacao-fechamento E23 - c0ccfce5]] (`capture_id` começa com `c0ccfce5`; fonte da proposta da nota `Módulo reporting`).
