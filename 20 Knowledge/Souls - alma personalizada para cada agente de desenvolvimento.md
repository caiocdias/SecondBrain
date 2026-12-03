---
type: knowledge
subtype: question
status: draft
created: 2026-10-22
sources:
  - "[[2026-10-22 - Souls - alma personalizada para cada agente do desenvolvimento - 2a56505b]]"
aliases:
  - "Souls"
---
# Souls - alma personalizada para cada agente de desenvolvimento

> **Superada em 2026-12-03.** A pedido do usuário (consumo de limite, demora e desenho ultrapassado), as souls foram removidas e o desenvolvimento passou a uma sessão única por etapa, com verificação por hooks e um único revisor no fim. Ficou só o agente `revisor`, no plugin `dev` de `99 System/Plugins/`. Design, evidências e motivos: `99 System/Plugins/docs/DESIGN-agente-unico.md`. Os caminhos `99 System/Souls/…` citados abaixo existem só no histórico do git.

## Ideia central

Opinião do usuário (2026-10-22), citação literal: "no futuro o conceito de Souls será implementado com uma "alma" personalizada para cada agente do desenvolvimento e o desenvolvimento via roadmap ira abraçar isso".

É uma direção futura declarada, não um conceito definido. Deve orientar a evolução da skill `development-roadmap` e possivelmente de outras skills de desenvolvimento.

## Explicação

Decisão tomada na mesma conversa: a skill `development-roadmap` passou a nomear os papéis de agente de cada execução (orquestrador, planejador, implementador, revisor de tarefa, revisor final) e reserva um ponto de encaixe para uma soul por papel. Enquanto nenhuma soul estiver definida, valem os prompts padrão do plugin superpowers. A skill instrui a não inventar souls (`99 System/Skills/development-roadmap/SKILL.md`, §7 "Papéis e Souls", e a tabela de papéis do "Protocolo de execução" em `references/template.md`).

Implementação (2026-10-27): as souls foram implementadas como subagentes do Claude Code em `99 System/Souls/agents/`, seis ao todo: `orquestrador`, `desenvolvedor`, `testador`, `revisor-seguranca`, `brain-escriba` e `brain-curador`. Cada uma tem identidade (corpo em português, com seis seções) e travas reais (`tools` e um hook `PreToolUse` que falha fechado), além de uma verificação mecânica da integridade dos testes rodada pelo orquestrador. O `orquestrador` e o `brain-curador` rodam como sessão principal (`claude --agent ...`); as demais são despachadas como subagentes. As souls valem para qualquer execução de plano do superpowers, com ou sem roadmap, e a skill `development-roadmap` passou a exigi-las. Guia: `99 System/Souls/README.md`; design e justificativas: `99 System/Souls/DESIGN.md`.

## Limites e implicações

Perguntas que estavam em aberto em 2026-10-22:

- O que uma soul contém: personalidade, regras, conhecimento, modelo?
- Em que formato e onde fica armazenada?
- É escolhida por papel, por projeto ou por agente?
- Como se relaciona com os prompts do superpowers?
- "Cada agente do desenvolvimento" coincide com os cinco papéis nomeados na skill? A lista de papéis foi escolha do agente.

Respostas (2026-10-27; **[usuário]** = decisão do usuário, **[agente]** = escolha do agente, que o usuário pode revisar):

- Conteúdo: identidade (como pensa, o que prioriza, o que recusa) mais travas reais (ferramentas, permissões e hooks aplicados pelo Claude Code), e não só personalidade. **[usuário]**. A divisão do corpo em seis seções e o tamanho curto são **[agente]**; conhecimento longo fica em referências abertas sob demanda.
- Formato e local: cada soul é um subagente do Claude Code (Markdown com frontmatter), em português **[usuário]**, versionado no vault em `99 System/Souls/` **[usuário]**, com as souls na subpasta `agents/` **[agente]**; o link `~/.claude/agents/second-brain-souls`, feito pelo sync para a pasta inteira, é **[agente]**.
- Escolha: por papel **[usuário]**; o orquestrador as despacha como `subagent_type`. O `model: inherit` e a escolha de modelo mais capaz em revisão final e rodadas de correção avançadas são **[agente]**.
- Relação com o superpowers: a soul define quem é o agente; o prompt do superpowers (implementer, task-reviewer, code-reviewer) continua definindo o que fazer na tarefa e é passado como tarefa **[usuário]**. O testador rodando depois de cada tarefa e a revisora combinada com uma verificação mecânica dos testes são **[usuário]**; como o orquestrador os insere no ciclo sem alterar o plugin é **[agente]**, assim como a substituição do revisor geral pela `revisor-seguranca` na revisão final.
- Os cinco papéis da skill versus os papéis das souls: não coincidem. O usuário escolheu os papéis: o orquestrador absorveu o planejador, entraram o testador e a revisora de segurança, e o Second Brain ganhou duas souls (`brain-curador` e `brain-escriba`) **[usuário]**; os nomes são **[agente]**. O usuário decidiu apenas que a revisão final exige scanner de dependências, com recomendação do scanner e link oficial de instalação **[usuário]**; a revisora ser somente leitura por ferramenta, sem Bash, com o orquestrador rodando os scanners, foi um ruling do agente **[agente]**.
- Opt-in do `brain-curador`: começa como opção (`--agent`); torná-lo padrão do vault fica para depois **[agente]**.

Atualização (2026-10-29): a soul `arquiteto` e a revisão de plano (**[usuário]** = decisão do usuário, **[agente]** = escolha do agente):

- Uma soul com dois usos e uma identidade **[usuário]**: sessão principal de desenho (`claude --agent arquiteto`) e revisor do plano de cada etapa. Como cada soul tem um só conjunto de ferramentas e hooks, viram dois arquivos, `arquiteto` e `revisor-arquitetura`, com a identidade só no primeiro **[agente]**. Com elas são oito souls.
- Lente: limites e contratos, irreversíveis primeiro, não funcionais, aderência a decisões **[usuário]**.
- O orquestrador escreve o plano e o arquiteto revisa **[usuário]**. A revisão é bloqueante: achado Crítico ou Importante impede a execução **[usuário]**; até 2 rodadas de correção e re-revisão **[usuário]**, retomando o mesmo revisor **[agente]**; divergência persistente vira entrevista com o usuário **[usuário]**. A regra vale para todo plano que o orquestrador executa, com ou sem roadmap **[usuário]**.
- Travas: o `arquiteto` escreve só documentos, diagramas e o contrato OpenAPI **[usuário]**; Bash livre para leitura e `Agent(brain-escriba)` apenas são **[agente]**; bloquear `git push` nele é recomendação do agente **[agente]**. O `revisor-arquitetura` é só leitura, sem Bash, sempre no modelo mais capaz **[usuário]**.
- Decisões de arquitetura ficam no repositório (spec ou ADR) e são capturadas no brain pelo `brain-escriba` **[usuário]**. O arquiteto para na spec ou no roadmap e não escreve o plano de etapa **[agente]**.
- Conferência cruzada: na revisão final, a `revisor-seguranca` exige no plano a seção "Revisão de arquitetura" aprovada **[usuário]**.

Atualização (2026-11-17): desempenho da execução (**[usuário]** = decisão do usuário, **[agente]** = escolha do agente):

- Meta: uma rodada de 3 a 4 etapas em 4 a 6 horas, em vez de 12 a 14, com a qualidade mantida **[usuário]**. A medição de cerca de 20 sessões mostrou que 60–70% do tempo dos agentes era espera de build e teste, e que as revisões custavam 3–5%.
- Abordagem escolhida: ondas com fila de integração **[usuário]**. O desenho de um construtor por etapa com avaliador no fim, descrito pela Anthropic, não foi adotado agora **[usuário]**.
- O gate do projeto sai dos agentes e passa ao orquestrador, uma vez por ponto de integração; desenvolvedor e testador rodam a verificação da tarefa **[agente]**.
- O testador por tarefa fica restrito a uma lista fechada de `Risco: alto` (autenticação ou autorização, dado pessoal ou segredo, valor monetário, migração ou escrita destrutiva, concorrência, parsing de entrada externa); nas demais tarefas, o testador de etapa ataca o diff inteiro antes da revisão final **[agente]**.
- O plano traz a seção `## Ondas`, e o `revisor-arquitetura` barra dependência declarada sem uso real **[agente]**.
- A pergunta de arquitetura não trava o lote: entrevista de abertura do lote e, durante a execução, pergunta registrada no handoff **[agente]**.
- A revisão por tarefa, a revisão final, a revisão do plano e a verificação mecânica não mudaram. O efeito é conferido nas duas primeiras rodadas com `agents/scripts/medir_sessao.py`.

Atualização (2026-11-17, depois da Medição 1): espera com prazo (**[usuário]** = decisão do usuário, **[agente]** = escolha do agente):

- A primeira rodada medida levou 9h00 para duas etapas, 2h39 delas com a etapa parada. O usuário pediu uma regra contra travamento, ajustada à causa real **[usuário]**.
- A causa não foi o Gradle: o testador de etapa esperava uma campanha de mutantes com um laço `until ! pgrep -f`, que casava com a própria linha de comando, e o orquestrador não tinha teto de espera.
- Regra **[agente]**: desenvolvedor e testador põem `timeout` em todo comando de teste, build ou lint, esperam a notificação do próprio comando e não criam laço de espera nem processo solto; o orquestrador põe limite no gate, arma um temporizador e confere o subagente que passa 20 min sem entregar, sem tomar processo de build na máquina como sinal de vida.
- Registro e números em `99 System/Souls/MEDICOES-desempenho.md`.

Atualização (2026-11-17): ciclo enxuto (**[usuário]** = decisão do usuário, **[agente]** = escolha do agente):

- Uma análise feita em outra sessão recomendou um modelo inspirado no desenho planejador → construtor → avaliador da Anthropic. O usuário pediu que fosse avaliada contra os transcritos e implementada se se sustentasse, e delegou ao agente a forma final **[usuário]**.
- Aceito da recomendação **[agente]**: plano como contrato da etapa, sem código; revisão de arquitetura só quando a etapa mexe em ADR, contrato público, persistência, fronteira de módulo ou peça nova de runtime; testador e revisão final ao mesmo tempo no fim da etapa; até 2 rodadas de correção; gate do projeto 2 a 3 vezes por etapa. Saíram as ondas, o worktree por tarefa e o testador por tarefa.
- Ajustado **[agente]**: um desenvolvedor por fatia (1 a 3 por etapa, com teto de 60 min de construção ou 12 arquivos de produção), e não por etapa inteira, porque nenhum subagente medido carregou um contexto desse tamanho; o ciclo continua sendo o `subagent-driven-development`, com fatias no lugar das tarefas; a dispensa da revisão de arquitetura é conferida pela `revisor-seguranca` contra o diff.
- Rejeitado **[agente]**: tirar a revisão intermediária (a revisão por tarefa abriu rodada de correção em 46% de 122 tarefas; ficou a revisão por fatia nas etapas de duas ou mais) e tirar a conferência de cada despacho e o ledger.
- Acrescentado depois de uma revisão independente da mudança **[agente]**: etapa `#bloqueada` que deixou código na branch encerra o lote, e o merge leva só até a última etapa concluída, porque esse código não passou pelo testador de etapa nem pela revisão final.
- A estimativa é de cerca de 2h35 por etapa, contra 3h10 da Medição 1 sem o travamento. É projeção; a próxima rodada medida confere.

Atualização (2026-11-27): ciclo econômico, pedido pelo usuário para gastar menos do limite semanal, aceitando perder alguma qualidade **[usuário]**. A forma é **[agente]**. Fonte: Medição 2, com 25 sessões e 62 etapas. Detalhe em `99 System/Souls/DESIGN-economia.md`.
- A Medição 2 não confirmou o ganho do ciclo enxuto: foram 3h02 por etapa, contra a projeção de 2h35.
- O custo por etapa é de 113 milhões de tokens, 97% em leitura de cache.
- A sessão principal do orquestrador chega a 966 mil tokens de contexto.
- A checagem repetida da saída de comandos gastou 10,5% do total.
- O que mudou:
  - uma etapa por sessão;
  - comandos em primeiro plano, com o timeout da ferramenta em 10 min;
  - sem revisão de fatia, ficando só a revisão final;
  - revisão de plano numa rodada, em que só Crítico bloqueia e não há re-revisão;
  - testador só com `Riscos:`, com teto de 20 min;
  - uma rodada de correção, com o Importante residual registrado como dívida;
  - modelos por papel: sonnet no desenvolvedor e no testador, opus nos revisores;
  - subagentes recebendo só a seção da etapa.
- O que se perde: o defeito é pego mais tarde, e um Importante pode chegar à principal registrado. Na Medição 3, se os Críticos pegos depois da principal passarem de 1 em 10 etapas, volta a revisão por fatia nas etapas com `Riscos:`.

## Relações

- [[Decidir pendências do usuário por entrevista com opção recomendada]]: a resposta sobre Souls veio de uma entrevista com opção recomendada.

## Proveniência

- 2026-10-22 — [[2026-10-22 - Souls - alma personalizada para cada agente do desenvolvimento - 2a56505b]] (capture_id: 2a56505b-41ee-42d8-9935-bd73090533c7): opinião literal do usuário sobre Souls, decisão de reservar o ponto de encaixe na skill `development-roadmap` e perguntas em aberto.
- 2026-10-27 — sessão curadora; design em 99 System/Souls/DESIGN.md: implementação das seis souls, respostas às perguntas em aberto e marcação do que foi decisão do usuário ou escolha do agente (entrevista com opção recomendada).
- 2026-10-29 — sessão de implementação do plano do arquiteto; a soul `orquestrador-etapa` foi renomeada para `orquestrador` (arquivo, `name` e textos; o trailer `Soul: orquestrador-etapa` segue aceito como alias histórico). O texto de estado acima já usa o nome novo.
- 2026-10-29 — design em 99 System/Souls/DESIGN-arquiteto.md (entrevista com o usuário com opção recomendada): soul `arquiteto`, soul `revisor-arquitetura` e revisão de plano bloqueante antes da execução; marcação de decisões do usuário e escolhas do agente conforme aquele documento.
- 2026-11-17 — sessão curadora; design em 99 System/Souls/DESIGN-desempenho.md, a partir da medição de cerca de 20 sessões do orquestrador (4 a 17/11/2026): ondas com fila de integração, verificação da tarefa, lista fechada de risco e entrevista de abertura do lote.
- 2026-11-17 — sessão curadora, a pedido do usuário, sobre a Medição 1 (99 System/Souls/MEDICOES-desempenho.md; transcrito da sessão 17d41971 do ZenyHotelManager-DesktopFront): causa do travamento de 2h39 e regra de espera com prazo nas souls `desenvolvedor`, `testador` e `orquestrador`.
- 2026-11-17 — sessão curadora; design em 99 System/Souls/DESIGN-enxuto.md. Origem: recomendação de outro agente, trazida pelo usuário, avaliada contra os transcritos das sessões do orquestrador de 4 a 17/11/2026 e contra três textos da Anthropic citados no design. O design marca o que foi decisão do usuário e o que foi escolha do agente.
- 2026-11-27 — sessão curadora, a pedido do usuário (otimizar tokens e revisar o ciclo enxuto); Medição 2 em 99 System/Souls/MEDICOES-desempenho.md, sobre 25 sessões do orquestrador do ZenyHotelManager e do ZenyHotelManager-DesktopFront (17 a 27/11/2026), e design em 99 System/Souls/DESIGN-economia.md.
- 2026-12-03 — sessão curadora, a pedido do usuário (pesquisa sobre o modelo mais recomendado de desenvolvimento com agentes, escolha da abordagem A): souls removidas; design em 99 System/Plugins/docs/DESIGN-agente-unico.md.
