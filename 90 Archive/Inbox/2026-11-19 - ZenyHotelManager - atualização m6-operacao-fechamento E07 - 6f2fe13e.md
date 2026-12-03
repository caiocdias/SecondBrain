---
type: capture
status: archived
created: 2026-11-19
capture_id: 6f2fe13e-8f13-477e-8a2f-e3a43ae2f8d2
projects:
  - "[[ZenyHotelManager]]"
---
# ZenyHotelManager - atualização m6-operacao-fechamento E07

## Conteúdo capturado

Resumo do agente (escriba), feito a partir da seção "E07" e do handoff do roadmap e do plano da etapa, citados em "Origem". Não conferi o código nem os números do gate; o que segue é o que o handoff afirma. A E07 (ordens de serviço corretivas e OOO/OOS do M6) está `#concluida` na branch `roadmap/m6-operacao-fechamento`, ainda sem merge na `main`.

Notas afetadas: (1) NOVA `ZenyHotelManager - Módulo maintenance`; (2) `ZenyHotelManager - Módulo rooms` (complementa); (3) `ZenyHotelManager - Estado por marco` (substitui o texto do estado do M6); (4) hub `ZenyHotelManager` (substitui a linha de Estado e acrescenta o link da nota nova no índice).

---

### 1. Nota NOVA: `ZenyHotelManager - Módulo maintenance` (proposta de texto)

Referência técnica do projeto [[ZenyHotelManager]]. Manutenção corretiva: ordem de serviço (OS) com estados, custos, anexos, aviso urgente e bloqueio da UH em OOO/OOS. Estado: M6 E07 concluída em 2026-11-19 na branch `roadmap/m6-operacao-fechamento`, fora da `main`; a abertura por checklist e o app offline vêm na E08. Referências "SPEC §x", "ARCHITECTURE §x", "Hn" e "Dn" apontam para `docs/SPEC.md`, `docs/ARCHITECTURE.md` e o roadmap do M6 (seção "E07") e o plano `docs/superpowers/plans/2026-11-19-m6-operacao-fechamento-e07.md`.

#### Módulo, schema, dependências e permissões

- Pacote `com.zeny.hotel.maintenance`, camada Operação, schema `maintenance` (migrações em `db/migration/maintenance/`, com `GRANT` ao papel da aplicação). `allowedDependencies`: `shared, hotel, rooms, staff, files, notifications`, subconjunto da linha da ARCHITECTURE §3.1 (a linha não mudou). Sem `checklists` (entra na E08) e sem `inventory` (só no M9); o `ModularityTest` confere a lista exata.
- Permissões, com código sem hífen (o `PermissionCode` não aceita hífen):
  - `maintenance.workorders.read` (escopos `ALL` e `OWN`);
  - `maintenance.workorders.request` (só `ALL`: abrir OS);
  - `maintenance.workorders.manage` (`ALL` e `OWN`: editar, atribuir, agir, custos, bloqueio).
- Modelos: Gerente e Manutenção recebem as três com `ALL` (U2: sem fila invisível; o técnico vê e assume as OS sem responsável); Governanta e Recepcionista recebem `request` e `read` com `ALL`. O `OWN` existe para roles criadas pelo administrador: dono da OS = quem abriu mais o usuário do colaborador responsável (pela `StaffApi`). Quem tem `manage` com `OWN` só age nas suas.
- Autorização vem antes de qualquer recusa que revele estado (`403` antes de `404`, `409` e `412`); no `OWN`, OS alheia dá `403`, não `404`.

#### OS: campos, estados, API, custos, número e erros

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

#### Texto livre fora da trilha

`description`, `holdReason`, `completionNotes`, `cancellationReason` e `thirdPartyName` não vão à trilha `@Audited` (só o fato de terem mudado e os demais campos). A OS não guarda nome, documento nem contato de hóspede (RN-13); a descrição é texto livre do operador, e o KDoc e o contrato orientam a não pôr dado de hóspede.

#### Anexos

- Duas finalidades comuns (não sensíveis): `maintenance.work-order-photo` (JPEG e PNG, reencode sem EXIF/GPS) e `maintenance.work-order-document` (PDF); até 10 MB cada. Upload exige `request`, download exige `read`.
- `POST /{id}/attachments` `{fileId}` vincula pela `FilesApi.attach`, com `request` na OS que o ator abriu e no arquivo que ele mesmo enviou, ou com `manage` no escopo dele; finalidade que não seja das duas dá `422 WORK_ORDER_ATTACHMENT_INVALID`; arquivo já vinculado a outra OS dá `409 FILE_ALREADY_ATTACHED`.
- `POST /{id}/attachments/{fileId}/detach` (`manage`) marca `detached_at`/`detached_by` na tabela `maintenance.work_order_attachment`, sem `DELETE`.
- Nenhum dos dois pede `If-Match` nem muda a versão ou o `ETag` da OS (o `ETag` não cobre a lista de anexos). OS final recusa vincular e desvincular. A resposta da OS lista os anexos vigentes (id e finalidade); o download é pela URL assinada do `files` (`GET /api/v1/files/{id}/download-url`).
- Limitação: no `files`, o `OWN` do download é "quem enviou", não o dono da OS (KDoc das finalidades).

#### Aviso urgente

`notifications.urgent-work-order` ao criar uma OS `URGENT` ou ao editá-la de outra prioridade para `URGENT`; editar uma OS que já era urgente não reavisa. Vai a quem tem `maintenance.workorders.manage` (em qualquer escopo), menos o ator, e leva número, local e categoria, sem a descrição. Limitação: um `manage` com `OWN` pode receber aviso de OS que não abriu.

#### Bloqueio da UH

`POST /{id}/room-block` `{kind: OUT_OF_ORDER|OUT_OF_SERVICE, startsOn, endsOn}` (`manage`, `If-Match`, cabeçalho `X-Approval-Token` para o OOO).

- **Step-up do OOO:** `authorization.requireOrApproval` com `SensitiveAction("maintenance.work-order.block-room", RoomsPermissions.OUT_OF_ORDER_MANAGE, resourceRef)`, em que o `resourceRef` é `maintenance.work-order:<id>/rooms.room:<roomId>`. A aprovação fica presa à OS **e à UH** (corrigido na revisão final, `a02d96e`; antes o recurso não incluía a UH). OOS exige `RoomsPermissions.OUT_OF_SERVICE_MANAGE`. Sem aprovação, `403 APPROVAL_REQUIRED`.
- **Abertura:** pela `RoomsApi.openOutOfOrder` com `returnStatus = DIRTY`, `reason = "OS <número>"` e `responsible` = nome do responsável, do terceiro ou "Manutenção" (cortado em 120 caracteres). Os erros do `rooms` passam como estão (`422 OUT_OF_ORDER_ROOM_OCCUPIED`, `422 OUT_OF_ORDER_PERIOD_IN_PAST`, `409 OUT_OF_ORDER_OVERLAP`). O `outOfOrderId` é gravado na OS. Período incoerente dá `400 OUT_OF_ORDER_PERIOD_INVALID` antes de qualquer autorização. Esse nome e o motivo vão para a trilha do `rooms`. O alerta de reserva alocada no período é do `reservations`, ao escutar `OutOfOrderChanged`; a OS não espera a realocação.
- **Recusas:** OS de área `422 WORK_ORDER_NOT_ROOM`; já com bloqueio vigente `409 WORK_ORDER_ROOM_ALREADY_BLOCKED`. Ordem: `400` do corpo, `403` sem `manage`, `404`, `412`, OS final / de área / já bloqueada, `403 APPROVAL_REQUIRED`, regras do `rooms`.
- **Concluir:** libera o período **sem step-up** (RF-MAN-03: o bloqueio já foi autorizado para essa OS), na mesma transação, pela `releaseOutOfOrder(id, RoomStatusSource.MANUAL)`, e a UH volta Suja. A origem do histórico da UH é `MANUAL` (U1); a proveniência está na trilha `maintenance.*`. Concluir sem bloqueio não mexe na UH. Período já liberado à mão no `rooms` não faz a conclusão falhar.
- **Cancelar:** com bloqueio vigente exige o step-up que o `rooms` exige para liberar: OOO `requireOrApproval` com `SensitiveAction("maintenance.work-order.cancel", OUT_OF_ORDER_MANAGE, resourceRef com a UH do período)`; OOS `require(OUT_OF_SERVICE_MANAGE)`. Sem bloqueio vigente, só `manage`.
- **Local travado:** o `PUT` não troca o local com bloqueio vigente: `409 WORK_ORDER_LOCATION_LOCKED`.
- **Período vigente:** bloqueio vigente = `outOfOrderId` presente e período não liberado (`releasedOn == null`). Um período que terminou sozinho continua "vigente" (trava o local e um novo bloqueio) até a OS concluir ou cancelar, quando a liberação só o encerra, sem mexer no status da UH. Prorrogar ou encurtar o período é no `rooms` (`PUT` do período).
- Ordem das recusas do `400` de texto acima do limite em `hold`, `complete` e `cancel` (sem bloqueio): sai depois do `412`/`409`.

#### Testes

`WorkOrderTest` (domínio, transições válidas e inválidas), `WorkOrdersApiTest`, `WorkOrderPermissionsTest` (role própria com `OWN`), `WorkOrderAttachmentsTest`, `WorkOrderUrgentNoticeTest`, `WorkOrderRoomBlockTest`, e os de ataque do testador: `WorkOrderStageAttackTest` (7), `WorkOrderNoChangeAttackTest` (4) e `WorkOrderConcurrencyAttackTest` (4: duas ações com o mesmo `If-Match`, conclusão contra liberação manual e dois bloqueios). Também `ModularityTest` (teste `maintenance depends only on shared, hotel, rooms, staff, files, notifications`), `DatabaseRolesTest` (tabelas sem `DELETE`, inclusive a de anexos) e `AuthorizationTest` (lista exata do Gerente).

---

### 2. Nota `ZenyHotelManager - Módulo rooms` (complementa)

Acrescentar, em OOO/OOS:

- A OS de manutenção ([[ZenyHotelManager - Módulo maintenance]], nota proposta acima) abre o período pela `RoomsApi.openOutOfOrder` e o libera ao concluir ou cancelar pela `releaseOutOfOrder(id, RoomStatusSource.MANUAL)`. Decisão U1: o enum publicado `RoomStatusSource` e a restrição do banco não mudam (precedentes M4 H6 e M5 H13); a proveniência fica na trilha `maintenance.*`. O `rooms` não mudou na E07.
- Dívida (para o `arquiteto`): o `rooms` responde `412 PRECONDITION_FAILED` quando perde a corrida otimista no período (por exemplo, liberação manual contra conclusão da OS). A convenção da E21 seria `409 CONCURRENT_UPDATE`. A E07 aceitou o `412` nos testes de corrida.

### 3. Nota `ZenyHotelManager - Estado por marco` (substitui o estado do M6)

M6: **E22 e E07 `#concluida` na branch** `roadmap/m6-operacao-fechamento`, sem merge na `main`. Total: 18 de 23 etapas concluídas. Pendentes: E08, E09, E23, E13 e E12. A E07 fechou em `1d47a14` (plano com 3 fatias, revisão de arquitetura aprovada na rodada 2, revisão final com re-revisões aprovadas, `./gradlew build` em `1d47a14` com 4702 testes e 0 falhas, `check-api-breaking.sh` sem `ERR`, `osv-scanner` sem Critical/High, lockfiles sem mudança).

### 4. Hub `ZenyHotelManager` (substitui a linha de Estado e acrescenta ao índice)

- Estado: M6 com E22 e E07 `#concluida` só na branch do M6, sem merge; 18 de 23 etapas concluídas; pendentes E08, E09, E23, E13 e E12.
- Em "Notas do projeto", módulos, incluir: `[[ZenyHotelManager - Módulo maintenance]]`: manutenção corretiva: OS, estados, custos, anexos, aviso urgente e bloqueio da UH em OOO/OOS (M6 E07). Leia antes da E08.

---

### Decisões tomadas pelo orquestrador pela opção recomendada, revisáveis pelo usuário

Decisão (do handoff da E07; sem confirmação do usuário):

- **U1:** a OS libera o OOO com origem `MANUAL` no histórico da UH, para não mudar o enum publicado `RoomStatusSource` nem a restrição do banco.
- **U2:** o modelo Manutenção tem `read` e `manage` com `ALL`, sem fila invisível; o `OWN` fica para roles do administrador.
- **U3:** concluir libera o OOO sem step-up; cancelar com bloqueio vigente pede o step-up do `rooms`. **Ressalva do handoff:** quem tem `manage` pode concluir em vez de cancelar e liberar o OOO sem aprovação; o usuário confirma se a aprovação no cancelamento protege o que ele espera.
- **U4:** a OS final não aceita mudança de custo.
- Códigos de permissão sem hífen (`maintenance.workorders.*`), por limite do `PermissionCode`.

### Aviso ao front desktop

Módulo novo `/api/v1/work-orders`, e o cabeçalho `X-Approval-Token` passa a valer em `room-block` (OOO) e `cancel` (quando há bloqueio OOO vigente).

### Outras notas do handoff para as próximas etapas

- E08: o `origin = CHECKLIST` já está no enum de entrada e é recusado no `POST`; a OS por checklist entra pela E08.
- Dado pessoal: o nome do responsável e o motivo "OS <número>" vão para a trilha do `rooms`.

## Contexto

Fechamento da etapa E07 do roadmap do M6 (operação diária e fechamento) do ZenyHotelManager. Esta captura segue a regra do `CLAUDE.md` do projeto: o orquestrador publica o texto novo ou alterado das notas afetadas e o curador consolida na Inbox.

## Origem

- Projeto: ZenyHotelManager, repositório `/home/caio/repos/ZenyHotelManager`, worktree `/home/caio/repos/ZenyHotelManager/.worktrees/m6-operacao-fechamento`, branch `roadmap/m6-operacao-fechamento`, commit `85ccf6b`.
- Roadmap: `docs/roadmaps/roadmap-m6-operacao-fechamento.md`, seção "E07" e "Evidências e handoff".
- Plano: `docs/superpowers/plans/2026-11-19-m6-operacao-fechamento-e07.md`.
- Data: 2026-11-19.

## Limitações e incertezas

- Não conferi o código, os testes nem os números do gate; tudo vem do handoff e do plano.
- A lista "pendentes E08, E09, E23, E13 e E12" é a do pedido. No arquivo do roadmap do worktree (com alteração ainda não commitada), a E08 aparece `#em-andamento`; o curador deve conferir ao integrar o Estado.
- A tabela de campos e o formato do corpo seguem o plano (D2, D4); o handoff pode ter ajustado detalhes que não listou.
- As referências ao código e ao roadmap dependem de a branch ser preservada (ainda sem merge na `main`).
- Não houve captura equivalente da E07 em `00 Inbox/` nem em `90 Archive/Inbox/` (busca por nome na Inbox; o Archive não foi listado).

## Possíveis conexões

[[ZenyHotelManager]], [[ZenyHotelManager - Estado por marco]], [[ZenyHotelManager - Módulo rooms]], [[ZenyHotelManager - Módulo housekeeping]], [[ZenyHotelManager - Módulo files]], [[ZenyHotelManager - Módulo notifications]], [[ZenyHotelManager - Segurança, autenticação e autorização]], [[ZenyHotelManager - Convenções de API]], [[ZenyHotelManager - Auditoria]].
