---
type: capture
status: inbox
created: 2026-12-01
capture_id: 2fdb8679-546e-4580-ba5c-f009408536d8
---

# ZenyHotelManager - pedido do front PF-14 Recebimento diz se entrou por um provedor integrado

## Conteúdo capturado

Pedido do front desktop ao servidor, no formato da seção "Como pedir" de `docs/pedidos-servidor.md`. Estado no controle do front: `aberto`.

- **Motivo:** na conta do desktop (M8 E04, devolução Pix pelo provedor), a ação "Devolver pelo provedor" só faz sentido num recebimento que entrou por um provedor integrado. No servidor fixado `db424c51c752`, todo recebimento manual também nasce de uma intenção de pagamento `MANUAL` (`PaymentService.receive`), então `PaymentResponse.paymentIntentId` vem sempre preenchido e não distingue o Pix integrado do manual. `POST /api/v1/folios/{folioId}/refund-requests` recusa o manual com `422 REFUND_REQUEST_NOT_INTEGRATED`.
- **Operação desejada:** no `PaymentResponse` (leituras da conta e `GET /api/v1/folios/{folioId}/payments`), o provedor da intenção que originou o recebimento (por exemplo `provider`, com `MANUAL` no manual) ou um booleano `providerRefundable`, legível com `billing.folios.read`, sem credencial nem segredo.
- **Etapa do front:** M8 E04. Não depende do pedido. Até a entrega, o desktop liga a ação ao pagamento que é o `paymentId` de um pedido de recebimento Pix `RECORDED` da mesma conta (uma leitura a mais de `receipt-requests?status=RECORDED` por leitura da conta). Um Pix integrado que chegasse à conta por outro caminho fica sem o botão, e resta o reembolso manual.
- **Commit do contrato:** fixado `db424c51c752` (`api/server-pin.properties` do front).
- **Prioridade:** baixa (o desktop já contorna).

## Contexto

Pedido registrado como PF-14 em `docs/pedidos-servidor.md` do repositório `ZenyHotelManager-DesktopFront` (linha de 2026-12-01), durante o M8 E04 do front (devolução Pix pelo provedor).

## Origem

- Projeto: ZenyHotelManager-DesktopFront, repositório `/home/caio/repos/ZenyHotelManager-DesktopFront`, branch `roadmap/m8-pagamentos-fiscal-restaurante`.
- Arquivos: `docs/pedidos-servidor.md` (linha PF-14), `api/server-pin.properties`.
- Servidor: `PaymentService.receive` e o endpoint `POST /api/v1/folios/{folioId}/refund-requests`, no commit `db424c51c752`.

## Por que registrar

O front não remenda o servidor; pede pelo brain (ADR 0005 do front). A resposta do servidor deve ser a captura de fechamento da etapa dele citando "atende PF-14".

## Limitações e incertezas

Os comportamentos do servidor (`PaymentService.receive`, `paymentIntentId` sempre preenchido, `422 REFUND_REQUEST_NOT_INTEGRATED`) vêm da leitura do front no commit fixado; não os reconferi no servidor ao escrever esta captura.

## Possíveis conexões

Pedidos-irmãos: PF-12 (formas de recebimento integrado) e PF-13 (mock do provedor falso FAKE_PSP).
