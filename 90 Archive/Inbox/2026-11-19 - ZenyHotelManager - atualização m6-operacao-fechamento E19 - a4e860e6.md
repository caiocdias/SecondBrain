---
type: capture
status: archived
created: 2026-11-19
capture_id: a4e860e6-db23-408b-93cf-971ec88d0151
---
# ZenyHotelManager - atualização m6-operacao-fechamento E19 (comandos offline, conflito RN-22 e feed da camareira)

## Contexto

Fechamento da E19 do M6 ("Comandos offline, conflito RN-22 e feed da camareira"), executada pelo orquestrador na branch `roadmap/m6-operacao-fechamento` do repositório `/home/caio/repos/ZenyHotelManager`.

- Commits `f2a4cfa` (início) a `dab21ad` (fecha a etapa com o handoff). Não integrados na `main`; o merge vem no fim do lote.
- Complementa as capturas pendentes do M6; esta vale sobre elas no que tratar do mesmo assunto, em especial [[2026-11-19 - ZenyHotelManager - atualização m6-operacao-fechamento E04 - 44c67e4e]] (a E19 leva a execução da E04 para o offline e reusa a máquina de estados, a ordem de trava e a permissão `housekeeping.tasks.execute`), [[2026-11-18 - ZenyHotelManager - atualização m6-operacao-fechamento revisão do arquiteto (E04 e E19 a E22) - 86776ea1]] (origem da divisão E04 online × E19 offline), [[2026-11-19 - ZenyHotelManager - atualização m6-operacao-fechamento E20 - 27e226dd]] (entrada estrita nos payloads) e [[2026-11-19 - ZenyHotelManager - atualização m6-operacao-fechamento E21 - 52521260]] (`409 CONCURRENT_UPDATE`).
- Natureza do texto: resumo do escriba do "Evidências e handoff" da seção "E19" de `docs/roadmaps/roadmap-m6-operacao-fechamento.md`, das decisões D1 a D7 do plano `docs/superpowers/plans/2026-11-19-m6-operacao-fechamento-e19.md` e do pedido do orquestrador. As decisões para o usuário (a) a (h) foram tomadas pela opção recomendada, são revisáveis e ainda não foram confirmadas; a revisão humana da etapa foi substituída pela autorização do usuário neste lote.
- Plano com 3 fatias. Revisão de arquitetura (`revisor-arquitetura`, opus) aprovada com notas na rodada 2; a rodada 0 bloqueou por 8 Importantes (escopo `ALL` ignorado, nomes das colunas de mudança, tipo de aviso no módulo errado, critério sem teste, `assigned_user_id` como segunda fonte de verdade, formato da posse em aberto, texto livre em tabela só de inserção, fatia 2 subdimensionada) e a rodada 1 por 2 (versão do aparelho de outro modelo sem sinal; `hasConflict` no feed antes de a coluna existir).

## Conteúdo capturado

### 1. [[ZenyHotelManager - Módulo housekeeping]]: complementa (nova seção "Execução offline e conflito RN-22 (M6 E19)")

**Comandos offline** (`HousekeepingOffline`, `HousekeepingTaskOfflineHandlers`; D1, D2)
- `housekeeping.start-task`, `pause-task`, `resume-task`, `complete-task`, `refuse-task` e `retry-task`. Nomes publicados, não mudam. Todo comando leva `taskId`; `start-task` leva `checklistVersionId` opcional (a versão que o aparelho tem); `complete-task` leva `answers` (tipo próprio do módulo, fotos por `fileId`, `answeredAt` por resposta), `foundOccupancy` e `foundGuestCount` opcionais; `refuse-task` leva `reason`. Nenhum leva versão: a idempotência é o `commandId`.
- Usam a `HousekeepingTaskExecution` da E04 com `expectedVersion` nulo, o `occurredAt` corrigido pelo protocolo e foto em `ChecklistPhotoPolicy.TOLERATE` (alertas `CHECKLIST_PHOTO_MISSING` e `INVALID`). O `answeredAt` é corrigido pela defasagem. Acima da tolerância o comando é aplicado com `CLOCK_SKEW_EXCEEDED`, não rejeitado; nenhum instante gravado fica antes da última transição (`max(instante, última transição)`).
- Uma entrada de trilha por comando, `housekeeping.task.<verbo>-offline`. Transição inválida da própria dona continua `REJECTED` com o código da E04 (não é conflito). Payload fora do formato: `REJECTED COMMAND_PAYLOAD_INVALID` (E20).
- **Versão do checklist do aparelho** no `start-task`: do mesmo modelo que a tarefa resolve, abre essa versão, com `CHECKLIST_VERSION_OUTDATED` se não for a vigente; de outro modelo HOUSEKEEPING, ou tarefa sem modelo, abre assim mesmo (RN-22: a execução offline não se descarta) com o alerta `HOUSEKEEPING_TASK_CHECKLIST_TEMPLATE_MISMATCH` e o desvio (modelo esperado e recebido) na trilha; inexistente ou de outro contexto, `REJECTED HOUSEKEEPING_TASK_CHECKLIST_VERSION_INVALID`, sem abrir execução. Ausente, usa a vigente como na E04.

**Escopo e posse** (D3, D4)
- Com escopo `ALL` (Governanta, Gerente) o comando aplica direto, como o online. Com `OWN` (Camareira), a decisão é tomada **com a tarefa travada** (ordem de trava da E04): (1) tarefa cancelada, de outra dona atual ou sem camareira, e o ator **foi** dona: conflito; (2) ator é a dona atual e a tarefa não está cancelada: aplica; (3) nunca foi dona, ou usuário sem colaborador: `REJECTED RESOURCE_OUT_OF_SCOPE`, sem registro. Reatribuição de volta (A, B, A) devolve a A o aplicar normal.
- **Posse:** `housekeeping.task_assignment(id, task_id, employee_id, assigned_at)`, só de inserção, uma linha a cada atribuição a uma camareira (mudar só a posição não grava), gravada pela publicação do plano (`AssignmentPlansService.write`). Guarda só as atribuições, sem saída nem motivo; a retirada (`ASSIGNED -> PENDING`) e a camareira atual vêm da própria tarefa. As tarefas já atribuídas foram preenchidas na migração (`assigned_at = updated_at`; nenhuma está em produção).

**Conflito RN-22** (D4, D5; H18 b)
- `housekeeping.task_conflict`, só de inserção: tarefa, `command_id`, tipo do comando, usuário e colaborador, `occurred_at`, status da tarefa no servidor e um **resumo estruturado sem texto livre** do que a ex-dona fez: cada resposta como item, tipo e valor não textual; `text` e `note` viram booleano "tinha texto"; fotos só pela contagem e **sem vínculo** (ficam órfãs e saem no expurgo do `files`); chaves só no formato do `checklists` e números só dentro dos limites do `checklists`; no `refuse-task` o motivo; `foundOccupancy` e `foundGuestCount`.
- Efeitos: `has_conflict = true` na tarefa (muda a `version` e publica `housekeeping.task`, mas **não** muda o `updatedAt`); entrada própria `housekeeping.task-conflict` na trilha (uma por conflito); aviso `housekeeping.task-conflict` a quem tem `housekeeping.assignments.manage`, com o número da UH (ou nome da área) e o verbo, sem dado de hóspede, **uma vez por par (tarefa, colaborador)**, conferido com a tarefa travada, seguindo as preferências; o resultado volta aplicado com o alerta `HOUSEKEEPING_TASK_CONFLICT`. Status, tempos, checklist e UH **não mudam**. O sinal durável é `hasConflict` (aparece no `GET`).
- Não há leitura nem resolução do registro de conflito nesta etapa; resolver seria etapa nova.
- Recusa por não perturbe offline: liga o sinal pela ocupação **atual** da UH, não pela do `occurredAt`.

**Feed `housekeeping-tasks`** (D6)
- Permissão `housekeeping.tasks.execute`, em `infrastructure` (`HousekeepingTaskOfflineSource`). Com `OWN`, resolve o colaborador por `StaffApi.employeeOfUser` e filtra por `assigned_employee_id` (uma fonte de verdade só; sem coluna de usuário na tarefa); usuário sem colaborador recebe a fonte vazia, sem erro; com `ALL`, todas.
- Itens: tarefas abertas (`ASSIGNED`, `IN_PROGRESS`, `PAUSED`, `REJECTED`, `REFUSED`), inclusive de datas anteriores (o cursor é a posição de mudança), com `id`, `version` (o `ETag` do `If-Match` online; resolve a decisão (j) da E04: agora a camareira obtém a versão), `roomId`, `areaId`, `cleaningTypeId`, `businessDate`, `status`, `priority`, `position`, `arrivalExpected`, `checklistExecutionId`, `refusalReason` e `hasConflict`. **Sem `notes`** (H18 c) e sem nome, documento, contato nem id de hóspede ou de reserva (RN-13). As UHs vêm da fonte `rooms`.
- *Tombstones*: derivado da linha quando a tarefa deixa de ser aberta (`DONE`, `AWAITING_INSPECTION`, `CANCELLED`); de escopo (`OfflineTombstones.record(..., leftScopeOf)`) para o usuário da antiga dona na reatribuição ou retirada; se a tarefa volta a ela, volta como upsert. A Governanta (`ALL`) segue vendo a tarefa o tempo todo.
- Colunas `change_seq`/`change_xid`, gatilho `shared.mark_offline_change`, `NOT NULL` e índice `(change_xid, change_seq)` na tarefa, no modelo `rooms/V2026_10_16_0111`.

**Mudança na E04 (decisão (h)):** o `complete` online também passa a usar `max(at, lastTransitionAt)` no checklist, na observação e na faxina.

**Para o `arquiteto` (do handoff):** a etapa que criar o cancelamento de tarefa grava o *tombstone* de escopo se limpar a camareira; a de expurgo ou remoção de tarefa trata as FKs de `task_conflict` e `task_assignment`; `recordLeftScope` está na store, não no serviço; não há teste dedicado da concorrência comando offline × ação online × reatribuição (vale a ordem de trava da E04); os limites numéricos do resumo do conflito são cópia dos do `checklists` e podem divergir (1 Menor da re-revisão).

### 2. [[ZenyHotelManager - Sincronização offline]]: complementa (nova subseção "Padrão offline do `housekeeping` (D7)" e nota sobre decimais)

Padrão que a E05, a E06 e a E08 repetem (o texto atual da nota descreve o protocolo; isto é o primeiro uso dele de ponta a ponta num módulo de negócio):
- **Nomes:** comandos `housekeeping.<verbo>-<objeto>` (kebab-case, publicados e imutáveis); fonte no plural (`housekeeping-tasks`).
- **Payloads próprios** do módulo (o `OfflineAnswerPayload` do `checklists` é interno a ele), com todos os campos validados pela entrada estrita da E20.
- **Recusa e alerta:** recusa é `DomainException` (vira `REJECTED` com o código, gravado); alerta é `OfflineCommandOutcome.warnings`; foto `TOLERATE` com alertas; versão do aparelho divergente aplica com alerta (`CHECKLIST_VERSION_OUTDATED`, `..._TEMPLATE_MISMATCH`) em vez de rejeitar, e só inexistente ou de outro contexto é recusada.
- **Instantes:** `occurredAt` corrigido e `max(instante, última transição)`.
- **ALL x OWN:** com `ALL` aplica direto; com `OWN` a posse é decidida com o registro travado: ex-dona vira conflito (aplicado com alerta, registrado sem texto livre e sem vincular fotos, marcado, avisado), quem nunca foi dona recebe `REJECTED RESOURCE_OUT_OF_SCOPE`. Transição inválida da própria dona não é conflito.
- **Fonte:** em `infrastructure`, com a permissão de execução, sem texto livre (RN-13), com `version` no item e *tombstones* de escopo pelo `OfflineTombstones`. A troca do vínculo usuário ↔ colaborador no `staff` **não** reenvia o feed (decisão (e), registrada).
- **Handler:** `@Audited` e `@Transactional` (regra `offlineCommandHandlersAreAudited`); uma entrada de trilha por comando.
- **Decimais (acréscimo à nota, achado do handoff):** os decimais dos payloads offline passam por `double` no protocolo do `shared`: acima de uns 15 algarismos perdem precisão, e o expoente fica limitado a uns 1e308 (o que afasta o DoS suspeito em `ChecklistAnswers`).
- ARCHITECTURE §6.2 (comando vigente `housekeeping.complete-task`, com a conclusão do checklist por dentro dele, no lugar de `CompleteHousekeepingTask`), §9 (fonte `housekeeping-tasks`) e §10 (mensagens) já registram os nomes na branch.

### 3. [[ZenyHotelManager - Módulo notifications]]: complementa (catálogo de tipos)

- Tipo `housekeeping.task-conflict`, **declarado pelo próprio módulo** em `HousekeepingNotificationTypes` e publicado como bean numa `@Configuration` do `housekeeping` (precedentes `ReservationsNotificationTypes`, `BillingNotificationTypes`); `notifications/NotificationTypes.kt` não foi tocado. Isto complementa a lista de tipos do catálogo (`task-assigned`, `room-released`, `inspection-rejected`, `urgent-work-order`, `low-stock`, `integration-failure`, `end-of-day-pending`), que passa a ter mais um.
- O `NotificationsApiTest` **fixa a lista exata** de tipos de aviso: cada tipo novo declarado por módulo entra nela (o gate ficou vermelho em `0801003` por isso; corrigido em `d5cb695`). Destinatários por permissão (`NotificationRecipients`): `housekeeping.assignments.manage`.

### 4. [[ZenyHotelManager - Schemas, migrações e views de relatório]]: complementa

- O `housekeeping` passa a declarar `AppendOnlyTables` (exigido na partida) com `task_assignment` e `task_conflict`; a concessão ao papel da aplicação faz `REVOKE UPDATE, DELETE` (padrão `checklists/V2026_10_16_0341`); o `DatabaseRolesTest` e o `HousekeepingTaskSchemaTest` cobrem a coluna e a tabela só de inserção.
- Colunas novas na tarefa: `has_conflict`, `change_seq`, `change_xid` (gatilho `shared.mark_offline_change`, índice `(change_xid, change_seq)`), com preenchimento das linhas existentes. Migrações com timestamp posterior a `V2026_11_19_1001`.

### 5. [[ZenyHotelManager - Auditoria]]: complementa

- Entrada própria `housekeeping.task-conflict` na trilha para cada conflito offline (achado I1 da revisão final: sem ela, do segundo conflito por tarefa em diante não sobrava entrada nenhuma; corrigido em `6f47934`). Cada comando offline tem uma entrada `housekeeping.task.<verbo>-offline` (variantes `internal`, uma por comando); o desvio de modelo de checklist do `start-task` fica registrado na trilha. O retrato não leva texto livre nem dado de hóspede.

### 6. [[ZenyHotelManager - Estado por marco]] (subseção nova "M6 E19"): substitui o estado

- M6 E19 `#concluida`, só na branch do M6, sem merge na `main` (como E01 a E04, E18, E20 e E21). A E05 está `#em-andamento` na branch.
- Gate: `./gradlew build` em `6f47934`, BUILD SUCCESSFUL em 15m 50s, 4483 testes, 0 falhas (em `d5cb695`, 4469 testes, 0 falhas; em `0801003` o gate foi vermelho pelo `NotificationsApiTest`, corrigido em `d5cb695`).
- oasdiff: sem `ERR`. `osv-scanner` 2.7.1 (426 + 74 pacotes): 0 Critical/High, 2 Medium e 3 Low, todos anteriores; lockfiles sem mudança. `check_test_integrity.py --base 1f9d6b7`: exit 0, 1 aviso `SEM_SOUL` em `0064b0e` (o `Soul: testador` ficou em parágrafo separado do trailer; justificado na re-revisão; histórico não reescrito).
- Revisão final (`revisor-seguranca`, opus, `1f9d6b7..d5cb695`): "With fixes", 0 Crítico e 1 Importante (I1, trilha do conflito, corrigido em `6f47934` junto com M1 limites numéricos e M4 contrato); re-revisão `d5cb695..6f47934` sem Crítico nem Importante novo. Cada fatia aprovada sem Crítico nem Importante.
- Testes: `HousekeepingTaskOfflineTest` (13), `HousekeepingTaskFeedTest`, `AssignmentPlanOwnershipTest`, `HousekeepingTaskConflictTest` (8), `HousekeepingTaskOfflineAttackTest` (12, testador), `HousekeepingTaskSchemaTest`, `DatabaseRolesTest`. `HousekeepingExecutionTestSupport.assign` grava a posse.
- Commits: Task 1 `da51bbe`, `42cb6fe`, `3f82b37`; Task 2 `9e0e02e`, `13c4250`, `f96d457`, `3224e4a` (testador); Task 3 `9db6594`, `43e0cd0`, `0801003` (testador); fim da etapa `d5cb695`, `6f47934`; testador `0064b0e`; plano e revisões `0fb164b`, `001a982`, `ade2cbe`; `dab21ad` fecha com o handoff.
- **Decisões para o usuário** (pela opção recomendada, revisáveis): (a) D1, versão do checklist de outro modelo HOUSEKEEPING aceita offline com alerta e registro na trilha, o que **permite concluir sem os itens obrigatórios do modelo do tipo** (a governanta só vê pela trilha, sem marca na tarefa nem aviso; alternativa: aviso ou marca como no conflito); (b) D3, a posse guarda só as atribuições, sem saída nem motivo (o roadmap pedia "quem e quando, inclusive retirada e cancelamento"); (c) D4, o conflito fica sem texto livre e sem vincular as fotos, que se perdem (o roadmap pedia "o que ela fez, inclusive as respostas do checklist"); (d) D5, aviso uma vez por par (tarefa, colaborador), segue as preferências, e o sinal durável é `hasConflict`; (e) D6, a troca do vínculo usuário ↔ colaborador no `staff` não reenvia o feed; (f) recusa por não perturbe offline pela ocupação atual da UH; (g) a marca de conflito muda só a `version`, não o `updatedAt`; (h) mudança na E04: o `complete` online usa `max(at, lastTransitionAt)` também no checklist, na observação e na faxina.
- Os critérios de aceite da E19 estão todos marcados.

### 7. Hub [[ZenyHotelManager]] ("Estado" e "Próximos passos"): acrescenta

- Texto sugerido para o item de etapas: M6 `orquestrador`: E05 (em andamento na branch) e demais; `arquiteto`: pauta da E04 e da E19 (Estado por marco).
- Avisar o app da camareira: contrato offline novo (comandos `housekeeping.<verbo>-task`, fonte `housekeeping-tasks` com `version` e `hasConflict`, alertas `HOUSEKEEPING_TASK_CONFLICT`, `CHECKLIST_VERSION_OUTDATED` e `HOUSEKEEPING_TASK_CHECKLIST_TEMPLATE_MISMATCH`, recusa `RESOURCE_OUT_OF_SCOPE`).

## Origem

- Projeto: ZenyHotelManager, `/home/caio/repos/ZenyHotelManager`, worktree `/home/caio/repos/ZenyHotelManager/.worktrees/m6-operacao-fechamento`, branch `roadmap/m6-operacao-fechamento`, commits `f2a4cfa`..`dab21ad`.
- Arquivos: `docs/roadmaps/roadmap-m6-operacao-fechamento.md` (seção "E19", "Evidências e handoff"); `docs/superpowers/plans/2026-11-19-m6-operacao-fechamento-e19.md` (decisões D1 a D7 e revisão de arquitetura); ARCHITECTURE §6.2, §9 e §10, conforme citado pelo handoff e pelo plano.
- Pedido do orquestrador do lote, por subagente `brain-escriba`, em 2026-11-19.

## Por que registrar

A E19 fixa o padrão offline que a E05, a E06 e a E08 repetem (nomes, payloads, posse, `ALL` x `OWN`, conflito RN-22 sem texto livre, feed sem dado de hóspede) e o primeiro tipo de aviso declarado pelo próprio módulo. A branch ainda não foi integrada e as etapas seguintes dependem desse padrão.

## Limitações e incertezas

- Texto derivado do handoff, do plano e do pedido; de ARCHITECTURE §6.2, §9 e §10 o escriba não releu o texto, só o que o handoff e o plano dizem dele. Das notas de tema, só `ZenyHotelManager - Sincronização offline` foi relida; o trecho exato substituído nas demais não foi conferido, por isso cada item diz "complementa". Nomes de testes e assinaturas vêm do handoff e do plano, sem verificação no código.
- O handoff tinha o campo "Capturas do brain" ainda como marcador (`CAPTURA_E19`) ao ser lido.
- O merge na `main` ainda não aconteceu; commits e caminhos só existem na branch do worktree.
- O handoff cita o intervalo de commits "de `f2a4cfa` a `6f47934`" na lista; `dab21ad` é o commit de fechamento, conforme o `git log`.

## Possíveis conexões

- [[ZenyHotelManager - Módulo housekeeping]]
- [[ZenyHotelManager - Sincronização offline]]
- [[ZenyHotelManager - Módulo notifications]]
- [[ZenyHotelManager - Schemas, migrações e views de relatório]]
- [[ZenyHotelManager - Auditoria]]
- [[ZenyHotelManager - Estado por marco]]
- [[ZenyHotelManager]]
