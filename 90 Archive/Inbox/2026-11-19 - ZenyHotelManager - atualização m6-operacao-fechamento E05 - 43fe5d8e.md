---
type: capture
status: archived
created: 2026-11-19
capture_id: 43fe5d8e-211c-42fa-86ba-ac59160bb200
---
# ZenyHotelManager - atualização m6-operacao-fechamento E05 (inspeção e liberação da UH)

## Contexto

Fechamento da E05 do M6 ("Inspeção e liberação da UH", RF-GOV-06 e RF-GOV-07), executada pelo orquestrador na branch `roadmap/m6-operacao-fechamento` do repositório `/home/caio/repos/ZenyHotelManager`.

- Commits `a0f5f5d` (início) a `7715d3d`. Não integrados na `main`; o merge vem no fim do lote.
- Complementa as capturas pendentes do M6; esta vale sobre elas no que tratar do mesmo assunto, em especial [[2026-11-19 - ZenyHotelManager - atualização m6-operacao-fechamento E04 - 44c67e4e]] (máquina de estados da tarefa, ordem de trava, `markCleanIfDirty`, tarefa `AWAITING_INSPECTION` cuja UH perdeu a pendência) e [[2026-11-19 - ZenyHotelManager - atualização m6-operacao-fechamento E19 - a4e860e6]] (padrão offline D7, feed `housekeeping-tasks`, alertas de versão do checklist do aparelho, correção do `answeredAt`).
- Natureza do texto: resumo do escriba do handoff da etapa (`.superpowers/lote-m6/e05-handoff.md` na worktree) e das seções "Decisões do plano" (D1 a D7) e "Revisão de arquitetura" do plano `docs/superpowers/plans/2026-11-19-m6-operacao-fechamento-e05.md`, mais o pedido do orquestrador. As decisões para o usuário (a) a (g) foram tomadas pela opção recomendada, são revisáveis e ainda não foram confirmadas.
- Plano com 3 fatias. Revisão de arquitetura (`revisor-arquitetura`, opus) aprovada com notas na rodada 1; a rodada 0 bloqueou por 7 Importantes (código de permissão do `frontdesk` citado como texto; inspeção offline sem fonte e itens reprovados fora do feed; ciclo da `Inspection` indefinido; rota e código da voluntária; gatilho do aviso de UH liberada; `housekeeping.task` nas transições; testes sem nome).

## Conteúdo capturado

### 1. [[ZenyHotelManager - Módulo housekeeping]]: complementa (nova seção "Inspeção e liberação da UH (M6 E05)")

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

**Comandos offline e fonte** (D7): ver nota "Sincronização offline" abaixo; pelo mesmo caso de uso `HousekeepingInspections`, no padrão D7 da E19. Handlers `@Audited`; testes `HousekeepingInspectionOfflineTest` e `HousekeepingInspectionFeedTest`.

**Decisões para o usuário** (pela opção recomendada, revisáveis):
- (a) D5: o aviso de UH liberada vai a quem tem `housekeeping.tasks.read`, e não só à recepção pela permissão de check-in do `frontdesk`; o roadmap proíbe `housekeeping` -> `frontdesk` e mudar isso seria decisão de fronteira de módulo.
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

### 2. [[ZenyHotelManager - Módulo rooms]]: complementa

Quatro operações condicionais novas na `RoomsApi`, todas decididas **com a linha da UH travada** e devolvendo `RoomStatusOutcome` com o status antes e depois (incluindo `readyForCheckIn`, RN-05); mudam a UH só quando a condição vale, senão a deixam como está:
- `markInspectedIfPending`: UH Limpa com inspeção pendente -> Inspecionada.
- `rejectInspectionIfPending`: reprovação da inspeção pendente -> UH Suja.
- `markInspectedIfClean`: UH Limpa **sem** pendência -> Inspecionada (voluntária; com pendência o `housekeeping` recusa com `HOUSEKEEPING_INSPECTION_USE_TASK`).
- `markCleanIfDirtyWithStatus`: variante da `markCleanIfDirty` da E04 que devolve antes e depois; a assinatura atual da `markCleanIfDirty` ficou intacta (para não quebrar o `RoomsApiHousekeepingOperationsTest`) e a conclusão da E04 passou a usar a variante.
Teste: `RoomsApiInspectionOperationsTest`. A prontidão (RN-05) continua do `rooms`; o evento/mensagem de status é o `rooms.room-status` já existente (nada novo no `rooms` para o SSE).

### 3. [[ZenyHotelManager - Módulo notifications]]: complementa (catálogo de tipos)

Os tipos `room-released` (RF-NOT-01) e `inspection-rejected`, que já constavam do catálogo sem emissor, passam a ser emitidos pelo `housekeeping`:
- `room-released`: destinatários por permissão `housekeeping.tasks.read`, menos quem agiu; só na passagem não pronta -> pronta.
- `inspection-rejected`: a camareira atribuída (por usuário, via `StaffApi`), com a UH e a contagem de itens.
Ambos sem dado de hóspede. Nesta etapa nenhum tipo novo foi criado no catálogo (`NotificationsApiTest`, que fixa a lista exata, não mudou por isso, segundo o handoff, que não o cita).

### 4. [[ZenyHotelManager - Sincronização offline]]: complementa (segue o padrão "housekeeping (D7)" da E19)

- Comandos novos: `housekeeping.start-inspection` (o `commandId` vira o id da inspeção; leva `checklistVersionId` do aparelho com os alertas da E19), `housekeeping.complete-inspection` e `housekeeping.inspect-room` (voluntária). Só `ALL`, sem caminho de conflito de posse. Inspeção offline de tarefa já inspecionada online: `REJECTED` com o código de transição, sem segunda inspeção. `CLOCK_SKEW_EXCEEDED` e `max(instante, última transição)` como na E19.
- Fonte nova `housekeeping-inspections`: permissão `housekeeping.inspections.perform`, `ALL`, com as tarefas `AWAITING_INSPECTION` (id, `version`, UH, área, tipo, data, `checklistExecutionId` da limpeza); deixou de aguardar, *tombstone* derivado. Sem `notes` nem dado de hóspede.
- O item da fonte `housekeeping-tasks` passa a levar `rejectedItems` e `inspectionChecklistVersionId`.
- ARCHITECTURE §6.2, §9 e §10 registram os comandos, a fonte e as transições na branch.

### 5. [[ZenyHotelManager - Estado por marco]] (subseção nova "M6 E05"): substitui o estado da E05

- M6 E05 `#concluida` em 2026-11-19, só na branch `roadmap/m6-operacao-fechamento` (commits `a0f5f5d`..`7715d3d`), sem merge na `main` (como E01 a E04, E18, E19, E20 e E21). Substitui a frase "A E05 está `#em-andamento` na branch" da captura da E19.
- Gate: `./gradlew build` em `7715d3d`: BUILD SUCCESSFUL, 4547 testes, 0 falhas (16m22s). `check_test_integrity.py --base dab21ad`: sem apontamentos. `check-api-breaking.sh`: nenhuma mudança `ERR`. `osv-scanner` (426 + 74 pacotes): 0 Critical, 0 High, 2 Medium e 3 Low, os mesmos de antes; lockfiles sem mudança.
- Revisão final (`revisor-seguranca`, opus, `dab21ad..12ebdf1`): aprovado com ressalvas, 0 Crítico e 0 Importante, 5 Menores; M1, M3, M4 e a recomendação do teste de UH em OOO corrigidos na rodada final (`20327b2`, `7715d3d`); M2 e M5 ficam como notas. Re-revisão `12ebdf1..7715d3d` limpa ("Ready to merge: Yes"), com 2 Menores de força de teste.
- Cada fatia passou por desenvolvedor, verificação mecânica e `revisor-seguranca`: Task 1 sem Importante; Task 2 com 1 Importante (UH desconhecida na voluntária sem o código `..._UNKNOWN_...`, H16); Task 3 com 1 Importante (`answeredAt` duplicado entre os handlers); corrigidos nas rodadas.
- Commits: Task 1 `a606944`, `d826adb` (desenvolvedor) e `f4887b6` (testador, listas exatas); Task 2 `ccfaad6`, `9b8c502` e rodada 1 `1d34f94`; Task 3 `f7701d1`, `ce8388e` e rodada 1 `12ebdf1`; rodada final `20327b2`; testador da etapa `5f90891` (`HousekeepingInspectionAttackTest`, 9; `HousekeepingInspectionCheckoutRaceTest`, 1) e `7715d3d` (aprovação em UH em OOO sem aviso), só `src/test`, sem defeito de produção.
- Testes por critério: `HousekeepingInspectionApiTest` (aprovação), `HousekeepingInspectionPermissionsTest`, `HousekeepingInspectionRejectionApiTest`, `HousekeepingRoomInspectionApiTest`, `HousekeepingRoomReleasedTest` (inclui SSE `rooms.room-status`), `RoomsApiInspectionOperationsTest`, `HousekeepingInspectionOfflineTest`, `HousekeepingInspectionFeedTest`, mais os do testador acima.

### 6. Hub [[ZenyHotelManager]] ("Estado" e "Próximos passos"): acrescenta

- Estado: M6 E05 `#concluida` só na branch (ver item 5).
- Avisar o app da camareira e o do inspetor: comandos `housekeeping.start-inspection`, `complete-inspection` e `inspect-room`; fonte `housekeeping-inspections`; `rejectedItems` e `inspectionChecklistVersionId` no feed `housekeeping-tasks`; rotas online `/housekeeping-tasks/{id}/inspection/start|complete` e `POST /api/v1/room-inspections`.
- Pauta do `arquiteto`: acrescentar as notas da E05 (item 1) à da E04 e da E19.

## Origem

- Projeto: ZenyHotelManager, `/home/caio/repos/ZenyHotelManager`, worktree `/home/caio/repos/ZenyHotelManager/.worktrees/m6-operacao-fechamento`, branch `roadmap/m6-operacao-fechamento`, commits `a0f5f5d`..`7715d3d`.
- Arquivos: `.superpowers/lote-m6/e05-handoff.md` (handoff da etapa) e `docs/superpowers/plans/2026-11-19-m6-operacao-fechamento-e05.md` (seções "Decisões do plano" e "Revisão de arquitetura"); ARCHITECTURE §6.2, §9 e §10, conforme citado pelo handoff.
- Pedido do orquestrador do lote, por subagente `brain-escriba`, em 2026-11-19.

## Por que registrar

A E05 fecha o ciclo da tarefa de governança (limpeza -> inspeção -> UH pronta), introduz as operações condicionais com status antes e depois no `rooms` e os dois primeiros emissores dos avisos `room-released` e `inspection-rejected`, e define a fonte offline do inspetor. A branch ainda não foi integrada e a E06 e a E08 repetem esse padrão.

## Limitações e incertezas

- Texto derivado do handoff, do plano e do pedido; ARCHITECTURE §6.2, §9 e §10 não foram relidas. Das notas de tema, só a `ZenyHotelManager - Estado por marco` (parte inicial) e a captura da E19 foram lidas; `Módulo housekeeping`, `Módulo rooms`, `Módulo notifications` e `Sincronização offline` não foram relidas nesta captura, e o trecho exato substituído não foi conferido, por isso cada item diz "complementa" (exceto o estado da E05). Nomes de testes, assinaturas e a forma de `RoomStatusOutcome` vêm do handoff e do plano, sem verificação no código.
- Sobre `notifications`: o handoff não menciona alteração em `NotificationsApiTest` nem em `notifications/NotificationTypes.kt`; a afirmação de que nenhum tipo novo foi criado é inferência (os dois tipos constam do catálogo descrito na captura da E19).
- O handoff tinha o campo "Capturas do brain" ainda como marcador (`CAPTURA_E05`) ao ser lido.
- O merge na `main` ainda não aconteceu; commits e caminhos só existem na branch do worktree.

## Possíveis conexões

- [[ZenyHotelManager - Módulo housekeeping]]
- [[ZenyHotelManager - Módulo rooms]]
- [[ZenyHotelManager - Módulo notifications]]
- [[ZenyHotelManager - Sincronização offline]]
- [[ZenyHotelManager - Estado por marco]]
- [[ZenyHotelManager]]
