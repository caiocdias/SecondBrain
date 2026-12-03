---
type: knowledge
status: processed
created: 2026-10-22
projects:
  - "[[ZenyHotelManager]]"
sources:
  - "[[2026-10-22 - ZenyHotelManager - Tempo real (SSE) - 52209457]]"
  - "[[2026-11-11 - ZenyHotelManager - atualização m5-recepcao-fnrh E10 - 4dd12e66]]"
  - "[[2026-11-13 - ZenyHotelManager - atualização m6-operacao-fechamento E10 - 1e4f709b]]"
---
# ZenyHotelManager - Tempo real (SSE)

Referência técnica do projeto [[ZenyHotelManager]]: o canal /api/v1/stream: tópicos, publicação, inscrição, protocolo, encerramento e testes.

Texto literal do `CLAUDE.md` do repositório, linhas 130–137, no commit `a6c0f03` (2026-10-22), escrito pelos agentes que executaram as etapas M0 E01 a M5 E03; integrado sem resumo nem reescrita. Referências como "SPEC", "ARCHITECTURE §x", "RF-…", "RN-…", "Hn" e "Mx Ey" apontam para `docs/SPEC.md`, `docs/ARCHITECTURE.md` e `docs/roadmaps/` do repositório; menções a uma seção (por exemplo, seção "Transições de hospedagem") apontam para outra parte do antigo `CLAUDE.md`, hoje numa das notas de tema listadas no hub. Mudanças posteriores chegam por capturas "ZenyHotelManager - atualização Mx Ey" (fluxo no hub).

---

- **Tempo real** (SSE, ARCHITECTURE §10, D10, RNF-04, M2 E04; API pública em `shared/Realtime.kt`, implementação em `shared/application/realtime/` — `RealtimeHub`, `RealtimeHistory`, `StreamService` — e `shared/web/StreamController.kt`):
  - **Registrar um tópico:** o módulo declara, na raiz do pacote, `RealtimeTopic("<nome>", XPermissions.Y_READ)` (nome em minúsculas, dígitos e hífen; a permissão de leitura que a inscrição exige) e o publica como bean numa `@Configuration` de `application` (`@Bean fun xRealtimeTopic(): RealtimeTopic = XRealtime.TOPIC`; o do `rooms` fica ao lado do bean das permissões). O boot recusa nome repetido ou permissão que nenhum `ModulePermissions` declara. **Tópico pessoal** (M2 E09): `RealtimeTopic("<nome>")`, sem permissão, aceita qualquer usuário autenticado, que recebe só as mensagens de que é dono (como com `OWN`; publique sempre com `owners`); o único é o `notifications`. Declare também os `type` das mensagens (`<módulo>.<recurso>` em kebab-case, como `rooms.room-status`), que não mudam depois de publicados.
  - **Publicar:** injete `RealtimePublisher` e, **dentro da transação de escrita** do caso de uso que mudou o registro, chame `publish(topic, RealtimeMessage(type, id, version, owners))`. A mensagem só sai no `afterCommit` (sincronização da transação, não o outbox: o buffer é em memória) e a transação desfeita não envia nada; fora de uma transação de escrita, `IllegalStateException`. `owners` (os `UserId` donos do registro) serve só ao escopo `OWN` e nunca vai ao cliente; vazio, só quem tem `ALL` recebe. O payload é só `type`, `id` e `version` (nada de dado pessoal, RN-13): o cliente aplica a mudança ou rebusca o recurso. Publique só quando algo mudou.
  - **Inscrição:** `GET /api/v1/stream?topics=a,b` com o mesmo `Authorization: Bearer` (H8) e, na reconexão, `Last-Event-ID`. Sem tópico, `400 VALIDATION_FAILED`; tópico não registrado, `400 UNKNOWN_STREAM_TOPIC` (campo `topics`); sessão revogada (o access token ainda não venceu), `401 UNAUTHENTICATED`; sem a permissão de algum tópico, `403 PERMISSION_DENIED`. A permissão e o escopo são avaliados na inscrição e guardados na conexão: uma permissão retirada só vale na reconexão. A transação da inscrição (só leitura) termina antes do stream; a conexão não segura conexão de banco.
  - **Protocolo:** cada mensagem é um evento SSE com `event: <tópico>`, `id: <época>-<sequência>` (sequência global crescente; a época é sorteada a cada boot) e `data: {"type":…,"id":…,"version":…}`. A conexão começa por `event: ready` (sem `Last-Event-ID`, ou depois de repor em ordem as mensagens perdidas dos tópicos inscritos que o escopo alcança) ou por `event: reset` (o `Last-Event-ID` é de outro boot, ilegível, à frente da posição ou anterior a uma mensagem que já saiu do buffer de algum tópico inscrito: o cliente recarrega o estado), os dois com `data: {}` e a posição corrente no `id`. O cliente abre o stream, espera o `ready` e só então carrega o estado pela API. Comentários `: heartbeat` a cada `zeny.realtime.heartbeat-interval` (15 s) mantêm a conexão viva nos proxies e fazem o servidor notar o cliente que sumiu.
  - **Encerramento:** no `exp` do access token (o cliente renova e reconecta com o `Last-Event-ID`); na revogação da sessão ou desativação do usuário, depois do commit, pelo evento `DeviceSessionsRevoked` (escutado em processo por `@EventListener`, sem outbox: o efeito é só em memória); quando a sessão abre mais de `zeny.realtime.max-connections-per-session` (3) conexões, sai a mais antiga; quando a fila de envio de uma conexão passa de `buffer-size × tópicos + 64` quadros (cliente que não acompanha); na falha de escrita; e na parada do servidor (o hub é um `SmartLifecycle` que para antes do *graceful shutdown* do Tomcat). O envio de cada conexão roda numa *virtual thread*, então quem publica nunca espera a rede de um cliente lento. A segurança libera o despacho `ASYNC` (o fim da resposta assíncrona), porque a requisição original já foi autorizada.
  - **Configuração** (`zeny.realtime.*`): `buffer-size` (1000 mensagens por tópico, H5), `heartbeat-interval` (PT15S) e `max-connections-per-session` (3). Instância única: o buffer é em memória e o reinício responde `reset` a todos; com mais de uma instância, o caminho é `LISTEN/NOTIFY` (ARCHITECTURE §10). Métrica `zeny_realtime_connections` (conexões abertas). No compose, o Caddy repassa `/api/v1/stream` com `flush_interval -1`.
  - **Testes:** `RealtimeStreamTest` (contexto próprio com `webEnvironment = RANDOM_PORT`, porque o `@IntegrationTest` é servlet simulado, e um cliente SSE de verdade, `testsupport/SseTestClient`; buffer de 8, *heartbeat* de 1 s e 2 conexões por sessão), com o tópico só de teste `example-notes` (`src/test/kotlin/realtimeexample/`, permissão com `OWN`) e o `rooms`; `SessionRevocationEventsTest` confere o evento em cada revogação do `iam` e que só a `SessionRevocations` revoga uma sessão (ArchUnit).

---

## Atualizações por capturas

Texto das capturas de atualização publicadas no repositório, integrado sem resumo nem reescrita. Vale sobre o texto literal acima quando trata do mesmo assunto.

### Segundo SSE: o do agente de impressão (M5 E10, 2026-11-11)

Origem: [[2026-11-11 - ZenyHotelManager - atualização m5-recepcao-fnrh E10 - 4dd12e66]] (ARCHITECTURE §10). Complementa o marcador "**Tempo real**" acima.

- **Segundo SSE, o do agente de impressão (M5 E10):** `GET /api/v1/print-agents/me/jobs/stream`, autenticado pelo token do agente, **fora do `RealtimeHub`**: sem broadcaster em processo e sem buffer circular. O `Last-Event-ID` é a posição persistida do job; cada conexão consulta a fila no banco a cada 1 s (`zeny.printing.delivery-poll-interval`); heartbeat `: heartbeat` a cada 15 s; duração máxima 30 min; um stream por agente (o novo despeja o anterior). A reivindicação (`FOR UPDATE SKIP LOCKED`) vale com uma ou várias instâncias, mas o registro de conexões é em memória e vale por instância. O encerramento na parada do servidor é de um `SmartLifecycle` próprio (`PrintAgentConnections`), que para antes do *graceful shutdown*. Protocolo completo em [[ZenyHotelManager - Módulo printing]].
- **Testes:** no modelo do `RealtimeStreamTest` (contexto com `webEnvironment = RANDOM_PORT` e cliente SSE real); o `SseTestClient` ganhou `openPath` para abrir um caminho qualquer com um cabeçalho de autorização próprio.

### Tópico `end-of-day` (M6 E10, 2026-11-13)

Origem: [[2026-11-13 - ZenyHotelManager - atualização m6-operacao-fechamento E10 - 1e4f709b]] (item 5; ARCHITECTURE §10).

- Tópico `end-of-day` (permissão `endofday.runs.read`), do módulo `endofday`: mensagem `endofday.run` a cada transição da execução; detalhe em [[ZenyHotelManager - Módulo endofday]] ("Tempo real").

### Tópico `housekeeping` (M6 E03, 2026-11-18)

Origem: [[2026-11-18 - ZenyHotelManager - atualização m6-operacao-fechamento E03 - 493d72a8]] (item 3; resumo do agente a partir do handoff e do plano; D9 do orquestrador, revisável). Plano de distribuição em [[ZenyHotelManager - Módulo housekeeping]] ("Distribuição: AssignmentPlan (M6 E03)").

- Tópico novo `housekeeping`, com a permissão `housekeeping.tasks.read` (inscrição sem ela dá `403 PERMISSION_DENIED`). Mensagem `housekeeping.assignment-plan` com o payload padrão do `shared` (`type`, `id` do plano, `version`). Só a publicação do plano publica; `suggest` e `PATCH` não. O tópico é um bean registrado na `HousekeepingConfiguration` (`HousekeepingRealtime.TOPIC`) e está listado na ARCHITECTURE §10. A E04 reaproveita o tópico para as mensagens das tarefas.

*Nota do curador (conferência por `git` em 2026-11-27, só leitura, no `41d9dcc`):* `housekeeping/HousekeepingRealtime.kt` declara `TOPIC = RealtimeTopic("housekeeping", HousekeepingPermissions.TASKS_READ)` e `ASSIGNMENT_PLAN = "housekeeping.assignment-plan"`; `HousekeepingConfiguration.kt` registra o bean `housekeepingRealtimeTopic()`; a ARCHITECTURE §10 tem o item "O tópico `housekeeping` (M6 E03, D9-E03) exige `housekeeping.tasks.read`".

### Mensagem `housekeeping.task` (M6 E04, 2026-11-19)

Origem: [[2026-11-19 - ZenyHotelManager - atualização m6-operacao-fechamento E04 - 44c67e4e]] (item 4; resumo do agente (escriba) do handoff e do plano da E04). Complementa a subseção "Tópico `housekeeping` (M6 E03)", acima.

- Tópico `housekeeping` (D9 da E03, reaproveitado): cada transição de tarefa publica a mensagem `housekeeping.task` com `id` e `version`, sem dado de hóspede. Registrada na ARCHITECTURE §10 (commit `9bc67fa`).
- A Camareira não recebe o tópico (o assinante precisa de `housekeeping.tasks.read`, que ela não tem, D2). Testes: `HousekeepingTaskRealtimeTest` (suas janelas de tempo são as primeiras suspeitas em caso de intermitência) e `HousekeepingAttendantReadTest`.
- Nota ao `arquiteto`: a publicação do plano não publica `housekeeping.task` por tarefa.

*Nota do curador (conferência por `git` em 2026-11-27, só leitura):* `9bc67fa` é "Registra na ARCHITECTURE §10 a mensagem housekeeping.task da E04" (2026-11-19 04:26). O texto da §10 não foi lido.

---

## Proveniência

- 2026-10-22 — [[2026-10-22 - ZenyHotelManager - Tempo real (SSE) - 52209457]] (capture_id: 52209457-a598-432e-a841-ad4b3ccc8217): texto literal do `CLAUDE.md` do repositório ZenyHotelManager (linhas 130–137, commit `a6c0f03`), integrado sem alteração; o tipo Knowledge em `20 Knowledge/` foi escolhido pelo usuário no processamento.
- 2026-11-15 — [[2026-11-11 - ZenyHotelManager - atualização m5-recepcao-fnrh E10 - 4dd12e66]] (capture_id: 4dd12e66-191b-406d-a974-4ae7dca3e15f): segundo SSE, o do agente de impressão, e seus testes, em "Atualizações por capturas" (item 3 da captura).
- 2026-11-15 — [[2026-11-13 - ZenyHotelManager - atualização m6-operacao-fechamento E10 - 1e4f709b]] (capture_id: 1e4f709b-7bbd-4c39-9725-1926aef1ca98): tópico `end-of-day` (item 5 da captura).
- 2026-11-27 — [[2026-11-18 - ZenyHotelManager - atualização m6-operacao-fechamento E03 - 493d72a8]] (capture_id: 493d72a8-ca6c-4287-87d7-34dd52154c9f): tópico `housekeeping` e mensagem `housekeeping.assignment-plan` (item 3 da captura); nota do curador com a conferência por `git`.
- 2026-11-27 — [[2026-11-19 - ZenyHotelManager - atualização m6-operacao-fechamento E04 - 44c67e4e]] (capture_id: 44c67e4e-867b-4045-bb52-bb01b5332fff): mensagem `housekeeping.task` em cada transição de tarefa, Camareira fora do tópico e nota ao `arquiteto` (item 4 da captura), na subseção nova "Mensagem `housekeeping.task` (M6 E04)"; nota do curador com a conferência por `git`.
