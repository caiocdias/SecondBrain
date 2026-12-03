---
type: capture
status: archived
created: 2026-11-19
capture_id: 44c67e4e-867b-4045-bb52-bb01b5332fff
---
# ZenyHotelManager - atualização m6-operacao-fechamento E04 (máquina de estados, ações online e conclusão da tarefa)

## Contexto

Fechamento da E04 do M6 ("Máquina de estados, ações online e conclusão da tarefa"), executada pelo orquestrador na branch `roadmap/m6-operacao-fechamento` do repositório `/home/caio/repos/ZenyHotelManager`.

- Commits `703a096` (início) a `694d74b`, mais o `1f9d6b7` que fecha a etapa com o handoff. Não integrados na `main`; o merge vem no fim do lote.
- Complementa as capturas pendentes do M6 (valem sobre as notas; esta vale sobre elas no que tratar do mesmo assunto):
  - [[2026-11-18 - ZenyHotelManager - atualização m6-operacao-fechamento E01 (refação) - 3bd9134b]], [[2026-11-18 - ZenyHotelManager - atualização m6-operacao-fechamento E02 - f7e6203c]] e [[2026-11-18 - ZenyHotelManager - atualização m6-operacao-fechamento E03 - 493d72a8]]: a E04 executa as tarefas que elas geram e distribuem;
  - [[2026-11-18 - ZenyHotelManager - atualização m6-operacao-fechamento revisão do arquiteto (E04 e E19 a E22) - 86776ea1]]: origem da divisão (E04 online, E19 offline);
  - [[2026-11-19 - ZenyHotelManager - atualização m6-operacao-fechamento E21 - 52521260]]: o `409 CONCURRENT_UPDATE` e o `lock_timeout` que a E04 usa; e [[2026-11-19 - ZenyHotelManager - atualização m6-operacao-fechamento E20 - 27e226dd]] (entrada estrita).
- Natureza do texto: resumo do escriba do "Evidências e handoff" da seção "E04" de `docs/roadmaps/roadmap-m6-operacao-fechamento.md`, das decisões D1 a D12 do plano e do pedido do orquestrador. As decisões para o usuário (a) a (k) foram tomadas pela opção recomendada, são revisáveis e ainda não foram confirmadas; a revisão humana da etapa foi substituída pela autorização do usuário neste lote.
- Plano: `docs/superpowers/plans/2026-11-19-m6-operacao-fechamento-e04.md` (3 fatias). Revisão de arquitetura (`revisor-arquitetura`, opus) aprovada com notas na rodada 1; a rodada 0 bloqueou por 4 Importantes (decisão sobre estado de outro módulo lido sem trava, `notes` na resposta das ações, faxina inativa ou concorrente na conclusão, tempo real sem teste nomeado).

## Conteúdo capturado

### 1. [[ZenyHotelManager - Módulo housekeeping]]: complementa (nova seção "Execução da tarefa (M6 E04)"); altera a linha da publicação do plano (D12)

**Máquina de estados** (`domain/HousekeepingTask.kt`)
- Cobre todas as transições da SPEC §8.4, inclusive `ASSIGNED → PENDING` (E03), `REJECTED → IN_PROGRESS` (refazer, que a E05 vai produzir) e `REFUSED → ASSIGNED` (nova tentativa).
- O instante de cada transição é `max(agora, last_transition_at)`; nunca fica antes da última transição, e a E19 reaproveita a regra com o `occurredAt` corrigido.
- `worked_seconds` soma só os trechos em `IN_PROGRESS`; um `pause` logo após o `start` dá zero.
- Colunas novas na tarefa: `started_at` (primeiro `start`), `finished_at`, `worked_seconds`, `in_progress_since`, `last_transition_at`, `cleaned_by` (usuário que concluiu; a Governanta, se foi ela), `refusal_reason` (migração `V2026_11_19_1000`) e `checklist_execution_id` (`V2026_11_19_1001`), com CHECKs de coerência. O histórico por camareira (RF-GOV-05) vem de `assigned_employee_id`, não de `cleaned_by`.

**Permissão `housekeeping.tasks.execute`** (D1; complementa a lista de permissões, que era só `ALL`)
- Não sensível, escopos `OWN` e `ALL`: `OWN` no modelo Camareira (`RoleTemplate.ROOM_ATTENDANT`), `ALL` na Governanta e no Gerente.
- A dona é a camareira atribuída (`StaffApi.employeeOfUser`).
- Com `OWN`, tarefa alheia e tarefa inexistente dão o mesmo `403 RESOURCE_OUT_OF_SCOPE`. Com `ALL`, `404`.
- A autorização vem antes de 404, 409 e 412; o `428` sem `If-Match` vem antes (padrão `shared/Concurrency.kt`) e não revela estado.
- A Camareira **não** recebe `housekeeping.tasks.read` (D2, decisão (a)): a lista do dia, o `GET` da tarefa, o plano e o tópico `housekeeping` dão `403` para ela. Ela vê as tarefas pela fonte offline da E19 e pela resposta das ações.

**Ações** (`POST /api/v1/housekeeping-tasks/{id}/start|pause|resume|refuse|retry|complete`, D4)
- Todas com `If-Match`, resposta `200` `HousekeepingTaskActionResponse` (sem `notes`, com `checklistExecutionId`) e `ETag` novo.
- `start` aceita `ASSIGNED` e `REJECTED`; `refuse` só de `ASSIGNED`, com corpo `{reason: DO_NOT_DISTURB | GUEST_REFUSED}` (`enum` fechado no request; `x-extensible-enum` só nos DTOs de resposta); `retry` leva `REFUSED → ASSIGNED`.
- Transição inválida: `409 HOUSEKEEPING_TASK_TRANSITION_NOT_ALLOWED`. `start` de tarefa com `businessDate` futura: `422 HOUSEKEEPING_TASK_NOT_DUE` (D11; tarefas abertas de datas anteriores seguem válidas).
- Recusa por não perturbe: chama `RoomsApi.setServiceFlagIfOccupied` (origem `TASK`); numa UH vaga ou tarefa de área não muda a UH e responde `200` com a tarefa `REFUSED`.
- `start` abre o checklist (D5): vínculo do tipo de limpeza (se ativo e publicado), senão `ChecklistsApi.resolveTemplate`, senão nenhum; havendo modelo, abre a execução com a versão publicada vigente (`ChecklistsApi.currentVersion`) e guarda `checklist_execution_id`; o refazer abre uma execução nova. `answers` (mesmo `[]`) numa tarefa sem checklist dá `400` no campo `answers`; `foundGuestCount` sem `foundOccupancy` dá `REQUIRED` em `foundOccupancy` (decisão (h)).

**Conclusão** (D3, D6, D7, D9, D10), numa transação, na ordem de trava **tarefa → execução do checklist → UH → faxina programada**; a espera passa pelo `lock_timeout` da E21 (`409 CONCURRENT_UPDATE`)
- `ChecklistsApi.completeExecutionIfOpen(..., ChecklistPhotoPolicy)` com `REFUSE` online. Execução já concluída por fora: sem erro e sem segundo `ChecklistCompleted` (as respostas do corpo são ignoradas). Item obrigatório faltando: `422` e nada muda (tarefa, execução, UH, faxina, observação, evento).
- `RoomsApi.markCleanIfDirty`: a tarefa vai a `AWAITING_INSPECTION` **só** se a UH foi de Suja a Limpa com inspeção pendente; nos demais casos (tipo sem inspeção, UH já Limpa ou Inspecionada, tarefa de área) vai a `DONE` e a UH não muda (D3, decisão (b); H18 d).
- `RoomsApi.recordObservation` (RF-UH-08) quando a camareira informa a ocupação encontrada.
- Tarefa `SCHEDULED`: `ScheduledCleaning.recordDone(businessDate da tarefa)` com a faxina travada; `recordDone` passa a atualizar `updatedAt` e a recusar data fora do `StorableRange`. Faxina **inativa** não muda e a tarefa conclui mesmo assim, com a trilha registrando que a faxina estava inativa (D10, decisão (c)): o critério "recusa faxina inativa" foi cumprido no sentido de não agir.
- Evento público `HousekeepingTaskCompleted(taskId, roomId?, areaId?, cleaningTypeId, businessDate, finalStatus, completedBy, completedAt)`, publicado uma vez na transação da conclusão, sem dado de hóspede e **sem consumidor ainda** (o status da UH muda pela chamada síncrona à `RoomsApi`; SPEC §8.3 corrigida em 2026-11-18).

**Dados de execução no `GET`** (achado I1 da revisão final, corrigido em `e7bfd7f`): o `GET` e a lista da tarefa mostram `refusalReason`, `startedAt`, `finishedAt`, `workedSeconds` e `cleanedBy`, todos campos aditivos.

**Publicação do plano (D12)**: substitui o tratamento do item de tarefa `DONE` ou `CANCELLED` (a E03 recusava a publicação inteira). Agora o item é ignorado: a tarefa não muda, o item **sai do plano publicado**, as posições são renumeradas e não há aviso à camareira (decisão (e)). Teste: `AssignmentPlanPublishFinishedTasksTest`.

**Trilha**: toda escrita é `@Audited`, com retrato sem dado pessoal; a conclusão inclui o estado da faxina inativa.

**Teste**: helper `HousekeepingExecutionTestSupport.neutralizeGeneralHousekeepingTemplates()`; ver o item 6.

**Pontos para a E19 e a E05** (do handoff): o feed `housekeeping-tasks` precisa levar a `version` de cada tarefa (a camareira não tem outro jeito de obter o `ETag`; decisão (j): até a E19 ela não consegue iniciar online a primeira tarefa); `HousekeepingTaskExecution` aceita `expectedVersion` nulo e o instante corrigido; os comandos offline usam `ChecklistPhotoPolicy.TOLERATE`; uma observação numa UH desativada (`ROOM_INACTIVE`) desfaz a conclusão inteira (offline: comando recusado); uma linha legada `IN_PROGRESS` sem `in_progress_since` daria 500 no `pause` (não existe dado real assim). E05: tratar a tarefa `AWAITING_INSPECTION` cuja UH já perdeu a pendência por check-out, fechamento ou aprovação manual.

### 2. [[ZenyHotelManager - Módulo rooms]]: complementa (seção da `RoomsApi`)

Operações condicionais novas na `RoomsApi`, que decidem com a linha da UH travada (precedente `markOccupiedIfReady`), sem permissão (quem chama se autoriza):
- `markCleanIfDirty`: leva Suja a Limpa (com ou sem inspeção pendente) e devolve se mudou; UH já Limpa, com inspeção pendente ou Inspecionada devolve "não mudou". Complementa o texto "uma UH já limpa... não volta a limpa" (`markClean`), que continua valendo.
- `setServiceFlagIfOccupied`: liga o sinal de serviço (não perturbe) só numa UH ocupada; numa UH vaga não faz nada, em vez do `422 ROOM_NOT_OCCUPIED` do `setServiceFlag`. Origem `TASK`.
- `recordObservation`: a observação de ocupação da governança (RF-UH-08, antes só por endpoint com `rooms.status.observe`) passa a ter método na API pública, chamado pela conclusão; a discrepância aparece nas discrepâncias do `rooms`. Teste: `RoomsApiHousekeepingOperationsTest`.

### 3. [[ZenyHotelManager - Módulo checklists]]: complementa (seção da `ChecklistsApi`)

- `currentVersion(templateId): ChecklistVersionView?`: a versão publicada vigente de um modelo (antes não existia).
- `completeExecutionIfOpen(..., ChecklistPhotoPolicy)`: trava a execução; se já foi concluída por fora, devolve "já concluída" sem erro e sem segundo `ChecklistCompleted`; aberta, conclui com as respostas e mantém o `422` de item obrigatório faltando. `ChecklistPhotoPolicy`: `REFUSE` (online, recusa foto obrigatória que não é de quem iniciou o checklist) e `TOLERATE` (offline, E19).
- Decisão (f): a foto obrigatória precisa ser de quem iniciou o checklist, também quando a Governanta conclui (regra do `checklists`); decisão (k): se a Governanta inicia a tarefa, ela vira a executora, e a foto que a camareira mandar depois é recusada. Origem: I1 da Task 2 (a conclusão tolerava foto obrigatória com UUID qualquer). Teste: `ChecklistsApiHousekeepingOperationsTest`.

### 4. [[ZenyHotelManager - Tempo real (SSE)]]: complementa (tópicos e mensagens)

- Tópico `housekeeping` (D9 da E03, reaproveitado): cada transição de tarefa publica a mensagem `housekeeping.task` com `id` e `version`, sem dado de hóspede. Registrada na ARCHITECTURE §10 (commit `9bc67fa`).
- A Camareira não recebe o tópico (o assinante precisa de `housekeeping.tasks.read`, que ela não tem, D2). Testes: `HousekeepingTaskRealtimeTest` (suas janelas de tempo são as primeiras suspeitas em caso de intermitência) e `HousekeepingAttendantReadTest`.
- Nota ao `arquiteto`: a publicação do plano não publica `housekeeping.task` por tarefa.

### 5. [[ZenyHotelManager - Segurança, autenticação e autorização]]: complementa (escopos e ordem das recusas)

- `housekeeping.tasks.execute` é a primeira permissão do `housekeeping` com `OWN`.
- Com `OWN`, tarefa alheia e tarefa inexistente dão o **mesmo** `403 RESOURCE_OUT_OF_SCOPE` (mesmo `code` e `detail`), sem revelar a existência; isso diverge de propósito do `checklists`, que dá `404` fora do escopo na leitura (decisão (i), D1: é escrita). Implementação sugerida e adotada: `authorization.require(EXECUTE, OwnedResource.of(emptyList()))`, sem importar o `iam`.
- Ordem das recusas: `428` (sem `If-Match`) antes de `403`, e `403` antes de `404`, `409` e `412`.
- Ressalva ao `arquiteto`: o `403` da tarefa alheia pode virar `409 CONCURRENT_UPDATE` se outra transação segurar a linha além do `lock_timeout` (vazamento marginal de existência, aceito pela D9).
- Testes: `HousekeepingTaskExecutionPermissionsTest`, `HousekeepingTaskExecutionAttackTest` (o `complete`), `HousekeepingPermissionsTest`.

### 6. [[ZenyHotelManager - Testes de integração]]: complementa

- Os modelos gerais HOUSEKEEPING **não são duráveis** no banco compartilhado: o `start` pega qualquer modelo geral HOUSEKEEPING ativo do banco. Todo teste que inicia ou conclui tarefa usa `HousekeepingExecutionTestSupport.neutralizeGeneralHousekeepingTemplates()` (I4 da Task 2: a neutralização estava presa a um teste).
- Tarefas de teste nascem na **data operacional corrente** (a avulsa só nasce nela ou depois, e o `start` só vai até ela), isoladas por UHs, áreas, tipos e camareiras próprios, e atribuídas pelo próprio teste; para datas anteriores, escrita direta explicada no teste. Os testes afirmam só sobre os próprios dados e nunca contam nada de forma global.
- Trava determinística por `pg_blocking_pids` com **espera exata** (o critério de espera do `HousekeepingTaskLockTest` foi endurecido em `694d74b`: exige a espera de fato numa trava não concedida). `HousekeepingTaskLockTest` cobre 6 corridas e `HousekeepingTaskLockAttackTest`. Limite conhecido: o teste serializa as operações e não prova a ausência de ciclo com duas operações em andamento.

### 7. [[ZenyHotelManager - Estado por marco]] (subseção nova "M6 E04"): substitui o estado

- M6 E04 `#concluida`, só na branch do M6, sem merge na `main` (como E01, E02, E03, E18, E20 e E21). A E19 segue `#pendente` no índice (o handoff mostrava a seção dela como em andamento ao ser lido, ver Limitações).
- Gate: `./gradlew build` em `694d74b`, BUILD SUCCESSFUL em 15m 24s, 4440 testes, 0 falhas; em `9bc67fa`, 4427 testes, 0 falhas.
- oasdiff: sem `ERR` em `/api/v1`; o contrato só ganhou caminhos, schemas e campos. `osv-scanner` 2.7.1 (426 + 74 pacotes): 0 Critical/High, 2 Medium e 3 Low, todos anteriores; lockfiles sem mudança. `check_test_integrity.py --base aa82c27`: exit 0, sem apontamento, também em cada fatia.
- Revisão final (`revisor-seguranca`, opus, `aa82c27..9bc67fa`): "With fixes", 0 Crítico e 2 Importantes (I1 dados de execução no `GET`, corrigido em `e7bfd7f`; I2 autorização do `complete` sem teste, coberta pelo testador); re-revisão escopada `9bc67fa..694d74b` sem Crítico nem Importante novo. Revisões por tarefa: Task 1 com 1 Importante de teste (trava da tarefa, foi ao testador); Task 2 com 4 Importantes (I1 foto, I4 neutralização corrigidos na rodada 1; os outros dois, lacunas de teste, foram ao testador); Task 3 sem Importante.
- Commits: Task 1 `ec5bfb0`, `dda1210`, `19164cf` e `52eaac0` (testador); Task 2 `8974f26`, `8d142af`, `2cd62bd`, `9ebb3ab` (testador), `56a446d`, `18b3ffe`; Task 3 `2fd79d6`, `d9941a3`, `1dcd493`, `07a15b5`, `2591569`; ARCHITECTURE §10 `9bc67fa`; testador da etapa `8753f80`; correção do fim da etapa `e7bfd7f` e `694d74b`; `1f9d6b7` fecha com o handoff.
- **Decisões para o usuário** (pela opção recomendada, revisáveis): (a) D2, a camareira não lê tarefas online; (b) D3, `AWAITING_INSPECTION` só quando a conclusão deixou a inspeção pendente na UH; (c) D10, a faxina inativa não bloqueia a conclusão; (d) D11, `start` só até a data operacional; (e) D12, o item terminado sai do plano publicado sem aviso; (f) foto obrigatória é de quem iniciou o checklist, também quando a Governanta conclui; (g) o `checklistExecutionId` vai nas respostas; (h) `foundGuestCount` sem `foundOccupancy` dá `REQUIRED`, e `answers` não nulo (inclusive `[]`) numa tarefa sem checklist dá `400`; (i) D1, o mesmo `403` para tarefa alheia e inexistente com `OWN` (diverge do `checklists`); (j) a camareira não consegue iniciar online a primeira tarefa até a E19, por não ter de onde tirar o `If-Match`; (k) quando a Governanta inicia a tarefa, ela vira a executora do checklist.
- Pauta do `arquiteto`: nota na SPEC §8.4 sobre o estado da conclusão (D3); a transição para `CANCELLED` não tem etapa dona no roadmap; a publicação do plano não publica `housekeeping.task` por tarefa; o `403` vs `409` da tarefa alheia sob trava (acima).

### 8. Hub [[ZenyHotelManager]] ("Próximos passos"): acrescenta

- Texto sugerido para o item de etapas: M6 (`orquestrador`): E19 e demais; `arquiteto`: pauta da E04 (Estado por marco).
- Avisar o front desktop e o app da camareira: contrato novo de execução (`housekeeping.tasks.execute`, ações `start|pause|resume|refuse|retry|complete` com `If-Match`, recusa por não perturbe numa UH vaga devolve `200`), e a camareira não lê a lista online.

## Origem

- Projeto: ZenyHotelManager, `/home/caio/repos/ZenyHotelManager`, worktree `/home/caio/repos/ZenyHotelManager/.worktrees/m6-operacao-fechamento`, branch `roadmap/m6-operacao-fechamento`, commits `703a096`..`1f9d6b7`.
- Arquivos: `docs/roadmaps/roadmap-m6-operacao-fechamento.md` (seção "E04", "Evidências e handoff"); `docs/superpowers/plans/2026-11-19-m6-operacao-fechamento-e04.md` (decisões D1 a D12 e revisão de arquitetura); ARCHITECTURE §10 (mensagem `housekeeping.task`), conforme citado pelo handoff.
- Pedido do orquestrador do lote, por subagente `brain-escriba`, em 2026-11-19.

## Por que registrar

A E04 fixa o contrato da camareira (permissão `OWN`, ações com `If-Match`, 403 uniforme), a máquina de estados que a E19 e a E05 repetem, as operações condicionais novas de `rooms` e `checklists` e a ordem de trava tarefa → execução → UH → faxina. A branch ainda não foi integrada e as etapas seguintes dependem desse padrão.

## Limitações e incertezas

- Texto derivado do handoff, do plano (D1 a D12) e do pedido; o texto da ARCHITECTURE §10, o código e as notas de tema atuais não foram relidos pelo escriba, então o trecho exato substituído em cada nota não foi conferido. Assinaturas e nomes de testes vêm do handoff e do plano, sem verificação no repositório.
- A leitura da ARCHITECTURE §10 e do `git log` não foi feita por restrição de ferramenta do escriba; os commits são os listados no handoff e no pedido.
- O handoff tinha o campo "Capturas do brain" ainda como marcador (`CAPTURA_E04`) ao ser lido, e a seção da E19 estava com a tag `#em-andamento` no título enquanto o índice mostrava `#pendente`.
- O merge na `main` ainda não aconteceu; commits e caminhos só existem na branch do worktree.

## Possíveis conexões

- [[ZenyHotelManager - Módulo housekeeping]]
- [[ZenyHotelManager - Módulo rooms]]
- [[ZenyHotelManager - Módulo checklists]]
- [[ZenyHotelManager - Tempo real (SSE)]]
- [[ZenyHotelManager - Segurança, autenticação e autorização]]
- [[ZenyHotelManager - Testes de integração]]
- [[ZenyHotelManager - Estado por marco]]
- [[ZenyHotelManager]]
