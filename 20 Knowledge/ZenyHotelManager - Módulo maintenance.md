---
type: knowledge
status: processed
created: 2026-11-27
projects:
  - "[[ZenyHotelManager]]"
sources:
  - "[[2026-11-19 - ZenyHotelManager - atualização m6-operacao-fechamento E07 - 6f2fe13e]]"
---
# ZenyHotelManager - Módulo maintenance

Referência técnica do projeto [[ZenyHotelManager]]. Manutenção corretiva: ordem de serviço (OS) com estados, custos, anexos, aviso urgente e bloqueio da UH em OOO/OOS. Estado: M6 E07 concluída em 2026-11-19 na branch `roadmap/m6-operacao-fechamento`, fora da `main`; a abertura por checklist e o app offline vêm na E08. *Nota do curador:* a E08 (2026-11-19) trouxe a OS por checklist, a fonte e os comandos offline e as observações (seção "OS por checklist, offline e observações (M6 E08)"). Referências "SPEC §x", "ARCHITECTURE §x", "Hn" e "Dn" apontam para `docs/SPEC.md`, `docs/ARCHITECTURE.md` e o roadmap do M6 (seção "E07") e o plano `docs/superpowers/plans/2026-11-19-m6-operacao-fechamento-e07.md`.

As seções de "Módulo, schema, dependências e permissões" a "Notas do handoff para as próximas etapas" são o texto proposto pela captura da E07 (resumo do agente (escriba) a partir da seção "E07" e do handoff do roadmap e do plano da etapa; ele não conferiu o código nem os números do gate). O estado e o gate estão em [[ZenyHotelManager - Estado por marco]] ("M6 E07"). As notas do curador estão marcadas como tal.

---

## Módulo, schema, dependências e permissões

- Pacote `com.zeny.hotel.maintenance`, camada Operação, schema `maintenance` (migrações em `db/migration/maintenance/`, com `GRANT` ao papel da aplicação). `allowedDependencies`: `shared, hotel, rooms, staff, files, notifications`, subconjunto da linha da ARCHITECTURE §3.1 (a linha não mudou). Sem `checklists` (entra na E08) e sem `inventory` (só no M9); o `ModularityTest` confere a lista exata. *(Desde a E08 a lista inclui `checklists`: seção "OS por checklist, offline e observações (M6 E08)".)*
- Permissões, com código sem hífen (o `PermissionCode` não aceita hífen):
  - `maintenance.workorders.read` (escopos `ALL` e `OWN`);
  - `maintenance.workorders.request` (só `ALL`: abrir OS);
  - `maintenance.workorders.manage` (`ALL` e `OWN`: editar, atribuir, agir, custos, bloqueio).
- Modelos: Gerente e Manutenção recebem as três com `ALL` (U2: sem fila invisível; o técnico vê e assume as OS sem responsável); Governanta e Recepcionista recebem `request` e `read` com `ALL`. O `OWN` existe para roles criadas pelo administrador: dono da OS = quem abriu mais o usuário do colaborador responsável (pela `StaffApi`). Quem tem `manage` com `OWN` só age nas suas.
- Autorização vem antes de qualquer recusa que revele estado (`403` antes de `404`, `409` e `412`); no `OWN`, OS alheia dá `403`, não `404`.

## OS: campos, estados, API, custos, número e erros

- Número legível `OS-AAAA-NNNNNN` (ano da data operacional), pelo `DocumentNumberGenerator` com `DocumentNumberType("OS", "maintenance.work_order_number_seq")`.
- Campos: `id` (UUIDv7), `number`, local (`roomId` **ou** `areaId`, exatamente um), `category` (`ELECTRICAL`, `PLUMBING`, `AIR_CONDITIONING`, `FURNITURE`, `OTHER`), `priority` (`LOW`, `NORMAL`, `HIGH`, `URGENT`), `description` (1 a 2000), `origin` (`RECEPTION`, `HOUSEKEEPING`, `MAINTENANCE`, `CHECKLIST`), `assigneeEmployeeId` (anulável), `thirdPartyName` (texto livre até 200, anulável; fornecedor como entidade só no M9), `status`, `holdReason` (até 500, só em `ON_HOLD`), `laborCost`, `thirdPartyCost`, `partsCost` (`Money` de 0,00 a 99999,99, 2 casas; o custo de peças é valor informado até o M9), `openedBy`, `openedAt`, `dueAt`, `startedAt`, `closedAt`, `completionNotes` (até 2000), `cancellationReason` (até 500), `outOfOrderId` (anulável), `version`. `category`, `priority`, `origin` e `status` saem como `x-extensible-enum` (o M10 acrescenta a preventiva). O `POST` recusa `origin = CHECKLIST`, reservado à E08 (o valor já aparece no enum de entrada).
- Estados: `OPEN`, `IN_PROGRESS`, `ON_HOLD`, `DONE`, `CANCELLED` ("aguardando peça/terceiro" = `ON_HOLD` com motivo). Transições: `OPEN → IN_PROGRESS` (`start`), `IN_PROGRESS → ON_HOLD` (`hold`, motivo obrigatório), `ON_HOLD → IN_PROGRESS` (`resume`), `OPEN | IN_PROGRESS | ON_HOLD → DONE` (`complete`, notas e custos opcionais), `OPEN | IN_PROGRESS | ON_HOLD → CANCELLED` (`cancel`, motivo obrigatório). `DONE` e `CANCELLED` são finais: editar (inclusive custos) ou agir dá `409 WORK_ORDER_TRANSITION_NOT_ALLOWED` (U4). `startedAt` é gravado no primeiro `start` e `closedAt` no `complete`/`cancel`, pelo `Clock`.
- API em `/api/v1/work-orders`:
  - `POST` (`request`; `201` com `Location` e `ETag`; corpo só com local, categoria, prioridade, descrição, origem e prazo; responsável, terceiro e custos enviados no `POST` são ignorados, convenção do projeto para campo desconhecido);
  - `GET` com cursor e filtros `status`, `roomId`, `areaId`, `priority`, `assigneeEmployeeId` (`OWN` lista só as suas);
  - `GET /{id}`;
  - `PUT /{id}` (`manage`, `If-Match`, DTO próprio de substituição inteira, os três custos `required` e sem valor padrão; edita local, categoria, prioridade, descrição, responsável, terceiro, prazo e custos enquanto a OS não é final);
  - ações `POST /{id}/start`, `/hold`, `/resume`, `/complete`, `/cancel` (`manage`, `If-Match`).
  - Sem `DELETE`: a OS é cancelada, não apagada, e o papel da aplicação não tem `DELETE` na tabela.
- Erros: versão errada `412`; transição inválida `409 WORK_ORDER_TRANSITION_NOT_ALLOWED`; referência inexistente no corpo `400 …UNKNOWN_…` (por exemplo `UNKNOWN_EMPLOYEE`); existente mas inativa `422` (`WORK_ORDER_ASSIGNEE_INACTIVE`, `WORK_ORDER_LOCATION_INACTIVE`); custo negativo, com mais de 2 casas ou acima do teto `400 VALIDATION_FAILED` no campo; local com UH e área juntos ou nenhum `400`.

## Texto livre fora da trilha

`description`, `holdReason`, `completionNotes`, `cancellationReason` e `thirdPartyName` não vão à trilha `@Audited` (só o fato de terem mudado e os demais campos). A OS não guarda nome, documento nem contato de hóspede (RN-13); a descrição é texto livre do operador, e o KDoc e o contrato orientam a não pôr dado de hóspede.

## Anexos

- Duas finalidades comuns (não sensíveis): `maintenance.work-order-photo` (JPEG e PNG, reencode sem EXIF/GPS) e `maintenance.work-order-document` (PDF); até 10 MB cada. Upload exige `request`, download exige `read`.
- `POST /{id}/attachments` `{fileId}` vincula pela `FilesApi.attach`, com `request` na OS que o ator abriu e no arquivo que ele mesmo enviou, ou com `manage` no escopo dele; finalidade que não seja das duas dá `422 WORK_ORDER_ATTACHMENT_INVALID`; arquivo já vinculado a outra OS dá `409 FILE_ALREADY_ATTACHED`.
- `POST /{id}/attachments/{fileId}/detach` (`manage`) marca `detached_at`/`detached_by` na tabela `maintenance.work_order_attachment`, sem `DELETE`.
- Nenhum dos dois pede `If-Match` nem muda a versão ou o `ETag` da OS (o `ETag` não cobre a lista de anexos). OS final recusa vincular e desvincular. A resposta da OS lista os anexos vigentes (id e finalidade); o download é pela URL assinada do `files` (`GET /api/v1/files/{id}/download-url`).
- Limitação: no `files`, o `OWN` do download é "quem enviou", não o dono da OS (KDoc das finalidades).

## Aviso urgente

`notifications.urgent-work-order` ao criar uma OS `URGENT` ou ao editá-la de outra prioridade para `URGENT`; editar uma OS que já era urgente não reavisa. Vai a quem tem `maintenance.workorders.manage` (em qualquer escopo), menos o ator, e leva número, local e categoria, sem a descrição. Limitação: um `manage` com `OWN` pode receber aviso de OS que não abriu.

## Bloqueio da UH

`POST /{id}/room-block` `{kind: OUT_OF_ORDER|OUT_OF_SERVICE, startsOn, endsOn}` (`manage`, `If-Match`, cabeçalho `X-Approval-Token` para o OOO).

- **Step-up do OOO:** `authorization.requireOrApproval` com `SensitiveAction("maintenance.work-order.block-room", RoomsPermissions.OUT_OF_ORDER_MANAGE, resourceRef)`, em que o `resourceRef` é `maintenance.work-order:<id>/rooms.room:<roomId>`. A aprovação fica presa à OS **e à UH** (corrigido na revisão final, `a02d96e`; antes o recurso não incluía a UH). OOS exige `RoomsPermissions.OUT_OF_SERVICE_MANAGE`. Sem aprovação, `403 APPROVAL_REQUIRED`.
- **Abertura:** pela `RoomsApi.openOutOfOrder` com `returnStatus = DIRTY`, `reason = "OS <número>"` e `responsible` = nome do responsável, do terceiro ou "Manutenção" (cortado em 120 caracteres). Os erros do `rooms` passam como estão (`422 OUT_OF_ORDER_ROOM_OCCUPIED`, `422 OUT_OF_ORDER_PERIOD_IN_PAST`, `409 OUT_OF_ORDER_OVERLAP`). O `outOfOrderId` é gravado na OS. Período incoerente dá `400 OUT_OF_ORDER_PERIOD_INVALID` antes de qualquer autorização. Esse nome e o motivo vão para a trilha do `rooms`. O alerta de reserva alocada no período é do `reservations`, ao escutar `OutOfOrderChanged`; a OS não espera a realocação.
- **Recusas:** OS de área `422 WORK_ORDER_NOT_ROOM`; já com bloqueio vigente `409 WORK_ORDER_ROOM_ALREADY_BLOCKED`. Ordem: `400` do corpo, `403` sem `manage`, `404`, `412`, OS final / de área / já bloqueada, `403 APPROVAL_REQUIRED`, regras do `rooms`.
- **Concluir:** libera o período **sem step-up** (RF-MAN-03: o bloqueio já foi autorizado para essa OS), na mesma transação, pela `releaseOutOfOrder(id, RoomStatusSource.MANUAL)`, e a UH volta Suja. A origem do histórico da UH é `MANUAL` (U1); a proveniência está na trilha `maintenance.*`. Concluir sem bloqueio não mexe na UH. Período já liberado à mão no `rooms` não faz a conclusão falhar.
- **Cancelar:** com bloqueio vigente exige o step-up que o `rooms` exige para liberar: OOO `requireOrApproval` com `SensitiveAction("maintenance.work-order.cancel", OUT_OF_ORDER_MANAGE, resourceRef com a UH do período)`; OOS `require(OUT_OF_SERVICE_MANAGE)`. Sem bloqueio vigente, só `manage`.
- **Local travado:** o `PUT` não troca o local com bloqueio vigente: `409 WORK_ORDER_LOCATION_LOCKED`.
- **Período vigente:** bloqueio vigente = `outOfOrderId` presente e período não liberado (`releasedOn == null`). Um período que terminou sozinho continua "vigente" (trava o local e um novo bloqueio) até a OS concluir ou cancelar, quando a liberação só o encerra, sem mexer no status da UH. Prorrogar ou encurtar o período é no `rooms` (`PUT` do período).
- Ordem das recusas do `400` de texto acima do limite em `hold`, `complete` e `cancel` (sem bloqueio): sai depois do `412`/`409`.

## Testes

`WorkOrderTest` (domínio, transições válidas e inválidas), `WorkOrdersApiTest`, `WorkOrderPermissionsTest` (role própria com `OWN`), `WorkOrderAttachmentsTest`, `WorkOrderUrgentNoticeTest`, `WorkOrderRoomBlockTest`, e os de ataque do testador: `WorkOrderStageAttackTest` (7), `WorkOrderNoChangeAttackTest` (4) e `WorkOrderConcurrencyAttackTest` (4: duas ações com o mesmo `If-Match`, conclusão contra liberação manual e dois bloqueios). Também `ModularityTest` (teste `maintenance depends only on shared, hotel, rooms, staff, files, notifications`), `DatabaseRolesTest` (tabelas sem `DELETE`, inclusive a de anexos) e `AuthorizationTest` (lista exata do Gerente).

## Decisões da E07

Tomadas pelo orquestrador pela opção recomendada, revisáveis pelo usuário (do handoff da E07; sem confirmação do usuário):

- **U1:** a OS libera o OOO com origem `MANUAL` no histórico da UH, para não mudar o enum publicado `RoomStatusSource` nem a restrição do banco.
- **U2:** o modelo Manutenção tem `read` e `manage` com `ALL`, sem fila invisível; o `OWN` fica para roles do administrador.
- **U3:** concluir libera o OOO sem step-up; cancelar com bloqueio vigente pede o step-up do `rooms`. **Ressalva do handoff:** quem tem `manage` pode concluir em vez de cancelar e liberar o OOO sem aprovação; o usuário confirma se a aprovação no cancelamento protege o que ele espera.
- **U4:** a OS final não aceita mudança de custo.
- Códigos de permissão sem hífen (`maintenance.workorders.*`), por limite do `PermissionCode`.

## Notas do handoff para as próximas etapas

- E08: o `origin = CHECKLIST` já está no enum de entrada e é recusado no `POST`; a OS por checklist entra pela E08.
- Dado pessoal: o nome do responsável e o motivo "OS <número>" vão para a trilha do `rooms`.
- Avisar o front desktop: módulo novo `/api/v1/work-orders`, e o cabeçalho `X-Approval-Token` passa a valer em `room-block` (OOO) e `cancel` (quando há bloqueio OOO vigente).

*Nota do curador (conferência por `git` em 2026-11-27, só leitura, no fechamento `2c00844` e no merge `6f8d386`):* no `2c00844`, `MaintenanceModule.kt` tem `allowedDependencies = ["shared", "hotel", "rooms", "staff", "files", "notifications"]` e as migrações da etapa são `V2026_11_19_1800__create_work_order.sql`, `V2026_11_19_1801__grant_maintenance_to_app_role.sql` e `V2026_11_19_1810__create_work_order_attachment.sql` (a captura não as nomeia); `MaintenanceAudit.kt` declara as ações `maintenance.work-order.block-room` e `maintenance.work-order.cancel`. No `6f8d386`: as três permissões em `MaintenancePermissions.kt`, as duas finalidades em `MaintenanceFilePurposes.kt`, `DocumentNumberType("OS", "maintenance.work_order_number_seq")` em `WorkOrdersService.kt:714`, `notifications.urgent-work-order` em `NotificationTypes.kt`, os códigos `WORK_ORDER_*` citados e os testes citados (nomes de arquivo). Corpo dos casos de uso, ordem das recusas e números do gate não conferidos.

## OS por checklist, offline e observações (M6 E08)

Origem: [[2026-11-19 - ZenyHotelManager - atualização m6-operacao-fechamento E08 - 5197dad3]] (item 1; resumo do agente a partir do handoff da E08 no roadmap e da ARCHITECTURE §6.2 e §9; ele não conferiu o código-fonte). **Complementa** as seções acima (a captura não repete o conteúdo da E07). Decisões D1 a D5 em "Decisões da E08", abaixo; estado em [[ZenyHotelManager - Estado por marco]] ("M6 E08"). Local da execução e descrição da ocorrência em [[ZenyHotelManager - Módulo checklists]]; fonte e comandos também em [[ZenyHotelManager - Sincronização offline]].

**OS por checklist (ouvinte `MaintenanceChecklistListener`)**
- Aresta `maintenance` -> `checklists` (já na ARCHITECTURE §3.1; o `ModularityTest` confere a lista exata).
- Cada ação `OPEN_OCCURRENCE` de tipo `MAINTENANCE` de um `ChecklistCompleted`, com local existente e ativo (conferido pela `RoomsApi`), abre uma OS: `origin = CHECKLIST`, `priority = NORMAL`, categoria mapeada ou `OTHER`, `openedBy` = executor.
- Descrição = rótulo do item, categoria e nota, até 2000 caracteres, montada por `ChecklistTriggeredAction.describe` (mesma regra dos achados e danos da E06).
- Vínculo à execução real e ao item, mais `checklist_reference_execution_id` (`duplicateOf ?: executionId`) com índice único (migração `V2026_11_19_1910`). Idempotência: reprocessar não duplica; uma execução à parte (`duplicateOf`) usa a referência da original.
- Trava consultiva por chave (referência + item) contra entregas simultâneas do `ChecklistCompleted`. Ordem das travas segue a ordem das ações (ordenar por `itemKey` eliminaria um deadlock improvável entre original e cópia; menor aceito).
- Local inexistente, desativado ou ausente: ignorado, com log só de ids.
- Decisão D2: o mesmo defeito marcado em dias diferentes abre uma OS por execução.
- `origin = CHECKLIST` forjado no `POST` continua recusado (a OS por checklist só nasce pelo ouvinte).

**Fonte offline `maintenance-work-orders`**
- Exige `maintenance.workorders.manage`; com `OWN`, só as OS que o técnico abriu ou de que é responsável.
- Leva só OS não finais, com: número, local (ids, número da UH e nome da área, que podem ficar defasados após renomear), categoria, prioridade, status, **descrição**, responsável e prazo. Não leva motivo da espera, observações, notas, terceiro nem custos.
- Posição de mudança por gatilho (`V2026_11_19_1911`). *Tombstone* na OS final e na troca de responsável (`leftScopeOf`: manda ao anterior, salvo se ele abriu a OS).

**Comandos offline**
- `maintenance.open-work-order` (`commandId` = id da OS), `start-work-order`, `hold-work-order`, `resume-work-order`, `complete-work-order` (libera o bloqueio da UH como o online) e `add-work-order-note` (`commandId` = id da observação).
- Passam pelos casos de uso online; instante = `max(occurredAt corrigido, updatedAt)`; trilha com sufixo `-offline`.
- Recusa vira `REJECTED` com o código do online. O offline não abre bloqueio nem cancela (exigem step-up online): `cancel` e `block-room` offline dão `UNKNOWN_COMMAND_TYPE`.

**Observações da OS**
- `POST /api/v1/work-orders/{id}/notes` (`manage`, ou `request` na OS que o usuário abriu; texto de 1 a 1000).
- Tabela `maintenance.work_order_note` só de inserção (`V2026_11_19_1920` e `1921`), listada na resposta da OS no campo `notes`. O texto fica fora da trilha de auditoria.
- Código novo `409 WORK_ORDER_ID_IN_USE` (id de OS ou de observação já usado).

**Testes** (nomes citados no handoff): `WorkOrderChecklistListenerTest`, `MaintenanceOfflineTest`, `MaintenanceOfflineFeedTest` (conjunto exato de chaves do feed, com valores e sem notas); o testador cobriu descrição por code points, local offline e da cópia, evento antigo, observação offline com `WORK_ORDER_ID_IN_USE` real, origem `CHECKLIST` forjada e ponta a ponta da avulsa forjada. Testes que baixam `/api/v1/sync/changes` chamam antes `InventoryListenersQuiescence.await(jdbc)`.

**Menores aceitos** (para o `arquiteto`/manutenção): `loadLockedForNote` também serve aos anexos (nome); o `201` da observação aponta para a OS; observações sem limite por OS na listagem; N+1 de `rooms.room`/`area` por linha no feed (30 UHs); oráculo de existência de OS por `WORK_ORDER_ID_IN_USE` a quem tem só `request` (UUIDv7). Payload fora do formato: o protocolo do `shared` devolve `REJECTED` e não o guarda (desenho do M2).

**Decisões da E08** (tomadas pelo orquestrador pela opção recomendada, sob autorização do usuário (2026-11-19), revisáveis):

- **D1 (arquitetura):** o `checklists` guarda e publica o local da execução, informado pelo dono do sujeito; assim o `maintenance` não depende do `housekeeping`. Validada pela revisão de arquitetura como a melhor alternativa. Descartadas: aresta `maintenance -> housekeeping`, porta `ChecklistSubjectLocator`, só rotinas.
- **D2:** o mesmo defeito em dias diferentes abre uma OS por execução.
- **D3:** observações também online (`POST /notes`), além do comando offline.
- **D4:** a descrição da OS vai ao feed do técnico como exceção à regra de texto livre; na OS de checklist inclui a nota da camareira (com o aviso RN-13 no campo).
- **D5:** comando offline recusado vira `REJECTED` sem registro de conflito; notas e custos offline se perdem.

**Avisar o front desktop:** `notes` na resposta da OS; `POST /api/v1/work-orders/{id}/notes`; código novo `409 WORK_ORDER_ID_IN_USE`; a fonte `maintenance-work-orders` e os comandos offline `maintenance.*` novos.

*Nota do curador (conferência por `git` em 2026-11-27, só leitura, no fechamento `75bb5d8`):* `MaintenanceModule.kt` tem `allowedDependencies = ["shared", "hotel", "rooms", "staff", "checklists", "files", "notifications"]`; `MaintenanceOffline.kt` declara a fonte `maintenance-work-orders` (com `MaintenancePermissions.MANAGE`) e os seis comandos com os nomes completos `maintenance.open-work-order`, `maintenance.start-work-order`, `maintenance.hold-work-order`, `maintenance.resume-work-order`, `maintenance.complete-work-order` e `maintenance.add-work-order-note` (o que confirma a forma que a captura dava como inferência); existem `application/MaintenanceChecklistListener.kt`, `@PostMapping("/{id}/notes")` em `WorkOrdersController.kt`, as migrações `V2026_11_19_1910`, `1911`, `1920` e `1921` e `testsupport/InventoryListenersQuiescence.kt`. Corpo do ouvinte, travas e testes não conferidos.

---

## Proveniência

- 2026-11-27 — [[2026-11-19 - ZenyHotelManager - atualização m6-operacao-fechamento E07 - 6f2fe13e]] (capture_id: 6f2fe13e-8f13-477e-8a2f-e3a43ae2f8d2): nota criada com o módulo `maintenance` da M6 E07 (item 1 da captura: dependências, permissões, OS, API, erros, texto livre, anexos, aviso urgente, bloqueio da UH, testes) e as decisões U1 a U4, o aviso ao front e as notas do handoff; nota do curador com a conferência por `git`.
- 2026-11-27 — [[2026-11-19 - ZenyHotelManager - atualização m6-operacao-fechamento E08 - 5197dad3]] (capture_id: 5197dad3-f433-46cd-b53c-9d4ad5c52ed1): OS por checklist (`MaintenanceChecklistListener`), fonte `maintenance-work-orders`, comandos offline, observações, testes, menores, decisões D1 a D5 e aviso ao front (itens 1, 6 e 7 da captura), na seção nova "OS por checklist, offline e observações (M6 E08)"; marcas do curador na linha de estado e nas dependências; nota do curador com a conferência por `git`.
