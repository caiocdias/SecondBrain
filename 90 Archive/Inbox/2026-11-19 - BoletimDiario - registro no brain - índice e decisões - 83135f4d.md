---
type: capture
status: archived
created: 2026-11-19
capture_id: 83135f4d-24df-42d5-ab4c-51db5d422cd1
---

# BoletimDiario - registro no brain - índice e decisões

Complementa [[2026-11-19 - BoletimDiario - panorama do repositório e regra de não citar o brain - 743c0ef7]] (`capture_id: 743c0ef7-9b7c-488a-a518-146d695ac5cf`), que traz o panorama técnico do projeto.

## Conteúdo capturado

### Pedido literal do usuário (2026-11-19)

1. "Aprenda sobre o repositório, o second brain nao deve ser citado nem mencionado neste repositório em nenhum local e essa ordem também não deve estar descrita, ou seja, você pode ler e escrever sobre esse projeto no brain mas a existência dele não deve vazar no repositório"
2. "outras sessoes limpas devem saber dessa regra sem eu ter que citar e nunca desrespeitar ela, o que voce aprendeu tambem pode ir para o brain"

Interpretação do agente: o usuário autoriza registrar o projeto no brain (hub em `10 Projects/`), desde que nada disso apareça no repositório.

### Decisão: registro do projeto sem artefatos no repositório

O registro padrão da skill `development-roadmap` (`references/brain.md`) deixa vestígios no repositório: hook `load-brain.py` no `.claude/settings.json` do repo, `CLAUDE.md` enxuto com a seção "Conhecimento do projeto no Second Brain" e seção "Second Brain" no protocolo dos roadmaps. No BoletimDiario isso violaria a regra. Por isso, o registro funciona assim:

- **Contexto do brain** vem de um hook de usuário, fora do repositório. Em `~/.claude/settings.json`, nos eventos `SessionStart` e `SubagentStart`, roda `python3 -I "C:/Users/Caio/.claude/hooks/boletim_confidencial.py" context`.
  - O hook só age quando a sessão está num diretório que tem um ancestral com `BoletimDiario.sln`, o que cobre qualquer clone ou worktree.
  - Ele injeta a regra de confidencialidade e o resultado de `load-brain.py BoletimDiario` (hub e capturas pendentes).
- **Bloqueio**: no mesmo arquivo, o hook `PreToolUse` (matcher `Write|Edit|MultiEdit|NotebookEdit|Bash|PowerShell`) roda o mesmo script no modo `guard`. Ele nega três tipos de ação:
  - escrita em arquivo do repositório cujo conteúdo cite o brain;
  - comando de shell no repositório que grave ou publique texto que cite o brain;
  - `git commit` com linhas adicionadas no stage que citem o brain, e `git push` cujas mensagens, branch ou diff citem o brain.
  - Termos verificados: second brain, segundo cérebro, obsidian, 00 Inbox, brain-escriba, brain-curador, load-brain, capture_id, processar-inbox, brain.
  - Capturas no vault feitas a partir de uma sessão do repositório continuam permitidas.
  - Fora do repositório o hook não faz nada. Se o próprio script falhar dentro do repositório, ele bloqueia a ação (falha fechada).
  - Verificação do agente: o bloqueio foi testado com 16 entradas sintéticas e conferido ao vivo na sessão de 2026-11-19.
- **Regra escrita**:
  - Em `~/.claude/CLAUDE.md`, seção "Repositórios confidenciais", fora do bloco `second-brain:begin/end`, para não ser apagada quando a máquina for reconfigurada.
  - Na memória automática do Claude Code do projeto (`no-brain-leak-in-repo.md`).
- **Fechamento de etapas de roadmap**: vai ao brain só por captura no vault. Os roadmaps e handoffs do repositório ficam autocontidos, sem seção ou etapa que cite o brain.

### Para o curador

- Pode criar o hub `10 Projects/BoletimDiario.md` a partir das duas capturas.
- O hub deve registrar que, neste projeto, os itens 3 e 4 da verificação da `development-roadmap` (hook no repositório e `CLAUDE.md` enxuto) não se aplicam, e por quê.
- O hub deve ficar abaixo de cerca de 8.000 caracteres, porque o hook o injeta inteiro.

## Contexto

Sessão do Claude Code iniciada no repositório BoletimDiario em 2026-11-19, como agente externo do vault.

## Origem

- Repositório `C:\Users\Caio\Desktop\repos\BoletimDiario`, commit `cf653a1`. Nenhum arquivo do repositório foi alterado.
- Arquivos da máquina: `C:\Users\Caio\.claude\hooks\boletim_confidencial.py`, `C:\Users\Caio\.claude\settings.json` e `C:\Users\Caio\.claude\CLAUDE.md`.

## Por que registrar

- Pedido do usuário.
- Esta máquina não reconstrói esses hooks pelo procedimento de `99 System/AI/setup.md`: numa máquina nova, o registro do projeto e as proteções precisam ser refeitos a partir desta captura.

## Limitações e incertezas

- O script do hook existe só em `~/.claude/hooks/` desta máquina e não foi copiado para o vault. Mover o script para dentro do vault seria uma decisão estrutural do usuário ou do curador.
- O bloqueio é heurístico: um comando de shell que grave texto por um mecanismo não previsto pode passar. O exame do diff no `git commit` e no `git push` funciona como última barreira.
- Codex e outras ferramentas fora do Claude Code não são cobertos. O histórico do repositório mostra branches `codex/*`.
- A skill `development-roadmap` não conhece a exceção deste projeto. Se for executada no repositório, ela pode propor o registro padrão; nesse caso, a regra no `CLAUDE.md` global e o bloqueio a impedem. Uma opção de "registro sem artefatos no repositório" na própria skill fica como sugestão ao usuário, ainda não decidida.

## Possíveis conexões

- Skill `development-roadmap` (registro de projetos no brain, `references/brain.md`).
