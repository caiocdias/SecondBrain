---
type: capture
status: archived
created: 2026-11-20
capture_id: c0ccfce5-c596-43e6-bc0d-49719675555a
projects:
  - "[[ZenyHotelManager]]"
---
# ZenyHotelManager - atualização m6-operacao-fechamento E23

## Conteúdo capturado

Atualização de fechamento da etapa **E23 (Snapshot diário e arquivo dos PDFs)** do M6. Cada bloco abaixo diz a nota de tema afetada e se o texto **substitui** ou **complementa** a nota. Tudo é resumo do agente a partir do handoff da E23 no roadmap (a divergência entre handoff e código não foi verificada nesta captura; ver "Limitações e incertezas").

### 1. Nota nova proposta: `ZenyHotelManager - Módulo reporting` (nota nova)

O módulo ainda não tem nota. A captura `2026-11-20 - ZenyHotelManager - atualização m6-operacao-fechamento E09 - af56646e` (pendente na Inbox) traz a parte da E09. O texto abaixo é o da E23 e complementa essa captura.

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

### 2. `ZenyHotelManager - Módulo files` (complementa)

- `FilesApi.store(purpose, ownerEntityId, name, content)`: grava conteúdo pelo servidor. Cifra se a finalidade é sensível, calcula SHA-256, apaga o objeto no rollback, grava a trilha `files.file.store`, deixa `createdBy` nulo quando não há ator (sistema) e recusa finalidade com reencode.
- `FilePurpose.serverOnly`: finalidade que só o servidor grava. O `POST /api/v1/files` recusa com `400 UNKNOWN_FILE_PURPOSE` antes da autorização, inclusive para o Administrador.
- A gravação comum foi extraída para `StoredFileWriter` (usado pelo upload e pelo `store`).
- Isto complementa o que a nota dizia sobre a D-E11-7 (a `FilesApi` não gravava conteúdo pelo servidor e `readContent` só lia anexo comum).

### 3. `ZenyHotelManager - Eventos e jobs` (complementa)

O `OutboxMetrics.refresh()` (M2, `@Scheduled`) passou a ser serializado por um `ReentrantLock`, com o `now` capturado dentro do lock (commit `d94718a`, rodada 2). Antes, um refresh mais antigo que terminasse depois sobrescrevia o snapshot do mais novo (o `OutboxMetricsTest` falhou com idade 359,971 fora de [360, 420]). O `OutboxMetricsOrderingTest` prova a ordem (vermelho antes, verde depois). Ressalvas da revisão: o `withLock` não tem prazo (hoje só o `@Scheduled` chama em produção; trocar por `tryLock` se surgir outro chamador); a consulta do `read()` não tem `statement_timeout` (fora do escopo).

### 4. `ZenyHotelManager - Schemas, migrações e views de relatório` (complementa)

Primeira migração do schema `reporting`: tabelas `daily_statistics` e `archived_report`, privilégios padrão só `SELECT, INSERT`, tabelas só de inserção (sem `UPDATE`/`DELETE`). Âncora no `DatabaseRolesTest`.

### 5. `ZenyHotelManager - Ambiente, banco, chaves e build` (complementa)

DNS do WSL nos gates (2026-11-20): o `resolv.conf` desta máquina (`nameserver 10.255.255.254`, `search Home 8.8.8.8`) leva cerca de 40 s para recusar um nome inexistente, e o `SerproFnrhGatewayAttackTest` (host `.invalid`, limite de 10 s) falha. Contorno: rodar o Gradle com `LOCALDOMAIN=" " RES_OPTIONS="timeout:1 attempts:1"` só no processo, com `--no-daemon`. Recomendação do orquestrador: corrigir o resolvedor da distro (por exemplo, tirar o `8.8.8.8` da linha `search`), que é configuração da máquina e fica com o usuário. Duração dos gates sob carga de outra sessão: de cerca de 27 a 54 min (houve estouros de 30 e 40 min sem falha de teste, e o gate final levou 29m 49s).

### 6. `ZenyHotelManager - Estado por marco` (complementa)

- M6 **E23 `#concluida` em 2026-11-20**, na branch `roadmap/m6-operacao-fechamento`, sem merge na `main` até o fim do lote.
- Gate final em `d94718a`: `BUILD SUCCESSFUL in 29m 49s`, 4870 testes, 0 falhas (inclui `ModularityTest`, ArchUnit, detekt, ktlint, `checkOpenApi` e `koverVerify`), com o resolvedor ajustado.
- Verificação mecânica: `check_test_integrity.py --base 7b57e03` exit 1, com 1 `ASSERCAO_REMOVIDA` no `ModularityTest`, julgado justificado pelas revisões; `osv-scanner` sem mudança de lockfiles (0 Critical, 0 High); `check-api-breaking.sh` sem `ERR`.
- Revisão de arquitetura do plano aprovada na rodada 2 (rodadas 0 e 1 bloquearam por Importantes). Revisão final (`revisor-seguranca`) aprovada com ressalvas, sem Crítico nem Importante.
- Decisão: a E13 passa a depender da E23 (e não mais direto da E09), conforme H23. A E13 está `#em-andamento` na branch (só plano).

**Decisões para o usuário (tomadas pela opção recomendada, sob a autorização de 2026-11-19, revisáveis):**

- PDF sensível sem nome de hóspede: o PDF arquivado continua anexo sensível (tem códigos de reserva, saldos e ids de operador). A premissa "com nome" da H23 c não se confirmou, porque as views não publicam nome.
- Finalidade só do servidor (`serverOnly`).
- Lista sem URLs: a lista do arquivo devolve ids, e o download sai pelo `files` (o roadmap dizia "devolve URLs assinadas").
- ADR pela receita `ROOM` dos lançamentos (inclui day use), um pouco acima da diária média.
- Sem endpoint HTTP do snapshot: os KPIs são do M10.
- Sem trilha própria para o snapshot e o índice (escrita de sistema; o anexo tem `files.file.store`).
- DNS do WSL nos gates (ver bloco 5).

**Notas para a E13:**

- Chamar `snapshotDailyStatistics` numa etapa e `archiveDayReports` noutra, com commit entre elas. Na mesma transação, o arquivo falha por `lock_timeout` em toda tentativa.
- Fechamento automático: o arquivo é `REQUIRES_NEW` por tipo e o `files.store` funciona sem ator.
- Painel no PDF: o painel das UHs é o da data operacional corrente; vale o da data que fecha enquanto a etapa rodar antes do avanço.
- Medir a duração do render na métrica da E10.
- `ArchivedReport.fileId` é `UUID`, o que evita a aresta `endofday → files`.

Menores da revisão final, para o handoff: o `shouldNotContain "Ataque"` genérico no `DailyStatisticsAttackTest`; os dados que esse teste deixa no banco compartilhado (conta aberta com saldo, lançamento ROOM na data corrente).

## Contexto

Fim da E23 na execução do roadmap M6 (`orquestrador`), conforme a regra do `CLAUDE.md` do projeto: ao fim de etapa que muda algo descrito no brain, publicar a captura de atualização com o texto novo ou alterado por nota afetada.

## Origem

- Projeto: ZenyHotelManager (`/home/caio/repos/ZenyHotelManager`).
- Fonte: handoff da E23 (seção "E23 — Snapshot diário e arquivo dos PDFs", subseção "Evidências e handoff") em `docs/roadmaps/roadmap-m6-operacao-fechamento.md`, worktree `/home/caio/repos/ZenyHotelManager/.worktrees/m6-operacao-fechamento`, branch `roadmap/m6-operacao-fechamento`, commit `e1cc451`.
- Plano: `docs/superpowers/plans/2026-11-20-m6-operacao-fechamento-e23.md` (não lido para esta captura).
- Captura equivalente: não há captura da E23 na Inbox. A da E09 (`af56646e`) é anterior e complementar.

## Por que registrar

Permitir ao curador criar a nota `ZenyHotelManager - Módulo reporting` e atualizar `files`, `Eventos e jobs`, `Schemas, migrações e views de relatório`, `Ambiente, banco, chaves e build` e `Estado por marco`.

## Limitações e incertezas

- O texto foi extraído do handoff; o código do worktree não foi conferido. O pedido diz que, em divergência, vale o código.
- A E23 está só na branch, sem merge na `main`; hashes de commit podem mudar se a branch for reescrita.
- Detalhes das fórmulas além do que o handoff lista (por exemplo, a definição exata de `sold` e `revenue_group`) não foram verificados no código.

## Possíveis conexões

- [[ZenyHotelManager]]
- [[ZenyHotelManager - Estado por marco]]
- [[ZenyHotelManager - Módulo files]]
- [[ZenyHotelManager - Módulo printing]]
- [[ZenyHotelManager - Eventos e jobs]]
- [[ZenyHotelManager - Schemas, migrações e views de relatório]]
- [[ZenyHotelManager - Ambiente, banco, chaves e build]]
- [[2026-11-20 - ZenyHotelManager - atualização m6-operacao-fechamento E09 - af56646e]]
