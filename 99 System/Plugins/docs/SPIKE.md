# Spike do Claude Code — 2026-12-03

Teste descartável da Tarefa 1 do [`PLAN-agente-unico.md`](PLAN-agente-unico.md). Ele usou um marketplace de diretório local com um plugin mínimo (uma skill, um hook `Stop` e um hook `PreToolUse` em `Bash`) e rodou `claude -p --model haiku`. As versões eram Claude Code 2.1.302 no Windows e 2.1.332 no WSL `Ubuntu-24.04`.

| Pergunta | Windows | WSL | Como se viu |
|---|---|---|---|
| O plugin de marketplace local carrega no lugar? | sim | sim | O hook gravou o log na pasta de origem (`${CLAUDE_PLUGIN_ROOT}` é a origem). Uma skill criada depois da instalação apareceu em `claude plugin details` sem reinstalar. Em `~/.claude/plugins/cache/<mkt>/<plugin>/unknown` fica só um esqueleto vazio. |
| O hook `Stop` bloqueia em `claude -p`? | sim | sim | `{"decision":"block","reason":...}` fez o modelo continuar e responder `OK2`. |
| `stop_hook_active` chega na segunda chamada? | sim | sim | O log registrou `false` e depois `true`. A entrada também traz `cwd`, `transcript_path`, `effort` e `last_assistant_message`. |
| `updatedInput` vale sem `permissionDecision`? | sim | não conferido à parte | `echo A` rodou como `echo B` (resultado `B` no transcrito). |
| `${CLAUDE_PLUGIN_ROOT}` e `${CLAUDE_SKILL_DIR}` são substituídos no corpo da skill? | sim | — | Vieram como caminhos absolutos da origem, com `/`. |
| Shell dos hooks no Windows | Git Bash (`C:\Program Files\Git\bin\bash.exe`); `python3 -I` funciona | bash | Variáveis de ambiente registradas pelo hook. |

## Decisões

- O plugin de marketplace local fica como mecanismo de distribuição. Os links (junctions) saem.
- O `verifica.py` funciona também nos lotes (`claude -p`).
- O `filtra_saida.py` fica, reescrevendo o comando por `updatedInput`.
- Skills chamam scripts por `${CLAUDE_PLUGIN_ROOT}/scripts/...`.
- `--max-budget-usd` não foi testado com assinatura. A opção `--teto-usd` do `rodar_lotes.sh` não entra.
- Observação: o Haiku recusou seguir o corpo de uma skill que mandava "responder exatamente" um texto, tratando-o como injeção. Corpos de skill devem dar instruções de trabalho, não pedir eco literal.
