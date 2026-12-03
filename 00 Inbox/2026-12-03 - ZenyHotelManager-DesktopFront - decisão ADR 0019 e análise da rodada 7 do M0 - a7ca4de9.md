---
type: capture
status: inbox
created: 2026-12-03
capture_id: a7ca4de9-f167-4d0d-88da-ba3fb75c2d62
---

# ZenyHotelManager-DesktopFront - decisão ADR 0019 e análise da rodada 7 do M0

## Conteúdo capturado

Resumo do agente, a partir dos documentos do repositório (nada além deles).

### Natureza da decisão

Decisão: o ADR 0019 foi tomado pelo arquiteto pela opção recomendada, na análise automática da rodada 7 do M0, **sem o usuário** (rodada automática, regra 10 do README dos roadmaps). Está em estado "aceita, revisável", datado de 2026-12-03. Se o usuário preferir outra opção, as etapas M8 E10 a E14 mudam antes de executar.

### ADR 0019 - Caução integrada e estorno de cartão no desktop: porta TEF com as operações da caução e do estorno, acerto só com caução integrada e caução do check-in só por cartão

Arquivo: `docs/adr/0019-caucao-integrada-e-estorno-de-cartao-no-desktop.md`. Etapas que aplicam: M8 E10 a E14 e, na leitura do contrato, a M0 E07. Relacionadas: ADR 0008, 0014, 0017 e 0018.

- **Contexto:** o servidor em `28e69a9fb17e` (M7 E23, E24, E25, E26, E04 e E27 dele) trouxe:
  - caução por cartão integrada na conta (`POST /folios/{folioId}/card-authorization-requests`, `card.mode` TEF ou SMART_POS), sem turno de caixa e sem mudar o saldo; captura (`…/capture`) e liberação (`…/release`); no TEF, o desktop fala com o terminal e reporta em `…/card-result`, `…/release-result` e na captura pelo `receipt-requests/{id}/card-result`, cada um com a sua tabela de `outcome` e `code`;
  - estorno de cartão: o reembolso manual de recebimento integrado (Pix, Smart POS, TEF com TEF ligado) passa a dar `422 REFUND_REQUIRES_PROVIDER`; a devolução vai por `POST …/refund-requests` (só total no cartão); no TEF, `provider.sending` `CLIENT_REPORT` e `provider.expiresAt`, e o reporte em `…/refund-requests/{id}/card-result` leva o NSU do estorno;
  - campo opcional `deposit` (`CARD` ou `PIX`) no check-in e no walk-in; com `PIX` exige turno aberto; qualquer forma exige `billing.payments.receive`;
  - acerto da caução (`POST /reservations/{id}/deposit-settlement`), passo explícito antes do check-out, com `refundSuggestions`, `remaining` e `409 DEPOSIT_SETTLEMENT_IN_PROGRESS`; o check-out recusa o late já lançado com outro valor (`409 LATE_CHECK_OUT_ALREADY_POSTED`).
  - O ADR 0017 fixou a porta local do TEF com três operações (passar a venda, confirmar, desfazer). O hotel usa a build da tag `inauguracao-2026-12-03` desde 03/12/2026, sem fornecedor: nenhuma caução integrada, Smart POS ou TEF.
- **Decisão (três itens):**
  1. **A porta TEF do `app` ganha as operações da caução e do estorno, na mesma interface:** pré-autorizar, capturar (pelo NSU da pré-autorização), liberar e estornar (pelo terminal e NSU da venda original), cada uma terminando em confirmar ou desfazer conforme o servidor. O simulador implementa todas, sem dado de cartão, e fica fora do pacote de produção. As tabelas de `outcome` e `code` ficam juntas num só lugar do desktop, **uma por endpoint** (venda e captura TEF, pré-autorização, liberação, estorno), cada uma testada caso a caso contra o contrato do pin; `outcome` ou `code` desconhecido é "não confirmar". Operação interrompida segue a regra da venda (o simulador desfaz a pendente na abertura seguinte); quando a tabela manda "não desfaça" ou "nada a desfazer" (por exemplo `DISCREPANCY` da liberação), o desktop não desfaz e avisa para escalar.
  2. **O desktop só chama o acerto da caução quando a reserva tem caução integrada ou Pix integrado:** alguma conta com pedido de caução por cartão `PENDING` ou `AUTHORIZED`, ou pedido de recebimento Pix `RECORDED`. Sem isso, o check-out faz exatamente as mesmas chamadas de hoje. O diálogo do check-out mostra o acerto como um passo: capturas e liberações com a situação ao vivo; no TEF, captura e liberação no terminal da estação; devoluções sugeridas pelo diálogo "Devolver pelo provedor" (M8 E04), com aprovação quando pedida; o que resta em `remaining` pelo recebimento de hoje. `DEPOSIT_SETTLEMENT_IN_PROGRESS` vira "aguardando", e a repetição usa outra `Idempotency-Key`.
  3. **A caução integrada no check-in e no walk-in é só por cartão, por enquanto:** a opção aparece ao lado da caução manual, só com terminal Smart POS na lista do servidor ou TEF configurado na estação. A caução Pix no check-in espera o PF-12 (leitura das formas de recebimento habilitadas); até lá, a caução Pix se faz depois do check-in pelo "Pedir Pix" da conta (M7 E15), e o acerto a reconhece.
- **Alternativas descartadas:**
  - uma porta por operação de cartão (o terminal real é um só; multiplicaria a configuração por estação e a recuperação da operação interrompida);
  - uma tabela de decisão só para os quatro endpoints (as tabelas diferem nos casos perigosos: `DISCREPANCY` da liberação não se desfaz, e o `404` do estorno manda desfazer, ao contrário do `404` da liberação);
  - chamar o acerto em todo check-out (mudaria o fluxo diário do hotel sem necessidade e contraria a regra de produção do M8);
  - acerto só por um botão separado na conta ou na reserva (o operador esqueceria, e o check-out falharia com `FOLIO_BALANCE_NOT_ZERO` ou `FOLIO_HAS_ACTIVE_PRE_AUTHORIZATION` sem dizer o que fazer);
  - caução Pix no check-in sempre visível, com o servidor recusando quando o Pix está desligado (botão que sempre falha; já descartado no ADR 0017);
  - manter o "Reembolsar" manual nos recebimentos integrados e deixar o servidor recusar com `REFUND_REQUIRES_PROVIDER` (a M8 E14 troca a ação por "Devolver pelo provedor", e a mensagem do código novo, na M0 E07, aponta o caminho até lá).
- **Consequências:** M8 E10 e E11, E12, E13 e E14 aplicam a decisão; revisão de arquitetura do plano obrigatória na E11 (primeira a estender a porta TEF) e na E13 (acerto). O check-out ganha um ramo novo que só existe com caução integrada, e um teste de cada etapa que o toca prova que, sem ela, a sequência de chamadas é a de antes. O PF-12 passa a ter mais uma etapa que espera por ele. A primeira integração com TEF real passa a cobrir também pré-autorização, captura, liberação e estorno. **Revisável:** se o usuário preferir outra opção, M8 E10 a E14 mudam antes de executar.

### Análise da rodada 7 do M0

Fonte: tabela "Rodadas de análise do M0" de `docs/pedidos-servidor.md`, seção da M0 E07 em `docs/roadmaps/roadmap-m0-sincronizacao.md` e `docs/roadmaps/roadmap-m8-pagamentos-fiscal-restaurante.md`.

- **Resumo:** data 2026-12-03. Servidor fixado passará de `db424c51c752` (pin anterior) a `28e69a9fb17e` (commit completo `28e69a9fb17e196a23a6db0b2b5633f674b619b3`, segundo o critério de aceite da E07). Análise do histórico do M0: 93 commits à frente, pré-voo **aditivo (código 11)** com o Docker ligado, oasdiff com 20 mudanças, todas `info`, e `docker/` do servidor **sem mudança**. Contrato de **426 para 438 operações** (12 novas; M7 E23 a E27 e E04 do servidor); schemas de 499 para 514, sem remoção; nenhum `oneOf`, `PATCH` ou esquema de segurança novo. Cerca de 14 códigos de erro novos (entre eles `REFUND_REQUIRES_PROVIDER`, `DEPOSIT_SETTLEMENT_IN_PROGRESS`, `LATE_CHECK_OUT_ALREADY_POSTED`, `REFUND_PARTIAL_NOT_SUPPORTED`).
- **Chegaram sem pedido:** a caução por cartão integrada na conta (TEF e Smart POS), a caução no check-in e no walk-in, o acerto da caução antes do check-out, o estorno de cartão Smart POS e TEF e os pedidos ao provedor das pré-autorizações.
- **Etapas novas:**
  - **M0 E07** "Sincronizar com o servidor em `28e69a9fb17e` (rodada 7)", `#pendente`, depende da E06 ("Aguardando o Windows", conta como concluída pela regra 7). Entrega: pin e contrato no commit novo, SDK com 438 operações, catálogo de erros com os códigos novos (a mensagem de `REFUND_REQUIRES_PROVIDER` aponta "Devolver pelo provedor"), corpos do check-in e do walk-in iguais (sem `deposit`, por teste), textos pt-BR dos valores novos de `operation` na tela "Pedidos ao provedor" (`CANCEL_TERMINAL_OPERATION`, `CAPTURE_TERMINAL_AUTHORIZATION`), `PutBodyCompletenessTest` contra o contrato novo, `zeny-front` recriado, `smokeTest` e verificações ao vivo verdes. Revisão humana: sim (fica "Aguardando o Windows", sem segurar o lote). As rotas novas do mock ficam na M8 E09, salvo a rota mínima de cancelamento se uma verificação existente quebrar.
  - **M8 E09 a E16** (leva da rodada 7; o roadmap do M8 passa a ter a M0 E07 como pré-requisito):
    - E09 Provedor falso: pré-autorização, captura, liberação e estorno no Smart POS (depende da E01);
    - E10 Caução integrada no Smart POS, na conta (E09);
    - E11 Caução integrada no TEF, na conta (E10; estende a porta TEF);
    - E12 Caução integrada por cartão no check-in e no walk-in (E11);
    - E13 Acerto da caução antes do check-out (E11);
    - E14 Estorno de cartão pelo provedor, Smart POS e TEF (E09, E11);
    - E15 Pedidos ao provedor das pré-autorizações, na Gestão, com `payments.integration.manage` (E10);
    - E16 Roteiro do M8 e atualização do hotel, leva da rodada 7, revisão humana: sim (E08, E12, E13, E14, E15).
  - Também entram hipóteses H5 a H7 e a decisão D4 (o ADR 0019) no roadmap do M8, e o "Fora de escopo" muda: saem a caução integrada, o estorno e a pré-autorização Smart POS; entram a renovação da caução no fechamento (M7 E28 do servidor, fora do pin) e a caução Pix no check-in (PF-12).
- **Pedidos ao servidor:** **nenhum PF foi atendido nem criado.** PF-01 a PF-08 e PF-10 a PF-14 seguem `aberto`; nenhuma captura do brain cita "atende PF-NN", e nenhum commit do intervalo nem arquivo mudado no servidor cita um `PF-NN`. O PF-14 continua necessário (o `PaymentResponse` não ganhou o provedor da intenção). O **PF-12 ganhou a caução Pix no check-in** como mais uma etapa que espera por ele: fica fora da M8 E12 até a entrega e, entregue, entra numa etapa nova do M8.
- **Condição de produção:** a build que leva a M0 E07 e as E09 a E16 exige o servidor da VPS em `28e69a9fb17e` ou depois. Em 2026-12-03, a tag `inauguracao-2026-12-03` do **servidor** está em `2f1b8bf`, anterior a esse pin (conferida com `merge-base --is-ancestor`, segundo o roadmap). Por isso a leva só vai ao hotel numa atualização posterior, com o servidor atualizado antes do front. Nenhuma tag mudou. Sem fornecedor, as ações integradas não aparecem na tela do hotel.
- **Próximo passo:** o orquestrador começa pela **M0 E07**; depois dela, o roadmap do M8 segue pela **E09**.

## Contexto

Fim da análise automática da rodada 7 do M0 do front desktop do Zeny Hotelmanager (`claude --agent arquiteto`, `development-roadmap` em modo atualização), que fixa o servidor em `28e69a9fb17e` e acrescenta as etapas E09 a E16 ao roadmap do M8. O repositório estava na `main`, com a árvore limpa, após o merge da E08 do M8.

## Origem

- Projeto: ZenyHotelManager-DesktopFront, repositório `/home/caio/repos/ZenyHotelManager-DesktopFront`, branch `main`, commit `ad39d7c2c53d1c47a7c5359dbc8e4027a881a6b9` (`ad39d7c2`).
- Arquivos: `docs/adr/0019-caucao-integrada-e-estorno-de-cartao-no-desktop.md`, `docs/pedidos-servidor.md`, `docs/roadmaps/roadmap-m0-sincronizacao.md`, `docs/roadmaps/roadmap-m8-pagamentos-fiscal-restaurante.md`.

## Por que registrar

Guarda no brain a decisão tomada sem o usuário (para ele revisar) e o estado da M0 E07 e das etapas M8 E09 a E16, para o curador atualizar a nota de estado e decisões do projeto e a de pedidos ao servidor (PF-12).

## Limitações e incertezas

- A decisão é revisável e não foi confirmada pelo usuário.
- Os números (426 para 438 operações, 93 commits, 20 mudanças `info`, pré-voo código 11) vêm do texto dos roadmaps; não rodei o `tools/server-drift.sh` nem li o contrato.
- Não verifiquei o estado da `main` após o commit citado, nem a tag do servidor (`2f1b8bf`); repito o que o roadmap registra.
- Li o corpo do ADR e as seções citadas do M0 (E07 e histórico) e do M8 (cabeçalho, hipóteses, índice, E12 a E16 e histórico); não li as seções E09 a E11 do M8 nem o texto do M0 anterior à linha 1290 da E07 (o contexto da E07 está resumido a partir do que li).

## Possíveis conexões

Complementa a nota de estado e decisões do projeto ZenyHotelManager-DesktopFront (o curador decide qual) e a nota de pedidos ao servidor (PF-12). Capturas relacionadas: `2026-11-30 - ZenyHotelManager-DesktopFront - decisão ADR 0017 e ADR 0018 e análise da rodada 6 do M0 - da19764a`, `2026-11-30 - ZenyHotelManager - pedido do front PF-12 Formas de recebimento integrado disponíveis para o cliente - 4341d6fe` e as capturas do servidor `ZenyHotelManager - atualização m7-pagamentos-fiscal` E04, E23, E24, E25, E26 e E27.
