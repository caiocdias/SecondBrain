---
type: capture
status: archived
created: 2026-11-19
capture_id: 877344cc-c11a-4746-bb4e-acf32fcf7e8c
---
# ZenyHotelManager - atualização m6-operacao-fechamento E06 (achados e perdidos e danos)

## Contexto

Fechamento da E06 do M6 ("Achados e perdidos e danos", RF-GOV-08 e RF-GOV-09), executada pelo orquestrador na branch `roadmap/m6-operacao-fechamento` do repositório `/home/caio/repos/ZenyHotelManager`.

- Commits `0fc3cf2` (início) a `604579a`. Não integrados na `main`; o merge vem no fim do lote.
- Complementa as capturas pendentes do M6; esta vale sobre elas no que tratar do mesmo assunto, em especial [[2026-11-19 - ZenyHotelManager - atualização m6-operacao-fechamento E05 - 43fe5d8e]] (`RoomReleaseNotices`, padrão D7 offline), [[2026-11-19 - ZenyHotelManager - atualização m6-operacao-fechamento E04 - 44c67e4e]] e [[2026-11-19 - ZenyHotelManager - atualização m6-operacao-fechamento E19 - a4e860e6]] (padrão offline D7, aviso `housekeeping.task-conflict`).
- Natureza do texto: resumo do escriba do handoff da etapa (`.superpowers/lote-m6/e06-handoff.md` na worktree) e das seções "Decisões do plano" (D1 a D6) e "Revisão de arquitetura" do plano `docs/superpowers/plans/2026-11-19-m6-operacao-fechamento-e06.md`, mais o pedido do orquestrador. As decisões para o usuário (a) a (g) foram tomadas pela opção recomendada, são revisáveis e ainda não foram confirmadas.
- Plano com 3 fatias. Revisão de arquitetura (`revisor-arquitetura`, opus) aprovada com notas na rodada 1; a rodada 0 bloqueou por 6 Importantes (aresta `housekeeping -> billing` inexistente no código; código de permissão com hífen; dano vinculado à reserva errada; código, taxa, valor e descrição da cobrança; descarte antes do prazo; ouvinte sem tratar `duplicateOf` nem rotinas).

## Conteúdo capturado

### 1. [[ZenyHotelManager - Módulo housekeeping]]: complementa (nova seção "Achados e perdidos e danos (M6 E06)")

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
- **Cobrança** (`.../charge`, `REVIEWED -> CHARGED`): exige `REVIEWED` (`409 HOUSEKEEPING_DAMAGE_NOT_REVIEWED`) e reserva vinculada (`409 HOUSEKEEPING_DAMAGE_NO_RESERVATION`); o corpo traz `folioId`, que precisa ser conta aberta da reserva vinculada (`409 HOUSEKEEPING_DAMAGE_FOLIO_INVALID`). Lança pela `BillingApi.post` (ver item 3) com a descrição fixa "Dano na UH <número>" (<= 200, sem o texto livre). Um lançamento só, provado em teste com `pg_blocking_pids` (`HousekeepingDamageLockTest`); a segunda cobrança dá `409` de transição, sem lançar. Dano achado depois do check-out não é cobrável pelo fluxo (decisão (c)).
- **Dispensa** (`.../waive`, `REPORTED|REVIEWED -> WAIVED`): exige motivo; não lança.
- **Ids inexistentes** (reserva, conta, código): `400 ..._UNKNOWN_...`, depois do 403 (H16).
- Aresta nova `housekeeping -> billing` (item 2); `HousekeepingModule.kt` ganha `billing` nas dependências permitidas.

**Prazo de guarda** (D3): ver item 4 (job).

**Ouvinte de `ChecklistCompleted`** (D5, `HousekeepingOccurrenceListener`, assíncrono pelo Modulith, sem autor humano: o executor fica como quem registrou)
- Para cada ação `OPEN_OCCURRENCE` de tipo `LOST_AND_FOUND` ou `DAMAGE`, cria o registro com origem `CHECKLIST`, instante do fato = `completedAt`, descrição = rótulo do item (de `ChecklistsApi.version(versionId).content`) + `category` + `note`, cortada em 500.
- **Regras de sujeito:** tarefa (`housekeeping.task`, UH, área e tipo resolvidos por ela); inspeção (`housekeeping.inspection`), **só pela execução da própria inspeção** (fecha o sujeito forjável); UH (`rooms.room`) ou área (`rooms.area`) **só de rotina**. O sujeito é opaco no `checklists`: o ouvinte confere a UH ou a área pela `RoomsApi` e ignora, com log, a inexistente e a rotina sem local. Execução avulsa com sujeito UH ou área não gera registro (o sujeito é escolhido pelo cliente; a camareira registra direto, decisão (d)). Outros sujeitos são ignorados.
- Deduplicação pelo índice único (`executionId`, `itemKey`, tipo): reentrega não duplica. A execução à parte de rotina (`duplicateOf`, outro `executionId`) **cria o próprio registro**; a revisão filtra o que vier em dobro.
- As constantes dos tipos de sujeito `housekeeping.task` e `housekeeping.inspection` (antes `private const` em `HousekeepingTaskExecution.kt` e `HousekeepingInspections.kt`) viram `internal` compartilhadas.

**Comandos offline:** ver o item 7 (`housekeeping.report-lost-found`, `housekeeping.report-damage`, padrão D7, `HousekeepingOccurrenceOfflineHandlers`). Revisão, cobrança e destino do achado são só online; não há fonte offline (o app só envia).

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

### 2. [[ZenyHotelManager - Arquitetura e estrutura de módulos]] (grafo): complementa

- Aresta nova `housekeeping -> billing`, já prevista na ARCHITECTURE §3.1 (linha do `housekeeping`) e sem ciclo (o `billing` não depende do `housekeeping`). O conjunto do `housekeeping` passa a `shared`, `hotel`, `rooms`, `checklists`, `billing` e as demais arestas já existentes de etapas anteriores (`reservations`, `staff`, `notifications`, conforme o plano); o `ModularityTest` está com o conjunto em igualdade exata. O `housekeeping` não depende de `frontdesk` nem de `endofday`.

### 3. [[ZenyHotelManager - Módulo billing (contas, roteamento e taxa de serviço)]]: complementa

- Novo consumidor da `BillingApi.post`: o `housekeeping` (cobrança de dano, `.../charge`), com `sourceReference` `housekeeping.damage:<id>` (idempotente pelo índice `posting_source_reference_uk`), **sem taxa de serviço** (`Percent.ZERO`, como os pacotes do check-out, H5), `PostingSource.MANUAL`, código de transação de `kind` `CHARGE` ou `PENALTY` escolhido na revisão, descrição fixa "Dano na UH <número>" e data operacional corrente (RF-FEC-05). A conta é validada pelo `housekeeping` (`BillingApi.folio`/`foliosOf` com `FolioOwner` `RESERVATION`: aberta e da reserva vinculada). A cobrança não passa pela `billing.postings.create` (risco aceito, item 1).

### 4. [[ZenyHotelManager - Eventos e jobs]]: complementa

- **Job `LostAndFoundExpiryJob`** (`housekeeping/infrastructure/`, como o `InventoryHorizonJob`), `@Scheduled` com ShedLock de nome `housekeeping-lost-found-expiry`: uma vez por dia lista os itens `STORED` vencidos ainda não avisados, grava `expiry_notified_at` e avisa **uma vez por item** quem tem `housekeeping.lostfound.manage`, com o tipo `housekeeping.lost-found-expired`, só com id, UH ou área e data em que foi achado, sem texto livre. Não descarta e não muda a versão do item. Adiado no `@IntegrationTest` (constante `LOST_FOUND_EXPIRY_DEFERRED`, ver item 5). Linha nova na tabela da ARCHITECTURE §13. Teste: `HousekeepingLostAndFoundExpiryJobTest` (job chamado direto; segunda execução não repete) e `LostAndFoundItemExpiryTest` (fusos de Tóquio e Manaus nas duas bordas).
- **Ouvinte de `ChecklistCompleted` do `housekeeping`** (`HousekeepingOccurrenceListener`): assíncrono (Modulith), idempotente pelo índice único (`executionId`, `itemKey`, tipo); regras de sujeito no item 1.

### 5. [[ZenyHotelManager - Testes de integração]]: complementa

- Constante `LOST_FOUND_EXPIRY_DEFERRED` em **todos** os contextos de teste com banco compartilhado (são 12; `grep` de `LOST_FOUND_EXPIRY_DEFERRED` em `src/test` lista todos). Regra geral: todo job novo agendado precisa de constante de adiamento em todos eles, e o job é chamado direto nos testes. A falta disso foi o Importante da revisão final (o job corria no meio da suíte), corrigido em `9d728b8` e `604579a`.
- Listas exatas de tipos de aviso: o `NotificationsApiTest` e o `HousekeepingTaskConflictTest` fixam a lista exata; cada tipo novo do `housekeeping` entra nos dois (`housekeeping.lost-found-expired` entrou). Um teste da E19 com lista exata deixou o gate do fim da construção vermelho e foi ajustado em `b5685e4`.
- Também as listas exatas de permissões em `HousekeepingPermissionsTest` e `AuthorizationTest` (`57927ac`).

### 6. [[ZenyHotelManager - Módulo notifications]]: complementa (catálogo de tipos)

- Tipo novo, do próprio `housekeeping`: `housekeeping.lost-found-expired` (precedente do `housekeeping.task-conflict` da E19). Destinatários: quem tem `housekeeping.lostfound.manage`; uma vez por item vencido; só id, UH ou área e data em que foi achado; sem texto livre nem dado de hóspede. Entra na lista exata do `NotificationsApiTest`.

### 7. [[ZenyHotelManager - Sincronização offline]]: complementa (padrão "housekeeping (D7)")

- Comandos novos: `housekeeping.report-lost-found` e `housekeeping.report-damage`, pela camareira (permissão `housekeeping.occurrences.report`), `commandId` vira o id do registro, `occurredAt` corrigido, `CLOCK_SKEW_EXCEEDED` como na E19, resultado sem dado de hóspede nem reserva. Sem permissão: `REJECTED`.
- **Custo estimado como texto decimal** (`"45.50"`), validado pela entrada estrita: 2 casas, >= 0, até 99 999,99; número JSON ou 3 casas dão `COMMAND_PAYLOAD_INVALID`.
- Revisão, cobrança e destino do achado são só online; não há fonte offline nova.
- ARCHITECTURE §6.2, §9 e §13 registram os nomes. Teste: `HousekeepingOccurrenceOfflineTest`.

### 8. [[ZenyHotelManager - Estado por marco]] (subseção nova "M6 E06"): substitui o estado da E06

- M6 E06 `#concluida` em 2026-11-19 na branch `roadmap/m6-operacao-fechamento` (commits `0fc3cf2`..`604579a`), sem merge na `main`. Lote E20, E21, E04, E19, E05 e E06: merge na `main` previsto no fim do lote.
- Gate: `./gradlew build` em `604579a`: BUILD SUCCESSFUL, **4598 testes**, 0 falhas (17m58s). `check_test_integrity.py --base ea763dd`: sem apontamentos. `check-api-breaking.sh`: nenhuma mudança `ERR`. `osv-scanner` (426 + 74 pacotes): 0 Critical, 0 High, 2 Medium e 3 Low, os mesmos de antes; lockfiles sem mudança.
- Revisão final (`revisor-seguranca`, opus, `ea763dd..b5685e4`): aprovado com ressalvas ("With fixes"), 0 Crítico e 1 Importante (job do prazo não adiado nos contextos de teste), corrigido em `9d728b8` e `604579a`. Re-revisão `b5685e4..604579a` limpa ("Ready to merge: Yes"), com 2 Menores de teste (item 1, notas ao arquiteto).
- Cada fatia passou por desenvolvedor, verificação mecânica e `revisor-seguranca`: Task 1 sem Importante (condição: anexar a execução verde em `57927ac`, 46 testes); Task 2 com 2 Importantes (ids inexistentes davam 409 em vez do 400 da H16; contrato sem dizer "envie o atual para manter"), corrigidos na rodada; Task 3 sem Importante.
- Commits: Task 1 `a32b874` (desenvolvedor) e `57927ac` (testador, listas exatas); Task 2 `6519fd4` e rodada 1 `1fe8f21`; Task 3 `378376d` e rodada final 1 `b5685e4` (lista exata de tipos de aviso de um teste da E19 e sujeito forjável do ouvinte); testador da etapa `2bd2f99` e `9d728b8` (`LostAndFoundItemExpiryTest`, 4; `HousekeepingDamageAttackTest`, 8; `HousekeepingOccurrenceAttackTest`, 3) e `604579a` (adiamento do job em todos os contextos), só `src/test`, sem defeito de produção.
- Testes por critério: `HousekeepingLostAndFoundApiTest`, `HousekeepingLostAndFoundStorageTest`, `HousekeepingLostAndFoundSchemaTest`, `HousekeepingLostAndFoundExpiryJobTest`, `HousekeepingDamageApiTest`, `HousekeepingDamageLockTest`, `HousekeepingOccurrenceListenerTest`, `HousekeepingOccurrenceOfflineTest`, `HousekeepingOccurrencePermissionsTest`, `HousekeepingPermissionsTest`, `AuthorizationTest`, `ModularityTest`, `DatabaseRolesTest`, `NotificationsApiTest`, mais os do testador.

### 9. Hub [[ZenyHotelManager]] ("Estado" e "Próximos passos"): acrescenta

- Estado: M6 E06 `#concluida` só na branch (item 8).
- Avisar o front (app da camareira e telas da recepção): comandos `housekeeping.report-lost-found` e `housekeeping.report-damage` (custo como string); recursos `/api/v1/lost-and-found-items` e `/api/v1/damage-reports` com as ações; avisos do item 1.
- Pauta do `arquiteto`: acrescentar as notas da E06 (item 1) às da E04, E19 e E05.

## Origem

- Projeto: ZenyHotelManager, `/home/caio/repos/ZenyHotelManager`, worktree `/home/caio/repos/ZenyHotelManager/.worktrees/m6-operacao-fechamento`, branch `roadmap/m6-operacao-fechamento`, commits `0fc3cf2`..`604579a`.
- Arquivos: `.superpowers/lote-m6/e06-handoff.md` (handoff da etapa) e `docs/superpowers/plans/2026-11-19-m6-operacao-fechamento-e06.md` (seções "Decisões do plano" e "Revisão de arquitetura"); ARCHITECTURE §3.1, §6.2, §9 e §13, conforme citado por eles.
- Pedido do orquestrador do lote, por subagente `brain-escriba`, em 2026-11-19.

## Por que registrar

A E06 adiciona dois agregados de governança (achados e perdidos, danos), a primeira cobrança do `housekeeping` na conta do hóspede (aresta nova para o `billing`), o primeiro job com ShedLock do módulo e o ouvinte de ocorrências do checklist. A branch ainda não foi integrada, e a regra do adiamento de jobs em todos os contextos de teste vale para os próximos jobs.

## Limitações e incertezas

- Texto derivado do handoff, do plano e do pedido. Das notas de tema só foi lida a parte inicial do `Módulo housekeeping` (que descreve apenas a E01); as demais notas afetadas (`Arquitetura e estrutura de módulos`, `Módulo billing`, `Eventos e jobs`, `Testes de integração`, `Sincronização offline`, `Módulo notifications`, `Estado por marco`) não foram relidas nesta captura, e o trecho exato substituído não foi conferido; por isso cada item diz "complementa" (exceto o estado da E06). Nomes de arquivos, testes, rotas e códigos vêm do handoff e do plano, sem verificação no código.
- Item 2: a lista completa das dependências do `housekeeping` não consta do handoff; só a aresta `billing` é afirmada, as demais vêm do plano ("já existem").
- Item 1: a forma exata das rotas de ação (`return|discard|donate`, `review|charge|waive`, `storage-place`) vem do plano e do handoff; as regras de `If-Match` e os campos de resposta não foram conferidos no contrato.
- O handoff tinha o campo "Capturas do brain" ainda como marcador (`CAPTURA_E06`) ao ser lido.
- O merge na `main` ainda não aconteceu; commits e caminhos só existem na branch do worktree.

## Possíveis conexões

- [[ZenyHotelManager - Módulo housekeeping]]
- [[ZenyHotelManager - Arquitetura e estrutura de módulos]]
- [[ZenyHotelManager - Módulo billing (contas, roteamento e taxa de serviço)]]
- [[ZenyHotelManager - Eventos e jobs]]
- [[ZenyHotelManager - Testes de integração]]
- [[ZenyHotelManager - Módulo notifications]]
- [[ZenyHotelManager - Sincronização offline]]
- [[ZenyHotelManager - Estado por marco]]
- [[ZenyHotelManager]]
