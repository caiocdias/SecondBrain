# Desenvolvimento com agente único — plano de implementação

> **Para quem executa:** use `superpowers:executing-plans`, tarefa por tarefa, na própria sessão. Os passos usam checkbox (`- [ ]`).

**Objetivo:** trocar o pipeline de souls por uma sessão única por etapa, com verificação por hooks e um revisor só no fim. O conhecimento de projeto passa para os repositórios, e skills e hooks viram dois plugins num marketplace local do vault, sincronizado por git.

**Arquitetura:** o marketplace `99 System/Plugins/` tem dois plugins:

- **`dev`** (sem nenhuma menção ao brain): skills `roadmap` e `etapa`, agente `revisor`, hooks `Stop` (verificação) e `PreToolUse` (filtro de saída), e os scripts `checa_testes.py`, `trecho_roadmap.py`, `check_roadmap.py` e `rodar_lotes.sh`;
- **`brain`**: skills `second-brain` e `migrar-projeto`, hook de confidencialidade do BoletimDiario e hook de sincronização do vault.

**Stack:** Python 3, só biblioteca padrão; Bash; Claude Code 2.1.302 (plugins, skills, hooks e subagentes).

**Spec:** [`DESIGN-agente-unico.md`](DESIGN-agente-unico.md).

## Restrições globais

- **Textos:** em português. Identificadores de script seguem os nomes em português dos scripts atuais. Mensagens de commit em inglês, no imperativo, como no histórico do vault, com o trailer de coautoria da sessão.
- **Scripts:**
  - só stdlib, rodando no Linux (WSL) e no Git Bash do Windows, chamados como `python3 -I "<caminho>"`;
  - caminhos com espaço (`99 System`) sempre entre aspas;
  - nos hooks, `${CLAUDE_PLUGIN_ROOT}`, nunca caminho absoluto de máquina.
- **Hooks nunca derrubam a sessão:** em erro inesperado, saem com 0 e sem saída. A exceção é o bloqueio intencional do `verifica.py`.
- **O plugin `dev` não contém as palavras `brain`, `Second Brain`, `vault`, `Inbox` nem `00 Inbox`** em nenhum arquivo. Um teste garante.
- **Tamanhos:**
  - skill `etapa` com no máximo 150 linhas;
  - agente `revisor` com no máximo 60 linhas;
  - modelo de `CLAUDE.md` da skill `migrar-projeto` com no máximo 100 linhas.
- **Modelos:**
  - etapa comum em `--model sonnet --effort medium`;
  - etapa com `Risco crítico: sim` em `--model opus --effort high`;
  - revisor com `model: opus` e `effort: medium`.
- **Push:** nunca em repositório de projeto. O único push automático é o do `sincroniza_vault.py`, no vault.
- **Testes:** `python3 -I -m unittest discover -s "99 System/Plugins/tests"`, da raiz do vault.

## Pontos de atenção na revisão

1. **Duas sessões abertas na mesma máquina terminam juntas.** O segundo `fim` encontra `index.lock` e não pode corromper nada: pula em silêncio. O teste fica na Tarefa 2.
2. **Vault com histórico divergente ou conflito no `inicio`.** Nada muda no working tree, e o aviso aparece no contexto. O teste fica na Tarefa 2.
3. **`verificação rápida` que trava.** O `verifica.py` corta no `timeout_s` e bloqueia com a mensagem "tempo esgotado"; não pode ficar pendurado. O teste fica na Tarefa 4.
4. **`verificação rápida` que falha sempre.** O hook para de bloquear depois de 2 tentativas na mesma árvore, para não entrar em laço. O teste fica na Tarefa 4.
5. **Roadmap antigo, com "Protocolo de execução" das souls e "Prompt de execução".** O `trecho_roadmap.py` não devolve essas seções, e o `check_roadmap.py` não dá erro por causa delas. O teste fica na Tarefa 5.

## Mapa de arquivos

```text
99 System/Plugins/
  .claude-plugin/marketplace.json            marketplace "caio" (plugins dev e brain, source relativo)
  docs/DESIGN-agente-unico.md                movido de Souls/ (Tarefa 9)
  docs/PLAN-agente-unico.md                  este plano, movido (Tarefa 9)
  docs/MEDICOES-desempenho.md                movido de Souls/ (Tarefa 9)
  docs/SPIKE.md                              resultados da Tarefa 1
  dev/.claude-plugin/plugin.json
  dev/hooks/hooks.json                       Stop → verifica.py; PreToolUse(Bash) → filtra_saida.py
  dev/agents/revisor.md
  dev/skills/etapa/SKILL.md
  dev/skills/roadmap/SKILL.md                de Skills/development-roadmap/SKILL.md
  dev/skills/roadmap/references/template.md
  dev/scripts/verifica.py  filtra_saida.py  checa_testes.py
  dev/scripts/check_roadmap.py  trecho_roadmap.py  rodar_lotes.sh
  brain/.claude-plugin/plugin.json
  brain/hooks/hooks.json                     SessionStart/SessionEnd → sincroniza_vault.py; boletim_confidencial.py
  brain/skills/second-brain/SKILL.md         de Skills/second-brain/
  brain/skills/migrar-projeto/SKILL.md
  brain/skills/migrar-projeto/references/modelo-claude-md.md
  brain/scripts/sincroniza_vault.py  boletim_confidencial.py
  tests/test_*.py
99 System/Skills/development-roadmap/scripts/load-brain.py   fica (legado, até o último repo migrar)
```

---

### Tarefa 1: Spike (descartável): confirmar o comportamento do Claude Code

**Arquivos:** criar `99 System/Plugins/docs/SPIKE.md`. Os plugins de teste ficam no scratchpad da sessão e não entram no vault.

- [ ] **Passo 1.** No scratchpad, criar um marketplace mínimo `spike` com o plugin `p`, que tem:
  - a skill `s`: imprime `MARCA-1` e o valor de `${CLAUDE_PLUGIN_ROOT}`;
  - um hook `Stop` que grava o JSON de entrada em um arquivo e, na primeira chamada, devolve `{"decision":"block","reason":"diga OK2"}`;
  - um hook `PreToolUse` em `Bash` que devolve `hookSpecificOutput.updatedInput.command` trocando `echo A` por `echo B`.
- [ ] **Passo 2.** `claude plugin marketplace add <dir>` e `claude plugin install p@spike`. Depois, `claude -p --model haiku "/p:s"`. **Esperado:** `MARCA-1` e um caminho de raiz.
- [ ] **Passo 3.** Trocar `MARCA-1` por `MARCA-2` no arquivo de origem, sem reinstalar, e repetir. **Esperado:** `MARCA-2`, o que mostra que o plugin carrega no lugar. Se aparecer `MARCA-1`, anotar o caminho do cache e o que atualiza (`claude plugin update`).
- [ ] **Passo 4.** `claude -p --model haiku "rode: echo A"`. **Esperado:** o hook `Stop` foi chamado duas vezes, a segunda com `stop_hook_active: true`; a resposta diz `OK2`; a ferramenta imprimiu `B`.
- [ ] **Passo 5.** Repetir os passos 2 a 4 no WSL (`wsl.exe -d Ubuntu-24.04`), com o marketplace pelo caminho `/mnt/c/...`.
- [ ] **Passo 6.** Registrar em `SPIKE.md`, item por item, o resultado de cada uma destas perguntas:
  - carrega no lugar (Windows e WSL)?
  - o `Stop` bloqueia em `-p`?
  - `stop_hook_active` chega?
  - `updatedInput` vale sem `permissionDecision`?
  - `${CLAUDE_PLUGIN_ROOT}` é substituído no corpo da skill?
  - qual shell roda os hooks no Windows?

  Remover o marketplace e o plugin do spike (`claude plugin uninstall`, `claude plugin marketplace remove`).
- [ ] **Passo 7: decisões,** que devem ser aplicadas nas tarefas seguintes e anotadas em `SPIKE.md`:
  - **não carrega no lugar:** a Tarefa 10 usa link de diretório inteiro (`~/.claude/skills` e `~/.claude/agents` como junction) em vez de plugin;
  - **`Stop` não bloqueia em `-p`:** a Tarefa 4 mantém o `verifica.py`, mas a skill `etapa` passa a ser o único mecanismo nos lotes;
  - **`updatedInput` não vale:** o `filtra_saida.py` sai, e a skill `etapa` manda canalizar a saída para `tail -n 60`;
  - **sem substituição de `${CLAUDE_PLUGIN_ROOT}` na skill:** as skills chamam os scripts por `${CLAUDE_SKILL_DIR}/../../scripts/`, conferido no mesmo spike.
- [ ] **Passo 8.** Commit: `Record Claude Code plugin spike results`.

### Tarefa 2: Marketplace e plugin `brain`: sincronização do vault e hook de confidencialidade

**Arquivos:**

- **Criar:**
  - `99 System/Plugins/.claude-plugin/marketplace.json`;
  - `brain/.claude-plugin/plugin.json`;
  - `brain/hooks/hooks.json`;
  - `brain/scripts/sincroniza_vault.py`;
  - `tests/test_sincroniza_vault.py`.
- **Mover:** `99 System/Skills/second-brain/` para `brain/skills/second-brain/` (`git mv`).
- **Copiar:** `~/.claude/hooks/boletim_confidencial.py` para `brain/scripts/boletim_confidencial.py`, sem mudar a lógica.

**Interfaces:**

- **Produz** `sincroniza_vault.py inicio|fim [--vault DIR]`.
  - O vault padrão é o primeiro ancestral do script com `AGENTS.md` e `99 System/`.
  - Cada comando git roda com `timeout=8` s e `GIT_TERMINAL_PROMPT=0`.
  - Sai sempre com 0.
- **`inicio`:**
  1. Se `<git-dir>/sincroniza-vault-aviso` existe, lê o arquivo, apaga e inclui o texto no aviso.
  2. Se o working tree está limpo, `git pull --ff-only`. Se está sujo, não faz pull e avisa: "vault com mudanças locais não sincronizadas".
  3. Se o pull falha, avisa com a primeira linha do erro.
  4. Só quando há aviso, imprime `{"hookSpecificOutput":{"hookEventName":"SessionStart","additionalContext":"VAULT: <aviso>"}}`.
- **`fim`:**
  1. Se `index.lock` existe, não faz nada.
  2. Faz `git add -A`; se não há nada staged, encerra.
  3. `git commit -m "Sincronização automática <hostname> <YYYY-MM-DD HH:MM>"`.
  4. `git pull --rebase`; se falha, `git rebase --abort` e grava o aviso.
  5. `git push`; se falha, grava o aviso.
- **O `hooks.json` registra:**
  - `SessionStart`: `sincroniza_vault.py inicio` (timeout 20) e `boletim_confidencial.py context` (timeout 20);
  - `SessionEnd`: `sincroniza_vault.py fim` (timeout 30);
  - `SubagentStart`: `boletim_confidencial.py context`;
  - `PreToolUse` com matcher `Write|Edit|MultiEdit|NotebookEdit|Bash|PowerShell`: `boletim_confidencial.py guard` (timeout 30).

  Todos no formato `python3 -I "${CLAUDE_PLUGIN_ROOT}/scripts/<x>.py" <modo>`.

**Passos:**

- [ ] **Passo 1: escrever os testes.** Cada teste usa um repositório bare temporário e dois clones, `a` e `b`, com `user.name` e `user.email` configurados.
  - `test_inicio_traz_commit_novo`: commit e push em `a`, depois `inicio` em `b`. O arquivo novo existe em `b` e não há saída.
  - `test_fim_commita_e_publica_tudo`: arquivo novo e arquivo alterado em `b`, depois `fim`. `git log origin/main -1 --format=%s` começa com `Sincronização automática` e o status fica limpo.
  - `test_fim_sem_mudanca_nao_commita`: o número de commits não muda.
  - `test_inicio_com_mudanca_local_nao_puxa_e_avisa`: a saída contém `VAULT:` e `mudanças locais`, e o HEAD não muda.
  - `test_conflito_no_fim_aborta_rebase_e_avisa_no_inicio_seguinte`:
    1. `a` e `b` alteram a mesma linha, e `a` publica;
    2. `fim` em `b` deixa `b` sem rebase em andamento e com o commit local preservado;
    3. o `inicio` seguinte em `b` imprime um aviso que contém `VAULT:`.
  - `test_fim_com_index_lock_nao_faz_nada`: com `.git/index.lock` criado, o HEAD e o status não mudam.
  - `test_sem_remoto_sai_em_silencio`: com `remote set-url` para um caminho inexistente, `inicio` sai com 0 e o aviso cita a falha do pull.
- [ ] **Passo 2.** Rodar `python3 -I -m unittest discover -s "99 System/Plugins/tests" -p "test_sincroniza*"`. **Esperado:** falha (módulo inexistente).
- [ ] **Passo 3.** Implementar `sincroniza_vault.py`, com `main(argv) -> int` e as funções `inicio(vault: Path) -> str | None` (devolve o aviso) e `fim(vault: Path) -> None`.
- [ ] **Passo 4.** Rodar os testes. **Esperado:** todos passam.
- [ ] **Passo 5.** Escrever o `marketplace.json` (nome `caio`, owner `Caio Cezar Dias`, plugins `dev` em `./dev` e `brain` em `./brain`), o `plugin.json` do `brain` e o `hooks.json`. O manifesto do `dev` vem na Tarefa 3. Mover o `second-brain` e copiar o `boletim_confidencial.py`. No `second-brain/SKILL.md`, trocar os caminhos `99 System/Skills/...` pelos novos.
- [ ] **Passo 6.** Rodar `claude plugin validate "99 System/Plugins"`. **Esperado:** sem erros.
- [ ] **Passo 7.** Commit: `Add vault plugin marketplace with the brain plugin and vault sync hook`.

### Tarefa 3: `checa_testes.py`, a auditoria de integridade dos testes sem souls

**Arquivos:** criar `dev/.claude-plugin/plugin.json`, `dev/scripts/checa_testes.py` e `tests/test_checa_testes.py`.

**Interfaces:** produz `checa_testes.py --base REV [--head REV=HEAD] [--repo DIR=.]`.

- **Saída:** uma linha por achado no formato `<CODIGO> <arquivo>: <detalhe>`, com `CODIGO` entre `TESTE_REMOVIDO`, `ASSERCAO_REMOVIDA` e `SKIP_ADICIONADO`. Sem achados, imprime `checa_testes: limpo`.
- **Código de saída:** 0 limpo, 1 com achados, 2 erro de git ou de uso.
- **Padrões de declaração, asserção e skip:** as listas `DECL`, `ASSERT` e `SKIP` de `Souls/agents/scripts/check_test_integrity.py`, copiadas.
- **Contagem:** por arquivo, no diff `base..head` (linhas `-` contra `+`).
- **Arquivo de teste:** caminho com segmento `test`/`tests`/`__tests__`/`spec`, ou nome `test_*`, `*_test.*`, `*Test.*`, `*.test.*` ou `*.spec.*`.

**Passos:**

- [ ] **Passo 1: escrever os testes**, num repositório git temporário:
  - `test_remover_funcao_de_teste_aponta`: `TESTE_REMOVIDO tests/test_a.py` e código de saída 1;
  - `test_remover_assert_aponta`: `ASSERCAO_REMOVIDA`;
  - `test_adicionar_skip_aponta`: `@pytest.mark.skip` dá `SKIP_ADICIONADO`;
  - `test_mudanca_so_em_producao_e_limpa`: código de saída 0 e saída `checa_testes: limpo`;
  - `test_renomear_teste_mantendo_contagem_e_limpo`;
  - `test_rev_invalida_sai_2`.
- [ ] **Passo 2.** Rodar os testes. **Esperado:** falha.
- [ ] **Passo 3.** Implementar `checa_testes.py`, com `main(argv) -> int`.
- [ ] **Passo 4.** Rodar os testes. **Esperado:** todos passam.
- [ ] **Passo 5.** Commit: `Add checa_testes.py: test integrity audit without soul attribution`.

### Tarefa 4: Hooks de verificação (`verifica.py`) e filtro de saída (`filtra_saida.py`)

**Arquivos:** criar `dev/scripts/verifica.py`, `dev/scripts/filtra_saida.py`, `dev/hooks/hooks.json`, `tests/test_verifica.py` e `tests/test_filtra_saida.py`.

**Interfaces:**

- **Configuração do repositório:** `.claude/verificacao.json`:

  ```json
  {"rapida": "<cmd>", "gate": "<cmd>", "timeout_s": 600, "filtrar": ["<prefixo>"]}
  ```

  `timeout_s` e `filtrar` são opcionais.
- **`verifica.py`** lê o JSON do `Stop` na entrada padrão (`cwd`, `stop_hook_active`).
  - **Raiz:** `git -C <cwd> rev-parse --show-toplevel`. Sem repositório ou sem `.claude/verificacao.json`, sai com 0.
  - **Árvore atual:** se o working tree está limpo, `HEAD^{tree}`; se não, o tree do `git stash create` (`<sha>^{tree}`).
  - **Estado:** em `<git-dir>/dev-verificacao.json`, no formato `{"verde": "<tree>", "tentativas": {"<tree>": n}}`.
  - **Pula (sai com 0):**
    - quando a árvore é igual a `verde`;
    - quando todos os caminhos de `git diff --name-only <verde> <árvore>` terminam em `.md`; nesse caso, grava `verde`;
    - quando `tentativas[árvore] >= 2`.
  - **Roda `rapida`** com `shell=True` e `timeout=timeout_s`, no diretório da raiz.
    - **Passou:** grava `verde` e sai com 0.
    - **Falhou ou estourou o tempo:** incrementa `tentativas` e imprime `{"decision":"block","reason":"verificação rápida falhou (<cmd>):\n<últimas 60 linhas>"}`, ou `"... tempo esgotado após <n>s"`. Sai com 0.
- **`filtra_saida.py`** lê o JSON do `PreToolUse` (`tool_input.command`, `cwd`).
  - **Quando age:** só se o comando, sem espaços nas pontas, começa por `rapida`, por `gate` ou por um item de `filtrar`.
  - **O que devolve:**

    ```json
    {"hookSpecificOutput":{"hookEventName":"PreToolUse","updatedInput":{"command":"<novo>"}}}
    ```

    com o comando novo:

    ```bash
    LOG="$(mktemp)"; { <cmd> ; } >"$LOG" 2>&1; rc=$?; tail -n 60 "$LOG"; echo "[saída completa: $LOG]"; exit $rc
    ```

  - **Fora disso:** não imprime nada.
- **`hooks.json`:** `Stop` → `python3 -I "${CLAUDE_PLUGIN_ROOT}/scripts/verifica.py"` (timeout 900); `PreToolUse` com matcher `Bash` → `filtra_saida.py` (timeout 10).

**Passos:**

- [ ] **Passo 1: escrever os testes do `verifica.py`.** Cada teste usa um repositório temporário com `verificacao.json` e alimenta a entrada padrão com JSON.
  - `test_sem_config_nao_faz_nada`: saída vazia e código 0.
  - `test_rapida_passa_grava_verde_e_nao_roda_de_novo`: a `rapida` é `echo x >> conta.txt`, com `conta.txt` no `.gitignore`. Na segunda chamada, `conta.txt` continua com uma linha.
  - `test_rapida_falha_bloqueia_com_cauda`: a `rapida` é `python3 -c "import sys; [print(i) for i in range(100)]; sys.exit(1)"`. A saída é JSON com `decision` igual a `block`, e o `reason` contém `99` e não contém `\n0\n`.
  - `test_falha_repetida_para_de_bloquear_apos_2`: a terceira chamada na mesma árvore tem saída vazia.
  - `test_timeout_bloqueia_com_tempo_esgotado`: `timeout_s` 1 e `rapida` com `sleep 5`. O `reason` contém `tempo esgotado`, e a chamada termina em menos de 4 s.
  - `test_so_markdown_mudou_nao_roda`.
- [ ] **Passo 2: escrever os testes do `filtra_saida.py`.**
  - `test_comando_declarado_e_reescrito`.
  - `test_outro_comando_passa_intacto`.
  - `test_reescrito_preserva_codigo_de_saida`: executar o comando reescrito com `bash -c`, partindo de um comando que imprime 100 linhas e sai com 3. O código de saída é 3 e a saída tem no máximo 61 linhas.
- [ ] **Passo 3.** Rodar os testes. **Esperado:** falha.
- [ ] **Passo 4.** Implementar os dois scripts, cada um com `main(stdin_text: str) -> tuple[int, str]` (código de saída e texto da saída), mais o `hooks.json`.
- [ ] **Passo 5.** Rodar os testes. **Esperado:** todos passam.
- [ ] **Passo 6.** Commit: `Add verification Stop hook and output filter to the dev plugin`.

### Tarefa 5: Skill `roadmap`, `check_roadmap.py` e `trecho_roadmap.py`

**Arquivos:**

- **Mover** (`git mv`):
  - `Skills/development-roadmap/SKILL.md` para `dev/skills/roadmap/SKILL.md`;
  - `references/template.md` para `dev/skills/roadmap/references/template.md`;
  - `scripts/check_roadmap.py` para `dev/scripts/check_roadmap.py`.
- **Apagar:** `Skills/development-roadmap/references/brain.md` e `tests/test_check_roadmap_souls.py`.
- **Ficam onde estão:** `Skills/development-roadmap/scripts/load-brain.py`, legado.
- **Criar:** `dev/scripts/trecho_roadmap.py`, `tests/test_check_roadmap.py` e `tests/test_trecho_roadmap.py`.

**Interfaces:**

- **`trecho_roadmap.py <roadmap.md> [--etapa EXX] [--risco]`**
  - Importa `strip_fences`, `parse_index` e `parse_stages` de `check_roadmap.py`, no mesmo diretório.
  - **Etapa escolhida:** a de `--etapa`; senão, a primeira `#em-andamento`; senão, a primeira `#pendente` com todas as dependências `#concluida`.
  - **Sem `--risco`, imprime:**
    - as seções de cabeçalho até o índice, sem `## Protocolo de execução` nem `## Prompt de execução`;
    - o índice;
    - a seção completa da etapa;
    - o bloco "Evidências e handoff" de cada dependência, encabeçado por `### Handoff de EXX`.
  - **Com `--risco`, imprime `sim` ou `não`:**
    - se a etapa tem o campo `**Risco crítico:**`, vale o valor dele;
    - se não tem, `sim` quando a seção da etapa casa (sem diferenciar maiúsculas) com `autentica|autoriza|pagamento|valor monet|monetári|cobrança|tarifa`; `não` caso contrário.
  - **Código de saída:** 0; 3 com `SEM-ETAPA` quando nenhuma etapa é elegível; 2 em erro de uso.
- **`check_roadmap.py`:**
  - `## Protocolo de execução` e `## Prompt de execução` deixam de ser obrigatórios;
  - saem `SOULS`, `PROMPT_SKILLS` e os avisos ligados a eles;
  - `**Risco crítico:**`, quando presente, precisa dizer `sim` ou `não` (erro, no mesmo formato do de `Revisão humana`).

**Passos:**

- [ ] **Passo 1: escrever os testes.**
  - **Em `test_check_roadmap.py`**, partindo do esqueleto do novo `template.md`, extraído como no teste atual (bloco ` ````markdown `):
    - `test_template_novo_passa_sem_erros`;
    - `test_roadmap_antigo_com_protocolo_de_souls_passa_sem_erros`;
    - `test_risco_critico_invalido_e_erro` (`**Risco crítico:** talvez`).
  - **Em `test_trecho_roadmap.py`**, com um roadmap de três etapas: E01 `#concluida` com handoff `HANDOFF-E01`, E02 `#pendente` dependendo de E01, E03 `#pendente` dependendo de E02.
    - `test_escolhe_primeira_elegivel_e_inclui_handoff_da_dependencia`: a saída contém `## E02`, contém `HANDOFF-E01` e não contém `## E03`.
    - `test_em_andamento_tem_prioridade`.
    - `test_nao_devolve_protocolo_antigo`: com as seções `## Protocolo de execução` e `## Prompt de execução` contendo `orquestrador`, a saída não contém `orquestrador`.
    - `test_risco_pelo_campo`.
    - `test_risco_por_palavra_chave_sem_campo`: o objetivo cita "autorização".
    - `test_sem_etapa_sai_3`.
- [ ] **Passo 2.** Rodar os testes. **Esperado:** falha.
- [ ] **Passo 3.** Implementar `trecho_roadmap.py` (`main(argv) -> int`) e ajustar `check_roadmap.py`.
- [ ] **Passo 4: editar o `template.md`.**
  - A seção "Protocolo de execução" inteira sai.
  - A seção "Prompt de execução" passa a ter só o bloco `/dev:etapa <caminho/relativo/roadmap-slug.md>` e uma linha dizendo que o lote sem usuário usa `rodar_lotes.sh`.
  - Entra `**Risco crítico:** não` depois de `**Revisão humana:**`, com uma linha explicando: sim quando a etapa implementa autenticação, autorização ou cálculo de valor monetário.
  - No handoff, `Plano: —` vira `Plano (até 40 linhas): —`.
- [ ] **Passo 5: editar o `SKILL.md`** (nome `roadmap`).
  - Saem o §0 inteiro, a exceção "registro no Second Brain" do "Limite da tarefa" e, no §7, os itens "Second Brain" e "Papéis e Souls".
  - O §7 passa a dizer que a execução é pela skill `etapa` do mesmo plugin (`/dev:etapa`) e que a validação usa `python3 -I "${CLAUDE_PLUGIN_ROOT}/scripts/check_roadmap.py"` (ou o caminho que o spike definiu).
  - Atualização de roadmap antigo: remover as seções de protocolo das souls.
- [ ] **Passo 6.** Rodar os testes. **Esperado:** todos passam.
- [ ] **Passo 7.** Commit: `Move development-roadmap into the dev plugin as the roadmap skill`.

### Tarefa 6: Skill `etapa` e agente `revisor`

**Arquivos:** criar `dev/skills/etapa/SKILL.md`, `dev/agents/revisor.md` e `tests/test_plugin_dev.py`.

**Interfaces:**

- **`etapa`:** frontmatter `name: etapa`, descrição dizendo que executa uma etapa de roadmap de ponta a ponta numa sessão, e `argument-hint: <roadmap.md>`.
- **`revisor`:** frontmatter `name: revisor`, `tools: Read, Grep, Glob`, `model: opus`, `effort: medium`.

**O que o corpo da skill `etapa` precisa conter**, nesta ordem e com até 150 linhas:

1. **Leitura:** o `CLAUDE.md`; a saída de `trecho_roadmap.py <roadmap>` (nunca o roadmap inteiro); os docs que o índice do `CLAUDE.md` aponta para a área da etapa. `SEM-ETAPA` encerra com `LOTE: sem-etapa -`.
2. **Branch** `roadmap/<slug>` no checkout principal: retoma se existe com trabalho não integrado; senão, cria a partir da principal. Nunca trabalha na principal. Tag `#em-andamento` no índice e no título.
3. **Plano** de até 40 linhas no handoff da etapa, commitado antes de codar.
4. **TDD vermelho/verde** no próprio loop (`superpowers:test-driven-development`), em commits pequenos. Nada de despachar subagente para escrever código ou teste. A exceção são os agentes de projeto que uma skill do próprio repositório exige, como os `curadoria-*` do ZenyProjectHandler.
5. **Comandos:**
   - primeiro plano, com `timeout` de até 600000 na ferramenta;
   - proibido `run_in_background` para esperar, laço que confere saída, `sleep` e `pgrep`;
   - leitura por trecho, nunca `cat` de arquivo grande.
6. **Verificação:**
   - a `verificação rápida` antes de cada commit, vinda de `.claude/verificacao.json` ou da linha `verificação rápida` do `CLAUDE.md`;
   - o `gate do projeto` uma vez no fim (no máximo 2 por etapa);
   - `checa_testes.py --base <merge-base>` depois do gate.
7. **Revisão:**
   - despachar `revisor` uma vez, com o caminho de um arquivo temporário que tem o diff `git diff <merge-base>..HEAD`, a seção da etapa, a lista de `docs/adr/` e a saída do `checa_testes.py`;
   - corrigir Crítico e Importante numa rodada só e re-despachar só se havia Crítico;
   - Importante restante vira `Dívida:` no handoff.
8. **Documentação no mesmo commit:** doc de módulo, ADR novo se houve decisão, tag e handoff de até 10 linhas.
9. **Fechamento:**
   - `#concluida` só com revisão sem Crítico aberto e com cada critério de aceite verificado;
   - impedimento real: `#bloqueada`, com causa, evidência e ação de desbloqueio;
   - merge local `--no-ff` na principal, com o gate verde no HEAD, sem push.
10. **Decisões:**
    - qualquer intervenção é decidida pela opção recomendada e registrada em "Decisões para o usuário";
    - decisão de arquitetura ou system design para: entrevista com opção recomendada quando há usuário; `#bloqueada` em modo não interativo.
11. **Instruções antigas:** instruções do `CLAUDE.md` para publicar atualizações fora do repositório ou para usar agentes específicos de etapa não valem nesta skill.
12. **Linha final:** `LOTE: <concluida|revisao|sem-etapa|bloqueada|parado> <EXX|->`, com os mesmos significados de hoje (ver `rodar_lotes.sh`).

**O que o corpo do `revisor` precisa conter**, com até 60 linhas:

- **Entrada:** o arquivo indicado.
- **Lente:**
  - correção contra a spec;
  - segurança (autenticação, autorização, injeção, segredos, dados) e supply chain (dependência nova);
  - aderência aos ADRs listados;
  - integridade dos testes (os achados do `checa_testes` e testes que não exercitam o que dizem).
- **Ignora** estilo e preferência.
- **Saída:** no máximo 10 achados, cada um com `Crítico|Importante|Menor`, `arquivo:linha`, o defeito e um cenário de falha concreto. No fim, uma linha de veredito: `aprovado`, `aprovado com notas` ou `bloqueado`.
- **Aviso:** achado sem cenário de falha concreto não entra.

**Passos:**

- [ ] **Passo 1: escrever os testes em `test_plugin_dev.py`.**
  - `test_plugin_dev_nao_menciona_o_brain`: percorre `dev/` (sem `__pycache__`) e falha se algum arquivo contém, sem diferenciar maiúsculas, `brain`, `second brain`, `vault` ou `inbox`.
  - `test_tamanhos`: `etapa/SKILL.md` com até 150 linhas e `revisor.md` com até 60.
  - `test_revisor_so_le`: o frontmatter tem `tools: Read, Grep, Glob` e `model: opus`.
  - `test_etapa_exige_linha_lote`: o corpo contém `LOTE:` e `trecho_roadmap.py`.
- [ ] **Passo 2.** Rodar os testes. **Esperado:** falha.
- [ ] **Passo 3.** Escrever `etapa/SKILL.md` e `revisor.md`.
- [ ] **Passo 4.** Rodar os testes e `claude plugin validate "99 System/Plugins"`. **Esperado:** tudo passa.
- [ ] **Passo 5.** Commit: `Add the etapa skill and the single read-only revisor agent`.

### Tarefa 7: `rodar_lotes.sh` sem souls

**Arquivos:** mover (`git mv`) `Souls/agents/scripts/rodar_lotes.sh` para `dev/scripts/rodar_lotes.sh` e `Souls/tests/test_rodar_lotes.py` para `tests/test_rodar_lotes.py`, depois alterar os dois.

**Interfaces:**

- **Prompt da sessão de etapa:** `/dev:etapa <ROADMAP>`, seguido de `NOTA` e do `EXTRA` de hoje (branch não integrada, `--instrucoes`). Sai `prompt_do_roadmap` e a saída 4.
- **Argumentos:** `-p --permission-mode "$PERMISSOES" --model M --effort E`.
  - Quando `--modelo` é dado, vale ele, e o effort é `medium`.
  - Senão, `trecho_roadmap.py "$REPO/<roadmap no ref>" --risco` decide: `sim` dá `opus high`, `não` dá `sonnet medium`. O roadmap é lido do ref por `git show` e gravado num arquivo temporário. Código 3 (`SEM-ETAPA`) também dá `sonnet medium`; a sessão responde `sem-etapa`.
- **Itens `arquiteto:PROMPT`:** continuam, sem `--agent`, em `--model opus --effort high`. Na `NOTA_ARQ`, o trailer `Soul: arquiteto` sai.
- **Opção nova `--teto-usd X`:** acrescenta `--max-budget-usd X`, só se o spike mostrou que a flag vale na assinatura. Senão, a opção não entra.
- **Variáveis de ambiente:** `SOULS_LOTES_*` viram `LOTES_*`, e a pasta de logs padrão passa a ser `~/.local/state/dev-lotes`.

**Passos:**

- [ ] **Passo 1: ajustar e acrescentar testes.**
  - O roadmap falso ganha índice e uma etapa E01 `#pendente`.
  - O `claude` falso grava `$*` e a entrada padrão, como hoje.
  - `test_prompt_e_a_skill_etapa_com_a_nota`: o prompt contém `/dev:etapa docs/r.md` e `Modo não interativo`, e não contém `--agent`.
  - `test_etapa_comum_usa_sonnet_medium`.
  - `test_etapa_com_risco_critico_usa_opus_high`: a etapa tem `**Risco crítico:** sim`.
  - `test_modelo_explicito_prevalece`.
  - `test_roadmap_antigo_com_prompt_de_execucao_funciona`: roadmap com "Prompt de execução" das souls; o prompt enviado é `/dev:etapa`.
  - Os testes de hoje continuam (concluída, sem etapa, bloqueada, revisão, limite de uso, parar, instruções, trava, linha de corte, arquiteto), com o `test_arquiteto_*` atualizado para "sem `--agent`".
- [ ] **Passo 2.** Rodar os testes. **Esperado:** os novos falham.
- [ ] **Passo 3.** Alterar o `rodar_lotes.sh`. O caminho do `trecho_roadmap.py` é `"$(dirname "$0")/trecho_roadmap.py"`. Atualizar o cabeçalho de uso.
- [ ] **Passo 4.** Rodar os testes. **Esperado:** todos passam.
- [ ] **Passo 5.** Commit: `Run batch stages as plain sessions of /dev:etapa with model by risk`.

### Tarefa 8: Skill `migrar-projeto`, do plugin `brain`

**Arquivos:** criar `brain/skills/migrar-projeto/SKILL.md` e `brain/skills/migrar-projeto/references/modelo-claude-md.md`.

**O que a skill precisa conter.** Roda numa sessão do repositório e segue a §7 do design, "Em cada repositório":

1. **Achar o projeto no vault:** o hub `10 Projects/<Projeto>.md`, as notas `20 Knowledge/<Projeto> - *.md` e as capturas `00 Inbox/* - <Projeto> - *`.
2. **Gerar a documentação:** `docs/ARCHITECTURE.md`, `docs/modules/<modulo>.md` e `docs/adr/NNNN-*.md`, a partir do código e dessas notas. Tudo conferido contra o código. Doc de módulo só com o que o código não diz, com ponteiros `arquivo:linha`. ADR que já existe no repo não é duplicado.
3. **Reescrever o `CLAUDE.md`** pelo `modelo-claude-md.md` (§5.6 do design, com até 100 linhas).
4. **Criar os arquivos de configuração:**
   - `.claude/rules/<modulo>.md` com `paths:`;
   - `.claude/verificacao.json` com `rapida`, `gate` e `filtrar`, com os comandos que o `CLAUDE.md` atual declara.
5. **Remover do `.claude/settings.json`** as entradas que chamam `load-brain.py`.
6. **Validar:** `check_roadmap.py` nos roadmaps; o gate do projeto verde.
7. **Commitar** na principal, com o diff revisado pelo usuário antes. No BoletimDiario (`BoletimDiario.sln`), nenhum texto, commit ou nome de arquivo menciona o brain.
8. **Criar uma captura na Inbox do vault** (`<data> - <Projeto> - migração para o repositório`) listando as notas e capturas substituídas, para a curadoria arquivá-las em `90 Archive/`.

**Passos:**

- [ ] **Passo 1.** Escrever os dois arquivos.
- [ ] **Passo 2.** `claude plugin validate "99 System/Plugins"`. **Esperado:** sem erros.
- [ ] **Passo 3.** Commit: `Add migrar-projeto skill: move project knowledge from the vault into the repo`.

### Tarefa 9: Limpeza do vault e documentação do sistema

**Arquivos:**

- **Mover para `99 System/Plugins/docs/`:** `Souls/DESIGN-agente-unico.md`, `Souls/PLAN-agente-unico.md` e `Souls/MEDICOES-desempenho.md`.
- **Apagar:**
  - o resto de `99 System/Souls/`: as souls, os scripts `soul_guard.py`, `check_test_integrity.py` e `medir_sessao.py`, os testes, os `DESIGN*`/`PLAN*` antigos e o `README.md`;
  - em `99 System/Skills/`: `sync-skills.sh`, `sync-skills.ps1`, `README.md` e o que sobrar de `development-roadmap/`, exceto `scripts/load-brain.py`.
- **Criar:** `99 System/Plugins/README.md`.
- **Alterar:**
  - `AGENTS.md`;
  - `99 System/README.md`;
  - `99 System/AI/architecture.md`, `external-agents.md`, `processing.md`, `ingestion.md`, `retrieval.md` e `setup.md`;
  - `.claude/skills/configurar-maquina/SKILL.md`.

**Passos:**

- [ ] **Passo 1.** Ajustar os links relativos dos documentos movidos e mover/apagar com `git mv`/`git rm`.
- [ ] **Passo 2: escrever o `Plugins/README.md`** (até ~60 linhas):
  - o que cada plugin traz;
  - que editar aqui vale na próxima sessão;
  - como testar;
  - a nota de legado sobre `99 System/Skills/development-roadmap/scripts/load-brain.py`: fica até o último repositório migrar; o hook antigo dos repositórios e o `boletim_confidencial.py context` o chamam pelo link `~/.claude/skills/development-roadmap`.
- [ ] **Passo 3: reescrever o procedimento do `setup.md`.** Por ambiente, Windows e WSL de cada computador, e sem junctions:
  1. pré-requisitos (`python3` e `git` com credencial para o `push` do vault);
  2. `claude plugin marketplace add "<VAULT>/99 System/Plugins"` (no WSL, `/mnt/c/...`), `claude plugin install dev@caio` e `brain@caio`;
  3. o bloco *Second Brain* em `~/.claude/CLAUDE.md`, com o texto novo: skills pessoais vivem em `99 System/Plugins/`; o hook de confidencialidade está no plugin `brain`;
  4. no `settings.json`:
     - `additionalDirectories` com o vault;
     - `permissions.deny` com `Bash(git push:*)` e `PowerShell(git push:*)`;
     - remover as entradas `SessionStart`/`SessionEnd` do `sync-skills` e as entradas do `boletim_confidencial.py` de `~/.claude/hooks/`, que agora vêm do plugin;
  5. instalar os plugins de `plugins.txt`;
  6. o link legado `~/.claude/skills/development-roadmap` (junction no Windows, symlink no WSL), só enquanto houver repositório não migrado;
  7. remover o link `~/.claude/agents/second-brain-souls`.

  A detecção da "máquina configurada" muda na mesma medida.
- [ ] **Passo 4: atualizar os protocolos.**
  - **`processing.md` e `ingestion.md`:** a regra da §5.7 do design. Conhecimento técnico de projeto com repositório não vira nota permanente; capturas de migração mandam arquivar as notas substituídas.
  - **`AGENTS.md`, `architecture.md`, `external-agents.md`, `retrieval.md` e `99 System/README.md`:** trocar as menções a Souls e `99 System/Skills/` por `99 System/Plugins/` e tirar o `brain-escriba` e as souls.
  - **`configurar-maquina/SKILL.md`:** aponta para o novo `setup.md`.
- [ ] **Passo 5.** Rodar `grep -rn "Souls\|soul\|brain-escriba\|sync-skills\|99 System/Skills" AGENTS.md "99 System/AI" "99 System/README.md" .claude/skills`. **Esperado:** só a nota de legado do `load-brain.py`.
- [ ] **Passo 6.** Rodar os testes de `99 System/Plugins/tests`. **Esperado:** todos passam.
- [ ] **Passo 7.** Commit: `Replace souls and skill junctions with the dev and brain plugins`.

### Tarefa 10: Configurar esta máquina e publicar

- [ ] **Passo 1.** Perguntar ao usuário se há outra sessão curadora aberta no vault. As mudanças pendentes de `20 Knowledge/`, `10 Projects/` e `00 Inbox/` vão no commit de sincronização, como manda o design (§5.8).
- [ ] **Passo 2.** Executar o `setup.md` novo no Windows. Validar o `settings.json` com `ConvertFrom-Json`.
- [ ] **Passo 3.** Executar o `setup.md` novo no WSL `Ubuntu-24.04` (`wsl.exe -d Ubuntu-24.04 -- bash -lc ...`).
- [ ] **Passo 4.** Rodar `claude -p --model haiku "liste as skills dev:* e brain:* disponíveis"` nos dois ambientes. **Esperado:** `dev:etapa`, `dev:roadmap`, `brain:second-brain` e `brain:migrar-projeto`.
- [ ] **Passo 5.** Commitar os arquivos pendentes do vault (`Sync pending vault changes`) e fazer `git push`. O push do vault foi autorizado pelo usuário no design.
- [ ] **Passo 6.** Atualizar a memória `prazos-conservadores` só se algo mudou nela; criar uma memória de projeto curta ("desenvolvimento passou a agente único em 2026-12-03; ver `99 System/Plugins/docs/`").

### Tarefa 11: Migrar o ZenyHotelManager e configurar a outra máquina (com o usuário)

- [ ] **Passo 1.** O usuário abre uma sessão no repositório do servidor do ZenyHotelManager (WSL) e roda `/brain:migrar-projeto`. Revisa o diff e aprova o commit.
- [ ] **Passo 2.** O mesmo no repositório do DesktopFront.
- [ ] **Passo 3.** Na outra máquina, o usuário faz `git pull` do vault e roda `/configurar-maquina` no Windows e no WSL.
- [ ] **Passo 4.** A próxima etapa de roadmap roda com `/dev:etapa`. A Medição 3 (§8 do design) acontece depois de 5 etapas, numa sessão própria.
