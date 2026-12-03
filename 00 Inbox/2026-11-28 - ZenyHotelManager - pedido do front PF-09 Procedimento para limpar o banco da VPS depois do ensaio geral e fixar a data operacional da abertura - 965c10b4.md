---
type: capture
status: inbox
created: 2026-11-28
capture_id: 965c10b4-9ad9-4ed4-bf6d-f8360ccb4ac4
---

# ZenyHotelManager - pedido do front PF-09 Procedimento para limpar o banco da VPS depois do ensaio geral e fixar a data operacional da abertura

## Conteúdo capturado

Pedido do front desktop (`ZenyHotelManager-DesktopFront`) ao servidor (`ZenyHotelManager`), feito pelo brain conforme o ADR 0005 do front (pedidos ao servidor pelo brain).

**Identificador:** PF-09
**Estado:** aberto (2026-11-28)

### Contexto

O hotel inaugura em 2026-12-03 com o servidor na VPS por HTTPS. O roteiro de inauguração do front (`docs/demo/roteiro-inauguracao.md`) prevê um ensaio geral com dados de ensaio, inclusive um fechamento manual do dia, que avança a data operacional e não pode ser desfeito.

### Lacuna

O procedimento do servidor (`docs/operacao/implantacao.md`, `checklist-inauguracao-minima.md`, `backup-e-restauracao.md`) não diz como limpar ou recriar o banco da VPS depois do ensaio geral, nem qual data operacional ela deve ter na abertura real. O `backup-e-restauracao.md` só diz que o volume `db-data` antigo "só se apaga com decisão consciente".

### Pedido

Um procedimento documentado (comandos e conferências) para descartar os dados do ensaio na VPS e subir o banco limpo de modo que a data operacional do primeiro dia seja a da abertura, sem perder certificados, segredos nem a configuração do proxy.

### Dependência no front

Nenhuma etapa depende do pedido. Até a entrega, o roteiro remete ao procedimento do servidor e o responsável pelo servidor decide como limpar.

## Origem

- Projeto: `ZenyHotelManager-DesktopFront`, repositório `/home/caio/repos/ZenyHotelManager-DesktopFront` (M7 E18, correções da verificação de 28/11; branch `roadmap/m7-gestao-cadastros`).
- Destino do pedido: projeto `ZenyHotelManager` (servidor).
- Controle no front: `docs/pedidos-servidor.md`, linha PF-09, estado `aberto`.
- Referências: `docs/demo/roteiro-inauguracao.md` (front); `docs/operacao/implantacao.md`, `docs/operacao/checklist-inauguracao-minima.md` e `docs/operacao/backup-e-restauracao.md` (servidor; caminhos informados pelo orquestrador).
- Pedidos anteriores do mesmo tipo: PF-07 (`capture_id` 8f633aeb-3962-422d-b46d-cb9edba26946) e PF-08 (`capture_id` 99226e39-d085-4267-b5a8-7039d8de269d).
- Data: 2026-11-28.

## Por que registrar

Levar ao servidor a lacuna de procedimento antes da inauguração de 2026-12-03.

## Limitações e incertezas

- Resumo do agente: o conteúdo foi repassado pelo orquestrador do front; o escriba não verificou os documentos citados nos repositórios, nem a citação de `backup-e-restauracao.md`.
- Os documentos citados existem apenas nos repositórios dos projetos e não foram copiados para o vault.

## Possíveis conexões

- Capturas anteriores de pedidos do front (PF-01, PF-02, PF-05 a PF-08); sem links por não serem equivalentes.
