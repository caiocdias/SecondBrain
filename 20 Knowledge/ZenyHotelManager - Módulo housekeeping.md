---
type: knowledge
status: processed
created: 2026-11-16
projects:
  - "[[ZenyHotelManager]]"
sources:
  - "[[2026-11-16 - ZenyHotelManager - atualização m6-operacao-fechamento E01 - dd5e01e3]]"
  - "[[2026-11-18 - ZenyHotelManager - atualização m6-operacao-fechamento E01 (refação) - 3bd9134b]]"
  - "[[2026-11-18 - ZenyHotelManager - atualização m6-operacao-fechamento E02 - f7e6203c]]"
  - "[[2026-11-18 - ZenyHotelManager - atualização m6-operacao-fechamento E03 - 493d72a8]]"
---
# ZenyHotelManager - Módulo housekeeping

Referência técnica do projeto [[ZenyHotelManager]]. Governança: tipos de limpeza com créditos por tipo de UH e faxinas programadas por UH ou área (E01), geração automática de tarefas (E02) e distribuição sugerida e publicação (E03). Estado: M6 E01 (refeita), E02 e E03 concluídas em 2026-11-18 e integradas na `main` no fim do lote E18–E03; desenho da execução da tarefa nas seções "Decisões da H18 para a E04" e "Revisão do `arquiteto`: E04 e E19"; E04 (execução online), E19 (offline, posse e conflito RN-22), E05 (inspeção e liberação da UH) e E06 (achados e perdidos e danos) concluídas em 2026-11-19 na branch do M6 (seções "Execução da tarefa (M6 E04)" e seguintes). *Nota do curador:* a E22 (2026-11-19) mudou a ordem da sugestão (early check-in primeiro, pela hora prevista de chegada; seção "Hora prevista e early check-in na sugestão (M6 E22)").

Referências como "ARCHITECTURE §x", "SPEC §x", "Hn", "Q-nn" e "Dn" apontam para `docs/ARCHITECTURE.md`, `docs/SPEC.md` e `docs/roadmaps/roadmap-m6-operacao-fechamento.md` (seção "E01") do repositório. As seções de "Camada e dependências" a "Notas para a E02 e a E04" são o texto da captura da E01 refeita (a lista de dependências cresce com `reservations` na E02 e `staff` e `notifications` na E03; ver as seções delas) (resumo do agente a partir do bloco "Evidências e handoff" da seção "E01", da H16 e do plano `docs/superpowers/plans/2026-11-17-m6-operacao-fechamento-e01.md`; o código, os commits e as notas do brain não foram relidos por ele), que **substitui** o texto da execução perdida (ver "Histórico", no fim). O estado e as decisões do lote estão em [[ZenyHotelManager - Estado por marco]] ("M6 E01 (refação)"). As notas do curador estão marcadas como tal.

---

## Camada e dependências

- Módulo `com.zeny.hotel.housekeeping`, camada Operação, com `allowedDependencies = ["shared", "hotel", "rooms", "checklists"]` (subconjunto da linha §3.1 da ARCHITECTURE, sem aresta nova). Usa `rooms` e `checklists` só pelas APIs públicas. O `ModularityTest` exige igualdade exata das dependências.

## Arquivos

- Arquivos de produção do plano: `HousekeepingModule.kt`, `HousekeepingPermissions.kt`, `HousekeepingTypes.kt`, `domain/CleaningType.kt`, `domain/ScheduledCleaning.kt`, `application/CleaningTypesService.kt`, `application/ScheduledCleaningsService.kt`, `infrastructure/CleaningTypePersistence.kt`, `infrastructure/ScheduledCleaningPersistence.kt`, `web/CleaningTypesController.kt` e `web/ScheduledCleaningsController.kt`.
- `ChecklistTemplateSummary` (pacote público do `checklists`; ver [[ZenyHotelManager - Módulo checklists]]) e `ScheduledCleaningCommand` na `application` do `housekeeping`.

## Banco

Quatro migrações em `src/main/resources/db/migration/housekeeping/` (ver [[ZenyHotelManager - Schemas, migrações e views de relatório]], "Schema `housekeeping`"):

- `V2026_11_17_1000__create_cleaning_types.sql`;
- `V2026_11_17_1001__grant_cleaning_types_to_app_role.sql`;
- `V2026_11_17_1002__create_scheduled_cleanings.sql` (inclui o trigger `cleaning_type_system_key_never_changed`);
- `V2026_11_17_1003__grant_scheduled_cleanings_to_app_role.sql`.

Regras do banco:

- Tabelas `cleaning_type`, `cleaning_type_credit` e `scheduled_cleaning`. `cleaning_type.checklist_template_id` não tem FK entre schemas.
- Trigger `refuse_delete` nas duas tabelas que só se desativam (`cleaning_type` e `scheduled_cleaning`); o papel da aplicação mantém DELETE só em `cleaning_type_credit`, porque o `PUT` substitui os créditos.
- A `key` estável da carga inicial (`system_key`) é imutável em três níveis: `updatable=false` na entidade, o índice único parcial `cleaning_type_system_key_uk` (onde `system_key` não é nulo; a E02 busca o tipo pela `key` por ele) e o trigger `cleaning_type_system_key_never_changed`, que mora na migração 1002 e não foi movido para a 1000/1001 por causa do checksum.
- `scheduled_cleaning`: CHECK de exatamente um local (`room_id` ou `area_id`) e índice único parcial `scheduled_cleaning_active_uk`, com `NULLS NOT DISTINCT WHERE active`, que garante uma faxina ativa por (local, tipo).

## Carga inicial (D5)

Carga D5: `CHECKOUT`, `STAYOVER`, `TOUCH_UP`, `DEEP_CLEAN` e `PRE_ARRIVAL` ativos e `TURNDOWN` inativo (H9, Q-14). O código de cada um é igual à `key`. Os testes nunca alteram os seis tipos da carga.

| key | nome | inspeção | prioridade | enxoval | ativo |
|---|---|---|---|---|---|
| `CHECKOUT` | Saída | sim | 4 | — | sim |
| `STAYOVER` | Permanência | não | 3 | 3 noites | sim |
| `TOUCH_UP` | Retoque | não | 2 | — | sim |
| `DEEP_CLEAN` | Faxina pesada | sim | 1 | — | sim |
| `PRE_ARRIVAL` | Pré-chegada | sim | 4 | — | sim |
| `TURNDOWN` | Abertura de cama | não | 2 | — | não (H9, Q-14) |

*Nota do curador:* a tabela vem da execução perdida (captura dd5e01e3); a captura da refação não a repete. Conferida por `git` em 2026-11-27 no `INSERT` da `V2026_11_17_1000` (`83a5839`): nome, inspeção, prioridade, enxoval e ativo dos seis tipos conferem, com `code` igual à `system_key`.

## API

- `/api/v1/cleaning-types`: `GET` com cursor (`code`, `id`) e filtro `active`; `GET /{id}` com `ETag`; `POST` (`201`, `Location`, `ETag`); `PUT` com `If-Match`; `/deactivate` e `/reactivate`. A resposta traz `key` (`x-extensible-enum`) e `missingCreditRoomTypeIds` (D6: tipo ativo sem crédito para um tipo de UH ativo; calculado na leitura; crédito para tipo de UH desativado é aceito). O enxoval nulo (`linenChangeEveryNights`) significa "sem regra de troca por noites, troca só a pedido", e a descrição do campo no contrato diz isso.
- `/api/v1/scheduled-cleanings`: `GET` com cursor (`nextDueOn`, `id`) e filtro `active`; `GET /{id}`; `POST`; `PUT`, que muda só `cleaningTypeId` e `frequencyDays`; `/deactivate` e `/reactivate`. Nenhuma das duas APIs tem `DELETE`.

## Regras (H16 no lugar da D8)

- **H16** (decidida pelo usuário em 2026-11-17, opção recomendada): referência inexistente no corpo (tipo de UH, modelo de checklist, local, tipo de limpeza) dá `400` com código `…UNKNOWN_…`, o padrão do projeto (`UNKNOWN_FOLIO`, `UNKNOWN_GUEST`, `UNKNOWN_RATE_PLAN`). Substitui a D8 da execução perdida e o `422` do critério original da E01. Referência existente que fere regra continua `422` (contexto de modelo incompatível, inativa, não publicada).
- D1: vínculo opcional (`0..1`) ao modelo de checklist, que precisa ser do contexto `HOUSEKEEPING` e estar ativo e publicado **só no momento do vínculo novo**; um modelo desativado ou despublicado depois continua vinculado e a leitura não falha. Na E04, a precedência é: vínculo ativo e publicado, depois `ChecklistsApi.resolveTemplate(HOUSEKEEPING, …cleaningTypeId…)`, depois sem checklist.
- D7: `nextDueOn = lastDoneOn + frequencyDays` ou, sem `lastDoneOn`, a data operacional (`HotelApi.currentBusinessDate()`).
- **Reativação** da faxina mantém o `nextDueOn` antigo e **confere tipo e local ativos** (regra nova desta execução, decisão do orquestrador na revisão do plano, que acrescenta um `422` ao `/reactivate`). O `PUT` que troca o tipo exige tipo ativo mesmo com a faxina inativa.
- **`credits` obrigatório** no corpo do tipo de limpeza (regra nova desta execução): omitido dá `400 REQUIRED`; `[]` explícito remove os créditos. Antes, um `PUT` sem `credits` apagava os créditos em silêncio.
- **Piso do `lastDoneOn`:** `StorableRange.MIN_DATE` (`-4712-01-01`; o pgjdbc gravaria antes disso como `-infinity`). Abaixo dele dá `400 VALIDATION_FAILED`, com `lastDoneOn` no campo (`INVALID_VALUE`). `lastDoneOn` posterior à data operacional dá `422 SCHEDULED_CLEANING_LAST_DONE_IN_FUTURE`.
- Faixas: prioridade 1 a 5; enxoval 1 a 60 noites ou nulo; `credits` 1 a 100; até 200 créditos por corpo; `frequencyDays` 1 a 365. Nomes recusam NUL (`400 HOUSEKEEPING_DATA_INVALID`).
- Concorrência: trava sempre na ordem faxina, depois tipo (`FOR NO KEY UPDATE`, porta `CleaningTypeStore.forUpdate`). Desativar tipo com faxina ativa dá `422 CLEANING_TYPE_HAS_ACTIVE_SCHEDULES`; nunca sobra faxina ativa em tipo inativo (testes de corrida determinísticos por `pg_blocking_pids`).
- `ScheduledCleaning.recordDone(date)` nunca faz o `lastDoneOn` voltar (a E04 o usa).
- Fica com a E02: o N de "UH vaga há N dias" da pré-chegada e o que gerar para um tipo da carga desativado.

D1, D5, o limite de 200 créditos, a reativação que mantém o `nextDueOn` antigo e as duas regras novas desta execução (reativação que confere o local; `credits` obrigatório) foram tomadas pela opção recomendada, **sem confirmação do usuário** ([[ZenyHotelManager - Estado por marco]], "M6 E01 (refação)").

## Códigos de erro com status

Os `…UNKNOWN_…` passam a 400.

| Código | Status |
|---|---|
| `CLEANING_TYPE_UNKNOWN_ROOM_TYPE` | 400 (era 422 na execução perdida) |
| `CLEANING_TYPE_UNKNOWN_CHECKLIST_TEMPLATE` | 400 |
| `SCHEDULED_CLEANING_UNKNOWN_LOCATION` | 400 |
| `SCHEDULED_CLEANING_UNKNOWN_CLEANING_TYPE` | 400 |
| `CLEANING_TYPE_CREDIT_DUPLICATED` | 400 |
| `SCHEDULED_CLEANING_LOCATION_INVALID` (os dois locais ou nenhum) | 400 |
| `HOUSEKEEPING_DATA_INVALID` (nome com NUL) | 400 |
| `CLEANING_TYPE_CODE_ALREADY_IN_USE` | 409 |
| `SCHEDULED_CLEANING_ALREADY_EXISTS` | 409 |
| `CLEANING_TYPE_CHECKLIST_CONTEXT_INCOMPATIBLE` | 422 |
| `CLEANING_TYPE_CHECKLIST_TEMPLATE_INACTIVE` | 422 |
| `CLEANING_TYPE_CHECKLIST_TEMPLATE_NOT_PUBLISHED` | 422 |
| `CLEANING_TYPE_INACTIVE` | 422 |
| `CLEANING_TYPE_HAS_ACTIVE_SCHEDULES` | 422 |
| `SCHEDULED_CLEANING_LOCATION_INACTIVE` | 422 |
| `SCHEDULED_CLEANING_LAST_DONE_IN_FUTURE` | 422 |

Prioridade, enxoval, `credits` e `frequencyDays` fora de faixa e mais de 200 créditos dão `400` no campo. Sem `If-Match`, `428`; `ETag` velho, `412`.

## Permissões e auditoria

- `housekeeping.config.read` e `housekeeping.config.manage`, só escopo `ALL`, não sensíveis, nos modelos Gerente e Governanta (ver [[ZenyHotelManager - Segurança, autenticação e autorização]], "Permissões do `housekeeping`"). A autorização vem antes de qualquer checagem que revele estado; um corpo malformado dá `400` antes do `403`.
- Trilha (`@Audited`, retrato só da configuração): `housekeeping.cleaning-type.<create|update|deactivate|reactivate>` e `housekeeping.scheduled-cleaning.<create|update|deactivate|reactivate>`.

## Testes

Lista nova, em `src/test/kotlin/com/zeny/hotel/housekeeping/`, mais os de outros módulos:

- `CleaningTypesApiTest`, `CleaningTypesChecklistLinkTest`, `CleaningTypesBoundaryTest`, `CleaningTypesChecklistLinkRefusalTest`;
- `ScheduledCleaningsApiTest`, `ScheduledCleaningsAttackTest`, `ScheduledCleaningDomainTest`, `ScheduledCleaningsTypeLockTest`, `ScheduledCleaningsTypeSwapLockTest`;
- `HousekeepingInputParsingAttackTest`, `HousekeepingPermissionsTest`, `HousekeepingSchemaTest`;
- fora do módulo: `AuthorizationTest` (grants dos modelos de papel), `DatabaseRolesTest` (`cleaning_type` e `scheduled_cleaning` em `NO_DELETE_TABLES`), `ModularityTest` (igualdade exata das dependências) e os testes do `checklists` para `template(id)`.
- Os testes do desenvolvedor deixam faxinas ativas e válidas em UHs reais do banco compartilhado, que a varredura das vencidas da E02 vai encontrar.

## Notas para a E02 e a E04

Do handoff:

- E02: falta a porta `byKey(CleaningTypeKey)` (o índice já existe); decidir o que gerar para um tipo da carga desativado (`TURNDOWN`); filtrar `active` e ignorar local inativo ou inexistente, porque o `rooms` não desativa faxinas; não gerar uma tarefa por dia enquanto houver uma aberta; decidir o N de "UH vaga há N dias"; garantir chegada acima de permanência com prioridades editadas; testes do desenvolvedor deixam faxinas ativas em UHs reais do banco compartilhado.
- E04: `ScheduledCleaning.recordDone(date)` não atualiza `updatedAt` (a versão sobe), não confere se a faxina está ativa e não limita `date` ao `StorableRange`.
- Menores aceitos: a data operacional é lida sem trava na criação e no `PUT` da faxina; uma consulta por tipo de UH novo no corpo (até 200); validação dupla no `update` do tipo; nome qualificado repetido em `ChecklistsApi`/`ChecklistTemplates.kt`; constantes de documentação e `HousekeepingAudit` espalhados (separar na E02); nos testes, `blockedOnCleaningType` é genérico e há `.ok()` em `finally`.

*Nota do curador (conferência por `git` em 2026-11-27, só leitura, no `83a5839`, branch `roadmap/m6-operacao-fechamento`):* os onze arquivos de produção e as quatro migrações existem com os nomes acima; `HousekeepingModule.kt` declara `allowedDependencies = ["shared", "hotel", "rooms", "checklists"]`; a `V2026_11_17_1000` cria `cleaning_type_system_key_uk` e `housekeeping.refuse_delete()`, e a `V2026_11_17_1002` cria `scheduled_cleaning_active_uk` em `(room_id, area_id, cleaning_type_id) NULLS NOT DISTINCT` e o trigger `cleaning_type_system_key_never_changed`; `HousekeepingTypes.kt` declara `CLEANING_TYPE_UNKNOWN_ROOM_TYPE` com o KDoc "400" (H16) e 18 códigos `CLEANING_TYPE_*`, `SCHEDULED_CLEANING_*` e `HOUSEKEEPING_*` (os 16 da tabela mais dois `…_NOT_FOUND`); `HousekeepingPermissions.kt` declara as duas permissões; os doze testes citados do módulo existem (`ScheduledCleaningDomainTest` em `housekeeping/domain/`, ao lado de `CleaningTypeDomainTest`), mais `HousekeepingTestSupport.kt`. O corpo dos casos de uso, das travas e dos testes não foi lido.

## Tarefas de governança (M6 E02)

Origem: [[2026-11-18 - ZenyHotelManager - atualização m6-operacao-fechamento E02 - f7e6203c]] (item 1; resumo do agente (escriba) do "Evidências e handoff" da seção "E02" e do plano `docs/superpowers/plans/2026-11-18-m6-operacao-fechamento-e02.md`; o código não foi relido por ele). Primeira execução documentada da E02 (a anterior se perdeu sem captura, H15). Complementa as seções acima. **As decisões D1 a D13 foram tomadas pelo orquestrador pela opção recomendada, sob a autorização noturna do usuário de 2026-11-17; são revisáveis e não foram confirmadas pelo usuário** (a D6 foi confirmada depois pela H19 (b); ver [[ZenyHotelManager - Estado por marco]], "M6 fim do lote E18–E03"). Estado e gate em [[ZenyHotelManager - Estado por marco]] ("M6 E02").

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

**Permissões:** `housekeeping.tasks.read` e `housekeeping.tasks.request`, só escopo `ALL`, nos modelos Gerente, Governanta e Recepção (ver [[ZenyHotelManager - Segurança, autenticação e autorização]]).

**Listeners e geração (`HousekeepingTaskListeners`, `HousekeepingTaskGeneration`)** (ver também [[ZenyHotelManager - Eventos e jobs]], "Listeners do `housekeeping`")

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
- D7: `ReservationsApi.assignedRooms` (ver [[ZenyHotelManager - Módulo reservations (ciclo de vida, alocação, grupos e busca)]]).
- D8: `arrivalExpected` é retrato do momento da geração; alocação, cancelamento ou no-show posteriores não o atualizam. "Chegada prevista" = reserva de `pendingArrivals(date)` com UH alocada; na data operacional ou antes inclui a chegada atrasada, numa data futura só a chegada exata.
- D9 (refinada pela revisão final): a ocupação vem do `reservations`; a permanência vale para `inHouse(date - 1)` menos as saídas da data (`pendingDepartures`), lidas antes, ou seja, só para quem chegou antes da data. Nunca para UH vaga nem para a UH que sai na data. O `rooms` informa só UH ativa, OOO/OOS e status de governança (lidos na data operacional). UH em OOO/OOS não recebe pré-chegada nem programada.
- D10: guarda do avanço atrasado (ver [[ZenyHotelManager - Eventos e jobs]]).
- D11: as programadas primeiro, para a tarefa levar o `scheduledCleaningId`; programada que colide com tarefa já existente do mesmo (local, data, tipo) não gera tarefa (log `INFO`). Programada não gera com tarefa aberta, nem para faxina inativa, nem para local inativo, inexistente ou em OOO/OOS.
- D12: estados esperados (tipo inativo, crédito ausente, UH inativa, inexistente ou em OOO) nunca lançam exceção; erro inesperado desfaz a geração do dia inteiro e o outbox a reenvia (aceitável para 30 UHs). Uma UH desativada entre o check-out e o listener não gera `CHECKOUT`.
- D13: as colunas de mudança da sincronização offline (`change_seq` etc., ARCHITECTURE §9) não entram na E02; a E04 as acrescenta.

**Testes do módulo:** `HousekeepingTasksApiTest`, `HousekeepingTasksAttackTest`, `HousekeepingTaskPermissionsTest`, `HousekeepingTaskSchemaTest`, `HousekeepingCheckoutTasksTest`, `HousekeepingDailyTasksTest`, `HousekeepingEndOfDayTasksTest` (`@EndOfDayIntegrationTest`), `HousekeepingTaskGenerationTest` (unidade, portas falsas), `HousekeepingPropertiesTest`. Regras de teste no banco compartilhado em [[ZenyHotelManager - Testes de integração]] ("M6 E02").

**Notas para a E03**

- A lista e a distribuição precisam incluir as tarefas abertas de datas anteriores (D4); hoje a lista filtra `business_date = :date`.
- Recalcular a chegada prevista na sugestão (D8). A prioridade do early check-in (RF-GOV-03) não está na E02.
- `HousekeepingTaskGeneration` está no limite do detekt (11 funções): extrair `arrivalsByRoom`/`dayOf` antes de acrescentar.
- Trocar para `INFO` o log da programada pulada por tipo ou local inválido.
- `HousekeepingAudit` mora em `CleaningTypesService.kt` e deve ser separado.
- Caso raro, anterior à etapa: reserva de D-1 que faz check-in em D, com a geração de D atrasada, ainda ganha `STAYOVER` em D. Corrigir exige a data efetiva do check-in no `reservations`.

**Notas para a E04:** colunas de mudança (`change_seq`) para o feed offline; as transições da tarefa; `ScheduledCleaning.recordDone` (sem carimbo e sem guarda; ver "Notas para a E02 e a E04", acima).

**Menores restantes:** N+1 em `rooms.status`; log com um só motivo na `CHECKOUT`; o teste RN-13 da trilha sem controle positivo; nenhum teste prova que a pré-chegada usa `inHouse(date)`; nenhum teste de API prova a ordem por chegada com prioridade editada.

*Nota do curador (conferência por `git` em 2026-11-27, só leitura, no `c2ae72a`):* existem `application/HousekeepingTaskListeners.kt` (três `@ApplicationModuleListener`), `application/HousekeepingTaskGeneration.kt`, `application/HousekeepingTasksService.kt`, `application/HousekeepingProperties.kt`, `domain/HousekeepingTask.kt`, `infrastructure/HousekeepingTaskPersistence.kt` e `web/HousekeepingTasksController.kt`; `HousekeepingModule.kt` declara `["shared", "hotel", "rooms", "reservations", "checklists"]`; `HousekeepingPermissions.kt` declara `housekeeping.tasks.read` e `housekeeping.tasks.request`; a `V2026_11_18_1000__create_housekeeping_tasks.sql` tem `UNIQUE NULLS NOT DISTINCT (room_id, area_id, business_date, cleaning_type_id)`, as CHECKs de local, status, origem, `(source = 'SCHEDULED') = (scheduled_cleaning_id IS NOT NULL)`, prioridade (1 a 5) e créditos (0 a 100) e o trigger `housekeeping_task_never_deleted`; o `application.yaml` documenta `pre-arrival-after-days` (de 1 a 30). Além dos testes citados há `HousekeepingTaskStoreTest` e `domain/HousekeepingTaskDomainTest`; `HousekeepingPropertiesTest` não foi procurado. O corpo da geração e dos testes não foi lido.

## Distribuição: AssignmentPlan (M6 E03)

Origem: [[2026-11-18 - ZenyHotelManager - atualização m6-operacao-fechamento E03 - 493d72a8]] (item 1; resumo do agente a partir do handoff da E03, da H17 e do plano `docs/superpowers/plans/2026-11-18-m6-operacao-fechamento-e03.md`; os "como" e "por quê" são os registrados nesses documentos). Complementa as seções acima. **As decisões D1 a D12 e a H17 são do orquestrador sob a autorização noturna do usuário, pela opção recomendada da revisão de arquitetura, revisáveis**; a D7, a D11 e a H17 (quanto a ficar com o `arquiteto`) foram confirmadas depois pela H19 ([[ZenyHotelManager - Estado por marco]], "M6 fim do lote E18–E03"). Estado e gate em [[ZenyHotelManager - Estado por marco]] ("M6 E03").

**Algoritmo** (`AssignmentSuggester`, em `housekeeping/domain`; função pura, ids próprios `AttendantId`; heurística gulosa e determinística, não ótima):

1. Ordena as tarefas por chegada (desc), prioridade (desc), andar em ordem natural (números como números, depois texto, depois sem andar), número da UH ou nome da área e id. *(Ordem substituída pela M6 E22: seção "Hora prevista e early check-in na sugestão (M6 E22)".)*
2. Distribui os andares inteiros, do maior total de créditos para o menor, cada um para a camareira menos carregada (desempate por nome e depois id).
3. Rebalanceia: se a diferença entre a mais e a menos carregada passar do maior crédito de uma tarefa, move tarefas de crédito > 0, a de menor crédito primeiro, da mais para a menos carregada, até cumprir o limite. O término é provado pela queda da soma dos quadrados das cargas; termina também com créditos 0.
4. A ordem de execução de cada camareira segue a do passo 1.

Garantia: a diferença de créditos entre a mais e a menos carregada nunca passa do maior crédito de uma tarefa; se a distribuição gulosa dos andares inteiros já cumpre o limite, nenhum andar é dividido. Todas as áreas valem 0 crédito (D2 da E02); o grupo "sem andar" vai inteiro para uma camareira, sem custo (efeito conhecido). DND tira só a `STAYOVER` da UH no momento da sugestão (ela segue `PENDING`; a governanta pode acrescentá-la no ajuste). A chegada é recalculada na sugestão pelo `ArrivalsByRoom` (vale a recalculada, não a gravada). Early check-in adiado (H17, abaixo).

**Extrações da dívida da E02:** `application/ArrivalsByRoom.kt`, `application/HousekeepingAudit.kt` (saiu de `CleaningTypesService.kt`) e `application/HousekeepingConfiguration.kt` (`@Configuration` dos beans do módulo, inclusive o tópico de tempo real). O log da faxina programada pulada por tipo ou local inválido passou a `INFO`.

**Tabelas e migrações** (schema `housekeeping`; ver [[ZenyHotelManager - Schemas, migrações e views de relatório]]):

- `V2026_11_18_1100` (cria `assignment_plan` e `assignment_plan_item`), `V2026_11_18_1101` (grants ao papel da aplicação) e `V2026_11_18_1102` (`assigned_employee_id` e `assignment_position` em `housekeeping_task`, nulos em `PENDING`, com CHECK de coerência).
- `assignment_plan`: `id` UUID, `business_date` único, status `DRAFT` ou `PUBLISHED`, `version`, carimbos, `published_at` e `published_by`; o banco recusa DELETE (planos nunca são apagados). `assignment_plan_item`: `plan_id`, `task_id` único por plano, `employee_id` nulável e `position`; aceita DELETE.

**Rotas** (`/api/v1/assignment-plans/{date}`):

- `POST …/suggest`: corpo com `employeeIds` opcional (subconjunto dos escalados, senão `422`); refaz o rascunho inteiro; exige `If-Match` quando o plano já existe (`428`/`412`); depois de publicado, volta a `DRAFT` e as tarefas só mudam na próxima publicação.
- `GET`: exige `housekeeping.tasks.read`.
- `PATCH` (com `If-Match`): move tarefa de camareira, acrescenta qualquer tarefa elegível (inclusive gerada depois da sugestão) e remove itens do rascunho (`remove` é diferente de "sem camareira"; remover tarefa fora do plano é ignorado em silêncio, como o contrato documenta).
- `POST …/publish` (com `If-Match`).
- Versão no `ETag`. A versão é comparada sob trava da linha do plano (`SELECT … FOR UPDATE`); a criação usa `INSERT … ON CONFLICT DO NOTHING` seguido do `FOR UPDATE`. Falha otimista numa tarefa durante a publicação dá `412`, nunca `500`.
- Recusas: `422 ASSIGNMENT_PLAN_DATE_INVALID`, `422 ASSIGNMENT_EMPLOYEE_NOT_SCHEDULED`, `422 ASSIGNMENT_TASK_NOT_ASSIGNABLE`, `400 ASSIGNMENT_UNKNOWN_TASK`, `404` no `PATCH` antes de existir plano; data malformada dá `400`. Trilha: `housekeeping.assignment-plan.suggest`, `.adjust` e `.publish` (a publicação registra a camareira antes e depois de cada tarefa alterada, só por ids).
- `GET /housekeeping-tasks` e o `GET` da tarefa passaram a expor `assignedEmployeeId` e `assignmentPosition`.

**Janela de datas e conteúdo do plano (D2):** a data do plano vai da data operacional até +7 dias; fora disso ou fora do `StorableRange` dá `422 ASSIGNMENT_PLAN_DATE_INVALID`. O plano de uma data que ficou para trás fica congelado (`suggest`, ajuste e publicação dão `422`). O plano da data operacional leva as tarefas `PENDING` ou `ASSIGNED` com `business_date` até essa data, inclusive as de datas anteriores (D4 da E02); o plano de data futura leva só as tarefas da própria data.

**Quem recebe tarefas (D1):** colaboradores na escala da data do setor `DepartmentKey.HOUSEKEEPING` (`StaffApi.daySchedule`); a publicação reconfere a escala. O `employeeIds` do `suggest` tira governanta e supervisoras; o ajuste manual aceita qualquer escalado. Sem o setor de governança (carga do `staff`), é `IllegalStateException` (invariante quebrada, sem código no contrato). `StaffApi.employees(ids)` em [[ZenyHotelManager - Módulos hotel e staff]].

**Publicação e retirada (D7), tarefa que já andou, aviso:**

- Grava `assigned_employee_id`, `assignment_position` e `ASSIGNED`; a tarefa publicada sem camareira e a **retirada** voltam a `PENDING` (`ASSIGNED → PENDING`). Retirada, só neste sentido: tarefa `ASSIGNED`, dentro do conteúdo do plano pela D2 e ausente do rascunho. Tarefa de outra data fora do conteúdo do plano não é retirada.
- Tarefa em `IN_PROGRESS`, `PAUSED`, `AWAITING_INSPECTION`, `REJECTED`, `DONE`, `REFUSED` ou `CANCELLED` não entra na sugestão nem no ajuste (`422`) e nunca é tocada na publicação: item dela com a mesma camareira é ignorado (inclusive a diferença de posição); item que a daria a outra camareira recusa a publicação inteira (`422 ASSIGNMENT_TASK_NOT_ASSIGNABLE`, ids em `errors[]`, nada gravado); fora do rascunho, não conta como retirada. *(Para tarefa `DONE` ou `CANCELLED`, substituído pela D12 da M6 E04: o item é ignorado e sai do plano publicado; seção "Execução da tarefa (M6 E04)"; nota do curador.)*
- Aviso: `notifications.task-assigned`, uma notificação por camareira com mudança (tarefa incluída ou removida em relação ao que estava atribuído; quem saiu da escala também é avisado). Republicação sem mudança não avisa ninguém. Texto em [[ZenyHotelManager - Módulo notifications]].
- A resposta da publicação (`PublishResult`) traz a versão, a contagem de avisados e os "não avisados" (id e motivo `NO_USER` ou `NOT_DELIVERED`). O `housekeeping` não sabe se o usuário está inativo; vale só o retorno do `notify`.

**Tópico e permissão:** tópico `housekeeping` em [[ZenyHotelManager - Tempo real (SSE)]]; permissão `housekeeping.assignments.manage` em [[ZenyHotelManager - Segurança, autenticação e autorização]].

**Decisões D1 a D12** (todas do orquestrador sob a autorização noturna do usuário, pela opção recomendada da revisão de arquitetura, revisáveis):

- D1: quem recebe tarefas (escala do setor de governança; `employeeIds` opcional; colaborador sem usuário recebe tarefas mas não aviso).
- D2: janela e conteúdo do plano, acima.
- D3: chegada recalculada; early adiado (H17).
- D4: DND tira só a `STAYOVER`.
- D5: algoritmo guloso não ótimo.
- D6: o `suggest` refaz o rascunho inteiro; o `PATCH` acrescenta e remove. Alternativa descartada: `suggest` que preserve as atribuições vigentes (melhoria futura).
- D7: `ASSIGNED → PENDING` para a tarefa retirada, extensão da SPEC §8.4 que o `arquiteto` ainda deve registrar. "Refused → Assigned" (nova tentativa) fica com a E04.
- D8: aviso com a data e só números de UH e nomes de área.
- D9: tópico de tempo real `housekeeping`.
- D10: permissão `housekeeping.assignments.manage`.
- D11: exceção à H16 (colaborador inexistente e colaborador fora da escala dão o mesmo `422 ASSIGNMENT_EMPLOYEE_NOT_SCHEDULED`, porque a validação é pela escala; tarefa inexistente continua `400 ASSIGNMENT_UNKNOWN_TASK`). O motivo foi reescrito na revisão final: a premissa original ("`StaffApi` não busca por id") caiu com `StaffApi.employees(ids)`, e a exceção foi mantida por simplicidade.
- D12: a posição publicada fica gravada na tarefa, para o app da camareira (E04) manter a ordem mesmo depois de um novo `suggest`.

**H17** (decidida pelo orquestrador em 2026-11-18, autorização noturna do usuário, opção recomendada da revisão de arquitetura): a prioridade de early check-in da RF-GOV-03 fica adiada. O `reservations` não guarda pedido de early nem hora prevista de chegada; a E03 cumpre "chegadas e early vêm primeiro" só para as chegadas. O `arquiteto` decide a etapa que leva o dado ao `reservations` e devolve o early à sugestão. Impacto: uma UH com early pedido é distribuída como chegada comum. *(O `arquiteto` criou a E22 para isso: seção "Revisão do `arquiteto`", abaixo. Cumprida pela E22: seção "Hora prevista e early check-in na sugestão (M6 E22)".)*

**Notas para a E04** (do handoff):

- Um rascunho com tarefa `DONE` ou `CANCELLED` dada a outra camareira recusa a publicação inteira; decidir se esse item deve ser ignorado. *(Decidido na M6 E04, D12: ignorado; nota do curador.)*
- Endurecer o CHECK `ASSIGNED ⇒ camareira`.
- Desempatar por posição e depois id (uma tarefa que andou pode repetir a posição).
- Ligar `mark_offline_change` em `housekeeping_task`.
- Publicar as mensagens de tarefa no tópico `housekeeping`.
- Montar o feed das tarefas abertas de datas anteriores, com a data no cursor (adiado pela E03; a lista `GET /housekeeping-tasks` hoje filtra `business_date = :date`).
- Extrair `AssignmentPlanPublication` do `AssignmentPlansService` (cerca de 520 linhas).
- A resposta da publicação não lista as "retiradas" e a governanta não as vê no rascunho; o `422` de escala na publicação não traz o `employeeId` em `errors[]`.
- `employeeIds: []` deixa tudo sem camareira, e o contrato não diz isso.
- Não há teste de colaborador inativo escalado.
- O `HousekeepingTaskSchemaTest` (E02) ainda grava `PENDING` antigas no banco compartilhado.
- Menores aceitos: `If-Match` em branco dá `428` também na criação (consistente com o projeto); N+1 em `rooms.area` e `rooms.status` na sugestão.

*Nota do curador (conferência por `git` em 2026-11-27, só leitura, no `41d9dcc`):* existem `domain/AssignmentSuggester.kt`, `application/ArrivalsByRoom.kt`, `application/HousekeepingAudit.kt`, `application/HousekeepingConfiguration.kt`, `application/AssignmentPlansService.kt`, `web/AssignmentPlansController.kt` e `HousekeepingRealtime.kt` (raiz do módulo, `TOPIC = RealtimeTopic("housekeeping", HousekeepingPermissions.TASKS_READ)`); `HousekeepingModule.kt` declara `["shared", "hotel", "rooms", "reservations", "checklists", "staff", "notifications"]` (a captura cita o uso do `staff` e a dependência do `notifications`, mas não a lista); `HousekeepingTypes.kt` declara `ASSIGNMENT_PLAN_NOT_FOUND`, `ASSIGNMENT_PLAN_DATE_INVALID`, `ASSIGNMENT_EMPLOYEE_NOT_SCHEDULED`, `ASSIGNMENT_TASK_NOT_ASSIGNABLE` e `ASSIGNMENT_UNKNOWN_TASK`; as três ações da trilha estão em `HousekeepingAudit.kt`; a `V2026_11_18_1100` tem `assignment_plan_date_uk UNIQUE (business_date)`, `assignment_plan_status_ck` (`DRAFT`, `PUBLISHED`) e o trigger `assignment_plan_never_deleted`; o título do aviso é `"Suas tarefas de ${date.format(DAY_MONTH)} mudaram"`. Os testes do plano são `AssignmentPlansApiTest`, `AssignmentPlansAttackTest`, `AssignmentPlansParsingAttackTest`, `AssignmentPlanConcurrencyTest`, `AssignmentPlanPermissionsTest`, `AssignmentPlanPublishTest`, `AssignmentPlanRealtimeTest`, `AssignmentPlanSchemaTest`, `application/AssignmentNoticeTest`, `application/AssignmentPlansServiceTest` e `domain/AssignmentSuggesterTest`. O corpo do algoritmo e dos testes não foi lido.

## Decisões da H18 para a E04 (fim do lote E18–E03)

Origem: [[2026-11-18 - ZenyHotelManager - atualização m6-operacao-fechamento fim do lote E18-E03 - af1936ea]] (seção "Para a nota Módulo housekeeping"; texto das decisões do roadmap e do relato do orquestrador). **Decisão do usuário em 2026-11-18, pelas opções recomendadas.** Valem para a E04 (dividida depois em E04 e E19; ver a seção seguinte) e para quem a planejar. O plano tentado e bloqueado, `docs/superpowers/plans/2026-11-18-m6-operacao-fechamento-e04.md`, existe só no repositório e não foi copiado para o vault.

- **Conflito RN-22:** o comando offline de quem foi dona da tarefa e a perdeu (reatribuída, desatribuída ou cancelada) só é **registrado e sinalizado** (o que a camareira fez, inclusive as respostas do checklist), sem mudar a tarefa nem a UH; a governanta resolve. Um **histórico de posse** distingue esse caso do de quem nunca foi dona, que é recusado (`403` online, `REJECTED` no comando offline).
- **`notes` da tarefa avulsa:** fica **fora do feed** offline (RN-13, regra "nada de texto livre no feed").
- **UH já Limpa ou Inspecionada:** concluir a tarefa **não mexe na UH** (só tarefa e checklist).
- **Achados do plano tentado e bloqueado** (ponto de partida para o desenho da divisão; as decisões D1–D11 daquele plano não são decisões tomadas):
  - o conflito RN-22 contradiz o escopo `OWN` sem histórico de posse;
  - `markClean` só vale para UH Suja (a pré-chegada nunca conclui; tarefa de área não tem status de UH);
  - a recusa por DND numa UH vaga dá `422 ROOM_NOT_OCCUPIED`;
  - `OWN` em `housekeeping.tasks.read` vazaria a lista do dia, o plano e o tópico (exige `scopeFilter` e `owners`);
  - a `ChecklistsApi` não dá a versão publicada de um modelo, o checklist offline precisa do `versionId` do aparelho (precedente `checklists.start-execution`) e a execução pode ser concluída por fora;
  - acima da tolerância do relógio o comando é aplicado com `CLOCK_SKEW_EXCEEDED` (não rejeitado) e os instantes precisam de ordem (`max(at, última transição)`);
  - falta estratégia de trava (tarefa, execução, UH) com teste determinístico;
  - o nome da fonte offline deve ser `housekeeping-tasks` e os comandos `housekeeping.<verbo>-task`;
  - transição inválida é `409`, no padrão do projeto;
  - o aviso de conflito pede um tipo novo no `notifications`.
- **Da E03, para a E04:** a E04 reaproveita o tópico `housekeeping`; a transição `ASSIGNED → PENDING` e a exceção D11 estão confirmadas (H19).

*Nota do curador (conferência por `git` em 2026-11-27, só leitura, no `f992696`):* a H18 do roadmap tem (a) a E04 de volta a `#pendente` para divisão, (b) o conflito RN-22 com histórico de posse, (c) a `notes` fora do feed e (d) a UH limpa intocada, como acima.

## Revisão do `arquiteto`: E04 e E19 (2026-11-18)

Origem: [[2026-11-18 - ZenyHotelManager - atualização m6-operacao-fechamento revisão do arquiteto (E04 e E19 a E22) - 86776ea1]] (item 6; resumo do despachante sobre a sessão do `arquiteto`). Complementa a seção anterior com o desenho da futura E04 (online) e da nova E19 (offline), **ainda não executadas** quando a captura foi escrita *(nota do curador: executadas em 2026-11-19, seções "Execução da tarefa (M6 E04)" e seguintes, abaixo)*. A divisão é da H21 (`arquiteto`, revisável); as regras da H18 e da H19 são do usuário. Índice e dependências em [[ZenyHotelManager - Estado por marco]] ("M6 revisão do `arquiteto`").

**E04 (online):**

- Todas as transições da SPEC §8.4, inclusive `ASSIGNED → PENDING`, `REJECTED → IN_PROGRESS` e `REFUSED → ASSIGNED`.
- Instantes em ordem.
- Permissão de execução própria: `OWN` na Camareira, `ALL` na Governanta e no Gerente.
- Transição inválida dá `409`, no padrão `…_TRANSITION_NOT_ALLOWED`.
- O checklist usa a versão publicada vigente; a `ChecklistsApi` ganha essa consulta.
- `markClean` só com UH Suja. Com UH Limpa/Inspecionada, ou em tarefa de área, a UH não muda (H18 d).
- Recusa por não perturbe em UH vaga não chama `setServiceFlag`.
- A observação de ocupação ganha método na `RoomsApi`.
- `recordDone` corrigido.
- Evento `HousekeepingTaskCompleted`.
- Tópico `housekeeping`.
- Ordem de trava: tarefa → execução → UH.
- Armadilha: dar `OWN` a `housekeeping.tasks.read` vazaria a lista, o plano e o tópico. O precedente do `checklists` usa a permissão de execução nas fontes offline.

**E19 (offline):**

- Comandos `housekeeping.<verbo>-task`.
- `CLOCK_SKEW_EXCEEDED` é alerta: o comando é aplicado. Os instantes são `max(occurredAt corrigido, última transição)`.
- No iniciar, vale o `versionId` do checklist que está no aparelho.
- O histórico de posse é gravado na atribuição, na reatribuição, na retirada e no cancelamento.
- Conflito RN-22 da ex-dona: o comando é aplicado com alerta e registrado, inclusive as respostas do checklist, e a tarefa fica marcada. Há aviso com tipo novo no catálogo do `notifications`. Tarefa e UH não mudam.
- Quem nunca foi dona recebe `REJECTED`.
- Fonte `housekeeping-tasks`: sem `notes` e sem dado de hóspede; inclui tarefas abertas de datas anteriores; manda tombstone quando a tarefa sai do escopo.

**SPEC §8.3 e ARCHITECTURE §6.1 (H19 b):**

- A governança não escuta `Reservation*`, `GuestCheckedIn` nem `GuestCheckInUndone`. Escuta só `GuestCheckedOut`, `RoomMoved` e `BusinessDateAdvanced`.
- A SPEC §8.4 registra `ASSIGNED → PENDING`: a tarefa é recolhida na republicação, e só se ainda não andou.
- SPEC §8.3 corrigida (H21): `HousekeepingTaskCompleted` não tem consumidor na Fase 1; o status da UH muda pela chamada síncrona à `RoomsApi`.

*Nota do curador:* a captura diz "Conflito RN-22 da ex-dona: o comando é aplicado com alerta e registrado … Tarefa e UH não mudam"; a H18 (seção anterior) diz que o comando "só é registrado e sinalizado … sem mudar a tarefa nem a UH". As duas convergem em não mudar tarefa nem UH; "aplicado com alerta" parece referir-se ao resultado do comando no protocolo offline (interpretação do curador, não conferida no roadmap). Conferido por `git` no `6a43f35` (commit da revisão, posterior à captura): a SPEC §8.3 tem `HousekeepingTaskCompleted` "sem consumidor na Fase 1" e a mudança da UH "pela chamada da governança à API de UHs"; o texto das seções E04 e E19 do roadmap não foi lido.

## Execução da tarefa (M6 E04)

Origem: [[2026-11-19 - ZenyHotelManager - atualização m6-operacao-fechamento E04 - 44c67e4e]] (item 1; resumo do agente (escriba) do "Evidências e handoff" da seção "E04", das decisões D1 a D12 do plano `docs/superpowers/plans/2026-11-19-m6-operacao-fechamento-e04.md` e do pedido do orquestrador). Cumpre a parte online do desenho da seção "Revisão do `arquiteto`: E04 e E19", acima; altera a publicação do plano (D12) da seção "Distribuição: AssignmentPlan (M6 E03)". Decisões (a) a (k) do orquestrador pela opção recomendada, revisáveis (lista em [[ZenyHotelManager - Estado por marco]], "M6 E04"). As operações novas da `RoomsApi` e da `ChecklistsApi` estão em [[ZenyHotelManager - Módulo rooms]] e [[ZenyHotelManager - Módulo checklists]]; permissão e ordem das recusas, em [[ZenyHotelManager - Segurança, autenticação e autorização]]; mensagem `housekeeping.task`, em [[ZenyHotelManager - Tempo real (SSE)]].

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

**Teste**: helper `HousekeepingExecutionTestSupport.neutralizeGeneralHousekeepingTemplates()`; ver [[ZenyHotelManager - Testes de integração]] ("M6 E04").

**Pontos para a E19 e a E05** (do handoff): o feed `housekeeping-tasks` precisa levar a `version` de cada tarefa (a camareira não tem outro jeito de obter o `ETag`; decisão (j): até a E19 ela não consegue iniciar online a primeira tarefa); `HousekeepingTaskExecution` aceita `expectedVersion` nulo e o instante corrigido; os comandos offline usam `ChecklistPhotoPolicy.TOLERATE`; uma observação numa UH desativada (`ROOM_INACTIVE`) desfaz a conclusão inteira (offline: comando recusado); uma linha legada `IN_PROGRESS` sem `in_progress_since` daria 500 no `pause` (não existe dado real assim). E05: tratar a tarefa `AWAITING_INSPECTION` cuja UH já perdeu a pendência por check-out, fechamento ou aprovação manual.

*Nota do curador (conferência por `git` em 2026-11-27, só leitura, no `9dd7012`):* existem as migrações `housekeeping/V2026_11_19_1000__add_task_execution.sql` e `V2026_11_19_1001__add_task_checklist_execution.sql`, a permissão `TASKS_EXECUTE = PermissionCode("housekeeping.tasks.execute")` em `HousekeepingPermissions.kt`, os mapeamentos `/{id}/start`, `pause`, `resume`, `refuse`, `retry` e `complete`, o evento `data class HousekeepingTaskCompleted` em `HousekeepingEvents.kt` e o `HousekeepingExecutionTestSupport.kt` em `src/test`. O corpo da máquina de estados, as CHECKs e os testes não foram lidos.

## Execução offline e conflito RN-22 (M6 E19)

Origem: [[2026-11-19 - ZenyHotelManager - atualização m6-operacao-fechamento E19 - a4e860e6]] (item 1; resumo do agente (escriba) do "Evidências e handoff" da seção "E19", das decisões D1 a D7 do plano `docs/superpowers/plans/2026-11-19-m6-operacao-fechamento-e19.md` e do pedido do orquestrador). Cumpre a parte offline do desenho da seção "Revisão do `arquiteto`: E04 e E19" e as regras da H18; vale sobre a seção "Execução da tarefa (M6 E04)", acima, no que tratar do mesmo assunto (decisão (h)). Decisões (a) a (h) do orquestrador pela opção recomendada, revisáveis (lista em [[ZenyHotelManager - Estado por marco]], "M6 E19"). O padrão offline está em [[ZenyHotelManager - Sincronização offline]] ("Padrão offline do `housekeeping` (D7)"); o tipo de aviso, em [[ZenyHotelManager - Módulo notifications]]; as tabelas, em [[ZenyHotelManager - Schemas, migrações e views de relatório]]; a trilha, em [[ZenyHotelManager - Auditoria]].

*Nota do curador:* a H18 dizia que o histórico de posse registra atribuição, reatribuição, retirada e cancelamento e que o conflito guarda "o que a camareira fez, inclusive as respostas do checklist"; a E19 grava só as atribuições (D3) e um resumo sem texto livre nem fotos vinculadas (D4). As duas divergências estão nas decisões (b) e (c) da E19 (lista em [[ZenyHotelManager - Estado por marco]], "M6 E19"), **confirmadas pelo usuário na H22 (d) e (c)** no fim do lote E20–E06.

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

*Nota do curador (conferência por `git` em 2026-11-27, só leitura, no `9dd7012`):* existem `housekeeping/HousekeepingOffline.kt`, `infrastructure/HousekeepingTaskOfflineSource.kt`, a fonte `"housekeeping-tasks"`, os seis nomes de comando `housekeeping.<verbo>-task` e as migrações `V2026_11_19_1100` a `1103` (posse, concessão, preenchimento, colunas offline) e `V2026_11_19_1200` a `1202` (`has_conflict`, `task_conflict`, concessão). O corpo dos handlers e o resumo do conflito não foram lidos.

## Inspeção e liberação da UH (M6 E05)

Origem: [[2026-11-19 - ZenyHotelManager - atualização m6-operacao-fechamento E05 - 43fe5d8e]] (item 1; resumo do agente (escriba) do handoff da etapa, `.superpowers/lote-m6/e05-handoff.md` na worktree, e das seções "Decisões do plano" (D1 a D7) e "Revisão de arquitetura" do plano `docs/superpowers/plans/2026-11-19-m6-operacao-fechamento-e05.md`). RF-GOV-06 e RF-GOV-07. Vale sobre as seções da E04 e da E19, acima, no que tratar do mesmo assunto (máquina de estados, ordem de trava, `markCleanIfDirty`, tarefa `AWAITING_INSPECTION` cuja UH perdeu a pendência; padrão offline D7). As operações novas da `RoomsApi` estão em [[ZenyHotelManager - Módulo rooms]]; os avisos, em [[ZenyHotelManager - Módulo notifications]]; comandos e fonte offline, em [[ZenyHotelManager - Sincronização offline]]; estado, em [[ZenyHotelManager - Estado por marco]] ("M6 E05").

**Permissão e agregado** (D1, D2)
- Permissão `housekeeping.inspections.perform`, escopo só `ALL`, não sensível, nos modelos Gerente e Governanta. A camareira não a tem; quem limpou a tarefa só a inspeciona com a permissão (`403` antes de `404`/`409`/`412`).
- Agregado `Inspection`, tabela `housekeeping.inspection`: `id`, `task_id` (anulável, na voluntária), `room_id`, `checklist_execution_id` (anulável sem modelo), `status` (`IN_PROGRESS`/`COMPLETED`), `result` (`APPROVED`/`REJECTED`, nulo enquanto aberta), `rejected_items text[]` (chaves do checklist; vazio na aprovação; gravado por `createArrayOf`), `inspector_id` (usuário que **concluiu**), `started_at`, `completed_at`. Índice único parcial (uma inspeção `IN_PROGRESS` por tarefa), CHECKs de coerência e recusa a DELETE (não é só de inserção: a conclusão grava o resultado). Sem campo de texto livre (RN-13).
- Os itens reprovados vivem só na inspeção: a tarefa e o feed os leem da última inspeção reprovada (`rejectedItems`).
- A inspeção não tem dono (decisão (c)): qualquer inspetor conclui a aberta por outro, mas a foto obrigatória do checklist segue a regra do `checklists` (de quem iniciou); `inspectorId` é quem concluiu.

**Rotas online e códigos** (D3, D4)
- `POST /api/v1/housekeeping-tasks/{id}/inspection/start` e `.../inspection/complete`, com `If-Match` da tarefa. O `start` exige tarefa `AWAITING_INSPECTION`, muda a `version` da tarefa (serializa dois inícios) e publica `housekeeping.task`; abre a execução do checklist de contexto `INSPECTION` quando `ChecklistsApi.resolveTemplate` achar modelo.
- `409 HOUSEKEEPING_INSPECTION_ALREADY_OPEN` (segundo `start`); `409 HOUSEKEEPING_INSPECTION_NOT_STARTED` (`complete` sem `start` quando a tarefa resolve modelo `INSPECTION`; sem modelo o `complete` abre e conclui numa chamada).
- Aprovar: tarefa `AWAITING_INSPECTION -> DONE` e UH por `RoomsApi.markInspectedIfPending`. Reprovar: tarefa `-> REJECTED` e UH por `rejectInspectionIfPending`; refazer é o `start` da E04 (`REJECTED -> IN_PROGRESS`). Com modelo, `rejectedItems` exige ao menos uma chave da versão do checklist (chave desconhecida: `400` no campo); sem modelo, nenhum (`400` se vier). Item obrigatório faltando: `422`, sem mudança.
- Voluntária: `POST /api/v1/room-inspections` (corpo `{ roomId }`), sem checklist, só aprova, por `markInspectedIfClean`; grava `Inspection` sem tarefa, `COMPLETED`/`APPROVED`. UH Limpa com pendência: `409 HOUSEKEEPING_INSPECTION_USE_TASK`; UH não Limpa: `409 HOUSEKEEPING_ROOM_NOT_CLEAN`; UH inexistente: `400 HOUSEKEEPING_INSPECTION_UNKNOWN_ROOM`.
- Aprovar tarefa cuja UH perdeu a pendência (check-out a deixou Suja, ou o `rooms` já a aprovou): tarefa `DONE`, UH não muda, a resposta diz que a UH não foi inspecionada (nunca 500 nem 422 do `rooms`). Aprovação em UH em OOO sem aviso de UH liberada: coberta em `7715d3d`.
- **Ordem de trava:** tarefa -> inspeção -> execução do checklist -> UH.
- Inspeção na trilha: o início da inspeção também registra a tarefa (achado M1 da revisão final, corrigido em `20327b2`).

**Itens reprovados na tarefa e no feed**
- `rejectedItems` (e, no feed, `inspectionChecklistVersionId`) aparecem na tarefa e no feed `housekeeping-tasks` em qualquer status aberto; seguem com a última reprovação depois de um refazer aprovado (decisão (e)). No contrato os itens de `rejectedItems` não são anuláveis. Regex única `CHECKLIST_ITEM_KEY` para a chave do item (era copiada, achado M3). Helpers `HousekeepingDeviceChecklist` (versão do checklist do aparelho e correção do `answeredAt` num ponto só, achado Importante da Task 3).

**Aviso de UH liberada (RF-GOV-07)** (D5)
- Centralizado em `RoomReleaseNotices`. Sai `notifications.room-released` **só** na passagem de não pronta para pronta, decidida com a linha travada: na aprovação e na conclusão da E04 de tipo sem inspeção (que agora usa `markCleanIfDirtyWithStatus`). Vai a quem tem `housekeeping.tasks.read` (Recepção, Governanta e Gerente), menos quem agiu. UH já pronta, ocupada ou em OOO: nenhum aviso. Sem dado de hóspede. O SSE da UH pronta é o `rooms.room-status` no tópico `rooms`, que o `rooms` já publicava.
- A voluntária nunca avisa (a UH Limpa sem pendência já estava pronta); a chamada a `notifyIfReleased` nela ficou como defesa (corrige a D5 do plano, que a listava como gatilho).
- Aviso `notifications.inspection-rejected` (D6): à camareira atribuída (usuário pela `StaffApi`; sem usuário, omitido sem erro), com o número da UH e a contagem de itens.

**Comandos offline e fonte** (D7): ver [[ZenyHotelManager - Sincronização offline]] ("Inspeção offline (M6 E05)"); pelo mesmo caso de uso `HousekeepingInspections`, no padrão D7 da E19. Handlers `@Audited`; testes `HousekeepingInspectionOfflineTest` e `HousekeepingInspectionFeedTest`.

**Decisões para o usuário** (pela opção recomendada, revisáveis):
- (a) D5: o aviso de UH liberada vai a quem tem `housekeeping.tasks.read`, e não só à recepção pela permissão de check-in do `frontdesk`; o roadmap proíbe `housekeeping` -> `frontdesk` e mudar isso seria decisão de fronteira de módulo. *(Confirmada pelo usuário na H22 (b), fim do lote E20–E06; nota do curador.)*
- (b) D4: a voluntária é sem checklist e só aprova; nunca avisa UH liberada.
- (c) D3: a inspeção não tem dono; foto obrigatória de quem iniciou; `inspectorId` é quem concluiu.
- (d) Reprovar uma UH ocupada, Limpa e com pendência a leva a Suja.
- (e) `rejectedItems` segue com a última reprovação depois de um refazer aprovado, e aparece no feed em qualquer status aberto.
- (f) A inspeção offline reutiliza os códigos `HOUSEKEEPING_TASK_CHECKLIST_VERSION_INVALID` e `..._TEMPLATE_MISMATCH` da E19.
- (g) Review Focus 2: reprovar uma tarefa cuja UH já não tem inspeção pendente (já Inspecionada, ou Limpa sem pendência, H18 d) deixa a UH como está, e ela pode seguir pronta para check-in. O roadmap pedia "a UH nunca fica pronta com a inspeção reprovada"; a alternativa é a reprovação levar a UH a Suja também nesse caso.

**Notas para o `arquiteto`:**
- Desvios da SPEC §8.2.10 na `Inspection`: sem `notes`; tarefa e checklist anuláveis; o inspetor é usuário, não colaborador.
- A fonte do inspetor não traz o id da inspeção aberta.
- O feed da camareira faz uma consulta `checklists.execution` por linha com reprovação.
- Um `commandId` igual ao id de uma inspeção existente vira `FAILED` no lote do próprio aparelho.
- Menores da re-revisão (força de teste): `HousekeepingInspectionCheckoutRaceTest` só confere que a UH existe (afirmar `DIRTY` e `VACANT`) e a corrida por `CountDownLatch` não garante a intercalação; o teste de dois inícios simultâneos espera `blockedBy >= 1`, não 2, e o perdedor recebe 412 pela versão.
- E06 e E08 repetem o padrão D7 da E19, com o aviso de UH liberada centralizado em `RoomReleaseNotices`.

*Nota do curador (conferência por `git` em 2026-11-27, só leitura, no `9dd7012`):* existem `INSPECTIONS_PERFORM = PermissionCode("housekeeping.inspections.perform")`, `application/HousekeepingInspections.kt`, `application/RoomReleaseNotices.kt` (KDoc "O aviso de UH liberada (RF-GOV-07, D5-E05), num ponto só"), `application/HousekeepingDeviceChecklist.kt`, `web/HousekeepingInspectionsController.kt` com `@PostMapping("/room-inspections")` e as migrações `V2026_11_19_1300__create_inspection` e `1301__grant_inspection_to_app_role`. As rotas `.../inspection/start|complete`, os códigos e o SQL não foram conferidos.

## Achados e perdidos e danos (M6 E06)

Origem: [[2026-11-19 - ZenyHotelManager - atualização m6-operacao-fechamento E06 - 877344cc]] (item 1; resumo do agente (escriba) do handoff da etapa, `.superpowers/lote-m6/e06-handoff.md` na worktree, e das seções "Decisões do plano" (D1 a D6) e "Revisão de arquitetura" do plano `docs/superpowers/plans/2026-11-19-m6-operacao-fechamento-e06.md`). RF-GOV-08 e RF-GOV-09. Vale sobre as seções da E04, da E19 e da E05, acima, no que tratar do mesmo assunto (`RoomReleaseNotices`, padrão offline D7). A aresta para o `billing` está em [[ZenyHotelManager - Arquitetura e estrutura de módulos]] e em [[ZenyHotelManager - Módulo billing (contas, roteamento e taxa de serviço)]]; job e ouvinte, em [[ZenyHotelManager - Eventos e jobs]]; aviso, em [[ZenyHotelManager - Módulo notifications]]; comandos offline, em [[ZenyHotelManager - Sincronização offline]]; testes, em [[ZenyHotelManager - Testes de integração]]; estado, em [[ZenyHotelManager - Estado por marco]] ("M6 E06").

**Permissões** (D1; nenhuma sensível; sem hífen, pela regra de `shared/Permissions.kt`)
- `housekeeping.occurrences.report`: `OWN` na Camareira (registra e lê os próprios, posse por `reported_by`); `ALL` na Governanta, no Gerente e na Recepção.
- `housekeeping.lostfound.manage`: `ALL` na Governanta, no Gerente e na Recepção (guarda, devolução, descarte, doação).
- `housekeeping.damages.manage`: `ALL` no Gerente e na Recepção (revisão, vínculo, cobrança, dispensa). O KDoc registra que a cobrança lança na conta sem passar pela `billing.postings.create`.
- `403` antes de `404`/`409`/`412`.

**Achados e perdidos** (D2) — recurso `/api/v1/lost-and-found-items`
- Agregado `LostAndFoundItem`, ciclo `STORED -> RETURNED | DISCARDED | DONATED`. Campos: UH ou área (um dos dois), descrição (texto livre, até 500), local de guarda (texto curto, opcional no registro), quem encontrou (o usuário que registrou, `UserId`, sem vínculo a colaborador), quando, status, destino, origem (`MANUAL`, `OFFLINE`, `CHECKLIST` com `executionId` + `itemKey`). Sem id de hóspede nem ligação à reserva.
- Rotas: registro, listagem (camareira só os seus por `OWN`; quem tem `lostfound.manage` lê todos; filtro `expired`, e `expired=false` inclui os itens que já tiveram destino), `PUT .../{id}/storage-place` (local de guarda) e ações `.../{id}/return|discard|donate`, com `If-Match` (o registro não exige).
- Devolução a qualquer tempo: guarda a quem (nome livre, até 200), quando e por quem. O "a quem" só aparece a quem tem `lostfound.manage` e fica fora da trilha.
- Descarte e doação exigem motivo e item **vencido** (RF-GOV-08, "após o prazo configurado"); antes do prazo: `409 HOUSEKEEPING_LOST_FOUND_NOT_EXPIRED`. Item já devolvido ou descartado: `409 HOUSEKEEPING_..._TRANSITION_NOT_ALLOWED`, sem mudar o registro.
- **Vencido** = data local de `found_at` no fuso do hotel (`HotelApi.timezone()`) + `lostAndFoundRetentionDays` <= data operacional (`HotelApi.currentBusinessDate()`), calculado na consulta, sem coluna. A resposta de gestão traz `expired`.
- A resposta à camareira (e o resultado offline) não traz hóspede, reserva nem o "a quem" (RN-13).

**Danos** (D4) — recurso `/api/v1/damage-reports`
- Agregado `DamageReport`, ciclo `REPORTED -> REVIEWED -> CHARGED | WAIVED`. Campos: UH ou área, descrição (até 500), custo estimado (`Money`, >= 0, 2 casas, até 99 999,99), instante do fato `occurred_at` (o `occurredAt` corrigido no offline, o `completedAt` do checklist, o instante do registro online), reserva vinculada (anulável, visível só com `damages.manage`), `folio_id`, quem registrou, status, revisão (valor final, código de transação, quem, quando), dispensa (motivo, quem, quando), id do lançamento. A tabela guarda `reservation_id` e `folio_id` para a E09 (indicadores).
- **Vínculo pelo instante do fato:** o registro sugere a reserva alocada hoje à UH (`ReservationsApi.inHouse` + `assignedRooms`) só se `max(checkIn.at, roomAssignment.assignedAt)` <= instante do fato (cobre a troca de UH). Nunca vincula quando a origem é tarefa `CHECKOUT` ou `ROOM_MOVE` (a tarefa de saída não guarda a reserva e a alocação já foi solta), nem em área, nem para fato anterior ao check-in atual.
- **Revisão** (`REPORTED|REVIEWED -> REVIEWED`, `.../review`): valor final > 0 (valor zero: `400`, vai à dispensa); código de transação ativo e de `kind` `CHARGE` ou `PENALTY`, senão `409 HOUSEKEEPING_DAMAGE_TRANSACTION_CODE_INVALID`; confirma, troca ou retira o vínculo, que é **substituído inteiro** (decisão (e): revisão sem `reservationId` retira o vínculo; o contrato manda enviar o atual para mantê-lo; trocar exige reserva `IN_HOUSE`).
- **Cobrança** (`.../charge`, `REVIEWED -> CHARGED`): exige `REVIEWED` (`409 HOUSEKEEPING_DAMAGE_NOT_REVIEWED`) e reserva vinculada (`409 HOUSEKEEPING_DAMAGE_NO_RESERVATION`); o corpo traz `folioId`, que precisa ser conta aberta da reserva vinculada (`409 HOUSEKEEPING_DAMAGE_FOLIO_INVALID`). Lança pela `BillingApi.post` (ver o `billing`) com a descrição fixa "Dano na UH <número>" (<= 200, sem o texto livre). Um lançamento só, provado em teste com `pg_blocking_pids` (`HousekeepingDamageLockTest`); a segunda cobrança dá `409` de transição, sem lançar. Dano achado depois do check-out não é cobrável pelo fluxo (decisão (c)).
- **Dispensa** (`.../waive`, `REPORTED|REVIEWED -> WAIVED`): exige motivo; não lança.
- **Ids inexistentes** (reserva, conta, código): `400 ..._UNKNOWN_...`, depois do 403 (H16).
- Aresta nova `housekeeping -> billing`; `HousekeepingModule.kt` ganha `billing` nas dependências permitidas.

**Prazo de guarda** (D3): ver o job `LostAndFoundExpiryJob` em [[ZenyHotelManager - Eventos e jobs]].

**Ouvinte de `ChecklistCompleted`** (D5, `HousekeepingOccurrenceListener`, assíncrono pelo Modulith, sem autor humano: o executor fica como quem registrou)
- Para cada ação `OPEN_OCCURRENCE` de tipo `LOST_AND_FOUND` ou `DAMAGE`, cria o registro com origem `CHECKLIST`, instante do fato = `completedAt`, descrição = rótulo do item (de `ChecklistsApi.version(versionId).content`) + `category` + `note`, cortada em 500.
- **Regras de sujeito:** tarefa (`housekeeping.task`, UH, área e tipo resolvidos por ela); inspeção (`housekeeping.inspection`), **só pela execução da própria inspeção** (fecha o sujeito forjável); UH (`rooms.room`) ou área (`rooms.area`) **só de rotina**. O sujeito é opaco no `checklists`: o ouvinte confere a UH ou a área pela `RoomsApi` e ignora, com log, a inexistente e a rotina sem local. Execução avulsa com sujeito UH ou área não gera registro (o sujeito é escolhido pelo cliente; a camareira registra direto, decisão (d)). Outros sujeitos são ignorados.
- Deduplicação pelo índice único (`executionId`, `itemKey`, tipo): reentrega não duplica. A execução à parte de rotina (`duplicateOf`, outro `executionId`) **cria o próprio registro**; a revisão filtra o que vier em dobro.
- As constantes dos tipos de sujeito `housekeeping.task` e `housekeeping.inspection` (antes `private const` em `HousekeepingTaskExecution.kt` e `HousekeepingInspections.kt`) viram `internal` compartilhadas.

**Comandos offline:** ver [[ZenyHotelManager - Sincronização offline]] ("Registro offline de achados e danos (M6 E06)"): `housekeeping.report-lost-found`, `housekeeping.report-damage`, padrão D7, `HousekeepingOccurrenceOfflineHandlers`. Revisão, cobrança e destino do achado são só online; não há fonte offline (o app só envia).

**Decisões para o usuário** (pela opção recomendada, revisáveis):
- (a) D4: o lançamento do dano sai **sem taxa de serviço**, como os pacotes do check-out (H5).
- (b) D2: descarte e doação **só depois do prazo de guarda** (RF-GOV-08); o perecível espera o prazo.
- (c) D4: dano achado **depois do check-out não é cobrável pelo fluxo**, porque a conta foi encerrada; a recepção reabre a conta (ação sensível já existente) e lança à mão.
- (d) D5: o `duplicateOf` de rotina cria o próprio registro; execução avulsa com sujeito UH ou área não gera registro.
- (e) A revisão do dano sem `reservationId` retira o vínculo.
- (f) O custo estimado no offline vai como texto decimal (`"45.50"`), como o `Money` online; número JSON dá `COMMAND_PAYLOAD_INVALID`. **Aviso ao front.**
- (g) Menores: local de guarda opcional no registro; quem encontrou é o usuário que registrou; quem tem `lostfound.manage` lê todos os itens; `expired=false` inclui os que já tiveram destino; o aviso de vencido não muda a versão do item.

**Risco aceito:** um papel com só `housekeeping.damages.manage` lança até 99 999,99 na conta de qualquer reserva hospedada, sem `billing.postings.create`; fica limitado pela trilha. A tela de papéis deve avisar ao conceder (os perfis Gerente e Recepção têm as duas).

**Notas para o `arquiteto`:**
- O "a quem" da devolução é dado pessoal de terceiro em texto livre, sem expurgo antes da anonimização do M10 E13.
- "Quem encontrou" é `UserId`, e não `Employee` (SPEC §8.2.10).
- A cobrança por `damages.manage` lança sem passar pela `billing.postings.create`.
- O sujeito de uma execução avulsa do `checklists` não é conferido, e o sujeito `housekeeping.task` é aceito (risco aceito: `reportedBy` na trilha e cobrança só com revisão).
- A tabela de danos guarda `reservation_id` e `folio_id` para a E09 (indicadores).
- Menores da re-revisão (força de teste): em `HousekeepingDamageAttackTest` (~linhas 122-123) `x?.isNull ?: true shouldBe true` não afirma nada (precedência do elvis) e o dano não foi cobrado; a revisão de dano `CHARGED`/`WAIVED` com código inexistente (409 de transição antes do 400) não é testada.

**Avisos ao front:** aviso de texto livre também nas telas de descarte, doação e dispensa (`disposalReason` e `waiverReason` são visíveis à camareira dona); o custo offline vai como string; na revisão do dano, enviar o `reservationId` atual para manter o vínculo.

*Nota do curador (conferência por `git` em 2026-11-27, só leitura, no `9dd7012`):* `HousekeepingPermissions.kt` declara `housekeeping.occurrences.report`, `housekeeping.lostfound.manage` e `housekeeping.damages.manage`; `HousekeepingModule.kt` tem `allowedDependencies = ["shared", "hotel", "rooms", "reservations", "checklists", "staff", "notifications", "billing"]`; o `web` mapeia `/lost-and-found-items`, `/damage-reports` e as ações `storage-place`, `return`, `discard`, `donate`, `review`, `charge` e `waive`; existem `application/HousekeepingOccurrenceListener.kt` e as migrações `V2026_11_19_1400` a `1600` (achados, danos, origem do checklist e aviso de vencido). Códigos de erro, campos e regras de vínculo não foram conferidos.

## Hora prevista e early check-in na sugestão (M6 E22)

Origem: [[2026-11-19 - ZenyHotelManager - atualização m6-operacao-fechamento E22 - cbcd0417]] (item 2; resumo do agente a partir do handoff da E22; o texto exato da condição do `require` não consta do handoff). **Complementa** a seção "Distribuição: AssignmentPlan (M6 E03)" e **substitui a ordem só por chegadas** do passo 1 do algoritmo de lá (que adiou o early pela H17). O campo e a porta do `reservations` estão em [[ZenyHotelManager - Módulo reservations (ciclo de vida, alocação, grupos e busca)]] ("Hora prevista de chegada (M6 E22)"); estado em [[ZenyHotelManager - Estado por marco]] ("M6 E22").

- `ArrivalsByRoom.arrivalTimesByRoom(date)` devolve a **menor hora prevista por UH** (usa `ReservationsApi.expectedArrivalTimes`; ordem no fuso do hotel, `HotelApi.timezone()`). O `arrivalsByRoom` não mudou.
- `SuggestionTask` ganhou `arrivalTime` e `earlyCheckIn`, com `require` no `init` (coerência entre os dois campos; o texto exato da condição não consta do handoff).
- **Ordem nova da sugestão** (substitui a ordem só por chegadas da E03, que adiou o early pela H17): early (hora estritamente antes do `checkInTime` da política) → chegadas por hora → chegadas sem hora → demais tarefas; depois, prioridade, andar, local e id.
- **D8 (decisão do orquestrador, opção recomendada, revisável):** a chegada atrasada (tarefa de chegada de uma reserva com hora anterior ao `checkInTime`) também sai early.
- RN-13: o dado que a governança recebe não contém nome, documento nem contato; testado por assinatura da `expectedArrivalTimes` e pelo conjunto exato de chaves da resposta da sugestão.
- A governança continua sem escutar eventos de reserva (H19 b).
- Teste sem atacar (do handoff): `AssignmentPlanEarlyArrivalTest` assume que o `checkInTime` não fica perto da meia-noite (padrão 14:00).

*Nota do curador (conferência por `git` em 2026-11-27, só leitura, no merge `6f8d386`):* `ArrivalsByRoom.kt:37` declara `fun arrivalTimesByRoom(date: LocalDate): Map<RoomId, LocalTime?>`; em `housekeeping/domain/AssignmentSuggester.kt:35-36`, `val arrivalTime: LocalTime? = null` e `val earlyCheckIn: Boolean = false`; `AssignmentPlanEarlyArrivalTest.kt` existe. A ordem e o `require` não foram lidos no código.

## Local da execução e descrição compartilhada (M6 E08)

Origem: [[2026-11-19 - ZenyHotelManager - atualização m6-operacao-fechamento E08 - 5197dad3]] (item 3; resumo do agente a partir do handoff da E08). **Complementa** as seções da execução (E04), da inspeção (E05) e dos achados e danos (E06). O tipo e a regra estão em [[ZenyHotelManager - Módulo checklists]] ("Local da execução e descrição da ocorrência (M6 E08)").

- Passa a UH ou a área da tarefa e da inspeção em `ChecklistsApi.startExecution(..., location)`.
- A descrição das ocorrências de achado e dano usa o `ChecklistTriggeredAction.describe` compartilhado (sem duplicar a regra da E06).
- Instabilidade de teste (para uma etapa de manutenção de testes): `HousekeepingOccurrenceListenerTest > an inspection checklist records the damage…` falhou uma vez por um modelo geral de governança deixado por outro teste no banco compartilhado (`CHECKLIST_REQUIRED_ITEMS_MISSING`).

*Nota do curador (conferência por `git` em 2026-11-27, só leitura, no `75bb5d8`):* existe `HousekeepingChecklistLocationTest.kt` (não citado pela captura). O código do `housekeeping` não foi relido.

## Histórico: a execução perdida da E01 (2026-11-16)

*Nota do curador (2026-11-27):* a primeira execução da E01, integrada aqui em 2026-11-16 pela captura [[2026-11-16 - ZenyHotelManager - atualização m6-operacao-fechamento E01 - dd5e01e3]], se perdeu com a branch local (H15); a captura da refação manda substituir as seções que mudaram, e o texto antigo segue legível na captura arquivada. O que mudou em relação a ele: migrações `V2026_11_15_1000__create_housekeeping.sql` e `V2026_11_15_1001__grant_housekeeping_to_app_role.sql` trocadas pelas quatro `V2026_11_17_*`; D8 (`422` para referência inexistente) trocada pela H16 (`400 …UNKNOWN_…`); a reativação passa a conferir tipo e local ativos; `credits` passa a ser obrigatório; piso do `lastDoneOn`; a `system_key` ganha o trigger de imutabilidade; a lista de testes mudou (saíram `CleaningTypesApiAttackTest`, `CleaningTypesEditAttackTest`, `HousekeepingSchemaAttackTest` e `HousekeepingPersistenceTest`, e com eles os "dois testes que fixam comportamento endurecível"); a `ChecklistsApi.template(id)` devolve `ChecklistTemplateSummary`, e não `ChecklistTemplateInfo`. Os commits `2471691`..`0d3eba1`, `e2a8e65` e `adba5e3` e a E02 em andamento daquela branch (migrações `V2026_11_16_*`) não existem mais.

---

## Proveniência

- 2026-11-16 — [[2026-11-16 - ZenyHotelManager - atualização m6-operacao-fechamento E01 - dd5e01e3]] (capture_id: dd5e01e3-3041-431b-81f8-3b801eec3fff): nota criada com o módulo `housekeeping` da M6 E01 (item 1 da captura); nota do curador com a conferência por `git`. Texto substituído em 2026-11-27 pela refação (seção "Histórico").
- 2026-11-27 — [[2026-11-18 - ZenyHotelManager - atualização m6-operacao-fechamento E01 (refação) - 3bd9134b]] (capture_id: 3bd9134b-ce47-42ae-b409-5e8e182f322b): E01 refeita (item 1 da captura): seções de "Camada e dependências" a "Notas para a E02 e a E04" substituídas, H16 no lugar da D8, tabela de códigos com status, lista nova de testes; seção "Histórico" do curador com o que mudou; notas do curador com a conferência por `git`.
- 2026-11-27 — [[2026-11-18 - ZenyHotelManager - atualização m6-operacao-fechamento E02 - f7e6203c]] (capture_id: f7e6203c-7ba7-4e92-be3d-8a8344202972): tarefas de governança da M6 E02 (tabela, API, permissões, listeners e geração, D1 a D13, testes, notas para E03 e E04, menores; item 1 da captura), na seção nova "Tarefas de governança (M6 E02)"; nota do curador com a conferência por `git`.
- 2026-11-27 — [[2026-11-18 - ZenyHotelManager - atualização m6-operacao-fechamento E03 - 493d72a8]] (capture_id: 493d72a8-ca6c-4287-87d7-34dd52154c9f): distribuição sugerida e publicação da M6 E03 (algoritmo, extrações, tabelas, rotas, janela, publicação e aviso, D1 a D12, H17, notas para a E04; item 1 da captura), na seção nova "Distribuição: AssignmentPlan (M6 E03)"; nota do curador com a conferência por `git`.
- 2026-11-27 — [[2026-11-18 - ZenyHotelManager - atualização m6-operacao-fechamento fim do lote E18-E03 - af1936ea]] (capture_id: af1936ea-7281-4cf4-b844-bc40f92f06dd): decisões do usuário da H18 para a E04 (conflito RN-22, `notes`, UH limpa) e achados do plano bloqueado (seção da captura para esta nota), na seção nova "Decisões da H18 para a E04"; nota do curador com a conferência por `git`.
- 2026-11-27 — [[2026-11-18 - ZenyHotelManager - atualização m6-operacao-fechamento revisão do arquiteto (E04 e E19 a E22) - 86776ea1]] (capture_id: 86776ea1-07fd-4682-b36c-4312bf66cf9d): desenho da E04 online e da E19 offline e SPEC §8.3/§8.4 e ARCHITECTURE §6.1 (item 6 da captura), na seção nova "Revisão do `arquiteto`: E04 e E19"; nota do curador com a conferência no `6a43f35`.
- 2026-11-27 — [[2026-11-19 - ZenyHotelManager - atualização m6-operacao-fechamento E04 - 44c67e4e]] (capture_id: 44c67e4e-867b-4045-bb52-bb01b5332fff): máquina de estados, permissão `housekeeping.tasks.execute`, ações online, conclusão com a ordem de trava, dados de execução no `GET`, publicação do plano (D12), trilha e pontos para a E19 e a E05 (item 1 da captura), na seção nova "Execução da tarefa (M6 E04)"; marcas do curador na publicação da E03, nas notas para a E04 e na seção da revisão do `arquiteto`; nota do curador com a conferência por `git`.
- 2026-11-27 — [[2026-11-19 - ZenyHotelManager - atualização m6-operacao-fechamento E19 - a4e860e6]] (capture_id: a4e860e6-db23-408b-93cf-971ec88d0151): comandos offline da tarefa, versão do checklist do aparelho, escopo e posse, conflito RN-22, feed `housekeeping-tasks`, mudança na E04 (decisão (h)) e notas para o `arquiteto` (item 1 da captura), na seção nova "Execução offline e conflito RN-22 (M6 E19)"; nota do curador sobre as divergências com a H18 e com a conferência por `git`.
- 2026-11-27 — [[2026-11-19 - ZenyHotelManager - atualização m6-operacao-fechamento E05 - 43fe5d8e]] (capture_id: 43fe5d8e-211c-42fa-86ba-ac59160bb200): permissão e agregado da inspeção, rotas online e códigos, ordem de trava, itens reprovados, aviso de UH liberada e de inspeção reprovada, decisões (a) a (g) e notas para o `arquiteto` (item 1 da captura), na seção nova "Inspeção e liberação da UH (M6 E05)"; nota do curador com a conferência por `git`.
- 2026-11-27 — [[2026-11-19 - ZenyHotelManager - atualização m6-operacao-fechamento E06 - 877344cc]] (capture_id: 877344cc-c11a-4746-bb4e-acf32fcf7e8c): permissões, achados e perdidos, danos (vínculo, revisão, cobrança, dispensa), ouvinte de `ChecklistCompleted`, decisões (a) a (g), risco aceito, notas para o `arquiteto` e avisos ao front (item 1 da captura), na seção nova "Achados e perdidos e danos (M6 E06)"; nota do curador com a conferência por `git`.
- 2026-11-27 — [[2026-11-19 - ZenyHotelManager - atualização m6-operacao-fechamento fim do lote E20-E06 - 15af1b35]] (capture_id: 15af1b35-b0ff-42ad-afc6-fd2f5deb26ba): H22 (b), (c) e (d) confirmadas pelo usuário, anotadas nas decisões da E05 e na nota do curador da E19.
- 2026-11-27 — [[2026-11-19 - ZenyHotelManager - atualização m6-operacao-fechamento E22 - cbcd0417]] (capture_id: cbcd0417-63ba-4c78-a9d6-b79812ea8b42): `ArrivalsByRoom.arrivalTimesByRoom`, `SuggestionTask` com `arrivalTime` e `earlyCheckIn`, ordem nova da sugestão com o early primeiro, D8 e RN-13 (item 2 da captura), na seção nova "Hora prevista e early check-in na sugestão (M6 E22)"; marcas do curador no passo 1 do algoritmo da E03, na H17 e na linha de estado do topo; nota do curador com a conferência por `git`.
- 2026-11-27 — [[2026-11-19 - ZenyHotelManager - atualização m6-operacao-fechamento E08 - 5197dad3]] (capture_id: 5197dad3-f433-46cd-b53c-9d4ad5c52ed1): local da tarefa e da inspeção em `startExecution` e `ChecklistTriggeredAction.describe` compartilhado (item 3 da captura) e a instabilidade do `HousekeepingOccurrenceListenerTest` (item 8), na seção nova "Local da execução e descrição compartilhada (M6 E08)"; nota do curador com a conferência por `git`.
