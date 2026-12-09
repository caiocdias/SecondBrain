# Configuração de máquina para Codex

Use este procedimento em cada ambiente onde o Codex executa localmente. O ChatGPT desktop em modo Codex, a CLI e a extensão usam as skills pessoais locais. O Windows e cada distribuição WSL têm instalações separadas. Chats comuns do ChatGPT e execução hospedada têm acesso distinto ao sistema de arquivos. [Skills do Codex](https://learn.chatgpt.com/docs/build-skills)

## Instalar e sincronizar

Pré-requisitos: o vault clonado, Python 3.10 ou posterior e o Codex instalado e autenticado nesse ambiente. Para os fluxos de engenharia, use também o Git e as ferramentas do projeto.

Na raiz do clone, rode:

```text
python "99 System/Plugins/codex/setup.py"
```

Use `python3` no macOS, Linux e WSL, ou `py -3` no Windows, se esse for o comando Python disponível. O instalador localiza o clone pelo próprio caminho. Abra um novo chat do Codex depois de executar. Se o seletor ainda mostrar o estado anterior, reinicie o cliente.

- `$CODEX_HOME/skills/` (por padrão `~/.codex/skills/`) recebe as skills versionadas em `99 System/Plugins/codex/skills/` com os caminhos deste clone. Edite as fontes versionadas. Depois de atualizar ou mover o clone, repita o mesmo comando para sincronizar as cópias e os caminhos. Use um clone ativo por ambiente.
- `$CODEX_HOME/AGENTS.md` (por padrão `~/.codex/AGENTS.md`) recebe um bloco curto. As instruções já existentes continuam no arquivo. Um `AGENTS.override.md` ativo tem precedência e o instalador avisa quando o encontra. [Instruções com AGENTS.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md)
- O perfil `second-brain-economia.config.toml` fica em `$CODEX_HOME`. É selecionado por sessão. O instalador preserva o `config.toml`, credenciais, plugins, permissões e a configuração do Claude. Arquivos com o mesmo nome que pertencem a outra instalação geram erro antes das alterações.

Acrescente `--check` ao comando para verificar arquivos ausentes ou desatualizados. O código de saída é `0` quando estão atuais, `1` quando precisam de sincronização e `2` em caso de colisão ou erro. O instalador roda sem rede e sem chamada a modelo. No cliente, confira o seletor digitando `$`.

## Usar

| Skill | Quando usar |
|---|---|
| `$roadmap` | Projetar uma mudança em várias entregas, explicitar decisões de arquitetura e critérios verificáveis, ou reconciliar um roadmap com o código. |
| `$etapa docs/roadmap-exemplo.md` | Implementar a etapa elegível com teste focado, gate do projeto, revisão proporcional ao risco e handoff no roadmap. |
| `$second-brain` | Consultar conhecimento e metodologias ou registrar uma nova captura. |
| `$processar-inbox` | Integrar capturas num chat iniciado no vault. |
| `$migrar-projeto` | Levar conhecimento técnico para a documentação e as instruções do repositório do projeto. |
| `$configurar-codex` | Orientar instalação ou diagnóstico a partir de um chat no vault. |

Roadmaps atuais continuam válidos. No Codex, passe o mesmo arquivo para `$etapa`. As duas skills de engenharia reutilizam o template, o validador de estrutura, o seletor de trechos e a auditoria de testes de `dev`. A etapa respeita os comandos e as regras de integração do projeto, verifica uma entrega por vez e deixa evidência para retomar em outro chat. Para a revisão independente, use a revisão nativa do Codex ou a revisão da equipe quando o risco ou o repositório exigirem. [Planejamento e revisão no Codex](https://learn.chatgpt.com/guides/best-practices)

Abra o vault como projeto local para curadoria. Em outro projeto, valem o papel externo definido em [[99 System/AI/external-agents]] e as permissões do Codex. Se uma captura externa exigir acesso adicional, use uma concessão por sessão (na CLI, `--add-dir` com o caminho absoluto de `00 Inbox/`; a leitura do restante depende do ambiente). A sincronização dos arquivos do Codex usa o Git do vault e a reexecução do instalador. O Codex não recebe hooks de sessão nem permissões globais de escrita.

## Usar menos contexto e raciocínio

- Na CLI, abra tarefas pontuais com `codex --profile second-brain-economia`. O perfil seleciona esforço `low` e mantém o modelo escolhido no ambiente. No desktop, escolha esforço baixo no seletor do chat quando o modelo oferecer essa opção. Use o esforço padrão ou maior para decisões de arquitetura, depuração difícil e mudanças críticas. [Perfis de configuração](https://learn.chatgpt.com/docs/config-file/config-reference)
- Para uma etapa, forneça o caminho do roadmap e, se necessário, o ID. O seletor lê o cabeçalho, índice, etapa e handoffs diretos. Abra os ADRs e trechos de código pertinentes. Em projetos próprios, mantenha `AGENTS.md` como índice curto com os comandos reais.
- Guarde logs completos de build e teste fora do repositório, trazendo apenas o erro relevante e o fim do log para o chat. Use um handoff curto entre entregas e inicie outro chat na próxima etapa. Para um chat longo que precisa continuar, use a compactação automática ou `/compact` na CLI. [Comandos do Codex](https://learn.chatgpt.com/docs/developer-commands?surface=cli)

Esses hábitos reduzem o contexto processado e o esforço em tarefas simples. O consumo da cota depende do modelo, do tamanho e da complexidade da tarefa e dos limites da conta. [Limites e uso do Codex](https://help.openai.com/en/articles/11369540-using-codex-with-your-chatgpt-plan)
