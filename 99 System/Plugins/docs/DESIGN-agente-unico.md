# Desenvolvimento com agente único — design

Status: abordagem A escolhida pelo usuário em 2026-12-03 ("Pode ser A como recomendado"). Este documento substitui o desenho em papéis de `DESIGN.md` (removido em 2026-12-03; está no histórico do git, em `99 System/Souls/`), `DESIGN-enxuto.md` (removido em 2026-12-03; está no histórico do git, em `99 System/Souls/`) e `DESIGN-economia.md` (removido em 2026-12-03; está no histórico do git, em `99 System/Souls/`). Onde diz **[decisão do agente]**, a escolha foi feita pelo agente e pode ser revista pelo usuário.

## 1. Intenção

O usuário apontou três problemas no jeito atual de fazer software: consome muito limite de uso (o principal), demora e parece ultrapassado. Pediu que tudo pudesse ser questionado: souls, brain, estrutura, multi-agentes e nomes. Restrições dele:

- o `CLAUDE.md` dos repositórios precisa ficar pequeno, e o agente ainda precisa achar sozinho o que precisa saber do projeto;
- a configuração tem que sincronizar rápido entre os dois computadores.

### O que as medições mostraram

Fonte: [`MEDICOES-desempenho.md`](MEDICOES-desempenho.md), Medição 2 (25 sessões, 62 etapas, 17 a 27/11).

- Cada etapa custou **113 milhões de tokens** e levou **3h02**.
- **97% dos tokens foram leitura de cache**, ou seja, contexto relido. O desenvolvedor respondeu por 41% e a sessão do orquestrador, que cresce até 966 mil tokens, por outros 41%.
- Houve 258 despachos de revisora e 52 revisões de plano, com 51 planos bloqueados ao menos uma vez. 48% das fatias voltaram para correção.
- Três rodadas de otimização incremental (desempenho, enxuto, econômico) não mudaram a ordem de grandeza.

### O que a pesquisa de 2026-12-03 mostrou

- **O guia oficial do Claude Code** ([best-practices](https://code.claude.com/docs/en/best-practices), [costs](https://code.claude.com/docs/en/costs)):
  - repassar uma tarefa a um subagente não melhora a resposta, e ele precisa reunir de novo o contexto que já existia;
  - "subagente para proteger o contexto" aparece como prática obsoleta (há janela de 1M e compactação automática);
  - subagentes servem para trabalho paralelo, para saída ruidosa e para **uma** revisão independente;
  - um revisor "sempre acha alguma coisa", e corrigir tudo gera abstração e testes desnecessários;
  - descrever a arquitetura no `CLAUDE.md` é antipadrão; o arquivo deve ficar abaixo de 200 linhas, e procedimentos vão para skills.
- **O cache dos subagentes** ([prompt-caching](https://code.claude.com/docs/en/prompt-caching)) não é compartilhado com o da sessão principal e dura 5 min. Isso explica os 97% de leitura de cache.
- **O custo de agentes, medido pela Anthropic** ([multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system)): agentes gastam ~4× os tokens de um chat, e sistemas multi-agente ~15×. Código ganha menos com isso que pesquisa.
- **O harness da própria Anthropic** ([harness design](https://www.anthropic.com/engineering/harness-design-long-running-apps), 2026-03) tirou os sprints e o avaliador por sprint quando o modelo melhorou e ficou com uma avaliação no fim.
- **Pesquisa acadêmica:**
  - em pipelines de papéis, a revisão iterativa consome 59% dos tokens ([arXiv 2601.14470](https://arxiv.org/abs/2601.14470));
  - 1 de 6 fluxos multi-agente superou o agente único ([arXiv 2606.05670](https://arxiv.org/abs/2606.05670));
  - a vantagem multi-agente cai conforme o modelo melhora ([arXiv 2505.18286](https://arxiv.org/abs/2505.18286)).
- **Cognition (Devin)**, em 2026 ([multi-agents working](https://cognition.com/blog/multi-agents-working)): o que funciona é um único agente que escreve; agentes extras só leem, como busca e revisor de contexto limpo.
- **Arquivos de contexto longos reduzem o sucesso e custam mais de 20% a mais** ([ETH, arXiv 2602.11988](https://arxiv.org/abs/2602.11988)). O recomendado é um arquivo mínimo, com índice de ponteiros e regras por caminho ([memory](https://code.claude.com/docs/en/memory)).
- **Sincronização:** um plugin num marketplace de diretório local carrega no lugar, então `git pull` basta e não há junctions, que têm bugs conhecidos no Windows ([plugins](https://code.claude.com/docs/en/plugins/create-marketplace.md)).

## 2. Objetivos, não objetivos e anti-objetivos

**Objetivos**

- Tokens por etapa caírem várias vezes. A meta é **≤ 25 milhões** (hoje 113 milhões). É projeção, a medir (§8).
- Relógio por etapa **≤ 1h30** (hoje 3h02).
- `CLAUDE.md` de cada repositório com **≤ 100 linhas**, e o agente achando o resto por índice e regras por caminho.
- Configuração nas duas máquinas sincronizada com um `git pull` do vault, sem passo manual além disso.
- Execução em lote sem o usuário (`rodar_lotes`) continua possível.

**Não objetivos**

- Paralelizar sessões em worktrees (abordagem C). Fica para depois, se A se pagar.
- Mudar a stack dos projetos ou o formato dos roadmaps além do necessário.
- Migrar agora todos os repositórios. A migração de cada um acontece quando o usuário voltar a trabalhar nele (§7).

**Anti-objetivos** (falha mesmo que funcione)

- **Qualidade cair sem aparecer.** Um Crítico que chega à principal sem ser visto é falha, por isso há critério de qualidade e reversão (§8).
- **Recriar o pipeline de papéis com outros nomes.** Isso inclui despachar subagente para escrever código ou testes.
- **Conhecimento de projeto em dois lugares.**
- **Qualquer menção ao Second Brain dentro do BoletimDiario** (regra global do usuário).

## 3. Restrições

- **BoletimDiario é confidencial:** nada no repositório pode citar o brain. A docs no próprio repo atende a isso sem esforço, e o hook `boletim_confidencial.py` continua valendo.
- **Ambiente:** Windows nas duas máquinas; os repositórios do ZenyHotelManager rodam no WSL `Ubuntu-24.04`.
- **Contrato do vault** ([[AGENTS]]): sessão fora do vault só cria capturas em `00 Inbox/`, e mudança estrutural exige decisão explícita. A aprovação deste documento é essa decisão para tudo o que ele descreve.
- **Plugin superpowers:** continua instalado. Brainstorming e TDD seguem úteis; `subagent-driven-development` sai do fluxo de etapas.
- **Push e deploy** dos repositórios de projeto continuam só com o usuário. O vault é exceção: tem sincronização automática (§5.8).

## 4. Abordagens consideradas

| | Abordagem | Troca | Decisão |
|---|---|---|---|
| A | **Agente único com verificação**: uma sessão planeja, implementa com TDD e verifica; um revisor só de leitura no fim; conhecimento de projeto no repositório; configuração como plugin | Perde os papéis especializados e as travas por papel; ganha custo e relógio | **Escolhida** |
| B | Enxugar o atual (fundir revisores, tirar o testador, escriba como hook, Sonnet em tudo) | Menos risco de transição, mas mantém as duas maiores fontes de custo (repasse ao desenvolvedor e sessão do orquestrador) | Descartada: quarta rodada incremental sobre um desenho que a evidência desaconselha |
| C | A mais várias sessões paralelas em worktrees, com o usuário coordenando | Relógio menor, mesmo custo por tarefa, exige atenção do usuário | Depois de A |

## 5. Design

### 5.1 Uma etapa numa sessão

A etapa de roadmap é executada por **uma sessão comum** do Claude Code, sem `--agent`. Quem dirige é a skill `etapa`, do plugin `dev` (§5.8), invocada como `/dev:etapa <roadmap>`. O protocolo vive só nessa skill e sai do corpo de cada roadmap, que hoje repete ~80 linhas de protocolo.

1. **Ler só o necessário.** O `CLAUDE.md` do repo; do roadmap, o cabeçalho, o índice, a seção da etapa e os handoffs das dependências. Um script extrai esses trechos, para não ler o arquivo inteiro de 1.000 a 2.800 linhas. Depois, os docs que o índice do `CLAUDE.md` aponta para os módulos tocados.
2. **Branch** `roadmap/<slug>` no checkout principal. **[decisão do agente]** Sem worktree: com uma sessão por vez ele não isola nada e custa um build a mais. Volta com a abordagem C.
3. **Plano curto antes de codar.** Sem arquivo de plano e sem revisão de plano. A sessão escreve um plano de até ~40 linhas no handoff da etapa e o commita. Ele serve de retomada se a sessão cair. **[decisão do agente]**
4. **Implementação com TDD vermelho/verde no próprio loop** (`superpowers:test-driven-development`), em commits pequenos.
5. **Verificação rápida automática** pelo hook de verificação (§5.3), a cada vez que a sessão encerra um turno com código mudado.
6. **Gate do projeto uma vez, no fim**, com a auditoria de integridade dos testes (`check_test_integrity.py`) sobre os commits da etapa.
7. **Revisão final** por um subagente (§5.2), uma vez. A sessão corrige o que for **Crítico** ou **Importante** numa rodada só. Re-revisão só depois de Crítico. Importante que sobrar vira "Dívida" no handoff.
8. **Documentação no mesmo commit do código:** o doc de módulo, um ADR novo quando houver decisão, a tag da etapa e um handoff de no máximo 10 linhas.
9. **Fechamento:** merge local `--no-ff` na principal, sem push. A parada e a pergunta ao usuário seguem as regras de hoje (§5.5).
O plugin `dev` não menciona o brain em nenhum texto: skill, agente ou hook. **[decisão do agente]** Assim ele é seguro no BoletimDiario. Um aprendizado pessoal é capturado pela skill `second-brain`, do plugin `brain`, quando o usuário pede (§5.7). Estado e conhecimento do projeto nunca vão para o vault.

**Regras de economia, dentro da skill:**

- comando sempre em primeiro plano, com `timeout`;
- nada de laço checando a saída nem `run_in_background` para esperar;
- leitura por trecho;
- nada de `cat` de arquivo grande.

Essas regras vêm do desperdício medido: 10,5% dos tokens em checagem repetida e 22,6% em `cat`/`sed`.

### 5.2 O revisor (única soul que fica)

- **Agente `revisor`** no plugin `dev`: `tools: Read, Grep, Glob`, `model: opus`, effort `medium`.
- **Contexto limpo.** Recebe o diff da etapa (`git diff <base>..HEAD`), a seção da etapa como spec, a lista de ADRs e a saída da auditoria de integridade dos testes.
- **Uma lente só, que junta as duas revisoras de hoje:**
  - correção contra a spec;
  - segurança e supply chain;
  - aderência aos ADRs;
  - integridade dos testes.
- **Ignora estilo.**
- **Devolve no máximo ~10 achados** classificados como Crítico, Importante ou Menor, cada um com arquivo:linha e cenário de falha, mais um veredito.
- **Corpo curto, até ~60 linhas.**

Saem as revisoras de plano e de fatia, que eram a maior parte dos 258+52 despachos.

### 5.3 Verificação determinística no lugar de papéis

O que hoje é garantido por papel e trava de soul passa a ser garantido pelo harness:

| Garantia | Hoje | Novo |
|---|---|---|
| Testes do que foi tocado passam | desenvolvedor roda e o testador ataca | **Hook `Stop`** do plugin roda a `verificação rápida` do repo quando a árvore mudou desde a última passagem verde. Em falha, devolve as últimas ~60 linhas e bloqueia o fim do turno, com teto de tentativas pelo `stop_hook_active` para não entrar em laço |
| Ninguém dá `git push` | `soul_guard.py` | Regra `deny` `Bash(git push:*)` nas permissões de usuário |
| Teste removido, pulado ou enfraquecido | auditoria e revisora | `check_test_integrity.py` no fechamento, com a saída ao `revisor` |
| Saída de teste não lota o contexto | regra no prompt | Hook `PostToolUse` filtra a saída de build e teste longa, guardando só o resumo e as falhas |

**Onde ficam os comandos.** O comando da `verificação rápida` e o do `gate do projeto` ficam declarados num arquivo do repo que o hook lê (o formato é do construtor). O `CLAUDE.md` traz os mesmos comandos para o modelo.

**Repositório não migrado.** Sem esse arquivo, o hook não faz nada. A skill `etapa` roda a `verificação rápida` e o `gate do projeto` que o `CLAUDE.md` atual de cada repo já declara. Os `CLAUDE.md` enxutos de hoje têm essas duas linhas nomeadas.

**Redundância [decisão do agente].** A skill sempre roda a verificação de forma explícita antes de cada commit e o gate no fim. O hook `Stop` é reforço, não o único mecanismo.

**Spike antes de construir:**

- conferir que o hook `Stop` de plugin dispara em `claude -p` e que o teto de tentativas funciona lá;
- conferir que o plugin de diretório local carrega no lugar, no Windows e no WSL.

Se algum dos dois falhar, a verificação fica só na skill, e a sincronização volta para o link de diretório inteiro (§5.8).

### 5.4 Modelos e esforço

- **Sessão da etapa:** Sonnet 5.5, effort `medium`. **[decisão do agente]** As medições de 28/11 deram 2 a 7 unidades por fatia em Sonnet medium, contra 13 a 16 em Opus high. A qualidade fica com o revisor em Opus e o gate.
- **Etapa com `Risco crítico: sim`** (autenticação, autorização ou cálculo de valor monetário, o mesmo critério de 28/11): a sessão roda em Opus 5.5, effort `high`.
  - `Risco crítico: sim|não` é um campo novo da etapa no template, validado por `check_roadmap.py` quando presente.
  - Em roadmap antigo, sem o campo, o `rodar_lotes.sh` decide por palavras-chave (autenticação, autorização, pagamento, valor monetário) na seção da etapa. Na dúvida, vai de Opus.
- **Revisor:** Opus, effort `medium`.
- **Desenho e roadmap** (sessão interativa com o usuário): Opus, a critério do usuário.
- **O modelo não muda no meio da sessão**, porque isso invalida o cache.

### 5.5 Execução em lote

`rodar_lotes.sh` continua, mais simples:

- cada sessão é `claude -p "/dev:etapa <roadmap>" --model <sonnet|opus> --max-turns <N>`, com o modelo escolhido pelo campo `Risco crítico` da próxima etapa;
- lê a linha final `LOTE: <estado> <etapa>`, como hoje;
- mantém as regras de hoje: parada em revisão humana, bloqueio, limite de uso, `--ate`, `--parar` e `--instrucoes`;
- sai a pré-condição de souls.

Sem usuário, a sessão não usa `AskUserQuestion`: decide pela opção recomendada e registra. Decisão de arquitetura bloqueia a etapa e vai para o handoff, como hoje. A regra "intervenção só para arquitetura" vale também na sessão interativa.

### 5.6 Conhecimento do projeto no repositório

Inverte a regra atual ("o conhecimento técnico de todo projeto vive no Second Brain").

**Estrutura em cada repositório:**

```text
CLAUDE.md                  ≤ 100 linhas (modelo abaixo)
docs/ARCHITECTURE.md       visão geral curta: módulos, fronteiras, fluxos principais
docs/adr/NNNN-<titulo>.md  decisões; substituídas, nunca reescritas
docs/modules/<modulo>.md   um por módulo: o que não se vê no código (regras, porquês, armadilhas)
docs/roadmaps/…            roadmaps (onde já estão hoje)
.claude/rules/<modulo>.md  3–10 linhas com `paths:`; carrega só quando o código do módulo é tocado
```

**Modelo do `CLAUDE.md`:**

1. O projeto em 2–3 linhas; idioma de documentação e de código.
2. Tabela de comandos: build, teste de um arquivo, `verificação rápida`, `gate do projeto`, lint e subir o ambiente.
3. Armadilhas que o código não mostra, só as corrigidas mais de uma vez.
4. **Índice de documentos**, uma linha por doc dizendo *quando* ler. Exemplo: "Mexeu em `billing/` → `docs/modules/billing.md`"; "Antes de mudar fronteira de módulo, contrato ou banco → `docs/adr/`".
5. Git: branch de trabalho; commit e push só a pedido.

**Regras do conteúdo:**

- Nada de arquitetura descrita no `CLAUDE.md`.
- Nenhum hook carrega o vault nos repositórios: saem o `load-brain.py` e os hooks `SessionStart` e `SubagentStart` do `.claude/settings.json`.
- Doc de módulo descreve o que o código não diz e aponta para `arquivo:linha` em vez de colar código. Um doc que repete o código envelhece e engana o agente.

### 5.7 O papel do brain

- **O vault fica como conhecimento pessoal e entre projetos:** metodologias, aprendizados que valem para mais de um projeto, fontes e preferências.
- **A nota de projeto em `10 Projects/`** vira um hub curto: o que é, estado em uma linha, onde está o repositório e aprendizados pessoais. Não espelha módulos.
- **Captura → Inbox → curador** continua para conhecimento pessoal. Projetos deixam de gerar a captura de fechamento de etapa. Uma sessão de projeto só captura um aprendizado reaproveitável, por escrita direta, sem `brain-escriba`.
- **As notas `<Projeto> - Módulo …` / `Arquitetura …` / `Estado …` em `20 Knowledge/`:** depois da migração do repositório (§7), vão para `90 Archive/` pelo curador, com link para o doc que as substituiu.
- **`99 System/AI/processing.md` e `ingestion.md` ganham a regra:** conhecimento técnico de um projeto com repositório não vira nota permanente, porque vive no repositório.

### 5.8 Configuração como plugin e sincronização

**Um marketplace de diretório local no vault**, em `99 System/Plugins/`, com `.claude-plugin/marketplace.json` e dois plugins:

| Plugin | Conteúdo |
|---|---|
| `dev` | skills `roadmap` (a atual `development-roadmap`, sem o §0 do brain e com o template enxuto) e `etapa` (§5.1); agente `revisor`; hooks de verificação (`Stop`) e de filtro de saída (`PostToolUse`); `check_test_integrity.py` e `rodar_lotes.sh` |
| `brain` | skill `second-brain`; hook `boletim_confidencial.py`, que hoje está solto em `~/.claude/hooks/` e por isso **não sincroniza**; hook de sincronização do vault (abaixo) |

**Por que funciona:** o plugin de caminho relativo carrega no lugar, de modo que editar no vault e abrir uma sessão nova (ou `/reload-plugins`) já vale, sem número de versão. As skills do vault que só operam dentro dele (`configurar-maquina`, `processar-inbox`) continuam em `.claude/skills/` do vault.

**Sincronização do vault entre as duas máquinas.** Hoje há 125 mudanças sem commit, e a última é de 29/11.

- **[usuário, 2026-12-03: "Tudo automático"]** O hook do plugin `brain` faz `git pull` do vault no `SessionStart`, em qualquer sessão de qualquer diretório. No `SessionEnd`, faz commit de **tudo** o que mudou no vault (`Sincronização automática <máquina> <data>`) e `push`.
- Esse push é só do vault e roda fora das permissões do modelo, porque é hook. Nos repositórios de projeto, push continua só com o usuário.
- Em conflito, ou em pull que não seja fast-forward, o hook não mexe em nada e avisa na próxima sessão (`additionalContext`).
- Sem rede, o hook falha em silêncio e tenta de novo na próxima sessão.
- Tudo com tempo-limite curto, para não atrasar a abertura nem o fechamento da sessão.
- As 125 mudanças pendentes de hoje entram no primeiro commit da migração (§7).

**`configurar-maquina` passa a fazer só:**

1. `claude plugin marketplace add "<vault>/99 System/Plugins"` e `claude plugin install dev@<mkt>` e `brain@<mkt>`;
2. o bloco *Second Brain* de `~/.claude/CLAUDE.md`, com caminho por máquina e mais curto;
3. `permissions.additionalDirectories` com o vault e a regra `deny` de `git push`;
4. os plugins de `plugins.txt`.

**Saem:** `sync-skills.sh`/`.ps1`, os links em `~/.claude/skills/` e o link `~/.claude/agents/second-brain-souls`. Plugin não aceita `hooks` em agente, mas o `revisor` não precisa de hook.

**Ambientes [decisão do agente].** Cada computador tem dois `~/.claude`: o do Windows e o do WSL `Ubuntu-24.04`, onde rodam as sessões do ZenyHotelManager. O `configurar-maquina` roda nos dois ambientes de cada computador. No WSL, o marketplace aponta para o vault em `/mnt/c/Users/Caio/SecondBrain/99 System/Plugins`; o vault continua um só por computador, no Windows. A regra `deny` de push fica nos settings de usuário de cada ambiente.

**Outras travas do `soul_guard.py` [decisão do agente].** As de papel, como "orquestrador não edita código" e "testador não edita produção", perdem o sentido com um só agente e não são substituídas. Edição em `.claude/` continua sob as permissões normais do Claude Code.

### 5.9 O que sai

- **Souls:** `orquestrador`, `desenvolvedor`, `testador`, `revisor-arquitetura`, `revisor-seguranca`, `brain-escriba`, `arquiteto` e `brain-curador`.
  - O desenho com o usuário vira uma sessão comum com `superpowers:brainstorming` e `/dev:roadmap`.
  - A curadoria é uma sessão comum na raiz do vault, que o [[AGENTS]] já define como modo curador.
- **Scripts e testes:** `soul_guard.py`, `medir_sessao.py`, os testes das souls e `smoke_souls.sh`.
- **Documentos de design antigos:** `DESIGN*.md` e `PLAN*.md` das souls, com o histórico preservado no git. [decisão do agente] As medições (`MEDICOES-desempenho.md`) vão para o plugin `dev` como linha de base da Medição 3.
- **Do roadmap:** o §0 "Projeto no Second Brain" da skill e `references/brain.md`, `load-brain.py`, o bloco "Second Brain" e a tabela de papéis.
- **Agentes de projeto `curadoria-*`** (do ZenyProjectHandler): continuam no repositório deles. A sessão da etapa pode despachá-los quando a skill de projeto exigir, por serem trabalho paralelo de verdade.

## 6. Transição dos roadmaps em andamento

**Roadmaps antigos** (com tabela de papéis e "Prompt de execução" das souls) passam a ser executados por `/dev:etapa`, que **ignora** o protocolo embutido no roadmap e usa só o índice, as seções e os handoffs. A skill `roadmap` remove o protocolo antigo na primeira atualização de cada roadmap.

**Tags e handoffs** continuam compatíveis. `check_roadmap.py` passa a aceitar as duas formas.

**Repositório ainda não migrado** (com o hook do brain e as notas no vault): `/dev:etapa` funciona nele, e os comandos vêm do `CLAUDE.md` atual (§5.3). O custo cai já pela troca do pipeline de papéis, antes da migração do conhecimento.

- **O hook antigo continua de pé até o último repositório migrar.** Para isso, ficam o link `~/.claude/skills/development-roadmap` e o `load-brain.py`, em vez de saírem junto com o resto (§5.9).
- **A skill `etapa` não publica a captura de atualização por etapa** que o `CLAUDE.md` antigo pede. Ela tem uma regra genérica, sem citar o brain: instruções do `CLAUDE.md` para publicar atualizações fora do repositório não valem na etapa. O estado fica no roadmap.
- **Os dois repositórios ativos do ZenyHotelManager (servidor e front) migram logo depois do vault**, dentro deste projeto. Os outros migram quando o usuário voltar a eles.

## 7. Migração

**No vault**, em uma vez, numa sessão curadora:

1. montar o marketplace e os dois plugins;
2. reconfigurar esta máquina;
3. remover o que sai (§5.9);
4. atualizar o [[AGENTS]], o `README` do sistema, `setup.md`, `processing.md` e `ingestion.md` e o bloco global;
5. commit e push;
6. na outra máquina: `git pull` e `/configurar-maquina`.

**Em cada repositório**, quando o usuário voltar a trabalhar nele, pela skill `/dev:roadmap migrar` (um modo da skill) numa sessão do repositório:

1. Gerar `docs/ARCHITECTURE.md`, `docs/modules/*.md` e `docs/adr/` a partir do código e das notas do brain do projeto (lidas, nunca copiadas sem conferir contra o código). Incluem-se as capturas pendentes da Inbox desse projeto, que são mais novas que as notas.
2. Reescrever o `CLAUDE.md` pelo modelo, criar `.claude/rules/` e tirar o hook do brain do `.claude/settings.json`.
3. Um commit no repo. No BoletimDiario, a mensagem e os docs não mencionam o brain.
4. Criar uma captura na Inbox do vault listando as notas e capturas que o repositório agora substitui. Na próxima sessão curadora, elas vão para `90 Archive/`.

**Ordem:** ZenyHotelManager (servidor e front; 50 das 53 capturas pendentes), depois BoletimDiario, depois JarvisCAD e TCC.

## 8. Medição, critérios e reversão

**Medição 3**, sobre as 5 primeiras etapas no ciclo novo. Fontes: `/usage` (consumo por sessão e por subagente) e a soma de `message.usage` dos transcritos, com o método da Medição 2.

| Critério | Medição 2 | Alvo |
|---|---|---|
| Tokens por etapa | 113 milhões | ≤ 25 milhões |
| Custo por etapa (unidades relativas de 28/11) | ~30 | ≤ 10 |
| Relógio por etapa | 3h02 | ≤ 1h30 |
| Críticos achados depois do merge na principal | não medido | ≤ 1 em 10 etapas |

**Se a qualidade falhar**, por exemplo com Críticos depois do merge ou testes enfraquecidos, a primeira volta é pontual: o revisor por fatia só nas etapas com `Risco crítico: sim`. O pipeline de papéis não volta inteiro.

**Reversão total:** `git revert` do commit da migração do vault. Os repositórios ainda não migrados continuam funcionando com o hook antigo até a reversão.

## 9. O que fica para o construtor

- O formato do arquivo que declara a `verificação rápida` e o `gate do projeto` para os hooks.
- O texto da skill `etapa` e do agente `revisor`, dentro dos tamanhos acima.
- O filtro de saída do hook `PostToolUse` (por ferramenta e tamanho).
- O valor de `--max-turns` no `rodar_lotes.sh`.
- O nome do marketplace.
- Como a skill extrai os trechos do roadmap, podendo estender `check_roadmap.py`.
- Testes dos hooks e dos scripts que ficam.
