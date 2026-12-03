---
type: capture
status: archived
created: 2026-11-17
capture_id: fb78fb33-2f69-4330-89f3-6fac64e7198f
---

# ZenyHotelManager - pedido do front PF-05 Nomes do tipo de UH e do plano nas combinações indisponíveis da cotação

## Conteúdo capturado

Pedido do front desktop (`ZenyHotelManager-DesktopFront`) ao servidor (`ZenyHotelManager`), feito pelo brain conforme o ADR 0005 do front (pedidos ao servidor pelo brain) e o formato de "Como pedir" em `docs/pedidos-servidor.md` do front: motivo, operação desejada, etapa do front que espera, commit fixado e prioridade.

**Identificador:** PF-05
**Estado:** aberto (2026-11-17)
**Bloqueante:** não

### Motivo

Na cotação do front (M3 E02), a lista de combinações indisponíveis mostra o código do plano (por exemplo, "Standard · GARANTIDA"). O schema `QuoteUnavailableResponse` de `GET /api/v1/quotes` (com `includeUnavailable=true`) só traz `ratePlanCode`, `ratePlanId`, `roomTypeCode`, `roomTypeId` e `reasons`. O front não tem fachada de planos para traduzir o código, e criá-la anteciparia o M7.

### Contorno no front

A linha mostra o código do plano. Nenhum código extra.

### Operação desejada

Acrescentar `ratePlanName` e `roomTypeName` (string) a cada item de `unavailable[]` em `GET /api/v1/quotes`, como já existe nas ofertas. É uma mudança aditiva.

### Etapa do front que espera

M3 E02. Ela não depende do pedido; quando ele for entregue, a linha passa a mostrar os nomes.

### Commit fixado do contrato no front

`5e06f16d51ff9913f0da09df8f62639996cd6c52` (`api/server-pin.properties`)

### Prioridade

Baixa. Não bloqueante.

### Decisão

Decidido pelo usuário em 2026-11-17, por entrevista (decisão D3 do roadmap `docs/roadmaps/roadmap-m3-reservas.md` do front).

## Origem

- Projeto: `ZenyHotelManager-DesktopFront`, repositório `/home/caio/repos/ZenyHotelManager-DesktopFront` (branch `roadmap/m3-reservas`).
- Destino do pedido: projeto `ZenyHotelManager` (servidor).
- Referências no front: ADR 0005, `docs/pedidos-servidor.md`, `docs/roadmaps/roadmap-m3-reservas.md` (D3), M3 E02, `api/server-pin.properties`.
- Referência no contrato: schema `QuoteUnavailableResponse`, `GET /api/v1/quotes`.
- Data: 2026-11-17.

## Por que registrar

Levar o pedido ao servidor pelo caminho do brain, com o motivo e o commit do contrato rastreáveis.

## Limitações e incertezas

- Resumo do agente: o conteúdo foi repassado pelo orquestrador do front; o escriba não verificou nada nos repositórios (schemas, endpoints, ADRs, roadmap citados).
- Os documentos citados existem apenas nos repositórios dos projetos, não foram copiados para o vault.
- As capturas modelo PF-03 e PF-04 não estavam na Inbox nem em `90 Archive/Inbox/`; o formato seguiu a captura PF-02.

## Possíveis conexões

- Captura PF-02 (histórico do desfazer check-in com a aprovação do superior), do mesmo formato de pedido do front ao servidor, arquivada em `90 Archive/Inbox/` (`capture_id` b6c7bc32-8f7c-4952-85c0-7e210f2b7f81); não é equivalente, sem complemento.
- Captura irmã PF-06 (prévia do novo total antes de salvar a alteração de uma reserva), publicada junto, de `capture_id` 94ef30f4-b214-4153-82e6-a077abde2d67.
