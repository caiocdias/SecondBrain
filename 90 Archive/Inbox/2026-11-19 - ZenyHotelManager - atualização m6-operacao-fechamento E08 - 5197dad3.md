---
type: capture
status: archived
created: 2026-11-19
capture_id: 5197dad3-f433-46cd-b53c-9d4ad5c52ed1
---
# ZenyHotelManager - atualização m6-operacao-fechamento E08

## Conteúdo capturado

Resumo do agente, a partir do handoff da E08 no roadmap e da ARCHITECTURE §6.2 e §9, para o curador integrar nas notas de tema. A E08 (OS por checklist e app offline da manutenção) está `#concluida` na branch `roadmap/m6-operacao-fechamento`, sem merge na `main`. Cada bloco abaixo diz qual nota afeta e se complementa ou substitui.

### 1. Nota "ZenyHotelManager - Módulo maintenance" (COMPLEMENTA a proposta da captura pendente da E07)

A nota é proposta pela captura [[2026-11-19 - ZenyHotelManager - atualização m6-operacao-fechamento E07 - 6f2fe13e]]; esta captura a complementa (não repete o conteúdo da E07). Texto novo:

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

### 2. Nota "ZenyHotelManager - Módulo checklists" (COMPLEMENTA)

- Novo tipo `ChecklistLocation(roomId | areaId)` na raiz do módulo.
- `ChecklistsApi.startExecution(..., location)`: parâmetro `location` **obrigatório** (mudança de assinatura).
- Colunas `location_room_id` e `location_area_id` na execução (`V2026_11_19_1900`); `ChecklistExecutionView.location` e `ChecklistCompleted.location` (padrão `null`).
- Local de rotina: com sujeito `rooms.room` ou `rooms.area`, o local é o sujeito. Execução avulsa do cliente (endpoint e comando offline) fica sem local; a duplicata (`duplicateOf`) copia o local da original. O local **não** sai na resposta HTTP da execução.
- `ChecklistTriggeredAction.describe` fica na raiz do `checklists`: regra única de descrição da ocorrência (rótulo, categoria, nota), usada por `housekeeping` e `maintenance`.
- Aviso RN-13 no campo `note` das respostas de checklist: a observação da resposta não deve conter dado de hóspede (o aviso está também no `note` do DTO de resposta, onde só informa).

### 3. Nota "ZenyHotelManager - Módulo housekeeping" (COMPLEMENTA)

- Passa a UH ou a área da tarefa e da inspeção em `ChecklistsApi.startExecution(..., location)`.
- A descrição das ocorrências de achado e dano usa o `ChecklistTriggeredAction.describe` compartilhado (sem duplicar a regra da E06).

### 4. Nota "ZenyHotelManager - Sincronização offline" (COMPLEMENTA)

- Nova fonte `maintenance-work-orders` e os comandos `maintenance.*` listados acima (texto também na ARCHITECTURE §9).
- Exceção registrada à regra "nada de texto livre no feed": a descrição da OS vai ao técnico (D4). Na OS por checklist ela inclui a observação digitada pela camareira; o campo `note` avisa para não escrever dado de hóspede.
- Comando offline recusado (OS final, fora do escopo) vira `REJECTED` com o código do online, **sem registro de conflito** (D5): as notas e os custos digitados offline se perdem nesse caso.
- Registros criados offline (OS, observação) usam o `commandId` como id; reenvio com o mesmo `commandId` não cria outro.
- ARCHITECTURE §6.2 (parágrafo da manutenção, local da execução e ouvinte) e §9 (item da fonte `maintenance-work-orders`) já foram atualizadas no fechamento da etapa.

### 5. Notas "ZenyHotelManager - Estado por marco" e o hub (SUBSTITUI o estado do M6)

- E22, E07 e E08 `#concluida` na branch `roadmap/m6-operacao-fechamento`, sem merge na `main`. M6: 19 de 23 etapas concluídas; pendentes E09, E23, E13 e E12.
- Verificação da E08: `BUILD SUCCESSFUL` em `2d6f42f`, 4758 testes e 0 falhas; `check_test_integrity.py --base b817443` exit 0; `osv-scanner` 0 Critical e 0 High (lockfiles sem mudança); `check-api-breaking.sh` sem `ERR`. Revisão final (`revisor-seguranca`, opus): aprovado com ressalvas, sem Crítico; os 2 Importantes foram fechados e a re-revisão `b38c1e2..2d6f42f` aprovou. Plano: `docs/superpowers/plans/2026-11-19-m6-operacao-fechamento-e08.md`. Commits-chave: `1f34ea8` (local no checklists), `89bfc3b`/`e247702`/`d8d1872` (OS por checklist e feed), `1d516c7`/`b38c1e2` (observações e comandos), `8f5a60a`/`d5279db`/`2d6f42f` (testador e fim da etapa).

### 6. Decisões tomadas pelo orquestrador pela opção recomendada, sob autorização do usuário (2026-11-19), revisáveis

- **D1 (arquitetura):** o `checklists` guarda e publica o local da execução, informado pelo dono do sujeito; assim o `maintenance` não depende do `housekeeping`. Validada pela revisão de arquitetura como a melhor alternativa. Descartadas: aresta `maintenance -> housekeeping`, porta `ChecklistSubjectLocator`, só rotinas.
- **D2:** o mesmo defeito em dias diferentes abre uma OS por execução.
- **D3:** observações também online (`POST /notes`), além do comando offline.
- **D4:** a descrição da OS vai ao feed do técnico como exceção à regra de texto livre; na OS de checklist inclui a nota da camareira (com o aviso RN-13 no campo).
- **D5:** comando offline recusado vira `REJECTED` sem registro de conflito; notas e custos offline se perdem.

### 7. Avisos ao front desktop

- `notes` na resposta da OS; `POST /api/v1/work-orders/{id}/notes`; código novo `409 WORK_ORDER_ID_IN_USE`; a fonte `maintenance-work-orders` e os comandos offline `maintenance.*` novos.

### 8. Instabilidade de teste (para uma etapa de manutenção de testes)

`HousekeepingOccurrenceListenerTest > an inspection checklist records the damage…` falhou uma vez por um modelo geral de governança deixado por outro teste no banco compartilhado (`CHECKLIST_REQUIRED_ITEMS_MISSING`).

## Contexto

Fim da etapa E08 do roadmap M6 do ZenyHotelManager, executada pelo `orquestrador` na branch `roadmap/m6-operacao-fechamento`. Publicada pelo `brain-escriba` a pedido do orquestrador, conforme o protocolo de atualização do `CLAUDE.md` do projeto.

## Origem

- Projeto: ZenyHotelManager (`/home/caio/repos/ZenyHotelManager`).
- Roadmap (seção E08, com o handoff): `/home/caio/repos/ZenyHotelManager/.worktrees/m6-operacao-fechamento/docs/roadmaps/roadmap-m6-operacao-fechamento.md`, commit `75bb5d8`, branch `roadmap/m6-operacao-fechamento`.
- `docs/ARCHITECTURE.md` no mesmo worktree: §6.2 (parágrafo da manutenção no fim de "Checklist concluído offline") e §9 (item da fonte `maintenance-work-orders`).

## Por que registrar

Os dados do brain sobre manutenção, checklists, governança, offline e estado do marco precisam refletir a E08 antes da E09 e do gate, e o curador consolida a partir desta captura.

## Limitações e incertezas

- O commit `75bb5d8` não foi integrado na `main`; os caminhos dependem do worktree local.
- O roadmap no worktree tinha alteração não commitada (E09 marcada `#em-andamento`); o estado informado aqui segue o pedido do orquestrador (pendentes E09, E23, E13, E12).
- Os nomes dos comandos `start-`, `hold-`, `resume-` seguem o handoff; a forma completa `maintenance.<verbo>-work-order` é inferência do agente a partir de `open-work-order` e `complete-work-order`.
- Os textos de código e de teste vêm do handoff; não conferi o código-fonte.

## Possíveis conexões

- [[2026-11-19 - ZenyHotelManager - atualização m6-operacao-fechamento E07 - 6f2fe13e]] (capturas da E07, complementada por esta; `capture_id` 6f2fe13e)
- [[2026-11-19 - ZenyHotelManager - atualização m6-operacao-fechamento E06 - 877344cc]] (convenção de consumo de `ChecklistCompleted`)
- [[ZenyHotelManager - Módulo checklists]]
- [[ZenyHotelManager - Módulo housekeeping]]
- [[ZenyHotelManager - Sincronização offline]]
- [[ZenyHotelManager - Estado por marco]]
- [[ZenyHotelManager]]
