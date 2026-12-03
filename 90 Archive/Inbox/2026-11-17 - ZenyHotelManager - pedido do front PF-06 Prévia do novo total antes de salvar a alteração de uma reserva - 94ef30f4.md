---
type: capture
status: archived
created: 2026-11-17
capture_id: 94ef30f4-b214-4153-82e6-a077abde2d67
---

# ZenyHotelManager - pedido do front PF-06 Prévia do novo total antes de salvar a alteração de uma reserva

## Conteúdo capturado

Pedido do front desktop (`ZenyHotelManager-DesktopFront`) ao servidor (`ZenyHotelManager`), feito pelo brain conforme o ADR 0005 do front (pedidos ao servidor pelo brain) e o formato de "Como pedir" em `docs/pedidos-servidor.md` do front: motivo, operação desejada, etapa do front que espera, commit fixado e prioridade.

**Identificador:** PF-06
**Estado:** aberto (2026-11-17)
**Bloqueante:** não

### Motivo

No diálogo de alteração de reserva do front (M3 E03: datas, tipo, ocupantes, inclusive estender ou reduzir uma estadia em curso), o recepcionista só vê o novo total depois de salvar com `PUT /api/v1/reservations/{id}`. O front nunca calcula preço por conta própria.

### Contorno no front

O diálogo salva sem mostrar o novo total antes. Nenhum cálculo de preço no front.

### Operação desejada

Uma prévia sem efeito, com o mesmo corpo do `PUT /api/v1/reservations/{id}`. Ela devolve o novo total (`BigDecimal`), a diferença para o total atual e as recusas (disponibilidade, tarifa, limite de desconto) que o `PUT` daria. Pode ser, por exemplo, `POST /api/v1/reservations/{id}/change-preview` ou um parâmetro `dryRun=true`; a forma fica com o servidor.

### Etapa do front que espera

M3 E03. Ela não depende do pedido; quando ele for entregue, o diálogo mostra o total antes de salvar.

### Commit fixado do contrato no front

`5e06f16d51ff9913f0da09df8f62639996cd6c52` (`api/server-pin.properties`)

### Prioridade

Baixa. Não bloqueante.

### Decisão

Decidido pelo usuário em 2026-11-17, por entrevista (decisão D6 do roadmap `docs/roadmaps/roadmap-m3-reservas.md` do front).

## Origem

- Projeto: `ZenyHotelManager-DesktopFront`, repositório `/home/caio/repos/ZenyHotelManager-DesktopFront` (branch `roadmap/m3-reservas`).
- Destino do pedido: projeto `ZenyHotelManager` (servidor).
- Referências no front: ADR 0005, `docs/pedidos-servidor.md`, `docs/roadmaps/roadmap-m3-reservas.md` (D6), M3 E03, `api/server-pin.properties`.
- Referência no contrato: `PUT /api/v1/reservations/{id}`.
- Data: 2026-11-17.

## Por que registrar

Levar o pedido ao servidor pelo caminho do brain, com o motivo e o commit do contrato rastreáveis.

## Limitações e incertezas

- Resumo do agente: o conteúdo foi repassado pelo orquestrador do front; o escriba não verificou nada nos repositórios (endpoints, ADRs, roadmap citados).
- Os nomes `change-preview` e `dryRun` são apenas exemplos; a forma da operação fica com o servidor.
- Os documentos citados existem apenas nos repositórios dos projetos, não foram copiados para o vault.
- As capturas modelo PF-03 e PF-04 não estavam na Inbox nem em `90 Archive/Inbox/`; o formato seguiu a captura PF-02.

## Possíveis conexões

- Captura PF-02 (histórico do desfazer check-in com a aprovação do superior), do mesmo formato de pedido do front ao servidor, arquivada em `90 Archive/Inbox/` (`capture_id` b6c7bc32-8f7c-4952-85c0-7e210f2b7f81); não é equivalente, sem complemento.
- Captura irmã PF-05 (nomes do tipo de UH e do plano nas combinações indisponíveis da cotação), publicada junto, de `capture_id` fb78fb33-2f69-4330-89f3-6fac64e7198f.
