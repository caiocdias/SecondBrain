# Plugins do vault

Marketplace local do Claude Code (`caio`) com os plugins pessoais do usuário. Não é conteúdo do brain: fica fora de buscas e do processamento da Inbox. O desenho e o porquê estão em [`docs/DESIGN-agente-unico.md`](docs/DESIGN-agente-unico.md); o plano da mudança, em [`docs/PLAN-agente-unico.md`](docs/PLAN-agente-unico.md); a linha de base das medições, em [`docs/MEDICOES-desempenho.md`](docs/MEDICOES-desempenho.md); o que o Claude Code faz com plugins locais, em [`docs/SPIKE.md`](docs/SPIKE.md).

As skills nativas do Codex ficam em `codex/skills/`. Elas compartilham o formato, o template e os verificadores de roadmap de `dev/`. Instalação e sincronização em [[99 System/AI/setup-codex]].

## `dev` — desenvolvimento

Não cita o brain em nenhum arquivo, para ser seguro em repositórios confidenciais (um teste garante).

| Peça | O que faz |
|---|---|
| skill `etapa` (`/dev:etapa <roadmap>`) | Executa uma etapa de roadmap de ponta a ponta numa sessão: plano curto no handoff, TDD, verificação, gate, auditoria dos testes, uma revisão independente e merge local. Termina com `LOTE: <estado> <etapa>`. |
| skill `roadmap` | Cria e atualiza roadmaps (template em `skills/roadmap/references/`). |
| agente `revisor` | Revisão final só de leitura (Opus, effort medium): correção contra a spec, segurança, supply chain, ADRs e integridade dos testes; até 10 achados e veredito. |
| hooks `PostToolUse` (edição) e `Stop` → `scripts/verifica.py` | Num turno em que o agente editou arquivos, roda a verificação rápida do `.claude/verificacao.json` do repositório se a árvore mudou desde a última passagem verde; em falha, bloqueia o fim do turno com as últimas 60 linhas (no máximo 2 vezes na mesma árvore). Turno sem edição do agente não roda nada. |
| hook `PreToolUse` → `scripts/filtra_saida.py` | Corta a saída dos comandos de build e teste declarados no `.claude/verificacao.json` nas últimas 60 linhas, guardando a saída completa num arquivo temporário. O comando reescrito começa com `LOG=…`, então regras de permissão do tipo `Bash(./gradlew test:*)` deixam de casar com ele: em sessão interativa sem modo automático, pode aparecer um pedido de permissão. |
| `scripts/checa_testes.py` | Aponta teste removido, asserção removida e skip adicionado num diff. |
| `scripts/trecho_roadmap.py` | Imprime só o trecho do roadmap que a etapa precisa ler; `--risco` diz se a etapa é de risco crítico. |
| `scripts/check_roadmap.py` | Verificador estrutural de roadmaps. |
| `scripts/rodar_lotes.sh` | Várias etapas sem o usuário, uma sessão `claude -p "/dev:etapa …"` por etapa, em Sonnet medium ou Opus high conforme o risco. Uso no cabeçalho do script. |

`.claude/verificacao.json` de um repositório: `{"rapida": "<cmd>", "gate": "<cmd>", "timeout_s": 600, "filtrar": ["<prefixo>"]}`.

## `brain` — Second Brain

| Peça | O que faz |
|---|---|
| skill `second-brain` | Consulta e captura no vault a partir de qualquer projeto. |
| skill `migrar-projeto` (`/brain:migrar-projeto`) | Leva o conhecimento técnico de um projeto do vault para o `docs/` do repositório e deixa o `CLAUDE.md` como índice curto. |
| hooks `SessionStart`/`SessionEnd` → `scripts/sincroniza_vault.py` | `git pull` do vault no início; commit e push de tudo o que mudou no vault no fim; problemas viram aviso `VAULT:` na sessão seguinte. |
| hooks → `scripts/boletim_confidencial.py` | Mantém o brain fora do repositório BoletimDiario (contexto e bloqueio de escrita). |

## Editar e testar

- Edite aqui. Vale na próxima sessão (ou `/reload-plugins`), nas duas máquinas depois da sincronização do vault, sem reinstalar.
- Testes: `python3 -I -m unittest discover -s "99 System/Plugins/tests"` (Windows/Git Bash e WSL).
- Validação: `claude plugin validate "99 System/Plugins"`, `claude plugin validate "99 System/Plugins/dev"` e o mesmo para `brain`.
- Plugins de outros marketplaces: `plugins.txt` (instalação em [[99 System/AI/setup]]).

## Legado

`99 System/Skills/development-roadmap/scripts/load-brain.py` fica até o último repositório migrar. Quem o chama, pelo link `~/.claude/skills/development-roadmap`:

- o hook antigo do `.claude/settings.json` dos repositórios ainda não migrados;
- o modo `context` do `boletim_confidencial.py`.

Depois da última migração, apague a pasta, o link nas duas máquinas e esta seção.
