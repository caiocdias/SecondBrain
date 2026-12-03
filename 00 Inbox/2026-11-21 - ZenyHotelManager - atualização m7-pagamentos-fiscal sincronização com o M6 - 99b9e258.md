---
type: capture
status: inbox
created: 2026-11-21
capture_id: 99b9e258-7a99-4638-a0de-9d713ebdfaad
---
# ZenyHotelManager - atualização m7-pagamentos-fiscal sincronização com o M6

## Conteúdo capturado

Sincronização do roadmap do M7 com o código depois do gate do M6 (pré-requisito atendido), feita em 2026-11-21 pela sessão `claude --agent arquiteto`, com a skill `development-roadmap` no modo atualização (regra 2 de `docs/roadmaps/README.md`). Ela também mexeu no M8 (E17 e E19), no M6 (nota da E13) e no `README.md` dos roadmaps. O curador integra; esta captura apenas propõe o texto, um bloco por nota afetada.

### 1. `ZenyHotelManager - Estado por marco` (complementa o item do M6/M7)

- Em 2026-11-21, o roadmap do M7 foi sincronizado com o código depois do gate do M6 (pré-requisito atendido).
- O M7 passa a ter **13 etapas**: etapa nova **E13 "Métricas do fechamento no primeiro boot e Menores dos roteiros do gate"**, no bloco "Manutenção herdada do M6", antes da E01, sem dependências, revisão humana não. O gate E12 do M7 passou a depender dela.
- O M8 passa a ter **19 etapas**: etapa nova **E19 "Pendências da FNRH agrupadas com a integração desligada"** (bloco "Prontidão para operação real", sem dependências, revisão humana não; o gate E13 do M8 depende dela), e a **E17** foi ampliada com os advisories de build.
- E09, E10 e E11 do M7 seguem `#bloqueada` pela Q-05 (e Q-02, Q-03 e Q-13).
- Próximo passo: primeiro lote do M7 com `claude --agent orquestrador`, que começa pela E13.

### 2. Hub `ZenyHotelManager`, seção "Estado" (substitui o "próximo passo" da captura "E12 (revisão humana)", `35eb7be8`)

- M7 sincronizado com o código em 2026-11-21 (13 etapas). Próximo passo: executar o primeiro lote do M7, que começa pela E13.

### 3. Decisões de 2026-11-21 (linha H8 do roadmap do M7), para `ZenyHotelManager - Estado por marco`

Decisões do usuário, pelas opções recomendadas:

- (a) O `WARN` do `EndOfDayMetrics` no primeiro boot e os Menores dos roteiros do gate vão para a nova **M7 E13**, antes da E01. Alternativas descartadas: distribuir na M7 E04 e no gate M7 E12, ou adiar ao M8.
- (b) Os advisories do `osv-scanner` anteriores ao M7 vão para a **M8 E17**, que já era dona do `opentelemetry-api`. Alternativas descartadas: corrigir na M7 E13, ou aceitar os de build como risco sem etapa.

Decisão do `arquiteto` (delegada pelo usuário, revisável): o agrupamento da H24 c do M6 virou a etapa própria **M8 E19**, e não parte do gate M8 E13 (o gate não aceita funcionalidade nova) nem da M8 E16 (expurgo, outro objetivo e irreversível).

### 4. `ZenyHotelManager - Módulo endofday` (complementa)

- O `WARN` do `EndOfDayMetrics` no boot com banco novo (o refresh roda antes de o hotel existir, cai em `IllegalStateException` e deixa os gauges `NaN` por até 30 s) tem dono: **M7 E13**, que trata "hotel ainda não criado" como "sem dado", sem `WARN`, e registra o padrão para as métricas de integração de `payments` e `fiscal`.
- A renovação das pré-autorizações do M7 entra na `CardPreAuthorizationsStep` existente (`card-pre-authorizations`, posição 600, hoje sempre `NOT_APPLICABLE`), na **M7 E04**.
- A nota da M6 E13 agora cita as três operações da aresta `endofday → reporting` (`snapshotDailyStatistics`, `archiveDayReports`, `endOfDayPendingItems`), cumprindo a H24 a do M6.
- As notas rejeitadas da RF-FEC-04 entram na **M7 E08** como um tipo novo de `EndOfDayPendingKind`, lido pelo `reporting` numa view `fiscal.report_*`, sem ampliar a aresta.
- O agrupamento das pendências `FNRH_SUBMISSION_PENDING` com a FNRH desligada fica na **M8 E19**; o relatório `GET /api/v1/reports/end-of-day-pending` continua listando cada submissão.

### 5. `ZenyHotelManager - Docker, observabilidade e CI` (complementa a seção do gate)

- Os Menores dos roteiros de `docker/gate/` têm dono na **M7 E13**:
  - a varredura em bytes crus não acha valor não-ASCII escapado pelo encoder JSON;
  - o `m6-roteiro.sh` tem laço de espera próprio e `RES_ID` global;
  - as linhas do log fora do JSON são só contadas;
  - o `gate.env` é sobrescrito no mesmo workdir;
  - o mock da FNRH faz templating sem escape JSON;
  - o `@tsv` dobra as barras.
- Nessa etapa, a entrada do `EndOfDayMetrics` sai da `WARN_ALLOWED` do `m5-roteiro.sh` e do `m6-roteiro.sh` e da tabela do `docker/gate/README.md`.
- O gate do M7 (E12) acrescenta `m7` ao `run-gate.sh`, que hoje aceita só `m5` e `m6`.

### 6. `ZenyHotelManager - Ambiente, banco, chaves e build` (complementa, dependências)

`osv-scanner` nos lockfiles em 2026-11-21: 0 Critical, 0 High, 2 Medium, 3 Low, todos anteriores ao M7:

- `commons-lang3` 3.16.0, só no `buildscript-gradle.lockfile` (GHSA-j288-q9x7-2f5v, CVSS 6.5, corrigido na 3.18.0);
- `logback-core` 1.3.16, só na configuração `ktlint` do `gradle.lockfile` (GHSA-jhq6-gfmj-v8fx, GHSA-p47f-322f-whfh, GHSA-qqpg-mvqg-649v, Low, corrigidos na 1.5.34; o runtime usa 1.5.38);
- `opentelemetry-api` 1.62.0, no runtime de produção (GHSA-ccrj-gw8r-854m, CVSS 5.3, corrigido na 1.67.0).

Os três ficam com a **M8 E17**.

## Contexto

Atualização do brain pela sincronização do roadmap do M7 com o código, feita depois do gate do M6 e antes do primeiro lote do M7. Publicada pelo escriba a pedido da sessão que fez a mudança, conforme a regra de atualização do `CLAUDE.md` do projeto.

## Origem

- Projeto: ZenyHotelManager, repositório `/home/caio/repos/ZenyHotelManager`, branch `main`, base `8450920`. **As mudanças estão na árvore de trabalho, ainda sem commit**, no momento desta captura (`git diff --stat`: 4 arquivos, 178 inserções e 27 remoções).
- Arquivos:
  - `docs/roadmaps/roadmap-m7-pagamentos-fiscal.md`: cabeçalho, "Contexto confirmado" > "Base técnica herdada do M6", linha H8, etapa E13 e entrada de 2026-11-21 do histórico;
  - `docs/roadmaps/roadmap-m8-restaurante-distribuicao.md`: E17, E19 e histórico de 2026-11-21;
  - `docs/roadmaps/roadmap-m6-operacao-fechamento.md`: nota da E13 e histórico de 2026-11-21;
  - `docs/roadmaps/README.md`: histórico de 2026-11-21.
- Autor da mudança: sessão `claude --agent arquiteto`, skill `development-roadmap` no modo atualização, regra 2 do `docs/roadmaps/README.md`, em 2026-11-21. Decisões H8 do usuário, tomadas na entrevista dessa sessão.

## Por que registrar

O hub e o `Estado por marco` apontam como próximo passo "sincronizar o M7". O curador precisa do novo estado, das decisões H8 e dos donos das pendências do M6 (E13 do M7, E17 e E19 do M8) para integrar o estado e as notas do `endofday`, do gate e das dependências.

## Limitações e incertezas

- Os roadmaps não foram sincronizados por inteiro além do M7. O M8 só recebeu a E17 e a E19; o resto dele se sincroniza antes do primeiro lote do M8.
- As mudanças estão sem commit no momento da captura. Se forem alteradas antes do commit, esta captura pode divergir; não há hash de commit para citar.
- O escriba conferiu no `git diff` do roadmap do M7 o cabeçalho, a "Base técnica herdada do M6", a H8 e o início da E13. Os demais trechos (M8 E17 e E19, nota da M6 E13, histórico do `README.md`, números do `osv-scanner`) vêm do pedido da sessão, sem conferência linha a linha.
- Não vi o texto atual das notas afetadas; os blocos dizem "substitui" ou "complementa" sem apontar a posição exata.

## Possíveis conexões

- [[ZenyHotelManager]]
- [[ZenyHotelManager - Estado por marco]]
- [[ZenyHotelManager - Módulo endofday]]
- [[ZenyHotelManager - Docker, observabilidade e CI]]
- [[ZenyHotelManager - Ambiente, banco, chaves e build]]
- [[2026-11-20 - ZenyHotelManager - atualização m6-operacao-fechamento E12 (revisão humana) - 35eb7be8]], cujo "próximo passo" esta captura substitui.
- Capturas do M6 que deram origem às pendências: E12 (`cd8a9129`) e E13 (`a78fbc91`).
