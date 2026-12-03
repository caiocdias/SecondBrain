---
type: capture
status: inbox
created: 2026-12-03
capture_id: 7a1c5df7-c1fe-420b-b58b-28fb853d1806
---
# ZenyHotelManager-DesktopFront - migração para o repositório

## Conteúdo capturado

Resumo do agente: o conhecimento técnico do projeto [[ZenyHotelManager-DesktopFront]] passou a viver no repositório, pela skill `brain:migrar-projeto`, com o ok do usuário em 2026-12-03.

### No repositório

Commit `a1984678` na `main` de `/home/caio/repos/ZenyHotelManager-DesktopFront` ("docs: move project knowledge into the repository"), sem push. Arquivos:

- `docs/ARCHITECTURE.md` (criado): módulos e fronteiras, fluxos principais, servidor fixado e M0, ambiente, pacotes, testes e build.
- `docs/modules/core.md`, `docs/modules/design.md`, `docs/modules/app.md`, `docs/modules/demo-seed.md` (criados). O `sdk` não ganhou doc: o ADR 0007 cobre o que o código não mostra.
- `.claude/rules/core.md`, `app.md`, `design.md`, `demo-seed.md`, `sdk.md` (criados): regras curtas por pasta.
- `.claude/verificacao.json` (criado): rápida `./gradlew test ktlintCheck detekt`, gate `./gradlew build && bash tests/run.sh`, `timeout_s` 900.
- `CLAUDE.md` (reescrito, 62 linhas): seções "Armadilhas" e "Onde está cada coisa"; mantém as seções, a tabela de comandos e as proibições que os testes de `tests/*.sh` conferem.
- Nenhum ADR novo: as decisões das notas e das capturas já estavam nos ADRs 0001 a 0019 do repositório.
- `.claude/settings.json` não existe no repositório; não havia hook do `load-brain.py` a remover.

Verificação: gate do projeto verde (`BUILD SUCCESSFUL`; `tests/run.sh` com 104 arquivos, 0 falhas, 1 caso pulado por falta do `busybox`). `check_roadmap.py` verde nos roadmaps M0 a M4 e M6 a M8; no M5, erro na linha 480 (ver "Limitações").

### O que o repositório substitui (para a curadoria mover para `90 Archive/`)

Notas de `20 Knowledge/`:

- [[ZenyHotelManager-DesktopFront - Arquitetura e decisões (ADRs 0001 a 0010)]]
- [[ZenyHotelManager-DesktopFront - Sincronização com o servidor (M0) e pedidos PF-NN]]
- [[ZenyHotelManager-DesktopFront - Marcos, roadmaps e demo]]
- [[ZenyHotelManager-DesktopFront - Processo de execução (ADRs 0011 e 0012)]], exceto as interpretações listadas abaixo

Capturas pendentes de `00 Inbox/` (o texto delas está nos ADRs e roadmaps do repositório):

- [[2026-11-17 - ZenyHotelManager-DesktopFront - decisão ADR 0013 fonte única de permissões por sessão - decd021b]] (capture_id: decd021b-f0f0-4ee7-841d-f81e65107450): ADR 0013 e roadmap M4.
- [[2026-11-20 - ZenyHotelManager-DesktopFront - decisão ADR 0014 e ADR 0015 da rodada 4 do M0 - dc6ac36e]] (capture_id: dc6ac36e-2001-435a-9a9f-5a30f9f59a45): ADRs 0014 e 0015 e roadmap M0.
- [[2026-11-26 - ZenyHotelManager-DesktopFront - decisão ADR 0016 e análise da rodada 5 do M0 - 41de825c]] (capture_id: 41de825c-6194-4fbe-99fe-e0f6b8f6d268): ADR 0016 e roadmaps.
- [[2026-11-30 - ZenyHotelManager-DesktopFront - decisão ADR 0017 e ADR 0018 e análise da rodada 6 do M0 - da19764a]] (capture_id: da19764a-cf76-43c0-a529-ffa9acf983e1): ADRs 0017 e 0018 e roadmaps.
- [[2026-12-03 - ZenyHotelManager-DesktopFront - decisão ADR 0019 e análise da rodada 7 do M0 - a7ca4de9]] (capture_id: a7ca4de9-f167-4d0d-88da-ba3fb75c2d62): ADR 0019 e roadmaps.

As capturas `ZenyHotelManager - pedido do front PF-NN …` são do projeto do servidor ([[ZenyHotelManager]]) e não entram nesta lista.

### O que continua no vault (pessoal ou entre projetos)

- As "Interpretações do agente das capturas" da nota de processo: a execução acelerada do front como segundo caso depois da do [[ZenyProjectHandler - Execução acelerada do roadmap de leitura vetorial]], e o front como primeiro repositório no ciclo novo das [[Souls - alma personalizada para cada agente de desenvolvimento]]. Aprendizado sobre processo, não sobre o software.
- O método das decisões por entrevista ([[Decidir pendências do usuário por entrevista com opção recomendada]]), que o projeto aplica.
- As pendências do vault citadas no hub: casamento por substring no `load-brain.py`, e o canal dos pedidos `PF-NN` pela Inbox (ADR 0005 do repositório), que segue ativo.

### Hub do projeto

Recomendação: o hub [[ZenyHotelManager-DesktopFront]] vira uma nota curta: o que é (cliente desktop em Compose do [[ZenyHotelManager]]), o estado em uma linha (servidor fixado em `28e69a9fb17e`, M8 em andamento, inauguração do hotel em 2026-12-03), onde está o repositório (`/home/caio/repos/ZenyHotelManager-DesktopFront`, com `docs/ARCHITECTURE.md` como entrada) e os aprendizados pessoais acima.

## Contexto

Sessão de agente externo no repositório do front, a pedido do usuário (`/brain:migrar-projeto`). O agente leu o hub, as 4 notas e as 5 capturas, conferiu-as contra o código atual e escreveu os docs a partir do código.

## Origem

- Repositório: `/home/caio/repos/ZenyHotelManager-DesktopFront`, commit `a1984678` na `main`.
- Data: 2026-12-03.

## Por que registrar

Para a curadoria arquivar as notas e capturas substituídas e reduzir o hub, conforme a regra de que o conhecimento técnico de software com repositório vive no `docs/` dele.

## Limitações e incertezas

- `check_roadmap.py` acusa erro em `docs/roadmaps/roadmap-m5-hospedes-empresas.md:480`. É falso positivo anterior à migração: o verificador lê a primeira linha da etapa que contém "revisão humana", e na E02 essa linha é uma nota em prosa. Ficou sem correção; o usuário decide entre reescrever a nota no roadmap ou ajustar o verificador no plugin `dev`.
- Correção feita ao migrar: a nota de arquitetura dizia que a regra correta é pôr o `Bearer` só em `bearerAuth`; o código ainda o põe em toda operação com esquema de autenticação (`core/.../session/AuthPlugin.kt:34`). O `docs/modules/core.md` descreve o comportamento atual.
- A verificação rápida do `.claude/verificacao.json` é uma escolha do agente: o `CLAUDE.md` descreve um comando com marcadores, e o hook precisa de um executável.

## Possíveis conexões

- [[ZenyHotelManager-DesktopFront]]
- [[ZenyHotelManager]]
