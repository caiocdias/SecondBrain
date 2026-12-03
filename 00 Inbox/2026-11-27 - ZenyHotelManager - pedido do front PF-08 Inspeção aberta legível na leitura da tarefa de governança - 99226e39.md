---
type: capture
status: inbox
created: 2026-11-27
capture_id: 99226e39-d085-4267-b5a8-7039d8de269d
---

# ZenyHotelManager - pedido do front PF-08 Inspeção aberta legível na leitura da tarefa de governança

## Conteúdo capturado

Pedido do front desktop (`ZenyHotelManager-DesktopFront`) ao servidor (`ZenyHotelManager`), feito pelo brain conforme o ADR 0005 do front (pedidos ao servidor pelo brain) e o formato de "Como pedir" em `docs/pedidos-servidor.md` do front: motivo, operação desejada, etapa do front, commit fixado e prioridade.

**Identificador:** PF-08
**Estado:** aberto (2026-11-27)

### Motivo

Na M6 E10 do front desktop (execução e inspeção das tarefas de governança), a governanta inicia a inspeção de uma tarefa `AWAITING_INSPECTION` por `POST /api/v1/housekeeping-tasks/{id}/inspection/start`, e só a resposta traz a inspeção aberta (`inspection.id` e `inspection.checklistExecutionId`). Nenhuma leitura devolve a inspeção aberta depois: o `GET /api/v1/housekeeping-tasks/{id}` não a traz, e a execução do checklist de inspeção nasce com o sujeito `housekeeping.inspection` + id da inspeção, sem o local na lista de execuções.

Se o app reinicia, se o início tem resultado desconhecido (rede) ou se outra sessão abriu a inspeção, o front não acha o checklist da inspeção aberta. Concluir sem as respostas dá `422 CHECKLIST_REQUIRED_ITEMS_MISSING`; um novo início dá `409 HOUSEKEEPING_INSPECTION_ALREADY_OPEN`. A tarefa fica presa para quem não abriu a inspeção naquela sessão.

### Operação desejada (uma das duas, a critério do servidor)

- (a) Em `HousekeepingTaskResponse` (`GET /api/v1/housekeeping-tasks/{id}` e a lista), um campo anulável `openInspection` com `{id, checklistExecutionId?, inspectorId, startedAt}`, nulo sem inspeção aberta; ou
- (b) `GET /api/v1/housekeeping-tasks/{id}/inspection` com a inspeção aberta ou `404`.

Sem dado de hóspede.

### Etapa do front

M6 E10: não depende do pedido. Na mesma sessão o desktop guarda a inspeção que abriu; fora dela mostra "A inspeção desta tarefa já foi aberta em outra sessão. Conclua-a por lá.".

### Commit fixado do contrato

`c942a356df5f959e064589cef79e3c8e3cdb0f50` (`api/server-pin.properties`).

### Prioridade

Média: afeta a inspeção com checklist quando a sessão que a abriu se perde.

## Origem

- Projeto: `ZenyHotelManager-DesktopFront`, repositório `/home/caio/repos/ZenyHotelManager-DesktopFront` (branch `roadmap/m6-governanca-operacao`).
- Destino do pedido: projeto `ZenyHotelManager` (servidor).
- Controle no front: `docs/pedidos-servidor.md`, linha PF-08, estado `aberto`.
- Referências no servidor: `POST /api/v1/housekeeping-tasks/{id}/inspection/start`, `GET /api/v1/housekeeping-tasks/{id}`, `HousekeepingTaskResponse`, erros `CHECKLIST_REQUIRED_ITEMS_MISSING` e `HOUSEKEEPING_INSPECTION_ALREADY_OPEN`.
- Pedido anterior do mesmo tipo e etapa: PF-07, captura "ZenyHotelManager - pedido do front PF-07 Tipos de limpeza ativos legíveis com housekeeping.tasks.request" (`capture_id` 8f633aeb-3962-422d-b46d-cb9edba26946).
- Data: 2026-11-27.

## Limitações e incertezas

- Resumo do agente: o conteúdo foi repassado pelo orquestrador do front; o escriba não verificou endpoints, erros nem o commit citados no código dos dois repositórios.
- Os documentos citados existem apenas nos repositórios dos projetos, não foram copiados para o vault.

## Possíveis conexões

- Capturas anteriores de pedidos do front (PF-01, PF-02, PF-05, PF-06, PF-07) e de ZenyHotelManager sobre o módulo housekeeping; sem links por não serem equivalentes.
