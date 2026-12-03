---
type: capture
status: archived
created: 2026-11-27
capture_id: c8b5e2e8-8a4d-4b00-a492-49786ed4d530
---

# BoletimDiario - fechamento da etapa E04 da frente UI

Sequência da captura [[2026-11-26 - BoletimDiario - fechamento da etapa E03 da frente UI - 55039965]] (capture_id 55039965-fab3-44c3-a891-8ce4ae2ea78f), que fechou a E03 (recursos operacionais). Esta é a quarta etapa da frente UI (`docs/roadmap-ramos-2-ui.md`).

## Conteúdo capturado

Relato do orquestrador da sessão (não reverifiquei no repositório): em 2026-11-27 a etapa E04 da frente UI, migração de Serviços programados, foi concluída na branch `roadmap/ramos-2-ui`, commits `71bbb2f..b8795c6`. Ainda não está integrada na main. O lote continua com a E05, a última do limite de 5 etapas.

### O que mudou

- A página passou de 1.206 para cerca de 200 linhas.
- O `ServicosProgramadosClient` concentra todas as rotas.
- O inventário numerado de comportamento foi transformado em testes.
- Filtros e lista viraram componentes próprios.
- `FormularioProgramacao` e `ManobrasProgramadas` também viraram componentes, com classes de estado.
- A `Idempotency-Key` continua a mesma entre falha de rede, retentativa e reenvio confirmado.
- Os dois diálogos passaram de `<dialog>` nativo para o serviço de diálogo do Fluent, com conteúdo próprio: o aviso de duplicidade D02 e a justificativa de não execução.

### Aprendizados e decisões

- **Título de diálogo:** o `Header.Title` dos diálogos do Fluent 5.1.0 renderiza HTML. O título passou a usar `TitleTemplate` codificado.
- **Nome do `alertdialog`:** o serviço de diálogo ignora os atributos das opções; o nome é dado por JS, com `setAttribute`.
- **Data e hora:** `FluentDatePicker` e `FluentTimePicker` não ligam o erro ao campo, e o `TimePicker` falhou no teclado. Datas e horas ficaram com controle nativo.
- **Axe e botão inativo:** o Axe não lê o `disabled` de `fluent-button` (`ElementInternals`) e acusa contraste no botão inativo. O WCAG isenta componente inativo.
- **Corrida do Escape:** fechar o diálogo durante o envio, ou logo depois da resposta, perdia o resultado. A página passou a seguir o resultado do envio. O testador de etapa reproduziu o caso tardio de forma determinística.
- **Severidade `Info`:** criada para desfechos que não são sucesso nem erro.
- **Lição de gate:** o gate pegou testes de filtro desatualizados que os recortes das fatias não rodavam. Incluir `FiltrosWeb` nos recortes.

### Ocorrências de permissão

O classificador de permissões negou duas edições de teste: um filtro de exceção do Axe e um script que mudava asserções para remover o último alerta CSS legado da página. O orquestrador não repassou essas edições a outro agente. O alerta ficou como resíduo para a E07 e vai ao usuário.

### Processo e gate

- Gate verde com 2119 testes e 91,34% de cobertura.
- A revisão final pediu a prova dos diálogos sob a CSP de produção e a correção do catálogo, que prometia reaproveitamento por Obras além do que o código permite. As duas foram feitas.

## Contexto

Fechamento da etapa E04 do roadmap `ramos-2-ui` no repositório corporativo BoletimDiario. Lembrete: nada no repositório pode citar o brain; esta captura existe só no vault.

## Origem

Projeto BoletimDiario, worktree `C:\Users\Caio\Desktop\repos\BoletimDiario\.worktrees\ramos-2-ui`, branch `roadmap/ramos-2-ui`, commits `71bbb2f..b8795c6` (último: `b8795c6 docs: concluir a E04 da frente UI`), conclusão em 2026-11-27. Roadmap `docs/roadmap-ramos-2-ui.md`. Fonte: pedido e relato do orquestrador da sessão.

## Por que registrar

Preservar as peculiaridades do Fluent UI Blazor 5.1.0 (diálogos, pickers, Axe com `ElementInternals`), a correção da corrida do Escape, a severidade `Info` e a lição dos recortes de teste, como continuação da E03.

## Limitações e incertezas

- Não consultei o repositório, o roadmap, o handoff nem os commits; tudo vem do relato do orquestrador.
- Não integrada na main; hashes dependem do repositório local.
- Os números (1.206 para cerca de 200 linhas, 2119 testes, 91,34%) são do relato, sem verificação.

## Possíveis conexões

Captura anterior da sequência: [[2026-11-26 - BoletimDiario - fechamento da etapa E03 da frente UI - 55039965]]; antes dela, [[2026-11-24 - BoletimDiario - fechamento da etapa E02 da frente UI - 86e4bb31]] e [[2026-11-23 - BoletimDiario - fechamento da etapa E01 da frente UI - 255dc010]]. Sem nota de projeto em `10 Projects/`. Temas sem nota: Fluent UI Blazor 5.1.0 (diálogos, pickers, acessibilidade), corrida de Escape em diálogos, WCAG e componentes inativos.
