---
type: capture
status: inbox
created: 2026-11-17
capture_id: decd021b-f0f0-4ee7-841d-f81e65107450
---

# ZenyHotelManager-DesktopFront - decisão ADR 0013 fonte única de permissões por sessão

## Conteúdo capturado

### Decisão: uma fonte de permissões por sessão (ADR 0013, D5 do M3, D2 do roadmap do M4)

Decisão: ADR 0013 "Uma fonte de permissões por sessão: as áreas consomem o `me` lido pela casca", estado "aceita", 2026-11-17. Origem: decisão D5 do M3, tomada na entrevista do fim do lote da M3 E06. O desenho foi fechado pelo usuário em entrevista numa sessão `claude --agent arquiteto`, antes da M4 E01, com as quatro respostas pela opção recomendada. No roadmap do M4, a decisão aparece como D2.

Resumo do agente, do contexto do ADR: no commit `dbeacff`, quatro estados liam `GET /api/v1/auth/me` (fachada `core.account.me()`) numa mesma sessão, cada um pela própria porta e com o próprio tratamento de falha: a casca (`ShellState.reload()`), a área Reservas (`AreaPermissionsState`), a Recepção (`DayPanelState`) e os Recados (`TracesListState`). Na Recepção e nos Recados, a falha da leitura virava conjunto vazio sem aviso e tirava as ações sem dizer por quê (o mesmo defeito que o `A-I1` corrigiu na Reservas na M3 E06). O fato que decide o desenho: a `ShellScreen` só desenha o conteúdo da área quando o `ShellState` saiu de `loading` sem `error`, então toda área desenhada já tem, na casca, um `me` da sessão que deu certo. Nas palavras do ADR: "A segunda leitura não traz informação nova; só traz uma segunda forma de falhar."

Os cinco itens da decisão (resumo do agente, fiel ao ADR):

1. **O estado fica no `ShellState`.** Guarda o conjunto de permissões do `me` que deu certo, em cópia imutável. É atribuído junto com o menu, só quando o `me` e a data operacional dão certo, e é zerado no início de cada `reload()`.
2. **Entrega por parâmetro.** A casca passa o conjunto às áreas como parâmetro do `AreaContent`; os *state holders* o recebem no construtor (como o `WalkInState` já recebe o do painel). Nenhuma área lê o `me` por conta própria: saem as portas `permissions()` de `ReceptionSource`, `AvailabilitySource` e `TracesSource` e as implementações em `ServerConnection`. Nomes, tipo do conjunto e forma do parâmetro ficam com o planejador da etapa.
3. **A falha é da casca.** A falha do `me` é a falha da casca, com o `ErrorState` e o "Tentar de novo" existentes (`ShellState.reload`), que releem tudo. Saem o `AreaPermissionsState`, o `PermissionsNotice` e o fallback "falha vira conjunto vazio" do `DayPanelState` e do `TracesListState`. A regra "nunca conceder sem uma leitura que deu certo" passa a valer pela construção: sem leitura boa, não há área desenhada.
4. **Invalidação pela sessão.** O conjunto vive no `ShellState`, que o `AppRoot` recria a cada `sessionId` (`remember(sessionId)`) e fecha ao sair (`close()` cancela a leitura em voo). Os *state holders* das áreas continuam com a chave `(source, sessionId)`. Nenhum valor sobrevive à troca de sessão. Não há releitura no meio da sessão: mudança de papel vale a partir do próximo login ou do próximo `reload`. Quem decide cada ação continua sendo o servidor (`403` e `APPROVAL_REQUIRED` tratados por ação).
5. **Migração numa etapa própria, antes da M4 E01.** Entra no roadmap do M4 a etapa **E06, "Fonte única de permissões"**, sem dependências e posta antes da E01 no índice. Ela cria a fonte e migra as três áreas (Reservas, Recepção com o walk-in, Recados). A E01 e a E02 passam a depender dela; as áreas novas do M4 já nascem consumindo a fonte.

O `core` não muda: a fachada `account.me()` continua lida só pela casca. A decisão é interna ao módulo `app` e não toca a fronteira do ADR 0008 (fronteira core/sdk).

### Alternativas descartadas (conforme o ADR)

Onde fica o estado:
- **CompositionLocal provido pela casca** (como o `LocalApprovalCoordinator`): muda menos assinaturas, mas a dependência fica implícita, e um teste que esquecer de prover o valor só falha na execução.
- **Cache por sessão no `core`**: contraria o D5, que manda consumir o que o `ShellState` já leu, e põe no `core` um estado de UI que hoje é do `app`.

Falha e "Tentar de novo":
- **Casca expõe Carregando/Falhou/Concedido, e cada área mantém aviso e "Tentar de novo" locais**: preserva a UI da Task 4 da M3 E06, mas o estado "Falhou" nunca chega a uma área desenhada; seria código morto.

Invalidação:
- **Conjunto observável, com as áreas reagindo sem ser recriadas**: prepara uma releitura no meio da sessão que nenhuma etapa pede e abre a corrida entre uma ação em curso e um conjunto que mudou.

Migração:
- **Tudo na M4 E01** (fonte, migração, extração do D4 e turno): um lote a menos, mas o plano passa de três fatias e mistura dois refactors transversais com a primeira tela de dinheiro.
- **A E01 cria a fonte e a usa só no caixa, migração depois**: durante o M4 conviveriam dois padrões, e a Recepção e os Recados manteriam a falha silenciosa.

### Consequências (resumo do agente, do ADR)

- Uma leitura do `me` por sessão, em vez de quatro; a falha passa a ter uma tela só, o `ErrorState` da casca.
- Mudança de comportamento: o aviso `PermissionsNotice` da Reservas (`A-I1` da M3 E06) deixa de existir, porque o caso que cobria deixa de ser possível; a Recepção e os Recados deixam de esconder ações por falha silenciosa; o painel do dia escolhe os tópicos do tempo real pelo conjunto da casca.
- Testes afetados: os do `AreaPermissionsState` e as portas falsas com `permissions()`; vários foram endurecidos pelo testador e, pela regra `C-M6`, quem mexe neles é o testador.
- Os Menores M1, M2 e M5 da revisão final da M3 E06 (levados à M4 E01) apontam para o `AreaPermissionsState`; se a E06 remover esse código antes, o destino deles é "resolvido pela remoção", com o commit citado.
- Telas futuras fora de uma área (por exemplo, o indicador de turno no topo, M4 E01) leem o mesmo conjunto do `ShellState`. Reler no meio da sessão, se um dia for preciso, passa pelo `reload` da casca ou por um ADR novo que reveja o item 4.

### Decisão D4 do M3 levada à M4 E01 (D1 do roadmap do M4)

Decisão (do usuário, 2026-11-17, pela opção recomendada): a regra do "resultado desconhecido" (`A-M10`/`B-M7`), hoje copiada em 8 estados com 3 variantes, vira uma função única no `core`, na **primeira tarefa da M4 E01**, antes da primeira escrita de dinheiro; vão junto o `B-M2a`, o `WalkInState`, a criação sem reserva como `IncompatibleResponse` e os Menores M1, M2 e M4 a M7 da revisão final da M3 E06.

### Mudança de estado do roadmap do M4

- Índice de etapas: E06 "Fonte única de permissões" (`#pendente`, sem dependências) vem antes da E01; a E01 passa a depender da E06, e a E02 da E06 e da E01. Nenhuma tag mudou.
- Consequência prática (resumo do agente, pela regra de escolha do protocolo: primeira etapa `#pendente` com dependências `#concluida`, na ordem do documento): **o próximo orquestrador começa pela M4 E06, não pela E01.**
- Histórico de revisões, entrada de 2026-11-17 (resumo): decisões do fim do M3 levadas ao marco antes da primeira execução (`claude --agent arquiteto`, `development-roadmap` em modo atualização). D2 entra como E06 antes da E01; D1 dá à E01 a primeira tarefa e os critérios de aceite, e a E02 passa a depender da E01; achados da M3 E06 distribuídos pelas etapas E02 a E05; entra a seção "Notas de máquina e de processo"; as restrições ganharam o resultado desconhecido e as permissões, e "Hipóteses e decisões em aberto" ganhou D1 e D2.

## Contexto

Cliente desktop do Zeny Hotel Manager em Compose Multiplatform (módulos `sdk`, `core`, `design`, `app`, `demo-seed`). A decisão saiu da sessão do arquiteto que fechou as decisões pendentes do fim do M3 (D4 e D5) antes da primeira execução do roadmap do M4 (Contas, caixa e check-out).

## Origem

- Projeto: ZenyHotelManager-DesktopFront, repositório local `/home/caio/repos/ZenyHotelManager-DesktopFront`.
- Commit `7d57455404b39863b123f15b78cc325cf2a2f9dd` ("Leva as decisões D4 e D5 do fim do M3 ao roadmap do M4"), integrado na `main` pelo merge `510bc448f977578a23af9f96a979b2900b9ce926` em 2026-11-17.
- Arquivos:
  - `docs/adr/0013-fonte-unica-de-permissoes-por-sessao.md` (ADR inteiro: contexto, decisão, alternativas, consequências);
  - `docs/roadmaps/roadmap-m4-contas-caixa-checkout.md`: linhas D1 e D2 da tabela "Hipóteses e decisões em aberto", última entrada do "Histórico de revisões" e o "Índice de etapas".

## Por que registrar

Registra uma decisão de arquitetura do cliente desktop tomada pelo usuário (onde vivem as permissões da sessão e como a falha da leitura aparece) e a mudança de ordem do roadmap do M4, para que consultas futuras saibam que a próxima execução começa pela E06.

## Limitações e incertezas

- O conteúdo foi lido só nos dois arquivos citados, no estado da `main` em 2026-11-17; o código do app não foi inspecionado.
- O ADR e o roadmap não foram copiados como anexo; o texto integral fica no repositório local acima.
- "Próximo orquestrador começa pela E06" é inferência da ordem do índice e da regra de escolha do protocolo do roadmap, e vale enquanto nenhuma etapa for executada.

## Possíveis conexões

- [[ZenyHotelManager]] (projeto do servidor; o cliente desktop ainda não tem hub próprio no vault).
- [[ZenyHotelManager - Segurança, autenticação e autorização]] (permissões efetivas do lado do servidor).
- [[Decidir pendências do usuário por entrevista com opção recomendada]] (método usado para fechar o desenho).
- Sugestão de destino, para o curador decidir: uma nota de tema de arquitetura/permissões do ZenyHotelManager-DesktopFront, ou o hub do projeto ZenyHotelManager-DesktopFront; nenhuma das duas existe ainda.
