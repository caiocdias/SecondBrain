---
type: capture
status: inbox
created: 2026-11-30
capture_id: 4341d6fe-72b3-49d0-a746-7c08ccd5c265
---

# ZenyHotelManager - pedido do front PF-12 Formas de recebimento integrado disponíveis para o cliente

## Conteúdo capturado

Pedido do front desktop ao servidor, no formato da seção "Como pedir" de `docs/pedidos-servidor.md`. Estado no controle do front: `aberto`.

- **Motivo (tela ou fluxo que precisa):** as ações de recebimento integrado da conta (Pix, cartão TEF e cartão Smart POS; M8 E02 e E03 do front). Sem uma leitura que diga o que está habilitado, o Smart POS aparece só quando `GET /card-terminals` devolve algum terminal, o TEF só com terminal configurado na estação, e o servidor com o TEF desligado responde `422 PAYMENT_TEF_NOT_ENABLED` ao pedir.
- **Operação desejada:** uma leitura, exigindo `billing.payments.receive`, que diga se o Pix, o cartão TEF e o cartão Smart POS estão habilitados, sem credencial nem segredo. Método, caminho e campos exatos ficam a critério do servidor; o front só descreveu o conteúdo.
- **Etapa do front que espera:** M8 E02 e E03. Não dependem do pedido (seguem sem ele, com o comportamento acima); quando entregue, as ações passam a aparecer conforme a leitura.
- **Commit do contrato:** hoje fixado `c942a356df5f959e064589cef79e3c8e3cdb0f50`; analisado na rodada 6 do M0 `db424c51c7525c6542fd3daff1b63e26f93f4fdc`.
- **Prioridade:** baixa.

## Contexto

Pedido registrado como PF-12 em `docs/pedidos-servidor.md` (linha de 2026-11-30) pela análise da rodada 6 do M0 do front. Segundo o ADR 0017, as ações de cartão integrado só devem aparecer quando o servidor as habilita.

## Origem

- Projeto: ZenyHotelManager-DesktopFront, repositório `/home/caio/repos/ZenyHotelManager-DesktopFront`, branch `main`, commit `377a247ef3463e29c386f61e43229355aee79655`.
- Arquivos: `docs/pedidos-servidor.md` (linha PF-12 e "Como pedir"), `docs/roadmaps/roadmap-m8-pagamentos-fiscal-restaurante.md`, `docs/adr/0017-cartao-no-desktop-sem-numero-do-cartao.md`.

## Por que registrar

O front não remenda o servidor; pede pelo brain (ADR 0005 do front). A resposta do servidor deve ser a captura de fechamento da etapa dele citando "atende PF-12".

## Limitações e incertezas

O desenho da operação é sugestão de conteúdo; o servidor decide forma e nome. Não há `PF-12` no servidor ainda.

## Possíveis conexões

Pedido-irmão: PF-13 (mock do `FAKE_PSP`). Decisões relacionadas na captura `ZenyHotelManager-DesktopFront - decisão ADR 0017 e ADR 0018 e análise da rodada 6 do M0`.
