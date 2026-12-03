---
type: capture
status: inbox
created: 2026-11-27
capture_id: 8f633aeb-3962-422d-b46d-cb9edba26946
---

# ZenyHotelManager - pedido do front PF-07 Tipos de limpeza ativos legíveis com housekeeping.tasks.request

## Conteúdo capturado

Pedido do front desktop (`ZenyHotelManager-DesktopFront`) ao servidor (`ZenyHotelManager`), feito pelo brain conforme o ADR 0005 do front (pedidos ao servidor pelo brain) e o formato de "Como pedir" em `docs/pedidos-servidor.md` do front: motivo, operação desejada, etapa do front, commit fixado e prioridade.

**Identificador:** PF-07
**Estado:** aberto (2026-11-27)

### Motivo

Na M6 E09 do front desktop (tarefas do dia e distribuição), a Recepção pede tarefas de governança avulsas (`POST /api/v1/housekeeping-tasks`, com `housekeeping.tasks.request`, que o modelo Recepção tem). O corpo exige `cleaningTypeId` (o controller faz `checkNotNull`), mas a única leitura dos tipos de limpeza, `GET /api/v1/cleaning-types`, exige `housekeeping.config.read`, que nos modelos só o Gerente e a Governanta têm (`HousekeepingPermissions.kt`). Assim a Recepção, com o modelo padrão, não tem como escolher o tipo nem ver o nome do tipo nas tarefas que ela lê.

### Operação desejada (uma das duas, a critério do servidor)

- (a) `GET /api/v1/cleaning-types` aceitar também `housekeeping.tasks.request` (ou `housekeeping.tasks.read`) para a leitura dos tipos ativos (id, code, name, key, active); ou
- (b) dar `housekeeping.config.read` ao modelo Recepção.

Sem mudança de esquema.

### Etapa do front

M6 E09: não depende do pedido. Enquanto isso, o `demo-seed` do front acrescenta `housekeeping.config.read` ao perfil de demo da Recepção (o mesmo perfil do PF-01, que dá `staff.employees.read`), e o desktop segue as permissões efetivas: sem a leitura, mostra a avulsa indisponível com um aviso. Quando o pedido for entregue e sincronizado pelo M0, o perfil de demo perde essa permissão.

### Commit fixado do contrato

`c942a356df5f959e064589cef79e3c8e3cdb0f50` (`api/server-pin.properties`).

### Prioridade

Média: afeta o modelo padrão da Recepção; a demo usa o perfil de demo.

## Origem

- Projeto: `ZenyHotelManager-DesktopFront`, repositório `/home/caio/repos/ZenyHotelManager-DesktopFront` (branch `roadmap/m6-governanca-operacao`).
- Destino do pedido: projeto `ZenyHotelManager` (servidor).
- Controle no front: `docs/pedidos-servidor.md`, linha PF-07, estado `aberto`.
- Referências no servidor: `HousekeepingPermissions.kt`, `POST /api/v1/housekeeping-tasks`, `GET /api/v1/cleaning-types`.
- Pedido anterior do mesmo tipo com o mesmo perfil de demo: PF-01 (captura arquivada "ZenyHotelManager - pedido do front PF-01 Setores dos recados legíveis com frontdesk.traces.manage").
- Data: 2026-11-27.

## Limitações e incertezas

- Resumo do agente: o conteúdo foi repassado pelo orquestrador do front; o escriba não verificou as permissões, endpoints nem o commit citados no código dos dois repositórios.
- Os documentos citados existem apenas nos repositórios dos projetos, não foram copiados para o vault.

## Possíveis conexões

- Capturas anteriores de pedidos do front (PF-01, PF-02, PF-05, PF-06) e de ZenyHotelManager sobre o módulo housekeeping; sem links por não serem equivalentes.
