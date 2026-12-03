---
name: migrar-projeto
description: Leva o conhecimento técnico de um projeto do Second Brain para o próprio repositório (docs/ARCHITECTURE.md, docs/modules/, docs/adr/), reescreve o CLAUDE.md como índice curto, cria as regras por caminho e o .claude/verificacao.json, e tira o hook do brain do repositório. Use numa sessão do repositório quando o usuário pedir para migrar o projeto para o repositório, tirar o projeto do brain ou "/brain:migrar-projeto".
disable-model-invocation: true
---

# Migrar o conhecimento de um projeto para o repositório

O conhecimento técnico de um projeto com repositório passa a viver no repositório, versionado com o código. O vault fica com o conhecimento pessoal e entre projetos. Esta sessão é agente externo do vault: lê notas e só cria uma captura nova em `00 Inbox/`; nunca edita nem apaga notas do vault.

Vault: `${CLAUDE_PLUGIN_ROOT}/../../..` (o plugin vive em `99 System/Plugins/brain/` do vault). Leia `AGENTS.md` e `99 System/AI/external-agents.md` de lá antes de escrever a captura.

## 0. Confidencialidade

Se algum ancestral do diretório tem `BoletimDiario.sln`, o repositório é confidencial: nenhum arquivo, commit, branch ou mensagem dele pode citar, mencionar ou insinuar o Second Brain, o vault, a Inbox ou capturas. Os docs gerados descrevem o sistema como se tivessem sido escritos do zero. O hook do plugin barra escrita que cite o brain; se barrar, reescreva sem a menção e nunca o contorne.

## 1. Levantar o que existe

- Nome do projeto: o do hub em `10 Projects/` do vault (`type: project`), ou o que aparece nos `aliases` dele, ou o que o `CLAUDE.md` atual cita.
- Fontes no vault: o hub `10 Projects/<Projeto>.md`, as notas `20 Knowledge/<Projeto> - *.md` e as capturas pendentes `00 Inbox/* - <Projeto> - *` (mais novas que as notas; prevalecem em conflito).
- No repositório: `CLAUDE.md`, `AGENTS.md`, `.claude/settings.json`, `docs/` (ADRs, specs, roadmaps que já existem) e a estrutura de módulos do código.

## 2. Gerar a documentação

Tudo conferido contra o código atual: o que a nota diz e o código desmente fica de fora ou é corrigido. Nada de colar a nota inteira.

- `docs/ARCHITECTURE.md`: o sistema em 1 página — módulos e fronteiras, fluxos principais, onde ficam testes, build e ambiente.
- `docs/modules/<modulo>.md`, um por módulo com conhecimento que o código não mostra: regras de negócio, porquês, armadilhas, invariantes, integrações. Aponte `arquivo:linha` em vez de colar código. Módulo sem nada além do que o código diz não ganha doc.
- `docs/adr/NNNN-<titulo>.md`: uma decisão por arquivo (contexto, decisão, consequências, status). Não duplique ADR que já existe no repositório; decisão superada vira ADR novo com `Substitui: NNNN`.
- Estado de roadmap e handoffs continuam nos roadmaps; não vão para `docs/modules/`.

## 3. CLAUDE.md, regras e verificação

- Reescreva o `CLAUDE.md` pelo `references/modelo-claude-md.md` (até 100 linhas). Preserve o que o arquivo atual tem de específico e ainda verdadeiro (comandos, armadilhas, regras de git do usuário).
- `.claude/rules/<modulo>.md`, só para módulos com convenção que o agente erra sem saber:

  ```markdown
  ---
  paths:
    - "src/<modulo>/**"
  ---
  3 a 10 linhas de regras duras do módulo. Detalhes: docs/modules/<modulo>.md.
  ```

- `.claude/verificacao.json` com os comandos que o `CLAUDE.md` atual chama de "verificação rápida" e "gate do projeto":

  ```json
  {"rapida": "<cmd>", "gate": "<cmd>", "timeout_s": 600, "filtrar": ["<prefixos de outros comandos de build e teste com saída longa>"]}
  ```

- No `.claude/settings.json`, remova as entradas de hook que chamam `load-brain.py` (e só elas). Valide o JSON depois.

## 4. Validar e commitar

- Rode `check_roadmap.py` do plugin dev em cada roadmap do repositório e o gate do projeto: precisa estar verde.
- Mostre ao usuário o resumo do diff (arquivos criados, o `CLAUDE.md` novo e o que saiu do `settings.json`) e só commite depois do ok dele, na branch principal, em um commit (`docs: move project knowledge into the repository`). Nunca faça push.

## 5. Captura no vault

Crie uma captura nova em `00 Inbox/` do vault, seguindo `99 System/AI/ingestion.md` e `schemas.md`, com o título `<Projeto> - migração para o repositório`. Ela lista:

- o commit e os arquivos criados no repositório;
- cada nota de `20 Knowledge/` e cada captura de `00 Inbox/` do projeto que o repositório agora substitui, para a curadoria mover para `90 Archive/`;
- o que ficou de fora por ser pessoal ou valer para outros projetos (aprendizados), que continua no vault;
- que o hub `10 Projects/<Projeto>.md` deve virar uma nota curta (o que é, estado em uma linha, onde está o repositório, aprendizados pessoais).

## Resposta final

Diga o que foi criado no repositório, o commit (ou que espera o ok), o caminho da captura no vault e que o arquivamento das notas acontece na próxima curadoria.
