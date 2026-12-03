---
type: capture
status: inbox
created: 2026-11-30
capture_id: 3185d9a0-7f57-4633-bacf-44a9116c9db8
---

# ZenyHotelManager - pedido do front PF-13 Mock do provedor falso FAKE_PSP reaproveitável no docker/gate

(Título exato do pedido; no nome do arquivo a barra de `docker/gate` virou hífen por causa da regra de nomes portáveis.)

## Conteúdo capturado

Pedido do front desktop ao servidor, no formato da seção "Como pedir" de `docs/pedidos-servidor.md`. Estado no controle do front: `aberto`.

- **Motivo:** o `zeny-front` (ambiente de demonstração do front) liga o provedor falso `FAKE_PSP` do servidor (ADR 0018 do front). O `FAKE_PSP` fala por HTTP com um protocolo mínimo (`FakePspWire` e `FakePspTerminalWire`), e o servidor só o testa contra um WireMock nos testes. O `docker/gate/` do servidor ainda não traz esse mock (o gate do M7 dele, E12, está pendente). Até a entrega, o front mantém um mock próprio do protocolo em `tools/server-env/`, com o custo de copiar um protocolo interno: se o `FakePspWire` mudar, as verificações ao vivo do front quebram até a rodada seguinte do M0 acertar os stubs.
- **Operação desejada:** o WireMock do gate do M7 do servidor publicado como o `fnrh-mock` (modelo de WireMock com stubs montados do `docker/gate/`), com stubs do Pix, da devolução e das orders do terminal e um jeito documentado de aprovar ou recusar uma cobrança, uma devolução e uma order.
- **Etapa do front que espera:** M8 E01. Não depende do pedido: até a entrega, o mock próprio do front serve. Quando o servidor entregar, o `zeny-front` passa a usar o mock dele e o do front sai.
- **Commit do contrato:** hoje fixado `c942a356df5f959e064589cef79e3c8e3cdb0f50`; analisado na rodada 6 do M0 `db424c51c7525c6542fd3daff1b63e26f93f4fdc`.
- **Prioridade:** média.

## Contexto

Pedido registrado como PF-13 em `docs/pedidos-servidor.md` (linha de 2026-11-30) pela análise da rodada 6 do M0 do front. O ADR 0018 descarta esperar o mock do servidor antes das telas (sem data, pois o gate do M7 dele depende de fornecedores em aberto) e prevê a troca quando o PF-13 for entregue. O `FAKE_PSP` só existe com `zeny.payments.allow-fake-provider=true` e recusa produção.

## Origem

- Projeto: ZenyHotelManager-DesktopFront, repositório `/home/caio/repos/ZenyHotelManager-DesktopFront`, branch `main`, commit `377a247ef3463e29c386f61e43229355aee79655`.
- Arquivos: `docs/pedidos-servidor.md` (linha PF-13 e "Como pedir"), `docs/adr/0018-zeny-front-minimo-e-provedor-falso.md`, `docs/roadmaps/roadmap-m8-pagamentos-fiscal-restaurante.md` (E01).

## Por que registrar

O front não remenda o servidor; pede pelo brain (ADR 0005 do front). A resposta do servidor deve ser a captura de fechamento da etapa dele citando "atende PF-13".

## Limitações e incertezas

Os nomes `fnrh-mock`, `FakePspWire` e `FakePspTerminalWire` vêm dos documentos do front; não os conferi no servidor. Não há `PF-13` no servidor ainda.

## Possíveis conexões

Pedido-irmão: PF-12 (formas de recebimento integrado). Decisões relacionadas na captura `ZenyHotelManager-DesktopFront - decisão ADR 0017 e ADR 0018 e análise da rodada 6 do M0`.
