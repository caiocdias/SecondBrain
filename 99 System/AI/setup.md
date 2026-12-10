# Configuração de máquina

Para configurar o ChatGPT desktop em modo Codex, a CLI ou a extensão do Codex, consulte [[99 System/AI/setup-codex]].

Documento principal sobre como preparar um computador (Linux, macOS ou Windows, com ou sem WSL) para usar este vault com o Claude Code. Executado por uma sessão curadora quando o usuário pede ("configure esta máquina", `/configurar-maquina`) ou aceita a proposta feita ao detectar uma máquina não configurada. Ponto de entrada: [[AGENTS]].

## O que fica onde

| Onde | O quê |
|---|---|
| Vault (Git) | Contrato e protocolos; o marketplace local `99 System/Plugins/` com os plugins `dev` (desenvolvimento) e `brain` (Second Brain), carregados direto do vault; registro dos plugins de outros marketplaces em `99 System/Plugins/plugins.txt`; skills de projeto do vault em `.claude/skills/`; configuração do Obsidian. |
| Máquina, fora do Git | Por ambiente (Windows e WSL de cada computador): bloco *Second Brain* em `~/.claude/CLAUDE.md`; leitura do vault e regra contra `git push` em `~/.claude/settings.json`; o marketplace e os plugins instalados (`~/.claude/plugins/`); o link legado `~/.claude/skills/development-roadmap`. Reconstruídos por este procedimento. |
| Repositórios de projeto | O conhecimento técnico do projeto, em `docs/` (ver [[99 System/AI/processing]], "Projetos com repositório"). Repositórios ainda não migrados têm em `.claude/settings.json` o hook antigo que chama `load-brain.py` pelo link legado. |
| Conta do usuário | Skills e plugins sincronizados do claude.ai (`~/.claude/skills/synced/` e `~/.claude/plugins/synced/`, voltam após o login); memória automática do Claude Code. Não fazem parte do vault. |

**Plugins carregam no lugar.** Editar um arquivo em `99 System/Plugins/` vale na próxima sessão (ou com `/reload-plugins`), sem reinstalar nem mudar versão.

**Sincronizar as máquinas é sincronizar o vault,** e o plugin `brain` faz isso sozinho (decisão do usuário de 2026-12-03):

- `git pull` no início de cada sessão;
- commit e push de tudo o que mudou no vault no fim da sessão;
- conflito ou falha de rede não mexem em nada e viram aviso (`VAULT: …`) na sessão seguinte.

`~/.claude` significa `$CLAUDE_CONFIG_DIR`, se definida; senão `~/.claude` no Linux, no macOS e no WSL, e `%USERPROFILE%\.claude` no Windows.

**Cada ambiente em que o Claude Code roda (Windows e WSL do mesmo computador) tem o seu `~/.claude` e é configurado separadamente.** O vault é um só por computador, no Windows, e o WSL o enxerga em `/mnt/c/...`.

## Pré-requisitos

- Claude Code instalado, com login na conta do usuário.
- Vault clonado em qualquer pasta (sugestão: `%USERPROFILE%\SecondBrain`).
- `git` autenticado para fazer push no remoto do vault, nos dois ambientes: no Windows, o Git Credential Manager; no WSL, `gh auth setup-git` ou o helper do Windows. Sem isso, a sincronização do fim da sessão avisa que o push falhou.
- Python 3 no PATH como `python3`, usado pelos hooks dos plugins. No Windows, os hooks rodam no Git Bash.
- Obsidian é opcional.

## Detecção

O ambiente está configurado quando:

1. `~/.claude/CLAUDE.md` contém o bloco entre `<!-- second-brain:begin -->` e `<!-- second-brain:end -->`, com o caminho atual do vault.
2. `~/.claude/settings.json` atende a três condições:
   - tem o vault em `permissions.additionalDirectories`;
   - tem `Bash(git push:*)` em `permissions.deny`;
   - não tem hooks que chamem `sync-skills` nem `~/.claude/hooks/boletim_confidencial.py`.
3. `claude plugin marketplace list` mostra o marketplace `caio` apontando para `<VAULT>/99 System/Plugins`, e `claude plugin list` mostra `dev@caio` e `brain@caio` habilitados.
4. Cada plugin de `99 System/Plugins/plugins.txt` aparece em `claude plugin list`.
5. Não existem `~/.claude/skills/second-brain` nem `~/.claude/agents/second-brain-souls`, que são do formato antigo.
6. Enquanto houver repositório não migrado, `~/.claude/skills/development-roadmap` é link para `<VAULT>/99 System/Skills/development-roadmap`.
7. `python3 --version` responde.

Se algum item faltar ou apontar para outro caminho (vault movido), a sessão curadora informa o usuário e executa o procedimento depois da confirmação.

## Procedimento

Repita para cada ambiente. Para o WSL, há duas formas: rodar os comandos com `wsl.exe -d <distro> -- bash -lc '...'` a partir da sessão do Windows, ou numa sessão do Claude Code aberta no próprio WSL. Lá, `<VAULT>` é o caminho `/mnt/c/...`.

No PowerShell 5.1, aspas duplas dentro do `bash -lc '...'` se perdem ao passar para o `wsl.exe`: escape o espaço com barra invertida (`/mnt/c/Users/<usuário>/SecondBrain/99\ System/Plugins`). No Git Bash, prefixe o comando com `MSYS_NO_PATHCONV=1`, para o caminho `/mnt/c/...` não ser convertido.

### 1. Identificar o ambiente

- Sistema operacional e, no Windows, as distribuições WSL em que o Claude Code está instalado (`wsl.exe -l -q` e `claude --version` dentro de cada uma).
- Caminho absoluto do vault (`<VAULT>`): a raiz da sessão curadora; no WSL, o mesmo caminho em `/mnt/c/...`.

### 2. Bloco global em `~/.claude/CLAUDE.md`

Criar o arquivo se não existir. Se o bloco já existir, substituir apenas o trecho entre os marcadores; senão, acrescentá-lo ao final. Preservar todo o resto do arquivo.

```markdown
<!-- second-brain:begin -->
## Second Brain

Meu Second Brain pessoal é um vault Obsidian em Markdown em `<VAULT>`. Guarda conhecimento pessoal, fontes, projetos e metodologias de qualquer área da vida. O conhecimento técnico de cada software vive no repositório dele (`docs/`), não no vault.

- Quando eu falar em "meu brain", "Second Brain", salvar, registrar ou capturar algo, consultar meu conhecimento ou usar minha metodologia, use a skill `brain:second-brain`.
- Em sessões iniciadas fora do vault você é agente externo: pode ler notas pertinentes e só cria capturas novas em `<VAULT>/00 Inbox/`. Não processa a Inbox nem altera notas existentes. Contrato: `<VAULT>/AGENTS.md` e `<VAULT>/99 System/AI/external-agents.md`.
- Minhas skills, hooks e agentes vivem nos plugins `dev` e `brain` do marketplace local `<VAULT>/99 System/Plugins/`; crie ou altere skills ali. Plugins de outros marketplaces ficam registrados em `<VAULT>/99 System/Plugins/plugins.txt`.
- Configuração desta máquina: `<VAULT>/99 System/AI/setup.md`.
<!-- second-brain:end -->
```

### 3. `~/.claude/settings.json`

Ler o arquivo (ou partir de `{}`) e mesclar, sem remover nada além do indicado:

- **`permissions.additionalDirectories`:** acrescentar `<VAULT>`, se ausente.
- **`permissions.deny`:** acrescentar `Bash(git push:*)` e, no Windows, `PowerShell(git push:*)`. O push dos repositórios fica com o usuário; o do vault é feito pelo hook do plugin `brain`, que não passa pelas permissões do modelo.
- **Hooks antigos:** remover as entradas que executam `sync-skills.sh`/`sync-skills.ps1` ou `~/.claude/hooks/boletim_confidencial.py`. O plugin `brain` traz o hook de confidencialidade do BoletimDiario e a sincronização do vault. Depois, apagar o arquivo `~/.claude/hooks/boletim_confidencial.py`.

Validar o JSON depois de editar (`python3 -m json.tool ~/.claude/settings.json` ou `Get-Content $HOME\.claude\settings.json -Raw | ConvertFrom-Json`). Um `settings.json` inválido desativa todas as configurações do arquivo.

### 4. Marketplace e plugins do vault

```bash
claude plugin marketplace add "<VAULT>/99 System/Plugins"
claude plugin install dev@caio
claude plugin install brain@caio
```

Se o marketplace `caio` já estiver registrado com outro caminho (vault movido), rodar `claude plugin marketplace remove caio` e adicionar de novo.

### 5. Plugins de outros marketplaces

Ler `99 System/Plugins/plugins.txt`, ignorando linhas com `#`. Cada linha tem `<plugin>@<marketplace> <origem do marketplace>`. Comparar com `claude plugin list --json` e `claude plugin marketplace list` e, para cada plugin que falte:

1. Se o marketplace não estiver configurado: `claude plugin marketplace add <origem>`.
2. `claude plugin install <plugin>@<marketplace>` (escopo de usuário, o padrão).

**Confirmações:** se a instalação pedir confirmação de um comando declarado pelo marketplace ou opções de configuração (`--config`), mostrar ao usuário e só prosseguir com a resposta dele. Nunca passar `-y` por conta própria.

**Falhas e registro:** falha em um plugin não interrompe os demais. Plugin novo instalado pelo usuário entra em `plugins.txt` à mão.

### 6. Links do formato antigo

- **Remover** `~/.claude/skills/second-brain` e `~/.claude/agents/second-brain-souls`, se forem links para o vault: a skill e as souls saíram de lá. Se o link apontar para outro lugar, ou se houver um diretório real com esse nome, informar o usuário e não mexer.
- **Manter o link legado** enquanto houver repositório não migrado: `~/.claude/skills/development-roadmap` precisa ser link para `<VAULT>/99 System/Skills/development-roadmap` (junction no Windows, com `New-Item -ItemType Junction`; symlink no WSL).
  - Ele só guarda `scripts/load-brain.py`, chamado pelo hook antigo dos repositórios e pelo hook de confidencialidade.
  - Depois que o último repositório migrar, apague o link e a pasta.

### 7. Verificar

- `claude plugin list` mostra `dev@caio` e `brain@caio` habilitados e os plugins de `plugins.txt`.
- Em outro diretório, `claude -p --model haiku "liste as skills disponíveis que começam com dev: ou brain:"` cita `dev:etapa`, `dev:roadmap` e `brain:second-brain`.
  - `brain:migrar-projeto` não aparece nessa listagem porque tem `disable-model-invocation: true` e só é chamada pelo usuário com `/brain:migrar-projeto`. A presença dela se confere em `claude plugin list`, com `brain@caio` habilitado.
- `python3 -I "<VAULT>/99 System/Plugins/brain/scripts/sincroniza_vault.py" inicio` sai sem erro (sem saída quando está tudo sincronizado).
- Se `git config user.name` ou `user.email` estiverem vazios, informar o usuário; não configurar a identidade sem pedido.

### 8. Relatar

Informar, por ambiente:

- o que foi criado ou alterado;
- quais plugins foram instalados ou falharam;
- que hooks e plugins valem a partir da próxima sessão;
- o que fica com o usuário: autenticação do git para o push do vault e, opcionalmente, o Obsidian.

## Vault movido ou máquina desativada

- **Vault movido:** repetir o procedimento, que troca os caminhos (marketplace, bloco do `CLAUDE.md`, `additionalDirectories`, link legado).
- **Desativar:** remover o bloco do `CLAUDE.md`, as entradas de `settings.json`, os plugins `dev@caio` e `brain@caio`, o marketplace `caio` e o link legado.

## Limites

- Alterar apenas os itens descritos aqui. Não mexer em outras configurações, outros agentes ou `synced/`, e não instalar plugins que não estejam em `plugins.txt`.
- Nunca registrar credenciais no vault nem nos arquivos de configuração.
- Este procedimento não faz push. O push automático do vault é do hook do plugin `brain`.
