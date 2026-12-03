---
type: capture
status: archived
created: 2026-11-17
capture_id: 6f1c16c9-e829-439f-8fdd-15aec4417f56
---
# ZenyHotelManager - atualização m6-operacao-fechamento E18 (refação)

## Contexto

Resumo do agente: a execução anterior da E18 e da E01 (2026-11-15 e 16), mais a E02 em andamento, estava numa branch local `roadmap/m6-operacao-fechamento` que nunca foi enviada ao remoto. Ela se perdeu com a troca da distro WSL em 2026-11-17. As notas do brain e as capturas anteriores descrevem commits (`a5b0902`..`ed0f5ab`, `2471691`, `e2a8e65`, `adba5e3` etc.) que não existem mais. A E18 foi refeita a partir da `main` `5e06f16`, nos commits `83f54fc`..`626de72`, com fechamento em `40fe94b`, na branch `roadmap/m6-operacao-fechamento` (worktree `.worktrees/m6-operacao-fechamento`). O merge na `main` acontece no fim do lote.

Esta captura **substitui ou complementa** as capturas anteriores da E18 e da E01 e o texto delas nas notas de tema, conforme cada item abaixo. Capturas relacionadas, já arquivadas: [[2026-11-15 - ZenyHotelManager - atualização m6-operacao-fechamento E18 - a68d398b]] (capture_id a68d398b), [[2026-11-15 - ZenyHotelManager - atualização m6-operacao-fechamento E18 (correção) - c383eb2b]] (c383eb2b) e [[2026-11-16 - ZenyHotelManager - atualização m6-operacao-fechamento E01 - dd5e01e3]] (dd5e01e3). Onde elas divergem desta, vale esta.

## Conteúdo capturado

### 1. Nota `ZenyHotelManager - Estado por marco`, subseções "M6 E18" e "M6 E01" (substitui o estado)

- Decisão H15 (usuário, 2026-11-17, opção recomendada): a branch anterior foi perdida; a `main` e o `origin` estão em `5e06f16`, onde E18, E01 e E02 seguem `#pendente`. As etapas são refeitas a partir da `main`, com as notas do brain como referência, para o comportamento sair igual ao documentado, salvo decisão nova registrada no handoff. Se a branch antiga reaparecer, é descartada.
- Decisão H16 (usuário, 2026-11-17, opção recomendada): no `housekeeping`, referência inexistente no corpo (tipo de UH, modelo de checklist, local, tipo de limpeza) dá `400` com código `...UNKNOWN_...` (padrão `UNKNOWN_FOLIO`, `UNKNOWN_GUEST`, `UNKNOWN_RATE_PLAN`), e não `422`. Substitui o `422` do critério da E01 para crédito com tipo de UH inexistente e a D8 da execução perdida. O modelo de checklist de contexto incompatível continua `422`.
- **E18 `#concluida` de novo**, na branch nova. Plano: `docs/superpowers/plans/2026-11-17-m6-operacao-fechamento-e18.md` (3 fatias; revisão de arquitetura aprovada com notas na rodada 1; na rodada 0 foi bloqueada por 6 Importantes, corrigidos).
- Commits (branch `roadmap/m6-operacao-fechamento`, de `83f54fc` a `626de72`, fechamento `40fe94b`): Task 1 (faixa do cursor) `d865e23`; Task 2 (datas estritas) `1cc28cc`; Task 3 (rollback e log dos jobs) `f6268a1` e `fda61ff`; testador `626de72` (só `src/test`).
- Revisões: Task 1 aprovada com 3 Menores; Task 2 com 3 Menores; Task 3 com 1 Importante de teste (controle positivo da trilha), resolvido pelo testador, e 4 Menores. Revisão final (`revisor-seguranca`, opus, `be3ecf3..626de72`): "Ready to merge? Yes", 0 Crítico, 0 Importante, 6 Menores sem correção.
- Gate: `./gradlew build` em `626de72` com BUILD SUCCESSFUL em 15m 7s, 4095 testes, 0 falhas, 0 ignorados (contagem dos XML do JUnit). oasdiff: "No changes detected", nenhuma mudança `ERR` em `/api/v1`; o contrato não mudou. Scanner `osv-scanner` 2.7.1 (`-L` em `gradle.lockfile`, 426 pacotes, e `buildscript-gradle.lockfile`, 74): 0 Critical/High, 2 Medium e 3 Low, todos anteriores à etapa (`commons-lang3` 3.16.0 só no buildscript, `logback-core` 1.3.16 só no ktlint, `opentelemetry-api` 1.62.0 aceito até a M8 E17); lockfiles e catálogo sem mudança. `check_test_integrity.py --base be3ecf3` com exit 0.
- **E01 e E02 voltaram a `#pendente`; a próxima elegível é a E01.** Os commits citados nas subseções antigas "M6 E18" e "M6 E01" não existem mais.
- O gate do marco (E12) depende das demais etapas do M6.

### 2. Nota `ZenyHotelManager - Eventos e jobs`, subseção "Log das exceções dos jobs: `JobErrorLoggingTaskScheduler`" (substitui a parte da decisão (f))

- O bean `taskScheduler` (`shared/infrastructure/scheduling/ScheduledJobErrors.kt`, montado pelo `ThreadPoolTaskSchedulerBuilder`) tem `defaultCandidate = false`, a convenção do `endofday/infrastructure/EndOfDayExecutionConfiguration`. **Não há** `spring.task.execution.mode: force` (a execução perdida o usava).
- No Boot 4.1.2 o `applicationTaskExecutor` continua sendo criado e o Boot não monta um segundo agendador; não há dois `Executor` padrão. A ARCHITECTURE §13 registra (d) e (f) com a alternativa descartada.
- Formato do log: `Job Classe.método falhou: Classe[ <- Causa...]`, sem mensagem, sem stack e sem suprimidas, com proteção contra ciclo de causas. O logger `net.javacrumbs.shedlock.provider.jdbctemplate.JdbcTemplateStorageAccessor` fica em `OFF`.
- São **14** `@Scheduled` em `src/main`, e não 15 como dizia a nota.

### 3. Nota `ZenyHotelManager - Auditoria`, subseção "Rollback em toda exceção: comportamento atual" (complementa)

- `rollbackOn = RollbackOn.ALL_EXCEPTIONS` em `TransactionOrderingConfiguration`; os 5 `noRollbackFor` (`Authentication.kt:80` e `:124`, `TokenRefreshService.kt:43`, `Approvals.kt:117`, `FilesService.kt:236`) seguem confirmando; as transições do `endofday` perderam o `rollbackFor = Throwable`. A ARCHITECTURE §5, item 6, registra a transação unida: *checked* engolida dentro dela leva a `UnexpectedRollbackException` no commit externo.
- O inventário foi reconferido na mesma base, **sem ajuste**: nenhum caminho dependia do commit. Itens: `printing` (`HtmlPdfRenderer.render`: `pdf(...)` é `readOnly` e `print(...)` renderiza antes da única escrita; antes confirmava uma transação vazia, agora desfaz uma vazia); `shared` (cifras capturam `GeneralSecurityException`; `IdempotencyFilter` e `OfflineCommands` usam `TransactionTemplate`, que desfaz em qualquer `Throwable`; `StreamController`/`RealtimeHub` fora de transação); `files` (`S3FileStorage.kt:183`, `URISyntaxException`, alcançado por `downloadUrl` sem escrita antes; o reencode do `upload` captura `IOException`); `MessageDigest.getInstance("SHA-256")` em 6 lugares, inalcançável; `notifications` (`FcmPushGateway.requestAccessToken` não captura `JOSEException`; pendência do `arquiteto` já registrada); `fnrh` (envio fora de transação; alerta em `afterCommit` com transação própria); `endofday` (motor sem transação; transições com transação própria); jobs `ProvisionalExpiry`, `InventoryHorizonJob`, `GuestDocumentRekeyJob`, `FileOrphanPurgeJob` (transação própria por item); `iam` (`JwtEncodingException` é não-checada).
- Contagem de `catch` amplos: **25** pelo critério novo (`Exception`/`Throwable`/`RuntimeException`/`runCatching`), contra 83 na nota (outro critério). Nenhum engole *checked* vinda de proxy na mesma transação.
- Controle positivo da trilha no `RollbackOnAllExceptionsTest` (`trailEntriesWith == 1`), junto do vermelho `expected:<0> but was:<1>` com a configuração antiga.

### 4. Nota `ZenyHotelManager - Convenções de API`, "Cursor e datas estritos: comportamento atual" (complementa)

- Mesmo comportamento, refeito. `StorableRange`: datas de `-4712-01-01` a `+5874897-12-31`; instantes de `-4712-01-01T00:00:00Z` a `+294276-12-31T23:59:59.999999Z`, extremos inclusivos (piso efetivo do pgjdbc, e não `-4713-11-24`). `PageCursor.instant`/`localDate` recusam fora da faixa com `400 INVALID_CURSOR`; as 15 consultas e as pendências do `endofday` passam por eles.
- Leitura estrita (`shared/infrastructure/json/StrictDateTimeJson.kt`, `JsonMapperBuilderCustomizer` com `leniency=false`): só texto, sem espaço nas pontas; data em `ISO_LOCAL_DATE` (ano com sinal aceito), instante em `ISO_INSTANT`. Número, epoch, data-hora numa data, array, objeto e `""` dão `400 VALIDATION_FAILED` com `INVALID_FORMAT` no campo, com caminho completo. Comando offline fora do formato volta `REJECTED COMMAND_PAYLOAD_INVALID`, sem efeito e sem ser guardado.
- A ARCHITECTURE §7 registra a regra do `""` (`400 INVALID_FORMAT`; antes virava `null`) contra ausente e `null` ("sem valor").
- O instante aceita deslocamento diferente de `Z` e `t`/`z` minúsculos (decisão (g)).
- Na query string, a época numa **data** já é recusada; a época em ms vale só nos instantes. Datas em query string seguem lenientes no formato curto do locale (`13/11/25`); fora do alcance por cima dá `500` (`traces`, `audit-entries`, `card-pre-authorizations/expiring`) e abaixo do piso vira `-infinity` sem erro. Não há `@PathVariable` de data.

### 5. Nota `ZenyHotelManager - Testes de integração`, "M6 E18" (substitui)

- As sondas ficam em `src/test/kotlin/com/zeny/hotel/testsupport/TransactionAndLockProbes.kt`: `TransactionAndLockProbesConfiguration`, `TransactionProbe` com `writeAudited`, `FailingLockProvider` (`ExtensibleLockProvider` que delega ao de produção e falha só para o nome armado, com `AtomicInteger`; cada teste desarma num `finally`). Não ficam em `KernelProbes.kt`.
- Testes novos: `CursorKeyRangeApiTest` (15 consultas; vermelho antes da correção nas 15: `200` com página vazia abaixo do piso e `500` acima do teto), `StrictDateTimeJsonApiTest`, `StrictDateTimeJsonMapperTest` (sobre o `JsonMapper` do contexto), `RollbackOnAllExceptionsTest` e `ScheduledJobErrorLogTest` (job real `IdempotencyKeyPurgeJob.purgeExpiredKeys`, falha no corpo, `Error`, `toString()` que lança, agendador único, prefixo `scheduling-` e ouvinte no `applicationTaskExecutor`). Também `PaginationTest` e `OfflineSyncTest` ampliados.
- Menores restantes da revisão final: cadeia de causas sem teto (`ScheduledJobErrors.kt:92-98`); comentários em `CursorKeyRangeApiTest.kt:78` (400 antes de 404) e `:112` ("o banco arredonda" não demonstrado); KDoc do `StrictDateTimeJson` sem o limite da chave de mapa; `?` em `problem["code"]` no `StrictDateTimeJsonApiTest`; fim de linha na afirmação da trava em `ScheduledJobErrorLogTest.kt:73-75`.

### 6. Nota `ZenyHotelManager - Ambiente, banco, chaves e build` (complementa)

- Nesta máquina (WSL recriado em 2026-11-17, 16 núcleos, 39 GB), o `systemd-timesyncd` precisa ficar desligado (`sudo systemctl disable --now systemd-timesyncd`). Com ele ligado, o relógio salta ±25 s (NTP contra a hora do Windows, atrasada) e os testes de prazo do `endofday` caem em cascata (`lock_timeout`/`statement_timeout` e ShedLock com `usingDbTime`); o baseline da `main` chegou a ter 12 falhas no `endofday`. O usuário o desligou em 2026-11-17; não houve mudança de código. O gate levou 15 min.

### 7. Hub `ZenyHotelManager`, Estado e Próximos passos (substitui a linha do M6)

- Estado: M6 (18 etapas) com E10, E11 e E14 a E18 `#concluida`; o restante `#pendente`. E18 só na branch do M6, sem merge na `main` (E01 voltou a `#pendente`).
- Próximos passos: `orquestrador` segue pela E01 (próxima elegível); `arquiteto` cuida das pendências do handoff da E18 (item 8). O aviso ao front desktop segue valendo: `""` em data ou instante opcional dá `400 INVALID_FORMAT`; para "sem valor", omitir o campo ou mandar `null`.

### 8. Decisões para o usuário da E18 (opção recomendada, revisáveis) e pauta do `arquiteto`

- (a) Piso da faixa `-4712-01-01` (limite do pgjdbc), e não `-4713-11-24`.
- (b) "Registrado" no comando offline lido como "devolvido com `REJECTED COMMAND_PAYLOAD_INVALID`, nunca descartado em silêncio", sem guardar a recusa (guardar mudaria o protocolo da §9).
- (c) A leitura estrita vai além do mínimo: recusa também array, epoch em texto, texto sem `T` num instante e espaço nas pontas; `""` passou a dar `400 INVALID_FORMAT` (avisar o front desktop).
- (d) Logger `JdbcTemplateStorageAccessor` em `OFF`; custo: o "Unlock failed after 10 attempts" também some. Alternativa: filtro que descarte só os eventos com exceção.
- (e) Regressão conhecida e aceita: recado com `dueOn` = `+999999999-12-31` vira `infinity` e é relido como `LocalDate.MAX`; o cursor seguinte é recusado com `400 INVALID_CURSOR` e o resto da lista fica inalcançável (antes da E18 a paginação seguia). Exige data absurda posta de propósito. Correção: recusar no corpo o que estiver fora do `StorableRange`.
- (f) Decisão nova da rodada 0 da revisão de arquitetura: `taskScheduler` com `defaultCandidate = false` no lugar do `spring.task.execution.mode: force`.
- (g) Instante aceita deslocamento diferente de `Z` e `t`/`z` minúsculos (`ISO_INSTANT`); o roadmap põe isso fora de escopo.
- Pauta do `arquiteto` (etapa de manutenção sugerida): recusar no corpo datas e instantes fora do `StorableRange` (resolve (e) e o `500` com `dueOn` `+5874898-01-01`); datas e instantes em query string seguem lenientes (ver item 4); chave de `Map` de data ou instante segue leniente (o `KeyDeserializer` não é coberto; hoje não há DTO de entrada com isso); `LocalTime`, `LocalDateTime` e `OffsetDateTime` fora da leitura estrita; quatro jobs ainda logam a própria falha com a mensagem (`OutboxMetrics.kt:74`, `FileOrphanPurgeJob`, `ProvisionalReservations`, `InventoryHorizonJob`); `JOSEException` sem captura em `FcmPushGateway.requestAccessToken`; trocar o `OFF` do ShedLock por filtro (d).
- Operação: manter `/actuator/scheduledtasks` fora da exposição (o Spring guarda o `Throwable` da última execução de cada `@Scheduled`, com a mensagem); ao subir o ShedLock, rever o `KeepAliveLockProvider`, que no `master` loga a exceção.

## Origem

- Projeto: ZenyHotelManager, repositório `/home/caio/repos/ZenyHotelManager`, branch `roadmap/m6-operacao-fechamento`, worktree `.worktrees/m6-operacao-fechamento`.
- Roadmap: `docs/roadmaps/roadmap-m6-operacao-fechamento.md` (seção "E18", bloco "Evidências e handoff", H15 e H16).
- Plano: `docs/superpowers/plans/2026-11-17-m6-operacao-fechamento-e18.md`.
- Commits: `83f54fc`..`626de72`, fechamento `40fe94b`; base `main` `5e06f16`.
- Data: 2026-11-17.

## Por que registrar

Os commits citados nas notas e capturas anteriores da E18 e da E01 não existem mais; o curador precisa substituir o estado e os comportamentos pelos desta refação.

## Limitações e incertezas

- Os commits só existem na branch local (ainda sem merge na `main` e sem push).
- Resumo do agente a partir do handoff e do plano; não reexecutei testes nem conferi o código.
- Não consultei o texto atual das notas de tema para delimitar exatamente o trecho substituído; os títulos das subseções vêm do pedido de quem me chamou.

## Possíveis conexões

[[ZenyHotelManager]], [[ZenyHotelManager - Estado por marco]], [[ZenyHotelManager - Eventos e jobs]], [[ZenyHotelManager - Auditoria]], [[ZenyHotelManager - Convenções de API]], [[ZenyHotelManager - Testes de integração]], [[ZenyHotelManager - Ambiente, banco, chaves e build]].
