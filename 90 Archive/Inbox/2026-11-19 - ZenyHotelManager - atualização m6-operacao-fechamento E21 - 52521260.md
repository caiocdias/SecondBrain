---
type: capture
status: archived
created: 2026-11-19
capture_id: 52521260-781d-465d-9991-c873f2c57f20
---
# ZenyHotelManager - atualização m6-operacao-fechamento E21 (erros de trava e logs restantes)

## Contexto

Fechamento da E21 do M6 ("Erros de trava e logs restantes"), executada pelo orquestrador na branch `roadmap/m6-operacao-fechamento` do repositório `/home/caio/repos/ZenyHotelManager`.

- Commits `b141612` (início, exclusivo) a `aa82c27` (fechamento com o handoff); código até `bb79b5b`. Não integrados na `main`; o merge vem no fim do lote.
- Complementa as capturas pendentes do M6 (valem sobre as notas; esta vale sobre elas no que tratar do mesmo assunto):
  - [[2026-11-17 - ZenyHotelManager - atualização m6-operacao-fechamento E18 (refação) - 6f1c16c9]]: a E21 fecha as pendências de erro e de log dela (decisão (d), `OutboxMetrics`, jobs, FCM, ShedLock);
  - [[2026-11-18 - ZenyHotelManager - atualização m6-operacao-fechamento revisão do arquiteto (E04 e E19 a E22) - 86776ea1]]: origem da etapa (H21 c);
  - [[2026-11-19 - ZenyHotelManager - atualização m6-operacao-fechamento E20 - 27e226dd]]: a E21 é independente da E20.
- Natureza do texto: resumo do escriba do "Evidências e handoff" da seção "E21" de `docs/roadmaps/roadmap-m6-operacao-fechamento.md`, da linha da "Definição global de pronto" (manutenção transversal, agora marcada) e dos commits. As decisões (a) a (c) foram tomadas pela opção recomendada, são revisáveis e ainda não foram confirmadas pelo usuário.
- Plano: `docs/superpowers/plans/2026-11-19-m6-operacao-fechamento-e21.md` (3 fatias). Revisão de arquitetura (`revisor-arquitetura`) aprovada na rodada 2 (rodada 0 bloqueada por 5 Importantes: o teste do ShedLock não passava pelo filtro; o `409` retentável ficaria guardado pela idempotência; a `UnexpectedRollbackException` não traz a causa; o FCM não tinha ponto de injeção; um controller de teste vazaria para o contrato. Rodada 1: 1 Importante, o sinal da liberação da chave e o caso negativo).

## Conteúdo capturado

### 1. [[ZenyHotelManager - Convenções de API]]: complementa (linhas "Concorrência" e "Idempotência" da ARCHITECTURE §7)

**`409 CONCURRENT_UPDATE`** (complementa "Concorrência")
- O `ApiExceptionHandler` reconhece `40P01` (deadlock) e `55P03` (`lock_timeout`) pelo SQLSTATE de qualquer `java.sql.SQLException` da cadeia, inclusive o `getNextException`, com teto de 64 elos. Antes era `500`.
- Responde `409`, retentável, com o código estável `CONCURRENT_UPDATE`, sem a mensagem nem o detalhe do banco.
- Loga o método, o caminho, a cadeia de classes e o SQLSTATE (sem a mensagem). Conta as ocorrências na métrica `zeny.api.concurrent.updates{sqlstate}`.
- Não muda: a `UnexpectedRollbackException`, que não traz a causa, segue `500`; a retomada do `endofday` mantém o tratamento próprio do `55P03`; no protocolo offline a exceção segue `COMMAND_FAILED` (reenviar). `40001` (serialização) e `57014` (`statement_timeout`) ficaram fora do `409`.
- O contrato só mudou a descrição do `code` (oasdiff: sem `ERR`).

**Idempotência (D4)** (altera o "guardada por 24h" nesse caso)
- No `409 CONCURRENT_UPDATE` a chave de idempotência é **liberada**: o tratador grava um atributo de requisição e o `IdempotencyFilter` libera a chave só com ele. O reenvio com a mesma chave executa de novo. Um `409` de outro código continua guardado por 24h.
- Alternativa descartada: manter guardada e pedir chave nova.
- Inventário dos `@Idempotent` (testador): só o fechamento do dia confirma efeito antes de um ponto em que um erro de trava pode escapar; nesse caso o reenvio cai em `409 END_OF_DAY_RUN_EXISTS` (RN-21), sem efeito duplicado.
- Para a E04 e seguintes: um deadlock ou `lock_timeout` que escapa vira `409 CONCURRENT_UPDATE` sem código local.

### 2. [[ZenyHotelManager - Ambiente, banco, chaves e build]]: complementa (§11 da ARCHITECTURE, `lock_timeout`)

- `lock_timeout=10s` em toda conexão da aplicação, pelo parâmetro de partida `options` do `data-source-properties`, que sobrevive a `RESET ALL`. Uma requisição que espera trava além disso recebe `409 CONCURRENT_UPDATE`; uma etapa do fechamento nessa situação falha e fica retomável.
- O Flyway usa um `SimpleDriverDataSource` próprio e **não herda** o prazo (nem `SET TIME ZONE` nem `logServerErrorDetail`, o que já era assim); um teste trava isso.
- Ressalva: um pooler na frente do banco (PgBouncer em modo transação, proxies gerenciados) pode ignorar o `options`. Nota ao `arquiteto`: um guarda de partida que confira `SHOW lock_timeout` = `10s`.

### 3. [[ZenyHotelManager - Eventos e jobs]]: complementa

- `ExceptionClasses.chain` (`shared`): devolve `A <- B <- C`, com proteção contra ciclo e teto de 10 elos. É usado pelo agendador, pelos quatro jobs (`OutboxMetrics`, `FileOrphanPurgeJob`, `ProvisionalReservations`, `InventoryHorizonJob`), pelo FCM e pelos logs do `409`. Regra: usar `ExceptionClasses.chain` em todo log de falha.
- Os quatro jobs agora logam a falha com o nome do job e só a cadeia de classes, sem a mensagem (como o tratador do agendador da E18). Teste: `JobFailureLogTest`, com sentinela na mensagem, na causa e nas suprimidas.
- ShedLock (§13 da ARCHITECTURE): o `OFF` do logger do `JdbcTemplateStorageAccessor` (decisão (d) da E18) foi **substituído** pelo `ShedLockLogFilter`, um `TurboFilter` que descarta só os eventos com exceção desse logger, tanto no `Throwable` do evento quanto nos `params`. O "Unlock failed after 10 attempts" voltou a aparecer.
- O instalador é um listener em `META-INF/spring.factories`; sobrevive à reinicialização do logging do Boot, inclusive na saída ECS do `prod`. Depende da API clássica do SLF4J e é fail-open se o backend não for Logback; rever ao subir o ShedLock, junto do `KeepAliveLockProvider` (fora do escopo).
- Testes: `ShedLockLogFilterTest` (as duas formas, um `JdbcTemplateLockProvider` real e uma mensagem sem exceção) e `ShedLockLogFilterStructuredOutputTest` (saída ECS do `prod`).

### 4. [[ZenyHotelManager - Docker, observabilidade e CI]]: complementa ("Valores do banco fora do log")

- Passaram a logar só classes (sem a mensagem): o tratador do `409`, os quatro jobs, o FCM, o agendador e o ShedLock (com o filtro acima).
- Nota ao `arquiteto`: caminhos que **ainda logam a exceção inteira**, com o texto do PostgreSQL (sem o DETAIL): `OfflineCommands.kt:305` (`COMMAND_FAILED`, que passa a disparar mais com o `lock_timeout`), `IdempotencyFilter.kt:202` e `:217`, e o caminho `500` do `ApiExceptionHandler`.

### 5. [[ZenyHotelManager - Módulo notifications]]: complementa (FCM)

- `FcmPushGateway.requestAccessToken`: a `JOSEException` de `SignedJWT.sign` e a `RuntimeException` da montagem da asserção são capturadas e viram o `TemporaryFailure` que já existia, sem a mensagem nem material de chave no log (só a cadeia de classes). O aviso segue o caminho de falha que o módulo já tem.
- Ponto de injeção: o parâmetro `signerFactory` do construtor, público (decisão (c)). Teste: `FcmPushGatewayTest`.

### 6. [[ZenyHotelManager - Estado por marco]] (subseção nova "M6 E21"): substitui o estado

- M6 E21 `#concluida`, só na branch do M6, sem merge na `main` (como E01, E02, E03, E18 e E20). A "Definição global de pronto" (manutenção transversal) foi marcada.
- Gate: `./gradlew build` em `bb79b5b`, BUILD SUCCESSFUL em 16m 29s, 4378 testes, 0 falhas. Em `5228dcc` também verde (4373 testes). Em `7a31dd4` o gate foi vermelho por um teste novo do testador que mexia no logging global; reescrito com um `LoggerContext` próprio em `bb79b5b`.
- oasdiff: sem `ERR` em `/api/v1`.
- `osv-scanner` 2.7.1: 0 Critical/High, 2 Medium e 3 Low, todos anteriores; `logback` de runtime 1.5.38; lockfiles e catálogo sem mudança.
- `check_test_integrity.py --base c2c2ab9`: exit 0, sem apontamento.
- Revisão final (`revisor-seguranca`, opus, `c2c2ab9..5228dcc`): "Ready to merge? Yes", 0 Crítico e 0 Importante de código. Re-revisão escopada (`5228dcc..bb79b5b`): sem Crítico nem Importante; 3 Menores de teste.
- Commits: Task 1 `5d53d55`, `b916ac0`, `a6d9af7`; Task 2 `e9c9488`, `eb7d1df`; Task 3 `5228dcc`; testador `7a31dd4`, `bb79b5b`; plano e revisões `dab1ce4`, `f4fc172`, `a24058a`; `aa82c27` fecha com o handoff.
- **Decisões para o usuário** (pela opção recomendada, revisáveis): (a) D1, `lock_timeout` de 10 s em toda conexão; (b) D4, chave de idempotência liberada no `409 CONCURRENT_UPDATE`; (c) `signerFactory` público no construtor.
- Pauta do `arquiteto`: os caminhos que ainda logam a mensagem (seção 4); guarda de partida do `lock_timeout`; `40001` e `57014` fora do `409`; Menores restantes (o `seen` compartilhado entre causas e `nextException`; o contador montado a cada resposta; cadeia cortada no teto sem marcador; `JobFailureLogTest` no pacote `shared` importando módulos; instalador fail-open sem Logback).

### 7. Hub [[ZenyHotelManager]] ("Próximos passos"): acrescenta

- Texto sugerido para o item de etapas: M6 (`orquestrador`): E04 e demais; `arquiteto`: pauta da E20 e da E21 (Estado por marco).
- Avisar o front desktop: a API pode responder `409 CONCURRENT_UPDATE` (retentável; a mesma chave de idempotência pode ser reenviada).

## Origem

- Projeto: ZenyHotelManager, `/home/caio/repos/ZenyHotelManager`, worktree `/home/caio/repos/ZenyHotelManager/.worktrees/m6-operacao-fechamento`, branch `roadmap/m6-operacao-fechamento`, commits `b141612`..`aa82c27`.
- Arquivo: `docs/roadmaps/roadmap-m6-operacao-fechamento.md` (seção "E21", "Evidências e handoff", e a linha da Definição global de pronto); ARCHITECTURE §7, §11 e §13 como citadas pelo handoff e pelo pedido.
- Pedido do orquestrador do lote, por subagente `brain-escriba`, em 2026-11-19.

## Por que registrar

A E21 muda o contrato de erro (`409 CONCURRENT_UPDATE`), a semântica da idempotência, o `lock_timeout` de toda conexão e os logs de falha, e a branch ainda não foi integrada. As etapas seguintes (E04 em diante) dependem desse padrão.

## Limitações e incertezas

- Texto derivado do handoff, da linha da Definição global de pronto e do `git log`; a ARCHITECTURE (§7, §11, §13), o código e as notas de tema atuais não foram relidos pelo escriba, então o trecho exato substituído em cada nota não foi conferido.
- O merge na `main` ainda não aconteceu; commits e caminhos só existem na branch do worktree.
- Nomes de testes e arquivos vêm do handoff, sem verificação no repositório.
- O handoff tinha o campo "Capturas do brain" ainda como marcador (`CAPTURA_E21`) ao ser lido.

## Possíveis conexões

- [[ZenyHotelManager - Convenções de API]]
- [[ZenyHotelManager - Ambiente, banco, chaves e build]]
- [[ZenyHotelManager - Eventos e jobs]]
- [[ZenyHotelManager - Docker, observabilidade e CI]]
- [[ZenyHotelManager - Módulo notifications]]
- [[ZenyHotelManager - Estado por marco]]
- [[ZenyHotelManager]]
