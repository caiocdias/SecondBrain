---
type: capture
status: inbox
created: 2026-11-29
capture_id: f668b6c2-86d4-4de5-9b53-a0612ecfc2e4
---

# ZenyHotelManager - pedido do front PF-10 Número da UH e nome da área legíveis na ordem de serviço para o modelo Manutenção

## Conteúdo capturado

Pedido do front desktop (`ZenyHotelManager-DesktopFront`) ao servidor (`ZenyHotelManager`), no mesmo formato dos pedidos anteriores (PF-07, PF-08): motivo, operação desejada, etapa do front, commit fixado e dependência.

**Identificador:** PF-10
**Estado:** aberto (2026-11-29)

### Lacuna

O `WorkOrderResponse` (tag `maintenance`) traz só `roomId` e `areaId`. No modelo de papel Manutenção do servidor (`MaintenancePermissions`, `RoomsPermissions`, `StaffPermissions`) não existem `rooms.status.read`, `rooms.registry.read` nem `staff.employees.read`. Assim, o técnico, que é quem gere as ordens de serviço (OS), não consegue ler o número da UH nem o nome da área. No desktop, a lista e o detalhe da OS mostram "UH —", e a abertura de OS fica sem local para escolher.

### Pedido (uma das duas, a critério do servidor)

- (a) Trazer o número da UH e o nome da área (e, se possível, o nome do responsável) na resposta da OS e da lista; ou
- (b) dar ao modelo Manutenção a leitura mínima das UHs e das áreas (números e nomes).

### Etapa do front

M6 E12 (ordens de serviço da manutenção).

### Commit fixado do contrato

Servidor de referência do front fixado em `c942a356df5f`.

### Dependência

O front não depende do pedido. Até a entrega, o hotel pode acrescentar essas leituras ao perfil da manutenção pela tela de roles (Gestão). A decisão de arquitetura do front (ler os números pela fonte `rooms` do sync offline, que o modelo Manutenção tem por `rooms.offline.read`) ficou para o usuário.

## Origem

- Projeto: `ZenyHotelManager-DesktopFront`, repositório `/home/caio/repos/ZenyHotelManager-DesktopFront` (branch `roadmap/m6-governanca-operacao`), M6 E12.
- Destino do pedido: projeto `ZenyHotelManager` (servidor).
- Controle no front: `docs/pedidos-servidor.md`, linha PF-10.
- Referências no servidor: `WorkOrderResponse` (tag `maintenance`), `MaintenancePermissions`, `RoomsPermissions`, `StaffPermissions`, permissões `rooms.status.read`, `rooms.registry.read`, `staff.employees.read` e `rooms.offline.read`.
- Pedidos anteriores do mesmo tipo: PF-07 (`capture_id` 8f633aeb-3962-422d-b46d-cb9edba26946) e PF-08 (`capture_id` 99226e39-d085-4267-b5a8-7039d8de269d).
- Data: 2026-11-29.

## Limitações e incertezas

- Resumo do agente: o conteúdo foi repassado pelo orquestrador do front; o escriba não verificou os modelos de papel, permissões, endpoints nem o commit citados no código dos dois repositórios.
- Os documentos citados existem apenas nos repositórios dos projetos, não foram copiados para o vault.
- Não há PF-09 desta sequência de pedidos sobre a manutenção; PF-09 existe na Inbox com outro assunto.

## Possíveis conexões

- Capturas anteriores de pedidos do front (PF-01, PF-02, PF-05, PF-06, PF-07, PF-08, PF-09); sem links por não serem equivalentes.
