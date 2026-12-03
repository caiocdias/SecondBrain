---
type: capture
status: inbox
created: 2026-11-30
capture_id: da19764a-cf76-43c0-a529-ffa9acf983e1
---

# ZenyHotelManager-DesktopFront - decisão ADR 0017 e ADR 0018 e análise da rodada 6 do M0

## Conteúdo capturado

Resumo do agente, a partir dos documentos do repositório (nada além deles).

### Natureza das decisões

Decisão: os ADR 0017 e 0018 foram tomados pelo arquiteto pela opção recomendada, na análise automática da rodada 6 do M0, **sem o usuário** (rodada automática, regra 10 do README dos roadmaps). Ambos estão em estado "aceita, revisável", datados de 2026-11-30. Se o usuário preferir outra opção, as etapas afetadas mudam antes de executar.

### ADR 0017 - Cartão no desktop: nenhum número de cartão, terminal TEF por uma porta local e tokenização pelo componente do provedor

Arquivo: `docs/adr/0017-cartao-no-desktop-sem-numero-do-cartao.md`. Etapas que aplicam: M8 E02, E03, E05 e E06.

- **Contexto:** o servidor em `db424c51c752` trouxe o cartão integrado em dois modos e o token de cartão para garantia de reserva.
  - TEF: o terminal é do hotel; o servidor cria a intenção (`POST /folios/{folioId}/receipt-requests` com `card: {mode: TEF}`) e o cliente passa a venda no terminal e a reporta em `POST …/receipt-requests/{id}/card-result`, num contrato de duas fases. O cliente só confirma a venda no terminal depois de `RECORDED`; em `DISCREPANCY` e nas recusas listadas desfaz; em `409 CARD_REPORT_CONFLICT` não desfaz. A venda fica `UNVERIFIED` até a conciliação.
  - Smart POS: o terminal é do adquirente; o servidor manda a order e confirma pela consulta ao provedor; o cliente só escolhe o terminal (`GET /card-terminals`) e acompanha.
  - Token de cartão: `POST /reservations/{id}/card-tokens` guarda o token gerado pelo componente do provedor; o servidor não tem operação de tokenização.
  - Guarda de PAN (M7 E21 do servidor, RNF-10): o servidor nunca recebe número de cartão; texto que pareça PAN dá `400 CARD_NUMBER_NOT_ACCEPTED`.
  - Nenhum fornecedor escolhido (Q-05 do servidor em aberto; adaptadores reais M7 E09 e E10 do servidor `#bloqueada`). O servidor só tem o provedor falso `FAKE_PSP` (Pix, devolução Pix e Smart POS); TEF e tokenização não têm falso no servidor.
- **Decisão:**
  1. O desktop nunca captura, guarda nem transmite número de cartão ou CVV; nenhuma tela tem campo para eles, nem em demonstração. Só vê o que o terminal devolve (NSU, autorização, bandeira, 4 últimos, código de recusa).
  2. O terminal TEF entra por uma porta local do `app` (não do `core`, para respeitar o ADR 0008), com as operações passar a venda, confirmar e desfazer. Até haver fornecedor, a única implementação é um simulador (aprova ou recusa por escolha do operador, dados fictícios coerentes), ligado só por configuração explícita da estação: o pacote de demonstração liga, o de produção (`tools/prod-package/`) nunca, com verificação do pacote. Terminal TEF configurado por estação; sem ele a ação TEF não aparece. A tabela de decisão por `outcome` e `code` do `card-result` fica num só lugar, testada caso a caso contra o contrato.
  3. O Smart POS não precisa de porta local; a ação aparece só quando `GET /card-terminals` devolve algum terminal.
  4. A tokenização para garantia espera o fornecedor. Até lá o desktop lista e remove tokens, e o `demo-seed` registra um token fictício pela API.
- **Alternativas descartadas:**
  - O operador digitar o resultado do TEF lido do comprovante (o contrato supõe terminal que espera a confirmação; o recebimento manual com cartão do M4 já cobre; digitar erra fácil).
  - Formulário de cartão no desktop, mesmo só para o provedor falso (ensina o caminho errado, põe o desktop no escopo do PCI-DSS, e a guarda de PAN recusaria).
  - A porta do TEF no `core` (contra o ADR 0008).
  - Mostrar sempre as ações de cartão integrado e deixar o servidor recusar (botão que sempre falha em produção sem fornecedor).
- **Consequências:**
  - A primeira integração com TEF real é uma etapa nova, com fornecedor escolhido; troca o simulador por um adaptador na mesma porta; decisão de arquitetura que espera o usuário.
  - A recuperação de venda interrompida segue o terminal real; o simulador desfaz a venda pendente na abertura seguinte (regra registrada no plano da M8 E03).
  - Em produção sem fornecedor, nada muda nas telas de recebimento.
  - A M8 E06 nasce `#bloqueada` até a escolha do provedor de cartão.
  - Revisável: se o usuário preferir outra opção, M8 E02, E03, E05 e E06 mudam antes de executar.

### ADR 0018 - O `zeny-front` sobe o mínimo do servidor novo e liga o provedor falso de pagamentos

Arquivo: `docs/adr/0018-zeny-front-minimo-e-provedor-falso.md`. Estende o ADR 0003. Etapas que aplicam: M0 E06 (item 1) e M8 E01 (item 2).

- **Contexto:** entre `c942a356df5f` e `db424c51c752` o `docker/compose.yaml` do servidor passou a ser o de produção (M8 E10, E11, E14 e E18 do servidor): serviço `migrate` de uso único, três papéis de banco, `db` construído com `archive_command` do pgBackRest e dependente do `backup-target-certs`, serviços `backup`, `storage-mirror`, `prometheus` e `alertmanager`, destino simulado do backup (profile `backup-target-local`) e cerca de vinte variáveis novas no `docker/.env.example`, várias exigidas como segredo. O notebook tem 14 GB e pouca memória livre, e o pacote do Windows leva as imagens salvas. O servidor também ganhou Smart POS, devolução Pix e token de cartão, todos dependentes de provedor; o único é o `FAKE_PSP`, adaptador HTTP real (`FakePspWire`, `FakePspTerminalWire`) contra WireMock nos testes do servidor, que só existe com `zeny.payments.allow-fake-provider=true` e recusa produção. O `docker/gate/` do servidor ainda não traz esse mock (gate do M7 dele, E12, pendente). A ruling H4 da rodada 5 deixou o `FAKE_PSP` desligado no `zeny-front` e mandou reavaliar nesta rodada; o prompt da rodada automática (decisão do usuário em 2026-11-28) pede que etapas dependentes de fornecedor usem o provedor falso do servidor.
- **Decisão:**
  1. Serviços: o `zeny-front` sobe só o que a `api` precisa para responder e o que o `db` exige para subir. Backup, espelho de anexos, Prometheus e Alertmanager ficam fora quando o override consegue tirá-los sem editar o compose do servidor. Se o `db` não sobe sem a cadeia do backup, ela sobe com o destino simulado do profile `backup-target-local` e padrões de desenvolvimento. Segredos novos gerados pelo `gen-env.sh` (H4 do M0). A M0 E06 registra no handoff, serviço por serviço, o que subiu e por quê. As imagens salvas para o Windows acompanham.
  2. Provedor falso: o `zeny-front` liga o `FAKE_PSP` como provedor Pix e de cartão, com terminais Smart POS de demonstração e TEF habilitado. O mock HTTP do protocolo do `FAKE_PSP` (WireMock, imagem fixada por digest) entra em `tools/server-env/`, só no projeto `zeny-front`, com ações documentadas para aprovar ou recusar cobrança, devolução e order (M8 E01). O pacote de produção nunca leva o mock nem a configuração do `FAKE_PSP`, com teste que prova. Os stubs seguem o protocolo do commit fixado; cada rodada do M0 compara `FakePspWire` e `FakePspTerminalWire` entre os pins. Quando o servidor publicar mock reaproveitável no `docker/gate/` (pedido PF-13), o front passa a usá-lo e o seu sai.
- **Alternativas descartadas:**
  - Subir o compose inteiro do servidor (mais imagens e memória, serviços que a demonstração não usa).
  - Manter a H4, sem provedor no `zeny-front` (telas de cartão, devolução e token só provadas com repositório falso; contra o pedido do usuário).
  - Esperar o mock do servidor (PF-13), sem data; todas as telas do M8 ficariam paradas.
  - Um provedor falso dentro do desktop (não testaria o servidor de verdade; código de simulação ficaria no app).
- **Consequências:**
  - `tools/server-env/` ganha uma peça de runtime, o mock, que o front mantém até o PF-13; se o `FakePspWire` mudar, as verificações ao vivo quebram até a rodada seguinte acertar os stubs.
  - O roteiro de demonstração passa a mostrar Pix (M7 E15), Smart POS, devolução e lista de tokens; a aprovação vem de ação explícita no mock.
  - O `zeny-front` deixa de ser igual à produção em pagamentos (lá não há provedor até haver fornecedor); as telas tratam os dois casos.
  - Revisável: se o usuário preferir manter a H4, a M8 E01 sai e as M8 E02, E04 e E05 voltam a provar o caminho feliz só por teste.

### Análise da rodada 6 do M0

Fonte: tabela "Rodadas de análise do M0" de `docs/pedidos-servidor.md`, `docs/roadmaps/roadmap-m0-sincronizacao.md` e `docs/roadmaps/roadmap-m8-pagamentos-fiscal-restaurante.md`.

- Data 2026-11-30. Servidor fixado passará de `c942a356df5f` (pin anterior) a `db424c51c752`. Contrato de 415 para 426 operações; pré-voo aditivo (código 11), segundo a descrição do pedido de captura (o dado "pré-voo aditivo código 11" não está nas tabelas lidas; ver limitações).
- Pedidos: PF-09 entregue sem citação (procedimento em `docs/operacao/implantacao.md` do servidor, commit `62e5c25`, na `main` desde antes de `db424c51c752`). PF-01 a PF-08, PF-10 e PF-11 seguem `aberto` (nenhuma captura do brain cita "atende PF-NN"; nenhum commit do intervalo nem documento da `main` do servidor cita `PF-NN`). Pedidos novos: PF-12 (formas de recebimento integrado disponíveis para o cliente) e PF-13 (mock do `FAKE_PSP` reaproveitável no `docker/gate/`), publicados em capturas próprias.
- Chegaram sem pedido: cartão TEF e Smart POS, devolução Pix, token de cartão, guarda de PAN e simulação do expurgo (11 operações; M7 E03, E16 a E22 e M8 E16 do servidor) e o compose de produção (M8 E10, E11, E14 e E18 do servidor).
- **M0 E06** (`docs/roadmaps/roadmap-m0-sincronizacao.md`), "Sincronizar com o servidor em `db424c51c752` (rodada 6)", `#pendente`, depende da E05. Entrega: pin e contrato em `db424c51c752`, SDK com 426 operações (webhook do terminal caracterizado), catálogo de erros com os códigos novos, `tools/server-env/` refeito para o compose novo pelo ADR 0018, `smokeTest` e verificações ao vivo verdes contra o servidor novo. **Só começa a partir de 2026-12-04, pela regra 9.** (O M0 E04 e E05 aparecem `#em-andamento` no índice lido.)
- **Roadmap novo** `docs/roadmaps/roadmap-m8-pagamentos-fiscal-restaurante.md` (branch de execução `roadmap/m8-pagamentos-fiscal-restaurante`, criado em 2026-11-30), 8 etapas:
  - Bloco A: E01 Provedor falso de pagamentos no `zeny-front`.
  - Bloco B (prioridade 1): E02 Cartão no terminal Smart POS e cartão nos pagamentos; E03 Cartão no terminal TEF; E04 Devolução Pix pelo provedor; E05 Garantia com cartão na reserva (lista e remoção); E06 Registro do token pelo componente do provedor, **`#bloqueada`** pelo fornecedor de cartão (D1, Q-05 do servidor).
  - Bloco C: E07 Simulação do expurgo dos dados sensíveis.
  - Fechamento: E08 Roteiro do M8 e atualização do hotel.
  - Pré-requisito: a etapa mecânica mais recente do M0 (hoje a E06) `#concluida`, ou `#em-andamento` só "Aguardando o Windows" (conta como concluída pela regra 7). **Exceção à regra 1** da regra 10 do README: o marco não espera o gate do M7 (decisão do usuário em 2026-11-28). D3 (leitura do pré-requisito) também foi tomada pela opção recomendada, revisável.
  - Fora de escopo até o servidor entregar: caução integrada, estorno/cancelamento de cartão, conciliação, fiscal (NFS-e, NFC-e), adaptadores reais, restaurante, channel manager, webhook do terminal e mobile.

## Contexto

Fim da análise automática da rodada 6 do M0 do front desktop do Zeny Hotel Manager (`claude --agent arquiteto`, `development-roadmap`), que fixa o servidor em `db424c51c752` e cria o roadmap do M8.

## Origem

- Projeto: ZenyHotelManager-DesktopFront, repositório `/home/caio/repos/ZenyHotelManager-DesktopFront`, branch `main`, commit `377a247ef3463e29c386f61e43229355aee79655`.
- Arquivos: `docs/adr/0017-cartao-no-desktop-sem-numero-do-cartao.md`, `docs/adr/0018-zeny-front-minimo-e-provedor-falso.md`, `docs/pedidos-servidor.md`, `docs/roadmaps/roadmap-m0-sincronizacao.md`, `docs/roadmaps/roadmap-m8-pagamentos-fiscal-restaurante.md`.

## Por que registrar

Guarda no brain as duas decisões tomadas sem o usuário (para ele revisar) e o estado do M0 E06 e do M8, para o curador atualizar a nota de estado e decisões do projeto.

## Limitações e incertezas

- As decisões são revisáveis e não foram confirmadas pelo usuário.
- "415 para 426 operações" e "pré-voo aditivo código 11" vêm do pedido de captura e do título da E06 (SDK com 426 operações); o resultado do `tools/server-drift.sh` não foi relido por mim.
- Não verifiquei o estado da `main` após o commit citado.

## Possíveis conexões

Complementa a nota de estado e decisões do projeto ZenyHotelManager-DesktopFront (o curador decide qual). Capturas relacionadas: `2026-11-26 - ZenyHotelManager-DesktopFront - decisão ADR 0016 e análise da rodada 5 do M0 - 41de825c` e as capturas dos pedidos PF-12 e PF-13 publicadas junto.
