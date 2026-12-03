---
type: capture
status: inbox
created: 2026-11-20
capture_id: dc6ac36e-2001-435a-9a9f-5a30f9f59a45
---

# ZenyHotelManager-DesktopFront - decisão ADR 0014 e ADR 0015 da rodada 4 do M0

## Conteúdo capturado

As duas decisões abaixo foram tomadas pelo usuário em entrevista em 2026-11-20, nas duas pela opção recomendada, numa sessão `claude --agent arquiteto` que fez a análise da rodada 4 do M0. Os dois ADRs estão no estado "aceita".

### Decisão: ADR 0014, o `core` sempre envia explícitos os campos com valor padrão do servidor

Resumo do agente, do contexto do ADR: no servidor em `8c563cda0575` (M6 E20 dele), o `required` dos schemas de requisição passou a sair do DTO. Campo anulável ou com valor padrão no DTO deixou de ser `required`: 34 campos de 26 schemas saíram, e nenhum entrou. O padrão existe só no DTO do servidor (às vezes em texto livre), não como `default:` no contrato. Há dois efeitos no front:

1. O ogen gera esses campos como `Option<T?> = Option.Undefined`, e o `core` e o `demo-seed` deixam de compilar.
2. Nos DTOs que o servidor usa tanto na criação quanto na alteração, um campo omitido num `PUT` recebe o padrão e apaga o valor gravado. Exemplos: `GuestProfileRequest.vip`, `RoomTypeRequest.featureIds`/`displayOrder`, `RoomRequest.featureIds`, `CashPointRequest.blindClose`, `PackageRequest.includedInRate` e `ChecklistRoutineRequest.weekdays`.

Decisão (resumo fiel ao ADR):
- Nas escritas, o `core` e o `demo-seed` enviam explícito (`Option.Some(valor)`) todo campo de requisição que não é `required` mas tem padrão no servidor, tanto na criação quanto na alteração. O valor é o que a tela decidiu. Se a tela não pergunta, vai o valor que o front já enviava. Numa alteração, vai o valor lido do recurso.
- `Option.Undefined` fica só para campo realmente opcional, isto é, anulável e sem padrão (por exemplo, `notes`, `tendered`, `nsu`).
- Um teste da fachada verifica que o corpo traz o campo e que a alteração reenvia o valor lido.
- A cada rodada do M0, a análise lista os campos que entraram no `required` ou saíram dele. A etapa mecânica aplica a regra ao que o front já constrói, e as etapas futuras recebem uma nota.

Alternativas descartadas:
- **Explícito só no `PUT`**: a regra viraria duas, e o resultado da criação dependeria de um padrão do servidor que pode mudar sem aparecer no contrato.
- **Omitir quando o valor é igual ao padrão**: o front teria de manter uma cópia dos padrões, que só existem em texto livre e ficariam defasados a cada M0, e uma divergência apagaria dados sem aviso.
- **Configurar o ogen para gerar esses campos como obrigatórios, ou editar o código gerado**: fere o ADR 0007, pelo qual o `sdk` não tem código escrito à mão e a fonte é o contrato.

Consequências:
- O JSON das escritas que já existem não muda (byte a byte). A troca na M0 E04 é mecânica.
- Nenhum `PUT` do front apaga dados por omissão. Recebem nota a M5 E01 (o `vip` do perfil) e, no M7, a E01, E03, E07 e E08.
- A regra cobre só campos de requisição, e a leitura das respostas não muda.
- Se o servidor separar os DTOs ou publicar `default:` no contrato, a regra continua valendo.

### Decisão: ADR 0015, as tarefas de governança no desktop são da Governanta, do Gerente e da Recepção, e a Camareira fica no mobile

Resumo do agente, do contexto do ADR: o design §1 do front diz que o desktop é o superconjunto do mobile, e o §2 deixa o modo offline fora do desktop. No servidor em `8c563cda0575` entram 41 operações na tag `housekeeping`. Pela D2 da M6 E04 do servidor, a Camareira não lê as tarefas online: ela as vê pela fonte offline `housekeeping-tasks` de `/api/v1/sync`. Como as ações online exigem `If-Match`, sem a lista ela não tem o id nem a versão da tarefa. Assim, o superconjunto não se cumpre para a Camareira sem leitura online nova no servidor ou sem sync no desktop.

Decisão (resumo fiel ao ADR):
1. No desktop, as tarefas são da Governanta, do Gerente e da Recepção, que têm escopo `ALL`. Quando a execução é registrada no desktop, quem a faz é a Governanta ou o Gerente, com `housekeeping.tasks.execute` `ALL`.
2. Um usuário que só tem `OWN` em `housekeeping.tasks.execute` (a Camareira) não vê a área de tarefas: o menu segue as permissões efetivas (ADR 0013). Achados e danos com `housekeeping.occurrences.report` `OWN` não dependem da lista de tarefas, e a M6 E11 confere o que ela consegue fazer ali.
3. Isso fica registrado como exceção ao superconjunto do design §1, e o design ganha uma nota. O offline continua fora do desktop.
4. Não se abre pedido ao servidor. Se o servidor abrir a leitura online com `OWN`, uma rodada do M0 reavalia o ADR.

Alternativas descartadas:
- **Pedir ao servidor a leitura online com `OWN` (`PF-07`)**: a parte da Camareira nasceria `#bloqueada`, à espera de que o servidor revisse uma decisão tomada de propósito.
- **O `core` ler a fonte offline só para a Camareira**: contraria o design §2 e a ARCHITECTURE §9 do servidor, e traria ao `core` o protocolo de sync (versões, *tombstones*, posse).

Consequências:
- O M6 E09 a E11 é desenhado para a Governanta, o Gerente e a Recepção. A Camareira aparece só no teste de que a área não é mostrada.
- O roteiro do M6 não tem passo da Camareira.
- O desktop continua cobrindo todo o contrato online da governança. Só a visão da Camareira, que depende do sync, fica no mobile.

### Resumo da rodada 4 do M0 (resumo do agente)

- O servidor foi de `5e06f16d51ff` para `8c563cda0575`, 174 commits à frente, com pré-voo aditivo (código 11).
- O contrato passou de 335 para 376 operações. As 41 novas estão na tag `housekeeping`, nenhuma saiu e nenhuma existente mudou. Também entra o primeiro `PATCH` do contrato (`adjustAssignmentPlan`).
- 34 campos de requisição saíram do `required` (ADR 0014).
- Há comportamento novo sem mudança no contrato:
  - a entrada estrita: `""` em UUID, inteiro ou booleano dá `400 INVALID_FORMAT`, e datas e instantes só valem como texto ISO;
  - o `409 CONCURRENT_UPDATE`: o servidor desfaz a transação e libera a `Idempotency-Key`.

  A M0 E04 trata os dois pela regressão ao vivo. Pela *ruling* da análise, a M0 E04 também classifica o `CONCURRENT_UPDATE` como `DEFINITIVE`, sem repetição automática.
- A **M0 E04** ("Sincronizar com o servidor em `8c563cda0575`") é `#pendente` e é a próxima etapa do orquestrador, antes da M5 E01. Na lista "Validações acumuladas no Windows", ela entra como item 6, a executar no gate do M5.
- A governança vai para o M6 (E09 a E11, e o marco passa a ter 11 etapas) e para o M7 (E13, e o marco passa a ter 13 etapas).
- Os pedidos PF-01 a PF-06 seguem abertos. Não foi achada nenhuma captura "atende PF-NN".
- Nenhuma tag de etapa mudou.

## Contexto

Este é o cliente desktop do Zeny Hotel Manager, em Compose Multiplatform (módulos `sdk`, `core`, `design`, `app`, `demo-seed`). A análise da rodada 4 do M0 veio depois do M4 e antes do M5, porque a `main` do servidor tinha avançado (regra 3 do README dos roadmaps). Captura anterior do mesmo projeto, ainda na Inbox: [[2026-11-17 - ZenyHotelManager-DesktopFront - decisão ADR 0013 fonte única de permissões por sessão - decd021b]] (`capture_id` `decd021b-f0f0-4ee7-841d-f81e65107450`), que trata de outro assunto e não é equivalente a esta.

## Origem

- Projeto: ZenyHotelManager-DesktopFront, repositório local `/home/caio/repos/ZenyHotelManager-DesktopFront`.
- Commit `7b3537bab06ae4a297e9f44dab82e55a9b8c1863` ("Registra a análise da rodada 4 do M0 (servidor em 8c563cda0575)", trailer `Soul: arquiteto`), na branch `roadmap/m0-rodada-4-analise`, **ainda não integrado na `main`** em 2026-11-20.
- Arquivos lidos:
  - `docs/adr/0014-campos-com-padrao-sempre-explicitos.md`;
  - `docs/adr/0015-tarefas-de-governanca-sem-a-camareira-no-desktop.md`;
  - `docs/roadmaps/roadmap-m0-sincronizacao.md`, seção "E04 — Sincronizar com o servidor em `8c563cda0575` (rodada 4)", parte "Contexto" (lida pelo diff do commit);
  - `docs/roadmaps/README.md`, última entrada do "Histórico de revisões" (2026-11-20).

## Por que registrar

São duas decisões de arquitetura do cliente desktop tomadas pelo usuário. A primeira é uma regra permanente do `core` para escritas, que vale em toda rodada do M0. A segunda é uma exceção registrada ao princípio do superconjunto. A captura também registra o novo estado do roadmap: a próxima execução começa pela M0 E04.

## Limitações e incertezas

- O commit ainda não está na `main`. Se a branch mudar antes do merge, o texto dos ADRs pode mudar.
- Os ADRs e o roadmap não foram copiados como anexo. O texto integral está só no repositório local acima.
- Os resumos acima são do agente. O código não foi inspecionado, e as contagens (34 campos, 41 operações, 48 códigos de erro) são da análise do arquiteto, não verificadas aqui.

## Possíveis conexões

- Notas afetadas (sugestão para o curador):
  - **Hub `ZenyHotelManager-DesktopFront`: não existe no vault** (só há `10 Projects/ZenyHotelManager.md`, do servidor). Se for criado, as seções "Estado" e "Próximos passos" devem dizer que o M4 está concluído (a M4 E05 aguarda o Windows) e que a próxima etapa é a M0 E04 e depois o M5. Devem citar também os ADRs 0013 a 0015 e os PF-01 a PF-06 abertos.
  - **Nota de tema do front sobre convenções do `core` ou do contrato: não existe** (não há nenhuma nota de tema do DesktopFront em `20 Knowledge/`). A regra do ADR 0014 caberia numa futura nota "ZenyHotelManager-DesktopFront - Convenções do core e do SDK", junto com a fronteira core/sdk (ADR 0008), o uso do ogen (ADR 0007) e a regra única do resultado desconhecido (M4 E01).
- Do lado do servidor:
  - [[ZenyHotelManager - Convenções de API]]: a regra do `required` gerado do DTO, a entrada estrita e o `CONCURRENT_UPDATE` (M6 E20 e E21 do servidor) são o fato que motivou o ADR 0014;
  - [[ZenyHotelManager - Módulo housekeeping]] e [[ZenyHotelManager - Sincronização offline]]: as permissões de governança e a leitura offline da Camareira, que motivaram o ADR 0015;
  - [[ZenyHotelManager - Segurança, autenticação e autorização]]: os escopos `ALL` e `OWN`.
- [[Decidir pendências do usuário por entrevista com opção recomendada]]: o método usado para fechar as duas decisões.
