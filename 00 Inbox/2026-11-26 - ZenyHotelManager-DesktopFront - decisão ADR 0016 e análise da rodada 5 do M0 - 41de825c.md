---
type: capture
status: inbox
created: 2026-11-26
capture_id: 41de825c-6194-4fbe-99fe-e0f6b8f6d268
---

# ZenyHotelManager-DesktopFront - decisão ADR 0016 e análise da rodada 5 do M0

## Conteúdo capturado

A decisão abaixo foi tomada pelo usuário em entrevista em 2026-11-26, pela opção recomendada, numa sessão `claude --agent arquiteto` que fez a análise da rodada 5 do M0. O ADR está no estado "aceita".

### Decisão: ADR 0016, numa alteração por substituição o `core` reenvia o valor lido de todo campo que a tela não edita

Resumo do agente, do contexto do ADR: no servidor em `c942a356df5f` (M6 E22 dele), a reserva ganhou a hora prevista de chegada, `expectedArrivalTime`. O campo entrou em `ReservationRequest`, `ReservationChangeRequest`, `ReservationResponse` e `ReservationStateResponse`. Ele é anulável e não tem valor padrão. O contrato diz, em `ReservationChangeRequest.expectedArrivalTime` (citação literal do ADR): "Como os pedidos especiais, a alteração substitui: ausente ou nula apaga a hora."

Hoje a fachada da alteração (`BookingsFacade.changeRequestOf`, no `core`) não manda o campo. Pelo item 2 do ADR 0014, isso estaria certo, porque `Option.Undefined` fica para o campo anulável e sem padrão. Mas o mesmo ADR 0014 promete que "nenhum `PUT` do front apaga dado por omissão". Com o pin novo, as duas frases se contradizem: a primeira alteração feita pelo desktop apagaria a hora gravada por outro cliente (o app mobile ou, no M8 do servidor, as OTAs). O problema vale para qualquer `PUT`, porque cada rodada do M0 pode acrescentar um campo anulável num schema que o front já envia. Os `PUT` usados hoje com campos fora do `required` são:
- no `core`: `updateCompany`, `updateFolio`, `updateGuest`, `recordGuestSensitiveData`, `changeReservation` e `updateTrace`;
- no `demo-seed`: `updateHotel` e `updateHotelTaxSettings`.

Decisão (resumo fiel ao ADR). Numa **alteração por substituição**, isto é, o `PUT` de um recurso que a tela leu antes, o `core` manda explícito todo campo da requisição, inclusive os anuláveis sem padrão:
1. Campo que a tela edita: vai o valor que a tela decidiu. "Apagar" é `null` explícito, por decisão da tela, e nunca `""` (entrada estrita do servidor).
2. Campo que a tela não edita: vai o **valor lido** do recurso, mesmo que seja nulo. O state holder guarda a leitura que abriu a edição e a passa à fachada. Com `If-Match`, essa leitura é a mesma versão que o `PUT` substitui.
3. `Option.Undefined` numa alteração só vale quando o contrato descreve a ausência como "mantém o atual", como no segredo que a leitura nunca devolve (`PaymentProviderSettingsRequest.clientSecret`).
4. Na criação, nada muda: segue o ADR 0014.
5. Um teste da fachada verifica a regra: a alteração que não mexe no campo reenvia o valor lido, e a que o apaga manda `null`.
6. A cada rodada do M0, a análise lista os campos que entraram nos schemas dos `PUT` que o front já usa. A etapa mecânica aplica a regra, e as etapas pendentes que vão escrever outros `PUT` recebem uma nota.

O `demo-seed` não altera recurso lido, porque escreve a configuração inicial de um banco novo. A regra só vale para ele quando ele relê um recurso para alterá-lo.

Alternativas descartadas:
- **Expor o campo na tela já, na etapa mecânica**: poria trabalho de tela numa etapa de sincronização, e o próximo campo novo num `PUT` traria o mesmo problema, por falta de regra geral. A tela da hora prevista fica com a M6 E14.
- **Aceitar o apagamento até uma etapa expor o campo**: o risco imediato é baixo, porque o desktop é hoje o único cliente que altera reservas. Mas apagaria sem aviso o dado de outro cliente, contra o que o ADR 0014 promete.
- **Mudar o item 2 do ADR 0014 só para a reserva**: criaria duas regras para o mesmo caso, e a escolha dependeria de ler o texto de cada campo no contrato.

Consequências:
- O ADR 0014 continua valendo para os campos com padrão. O ADR 0016 fecha a lacuna dos anuláveis sem padrão nas alterações, e "nenhum `PUT` do front apaga dado por omissão" passa a valer também para eles.
- A M0 E05 aplica a regra ao `expectedArrivalTime` da alteração de reserva e confere os outros `PUT` do `core`, corrigindo com teste o que faltar.
- Recebem nota as etapas que vão escrever `PUT`, como as ordens de serviço da M6 E12 e os cadastros do M7.
- O JSON das alterações fica um pouco maior, e a leitura das respostas não muda.
- Se o servidor um dia aceitar `PATCH` com mesclagem nesses recursos, a regra continua valendo para os `PUT`.

Relações do ADR: estende o ADR 0014. Relacionados: ADR 0007 (gerador do SDK) e ADR 0008 (fronteira core/sdk). Design: spec §6.1 e §6.2.

### Estado depois da análise da rodada 5 do M0 (resumo do agente, a partir dos roadmaps)

- **Pin:** continua em `8c563cda0575` (conferido em `api/server-pin.properties`) até a M0 E05 ser executada. A E05 vai fixar `c942a356df5f959e064589cef79e3c8e3cdb0f50`.
- **Servidor:** `c942a356df5f` está 184 commits à frente do pin. O pré-voo deu aditivo (código 11), e o oasdiff achou 56 mudanças, todas `info`. O contrato passa de 376 para 415 operações. Nenhuma existente mudou, e nenhum campo entrou no `required` ou saiu dele. As 39 novas estão nas tags `maintenance` (13), `reporting` (13), `payments` (9) e `billing`/`receipt-requests` (4). Também há respostas em `text/csv` e XLSX e o esquema de segurança `paymentsWebhookToken`, usado só pelo webhook Pix, que fica fora do desktop.
- **M0 E05** ("Sincronizar com o servidor em `c942a356df5f` (rodada 5)"), `#pendente`: depende da M0 E04, que conta como concluída pela regra 7. Escopo:
  - trocar o pin e o contrato e regenerar o SDK com as 415 operações;
  - aplicar o ADR 0016 na alteração de reserva e auditar os outros `PUT`;
  - ampliar o catálogo de erros com cerca de 24 códigos novos;
  - rever `tools/server-env/` diante do `docker/gate/` novo do servidor;
  - rodar o `smokeTest` e as verificações ao vivo contra o servidor novo.
- **Ordem de execução:** o próximo orquestrador começa pela M0 E05 e depois segue para a M6 E01.
- **Windows:** a M0 E05 entra como item 8 da lista "Validações acumuladas no Windows" quando for executada. Ela vai para a mesma execução dos itens 5 a 7 (M4 E05, M0 E04 e M5 E05), no gate do M6 (M6 E07), com o `roteiro-m6.md`. Com isso, os itens 5 a 7 passam a ser validados em `c942a356df5f`.
- **M6 passa a 14 etapas**, agrupadas em blocos A, B e C:
  - novas no bloco C: E12 (ordens de serviço da manutenção, com bloqueio da UH em OOO/OOS), E13 (relatórios operacionais, exportação em CSV e XLSX e o arquivo do PDF do dia) e E14 (hora prevista de chegada nas telas);
  - E08 ampliada: as pendências antes de fechar (`/reports/end-of-day-pending`, com o `receiptRequests` do Pix "a alocar") e as 11 etapas do fechamento;
  - o gate E07 passa a depender de E12, E13 e E14;
  - novas hipóteses: H5 (o SDK dá acesso aos bytes do CSV e do XLSX) e H6 (usuário Manutenção no seed).
- **M7 passa a 15 etapas**, com o novo bloco D: E14 (provedores de pagamento, com `Revisão humana: sim`) e E15 (Pix na conta, que depende da E14). O gate E11 passa a depender da E15, e na tabela de cobertura o webhook Pix aparece como "provedor de pagamento".
- **Ruling (H4 do M7):** o `zeny-front` não liga o `FAKE_PSP` nem cria mock do provedor Pix, pelo mesmo critério do `fnrh-mock`. A rodada do M0 antes do M7 reavalia a questão. Adotar uma peça de runtime nova será decisão do usuário, por entrevista. Até lá, a demo mostra a recusa `PAYMENT_PIX_NOT_CONFIGURED`, e o caminho feliz é provado por teste com repositório falso.
- **Divisão dos marcos:** o M6 e o M7 passaram da referência de 12 etapas. A divisão de cada um em dois arquivos fica para o usuário decidir.
- **Regra 5 do README:** o fechamento passa a gravar o snapshot e o PDF do dia.
- **Pedidos ao servidor:** de PF-01 a PF-06, todos seguem abertos. Não foi achada nenhuma captura "atende PF-NN", e nenhum pedido novo foi aberto.
- Nenhuma tag de etapa mudou.

## Contexto

Este é o cliente desktop do Zeny Hotel Manager, em Compose Multiplatform (módulos `sdk`, `core`, `design`, `app` e `demo-seed`). A análise da rodada 5 do M0 veio depois do M5 e antes do M6, porque a `main` do servidor tinha avançado (regra 3 do README dos roadmaps). Esta captura continua a [[2026-11-20 - ZenyHotelManager-DesktopFront - decisão ADR 0014 e ADR 0015 da rodada 4 do M0 - dc6ac36e]] (`capture_id` `dc6ac36e-2001-435a-9a9f-5a30f9f59a45`), ainda na Inbox. Não é equivalente a ela: trata de outra rodada e de outro ADR, mas estende o ADR 0014 registrado lá.

## Origem

- Projeto: ZenyHotelManager-DesktopFront, repositório local `/home/caio/repos/ZenyHotelManager-DesktopFront`.
- Commit `ed2d57cdc21e7e74038e2776cd79bc88d955f702` ("Registra a análise da rodada 5 do M0 (servidor em c942a356df5f)", trailer `Soul: arquiteto`), na branch `roadmap/m0-rodada-5-analise`, **ainda não integrado na `main`** em 2026-11-26, segundo quem pediu a captura.
- Arquivos lidos:
  - `docs/adr/0016-alteracao-reenvia-o-valor-lido.md`, lido inteiro;
  - `docs/roadmaps/roadmap-m0-sincronizacao.md`, seção "E05 — Sincronizar com o servidor em `c942a356df5f` (rodada 5)" e a última entrada do "Histórico de revisões" (2026-11-26);
  - `docs/roadmaps/README.md`, a última entrada do "Histórico de revisões" e o item 8 de "Validações acumuladas no Windows";
  - as entradas de 2026-11-26 dos históricos de `docs/roadmaps/roadmap-m6-governanca-operacao.md` e `docs/roadmaps/roadmap-m7-gestao-cadastros.md`, e o índice de etapas dos dois (lidos pelo diff do commit);
  - `api/server-pin.properties`, para confirmar o pin atual.

## Por que registrar

O ADR 0016 é uma decisão de arquitetura do cliente desktop tomada pelo usuário. Ele cria uma regra permanente do `core` para toda alteração por substituição e completa o ADR 0014. A captura também registra o novo estado do roadmap: a próxima execução começa pela M0 E05, o M6 e o M7 cresceram, e há a ruling do Pix no `zeny-front`.

## Limitações e incertezas

- O commit ainda não está na `main`. Se a branch mudar antes do merge, o texto do ADR e dos roadmaps pode mudar.
- O ADR e os roadmaps não foram copiados como anexo. O texto integral está só no repositório local acima.
- Os resumos são do agente. O código não foi inspecionado. As contagens (184 commits, 56 mudanças, 415 operações, 39 novas, cerca de 24 códigos de erro) vêm da análise do arquiteto e não foram verificadas aqui.
- A existência de notas no vault foi conferida pelos nomes dos arquivos em `10 Projects/` e `20 Knowledge/`, sem busca no conteúdo.

## Possíveis conexões

- Notas afetadas (sugestão para o curador):
  - **Hub `ZenyHotelManager-DesktopFront`: ainda não existe no vault.** `10 Projects/` tem só `ZenyHotelManager.md` (o servidor) e `TCC.md`. Se o hub for criado:
    - "Estado" deve trazer: M5 aguardando o Windows; análise da rodada 5 feita; pin em `8c563cda0575` até a M0 E05; M6 com 14 etapas e M7 com 15; PF-01 a PF-06 abertos;
    - "Próximos passos" deve trazer: M0 E05, depois M6 E01; a validação acumulada no Windows (itens 5 a 8) no gate do M6; a divisão do M6 e do M7 em dois arquivos, que o usuário ainda vai decidir;
    - deve citar os ADRs 0013 a 0016.
  - **Nota de tema do front sobre as convenções do `core` e do contrato: ainda não existe.** Nenhuma nota de `20 Knowledge/` tem DesktopFront no nome. O ADR 0016 entraria, ao lado do ADR 0014, na futura nota "ZenyHotelManager-DesktopFront - Convenções do core e do SDK" sugerida pela captura da rodada 4. As duas regras de escrita seriam: com padrão, explícito; numa alteração, o valor lido.
- Do lado do servidor:
  - [[ZenyHotelManager - Convenções de API]]: o `PUT` que substitui o recurso e a entrada estrita;
  - [[2026-11-19 - ZenyHotelManager - atualização m6-operacao-fechamento E22 - cbcd0417]]: a hora prevista de chegada e o aviso ao front que motivou o ADR 0016;
  - [[ZenyHotelManager - Módulo endofday]] e [[2026-11-20 - ZenyHotelManager - atualização m6-operacao-fechamento E13 - a78fbc91]]: as 11 etapas e as pendências do fechamento (M6 E08 do front);
  - [[2026-11-19 - ZenyHotelManager - atualização m6-operacao-fechamento E07 - 6f2fe13e]] e [[2026-11-19 - ZenyHotelManager - atualização m6-operacao-fechamento E08 - 5197dad3]]: as ordens de serviço (M6 E12 do front);
  - [[2026-11-20 - ZenyHotelManager - atualização m6-operacao-fechamento E09 - af56646e]] e [[2026-11-20 - ZenyHotelManager - atualização m6-operacao-fechamento E23 - c0ccfce5]]: os relatórios e o arquivo do PDF do dia (M6 E13 do front);
  - [[2026-11-23 - ZenyHotelManager - atualização m7-pagamentos-fiscal E01 - 1985b140]], [[2026-11-23 - ZenyHotelManager - atualização m7-pagamentos-fiscal E14 - e9a1a4e4]], [[2026-11-23 - ZenyHotelManager - atualização m7-pagamentos-fiscal E02 - b393d9ac]] e [[2026-11-24 - ZenyHotelManager - atualização m7-pagamentos-fiscal E15 - bb77521a]]: os provedores, o `FAKE_PSP` e o Pix na conta (M7 E14 e E15 do front e H4);
  - [[ZenyHotelManager - Segurança, autenticação e autorização]]: as permissões novas `maintenance.*`, `reporting.*` e `payments.*`.
- [[Decidir pendências do usuário por entrevista com opção recomendada]]: o método usado para fechar o ADR 0016.
