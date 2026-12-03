---
type: capture
status: inbox
created: 2026-11-29
capture_id: ddef411e-df91-4c9d-a531-bc91e37b53ac
---

# ZenyHotelManager - pedido do front PF-11 PUT da configuração da FNRH sem o CPF padrão mantém o atual

Pedido do front desktop ao servidor, no formato de "Como pedir" do `docs/pedidos-servidor.md` do front.

## Conteúdo capturado

**Motivo.** A tela "Gestão → FNRH → Configuração" do front desktop (M7 E10) altera a configuração com `PUT /api/v1/fnrh/settings`. No servidor fixado (`c942a356df5f`), `FnrhSettings.update` grava o `defaultRequesterCpf` como chega, então o CPF ausente ou `null` APAGA o CPF solicitante padrão. O `GET` só devolve o CPF mascarado, com os 2 últimos dígitos, então o front não consegue reenviar o valor lido (ADR 0016 do front). Hoje a tela exige redigitar o CPF padrão, ou marcar "Remover o CPF padrão", a cada gravação, até para só ligar ou desligar a integração.

**Operação desejada.** No `PUT /api/v1/fnrh/settings`, `defaultRequesterCpf` ausente mantém o CPF atual, como `password` já faz ("Ausente: mantém a atual"). A remoção fica explícita: um campo próprio ou `null` documentado como "remove". Contrato e descrição atualizados no OpenAPI.

**Etapa do front.** M7 E10 (FNRH e trilha de auditoria). Não depende do pedido: o front já trata a lacuna.

**Commit fixado do contrato.** `c942a356df5f` (`api/server-pin.properties`).

**Prioridade.** Baixa a média. É atrito de uso, sem perda de dado, porque a tela recusa gravar sem o CPF.

## Contexto

Pedido PF-11 da lista de controle do front (`docs/pedidos-servidor.md`), estado `aberto`. Registrado pelo orquestrador do front no fechamento da M7 E10.

## Origem

- Projeto: ZenyHotelManager-DesktopFront (cliente desktop do Zeny Hotel Manager).
- Branch: `roadmap/m7-gestao-cadastros`.
- Data: 2026-11-29.
- Autor: o orquestrador do front.
- Documentos do front citados: `docs/pedidos-servidor.md`, ADR 0016 (alteração reenvia o valor lido).

## Por que registrar

Levar o pedido ao servidor pelo brain (ADR 0005 do front), para que o responsável pelo servidor o planeje e, ao entregar, cite "atende PF-11".

## Limitações e incertezas

- O comportamento do servidor descrito (`FnrhSettings.update`, mascaramento no `GET`) vem do relato do orquestrador do front sobre o pin `c942a356df5f`; o escriba não o verificou no código do servidor.
- Os documentos do front citados estão apenas no repositório do front.
