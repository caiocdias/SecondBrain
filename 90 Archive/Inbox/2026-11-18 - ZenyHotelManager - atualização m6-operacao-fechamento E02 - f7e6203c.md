---
type: capture
status: archived
created: 2026-11-18
capture_id: f7e6203c-7ba7-4e92-be3d-8a8344202972
---
# ZenyHotelManager - atualização m6-operacao-fechamento E02 (geração automática de tarefas)

## Contexto

Fechamento da E02 do M6 ("Geração automática de tarefas", RF-GOV-02), executada pelo orquestrador na branch `roadmap/m6-operacao-fechamento` do repositório `/home/caio/repos/ZenyHotelManager`.

- A execução anterior da E02 se perdeu sem captura, junto com a branch (H15). Esta é a primeira execução documentada da E02.
- Commits: `2676247` (início e plano) a `c2ae72a`; fechamento em `69517e1`. O merge na `main` acontece no fim do lote e ainda não foi feito.
- Complementa as capturas irmãs pendentes (valem sobre as notas; esta vale sobre elas no que tratar do mesmo assunto):
  - [[2026-11-17 - ZenyHotelManager - atualização m6-operacao-fechamento E18 (refação) - 6f1c16c9]] (capture_id `6f1c16c9`);
  - [[2026-11-18 - ZenyHotelManager - atualização m6-operacao-fechamento E01 (refação) - 3bd9134b]] (capture_id `3bd9134b`).
- Natureza do texto abaixo: resumo do agente (escriba) do "Evidências e handoff" da seção "E02" de `docs/roadmaps/roadmap-m6-operacao-fechamento.md` e do plano `docs/superpowers/plans/2026-11-18-m6-operacao-fechamento-e02.md`. As decisões D1 a D13 foram tomadas pelo orquestrador pela opção recomendada, sob a autorização noturna do usuário de 2026-11-17; são revisáveis e ainda não foram confirmadas pelo usuário.

## Conteúdo capturado

### 1. [[ZenyHotelManager - Módulo housekeeping]] — complementa (seção nova "Tarefas de governança (M6 E02)")

**Tabela e banco**
- `housekeeping.housekeeping_task`, nascida em `PENDING`, pelas migrações `V2026_11_18_1000` (criação) e `V2026_11_18_1001` (grants ao papel da aplicação).
- Unicidade `(room_id, area_id, business_date, cleaning_type_id)` com `NULLS NOT DISTINCT`.
- CHECKs: `scheduled_cleaning_id` preenchido se e somente se `source = 'SCHEDULED'`; exatamente um local (UH ou área); `status` e `source` nos valores dos enums.
- DELETE recusado pelo banco. Sem coluna de dado pessoal, de hóspede ou de reserva (RN-13); colunas: local, data, tipo, origem, status, prioridade, créditos, `arrival_expected`, `scheduled_cleaning_id`, `notes`, `created_by`, carimbos e `version`.
- `TaskStatus`: `PENDING, ASSIGNED, IN_PROGRESS, PAUSED, AWAITING_INSPECTION, REJECTED, DONE, REFUSED, CANCELLED`. `TaskSource`: `CHECKOUT, ROOM_MOVE, STAYOVER, PRE_ARRIVAL, SCHEDULED, AD_HOC`. As transições são da E03 e da E04.
- Porta `CleaningTypeStore.byKey(key)` (nova). Porta `HousekeepingTaskStore` com `insertIfAbsent` (`ON CONFLICT DO NOTHING`, devolve `false` sem lançar), `hasOpenTaskFor(scheduledCleaningId)` (aberta = `status NOT IN ('DONE','CANCELLED')`) e `lastTaskDate(roomId, onOrBefore)` (ignora `CANCELLED`). `ScheduledCleaningStore.dueOn(date)` (ativas de `nextDueOn` até a data).

**API (`/api/v1/housekeeping-tasks`)**
- `GET ?date=…` por cursor na ordem (`arrivalExpected` desc, `priority` desc, `id`), filtros `roomId`, `areaId`, `status`, `cleaningTypeId`, `source`. `date` fora do `StorableRange` dá página vazia. O cursor não leva a data.
- `GET /{id}`.
- `POST` da solicitação avulsa (`AD_HOC`; `roomId` ou `areaId`, `cleaningTypeId`, `date` padrão = data operacional, `notes` opcional até 500 caracteres sem NUL, sem dado do hóspede): `201` com `Location` e `ETag`.
  - Recusas: `409 HOUSEKEEPING_TASK_ALREADY_EXISTS`; `422 HOUSEKEEPING_TASK_DATE_INVALID` (fora de [data operacional, +30 dias]); `422 HOUSEKEEPING_TASK_LOCATION_INACTIVE`; `422 CLEANING_TYPE_INACTIVE`; `400 …UNKNOWN_…` para referência inexistente (H16); `400` para os dois locais ou nenhum; `400 INVALID_CURSOR` para cursor adulterado.
- Sem `DELETE`. `status` e `source` saem como `x-extensible-enum`. `arrivalExpected` é descrito como "retrato do momento da geração".
- Auditoria da avulsa: `housekeeping.task.request`, com autorização antes de qualquer recusa que revele estado.

**Permissões:** `housekeeping.tasks.read` e `housekeeping.tasks.request`, só escopo `ALL`, nos modelos Gerente, Governanta e Recepção.

**Listeners e geração (`HousekeepingTaskListeners`, `HousekeepingTaskGeneration`)**
- `@ApplicationModuleListener` (outbox) para `GuestCheckedOut`, `RoomMoved` e `BusinessDateAdvanced`; cada um só delega a `HousekeepingTaskGeneration`, `@Audited("housekeeping.task.generate")` com o ator sistema, retrato só de ids, local, tipo, origem e data, e `noChanges()` quando nada é criado.
- `GuestCheckedOut` e `RoomMoved` geram `CHECKOUT` (origens `CHECKOUT` e `ROOM_MOVE`) na UH que ficou vaga (em `RoomMoved`, a `fromRoomId`), na `businessDate` do evento.
- `BusinessDateAdvanced` gera para a data `current`, nesta ordem (D11): as faxinas programadas vencidas, depois as permanências e as pré-chegadas.
- `generateForDate(date)` devolve `DailyGenerationResult`, contagem por origem usada só no log. `generateCheckout(roomId, date, source)` e `arrivalsByRoom(date)` completam a interface.
- Propriedade `zeny.housekeeping.pre-arrival-after-days` (padrão `3`, validada de 1 a 30).
- O módulo passa a declarar `["shared", "hotel", "rooms", "reservations", "checklists"]` (igualdade exata no `ModularityTest`; aresta já prevista na ARCHITECTURE §3.1).

**Regras D1 a D13** (decisões do orquestrador, revisáveis)
- D1: tipo por origem pela `key` (saída e troca de UH = `CHECKOUT`; permanência = `STAYOVER`; pré-chegada = `PRE_ARRIVAL`; programada = o tipo dela; avulsa = o do corpo). Tipo inativo: a origem não gera tarefa (log `INFO` sem dado do hóspede). `TURNDOWN` não tem origem automática.
- D2: créditos = o crédito do tipo para o tipo da UH; sem crédito, ou em área, 0. A prioridade vem do tipo.
- D3: pré-chegada para UH ativa, fora de OOO/OOS, vaga pela `reservations`, não Suja pela `rooms`, com chegada alocada na data e sem tarefa (fora as `CANCELLED`) nos últimos N dias; janela (D-N, D]. Uma programada gerada no mesmo dia barra a pré-chegada. A condição "não Suja" é gravada na transação do check-out e torna o resultado independente da ordem dos eventos.
- D4: a data da tarefa é a `businessDate` do evento ou a `current` do avanço (chave determinística da idempotência). Uma tarefa não feita fica aberta na data dela; a `CHECKOUT` entregue depois do avanço fica na data anterior.
- D5: unicidade por (local, data, tipo) em qualquer status. Uma segunda saída no dia não gera outra `CHECKOUT`; uma avulsa repetida dá `409`, mesmo com a existente `CANCELLED`. Para uma segunda limpeza no dia, avulsa de outro tipo (ex.: `TOUCH_UP`).
- D6: a governança não escuta `GuestCheckedIn`, `GuestCheckInUndone`, `ReservationCreated`, `ReservationChanged` nem `ReservationCancelled`. O plano do dia sai do avanço da data; o desfazer do check-in devolve a UH vaga sem sujar.
- D7: `ReservationsApi.assignedRooms` (ver item 2).
- D8: `arrivalExpected` é retrato do momento da geração; alocação, cancelamento ou no-show posteriores não o atualizam. "Chegada prevista" = reserva de `pendingArrivals(date)` com UH alocada; na data operacional ou antes inclui a chegada atrasada, numa data futura só a chegada exata.
- D9 (refinada pela revisão final): a ocupação vem do `reservations`; a permanência vale para `inHouse(date - 1)` menos as saídas da data (`pendingDepartures`), lidas antes, ou seja, só para quem chegou antes da data. Nunca para UH vaga nem para a UH que sai na data. O `rooms` informa só UH ativa, OOO/OOS e status de governança (lidos na data operacional). UH em OOO/OOS não recebe pré-chegada nem programada.
- D10: ver item 3.
- D11: as programadas primeiro, para a tarefa levar o `scheduledCleaningId`; programada que colide com tarefa já existente do mesmo (local, data, tipo) não gera tarefa (log `INFO`). Programada não gera com tarefa aberta, nem para faxina inativa, nem para local inativo, inexistente ou em OOO/OOS.
- D12: estados esperados (tipo inativo, crédito ausente, UH inativa, inexistente ou em OOO) nunca lançam exceção; erro inesperado desfaz a geração do dia inteiro e o outbox a reenvia (aceitável para 30 UHs). Uma UH desativada entre o check-out e o listener não gera `CHECKOUT`.
- D13: as colunas de mudança da sincronização offline (`change_seq` etc., ARCHITECTURE §9) não entram na E02; a E04 as acrescenta.

**Testes do módulo:** `HousekeepingTasksApiTest`, `HousekeepingTasksAttackTest`, `HousekeepingTaskPermissionsTest`, `HousekeepingTaskSchemaTest`, `HousekeepingCheckoutTasksTest`, `HousekeepingDailyTasksTest`, `HousekeepingEndOfDayTasksTest` (`@EndOfDayIntegrationTest`), `HousekeepingTaskGenerationTest` (unidade, portas falsas), `HousekeepingPropertiesTest`.

**Notas para a E03**
- A lista e a distribuição precisam incluir as tarefas abertas de datas anteriores (D4); hoje a lista filtra `business_date = :date`.
- Recalcular a chegada prevista na sugestão (D8). A prioridade do early check-in (RF-GOV-03) não está na E02.
- `HousekeepingTaskGeneration` está no limite do detekt (11 funções): extrair `arrivalsByRoom`/`dayOf` antes de acrescentar.
- Trocar para `INFO` o log da programada pulada por tipo ou local inválido.
- `HousekeepingAudit` mora em `CleaningTypesService.kt` e deve ser separado.
- Caso raro, anterior à etapa: reserva de D-1 que faz check-in em D, com a geração de D atrasada, ainda ganha `STAYOVER` em D. Corrigir exige a data efetiva do check-in no `reservations`.

**Notas para a E04:** colunas de mudança (`change_seq`) para o feed offline; as transições da tarefa; `ScheduledCleaning.recordDone` (sem carimbo e sem guarda; ver a captura da E01).

**Menores restantes:** N+1 em `rooms.status`; log com um só motivo na `CHECKOUT`; o teste RN-13 da trilha sem controle positivo; nenhum teste prova que a pré-chegada usa `inHouse(date)`; nenhum teste de API prova a ordem por chegada com prioridade editada.

### 2. [[ZenyHotelManager - Módulo reservations (ciclo de vida, alocação, grupos e busca)]] — complementa

- `ReservationsApi.assignedRooms(ids: Collection<ReservationId>): Map<ReservationId, RoomId>`: devolve a alocação vigente (`released_at IS NULL`, única por reserva por `room_assignment_active_uk`), em lote, sem conferir permissão; id sem alocação ou com alocação liberada fica fora. Implementada no `InventoryService`, com a porta em `RoomAssignmentPorts.kt` e `JdbcRoomAssignmentStore`. Motivos para não usar o `ReservationSummary.roomAssignment` (D7): uma consulta em lote em vez de N, minimização (RN-13: o resumo traz hóspedes e `specialRequests`) e menos tipos do `reservations` dentro do `housekeeping`.
- KDoc de `reservations/ReservationsEvents.kt` (D6): só `GuestCheckedOut` e `RoomMoved` citam a governança como ouvinte. `ReservationCreated`, `ReservationCancelled`, `GuestCheckedIn` e `GuestCheckInUndone` deixaram de citá-la.

### 3. [[ZenyHotelManager - Eventos e jobs]] — complementa

- Listeners do `housekeeping` (`GuestCheckedOut`, `RoomMoved`, `BusinessDateAdvanced`): `@ApplicationModuleListener`, ator sistema e `@Audited("housekeeping.task.generate")`, como o `ChecklistRoutineListener`.
- Guarda do avanço atrasado (D10): um `BusinessDateAdvanced` cuja `current` é anterior à `HotelApi.currentBusinessDate()` é ignorado, com log `WARN` que traz as duas datas. A guarda fica no listener, não em `generateForDate`, para que as chamadas diretas dos testes não dependam dela.
- Convivência com as rotinas de checklist: o `BusinessDateAdvanced` tem agora dois ouvintes (rotinas de checklist e governança); o outbox registra uma publicação por listener, e a falha de um não impede o outro.
- Idempotência por entrega repetida: reprocessar o mesmo evento não cria segunda tarefa nem falha o listener (unicidade + `ON CONFLICT DO NOTHING`). Testado com 4 entregas simultâneas do mesmo check-out.
- Ordem dos eventos: o resultado é o mesmo com o check-out entregue antes ou depois do avanço (uma `CHECKOUT` em D; nenhuma `STAYOVER` nem `PRE_ARRIVAL` em D+1 na estadia de uma noite com chegada alocada em D+1).

### 4. [[ZenyHotelManager - Testes de integração]] — complementa

- O banco compartilhado do `@IntegrationTest` recebe avanços de data de outros testes (`BusinessDateTest`, `ChecklistRoutinesTest`, `StayTransitionsApiTest`), e a geração roda para o hotel inteiro. Os testes do `housekeeping` afirmam só existência e conteúdo das tarefas nas UHs e áreas que o próprio teste criou, nunca totais por data nem contagens do resultado da geração, e não publicam `BusinessDateAdvanced` nem avançam a data no banco compartilhado.
- Nunca contar `audit.audit_entry` de forma global: três testes foram estreitados na E02 (`BusinessDateTest`, `ReservationFolioOwnerDescriberAttackTest`, `FilesApiReadContentAttackTest`).
- A ordem B (check-out confirmado, listener ainda não rodou) é testada por chamadas diretas: UH deixada Suja por `RoomsApi.markVacant(id, CHECK_OUT)`, `generateForDate(data)` sem gerar `PRE_ARRIVAL` nem `STAYOVER`, depois `generateCheckout(id, data - 1, CHECKOUT)`.
- O avanço real de data usa `@EndOfDayIntegrationTest` (banco isolado), com `EndOfDayTestRuns.settle(context)`.
- Convenções: os testes nunca alteram os seis tipos da carga (comportamento com tipo inativo ou prioridade editada vai em teste de unidade com portas falsas); deixam inativas as faxinas programadas que criam; a espera do outbox filtra o próprio listener.
- Pendência registrada: um teste da lista grava uma linha `-infinity` permanente numa UH aleatória, porque o trigger impede a limpeza.

### 5. [[ZenyHotelManager - Segurança, autenticação e autorização]] — complementa

- `housekeeping.tasks.read` e `housekeeping.tasks.request`, só escopo `ALL`, nos modelos Gerente, Governanta e Recepção (via `PermissionDefinition.templates` do módulo). Sem a permissão, `403` antes de qualquer `400 UNKNOWN`, `404`, `409` ou `422`. A geração automática não é uma permissão: roda como ator sistema.

### 6. [[ZenyHotelManager - Schemas, migrações e views de relatório]] — complementa

- Schema `housekeeping`: migrações `V2026_11_18_1000__create_housekeeping_tasks.sql` e `V2026_11_18_1001__grant_housekeeping_tasks_to_app_role.sql`. A próxima migração vem depois de `V2026_11_18_1001`.
- A tabela entra em `NO_DELETE_TABLES` (DELETE recusado pelo banco).

### 7. [[ZenyHotelManager - Estado por marco]] (subseção nova "M6 E02") e hub [[ZenyHotelManager]] — substitui o estado

- M6 com E01, E02, E10, E11 e E14 a E18 `#concluida`; demais `#pendente`. Próxima etapa elegível: E03. E01, E02 e E18 só na branch do M6, sem merge na `main`.
- Gate em `c2ae72a`: `./gradlew build` com 4239 testes, 0 falhas, 0 ignorados (16m 6s). oasdiff sem breaking change (o contrato só ganhou caminhos e schemas). `osv-scanner`: 0 Critical/High, 2 Medium e 3 Low pré-existentes. `check_test_integrity.py --base 78a3630`: exit 1 com um apontamento `DEV_TESTE_DO_TESTADOR`, justificado (o desenvolvedor mudou só a montagem de testes dele, com as asserções iguais).
- Revisão de arquitetura do plano (`revisor-arquitetura`, opus): aprovada com notas na rodada 2 (rodada 0 bloqueada por 12 Importantes; rodada 1, por 2).
- Revisões de tarefa: Task 1, 1 Importante (`?date=` fora do alcance dava 500), corrigido; Task 2, 1 Importante (avulsa futura marcada com chegada de outra data), corrigido; Task 3, 2 Importantes de teste (contagens globais da trilha e idempotência parcial), resolvidos pelo testador.
- Revisão final (`revisor-seguranca`, opus, `78a3630..c83b058`): "With fixes", 0 Crítico; o I1 (`STAYOVER` indevida no dia do check-in com a geração do dia atrasada, somada à corrida `inHouse`/`pendingDepartures`) foi corrigido em `4d75571`. Re-revisão escopada (`c83b058..c2ae72a`): aprovada.
- Decisões para o usuário D1 a D13: ver o item 1. Tomadas pelo orquestrador, sob a autorização noturna de 2026-11-17, e revisáveis; as que mais pesam são D3, D4, D5, D6, D8, D10 e D13.
- Pauta do `arquiteto`:
  - D6 contra a SPEC §8.3 e a ARCHITECTURE §6.1 ("atualizar plano do dia"), que prometem a governança como ouvinte dos eventos de reserva;
  - as pendências transversais da E01 (número fracionário em campo inteiro, `""` em UUID opcional, `40P01`/`55P03` virando 500, `required` ausente nos schemas de request).
- Texto sugerido para o "Próximos passos" do hub: M6 (`orquestrador`): E03 e demais.

## Origem

- Projeto: ZenyHotelManager, `/home/caio/repos/ZenyHotelManager`, worktree `/home/caio/repos/ZenyHotelManager/.worktrees/m6-operacao-fechamento`, branch `roadmap/m6-operacao-fechamento`, commits `2676247`..`c2ae72a` e fechamento `69517e1`.
- Arquivos: `docs/roadmaps/roadmap-m6-operacao-fechamento.md` (seção "E02", "Evidências e handoff") e `docs/superpowers/plans/2026-11-18-m6-operacao-fechamento-e02.md`.
- Pedido do orquestrador do lote, por subagente `brain-escriba`, em 2026-11-18.

## Por que registrar

É a referência técnica nova do módulo `housekeeping` (geração de tarefas), de `reservations` e dos eventos que as próximas etapas (E03 a E06) vão consumir, e preserva as decisões D1 a D13 revisáveis, já que a branch ainda não foi integrada (a execução anterior da E02 se perdeu sem captura).

## Limitações e incertezas

- Texto derivado do handoff e do plano; o código não foi relido pelo escriba.
- O merge na `main` ainda não aconteceu; os caminhos e commits só existem na branch do worktree.
- O handoff registra "Capturas do brain: ver o início da E03 ou o fim do lote", ou seja, o campo foi preenchido antes desta captura existir.
- Os nomes dos testes e das migrações vêm do handoff e do plano, sem verificação no repositório.

## Possíveis conexões

- [[ZenyHotelManager - Módulo housekeeping]]
- [[ZenyHotelManager - Módulo reservations (ciclo de vida, alocação, grupos e busca)]]
- [[ZenyHotelManager - Hospedagem e recepção]]
- [[ZenyHotelManager - Eventos e jobs]]
- [[ZenyHotelManager - Testes de integração]]
- [[ZenyHotelManager - Segurança, autenticação e autorização]]
- [[ZenyHotelManager - Schemas, migrações e views de relatório]]
- [[ZenyHotelManager - Estado por marco]]
- [[ZenyHotelManager]]
