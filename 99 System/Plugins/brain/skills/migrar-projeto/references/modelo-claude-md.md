# Modelo do CLAUDE.md de um repositório

Até 100 linhas. Só o que o agente não descobre lendo o código: comandos, armadilhas e onde está cada conhecimento. Arquitetura, módulos e decisões ficam em `docs/`; o `CLAUDE.md` aponta para eles e diz quando ler cada um. Regras que precisam valer sempre vão para hooks, permissões ou `.claude/rules/`, não para cá.

```markdown
# <Projeto>

<O que é, em 2–3 linhas. Idioma da documentação e do código.>

## Comandos

| Para | Comando |
|---|---|
| Build | `<cmd>` |
| Teste de um arquivo ou classe | `<cmd com o filtro como parâmetro>` |
| Verificação rápida | `<cmd>` (testes do que a tarefa toca, compilação e lint; também em `.claude/verificacao.json`) |
| Gate do projeto | `<cmd>` (precisa estar verde antes de integrar) |
| Lint | `<cmd>` |
| Subir o ambiente | `<cmd>` |

## Armadilhas

- <Só o que já causou erro mais de uma vez e o código não deixa claro. Uma linha cada.>

## Onde está cada coisa (leia quando…)

- Visão geral, módulos e fronteiras → `docs/ARCHITECTURE.md` (antes de criar módulo ou mexer em fronteira).
- Mexeu em `<pasta do módulo>/` → `docs/modules/<modulo>.md`.
- Antes de mudar fronteira de módulo, contrato público, banco ou dependência → `docs/adr/` (decisões em vigor; decisão nova vira ADR novo).
- Roadmaps e estado das etapas → `docs/roadmaps/` (execute com `/dev:etapa <roadmap>`).

## Git

- Trabalho em branch; commit e push só a pedido do usuário.
```
