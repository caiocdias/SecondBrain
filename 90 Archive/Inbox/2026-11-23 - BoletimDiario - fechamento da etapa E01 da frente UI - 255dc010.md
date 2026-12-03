---
type: capture
status: archived
created: 2026-11-23
capture_id: 255dc010-b0bb-4451-8c30-0f0944bc5cbf
---

# BoletimDiario - fechamento da etapa E01 da frente UI

Sequência da captura [[2026-11-23 - BoletimDiario - fechamento da etapa E09 da frente Base - 5faedae8]] (capture_id 5faedae8-7577-4038-aa3e-52d010c71a2c), que apontava a frente UI (`docs/roadmap-ramos-2-ui.md`) como próximo passo. Esta é a primeira etapa dessa frente.

## Conteúdo capturado

Relato do orquestrador da sessão (não reverifiquei no repositório): em 2026-11-23 a etapa E01 da frente UI foi concluída na branch `roadmap/ramos-2-ui`, commits `9e9cbd1..e649074`. Ainda não está integrada na main; o lote continua.

### O que mudou

- A Web (Blazor WebAssembly) adotou Microsoft Fluent UI Blazor 5.1.0; os pacotes ASP.NET da Web foram para 10.0.15.
- Shell com navegação lateral recolhível por papel e ramo, montada por `MenuNavegacao`: Cadastros e Administração vêm das roles do token; Manutenção depende do perfil de `acesso/me`.
- Seletor de ramo só de navegação, em memória, sem nenhuma requisição à API (DEC-SEG-010).
- Tema claro e escuro: `#006B47` como destaque e fundo interativo; `#009966` só como marca.
- Componentes de padrão: `FiltroRecolhivel`, `GradeDados`, `EstadoConteudo`, `Formatacao` (com `NumberFormatInfo` próprio, sem ICU `pt-BR`), `ConfirmacaoService` e `ResultadoService` (mostra os toasts).
- Cliente HTTP tipado: `ClienteApiBase`, `SubmissaoIdempotente` e `MapeadorProblemDetails`.
- Piloto Centros de trabalho e catálogo `docs/ui-componentes.md`.

### Decisões e aprendizados para o futuro

- **Fluent x nativo (decisão):** o Fluent entra como tema, tokens, serviços e controles de formulário. Navegação e contêineres são nativos, nos padrões WAI-ARIA, porque na 5.1.0 o `FluentNav` tira os links do Tab e o `FluentLayoutHamburger` não tem `aria-expanded`.
- **`FluentTextInput` 5.1.0:** não liga ajuda e erro ao `input`, porque o shadow DOM barra o `aria-describedby`. A exceção é usar `InputText` nativo.
- **`fluent-button`:** expõe o papel por `ElementInternals`, que o Axe e o `GetByRole` do Playwright não leem. A prova é feita pela árvore de acessibilidade do Chromium.
- **Rolagem:** o `default-fuib.css` põe `overflow: hidden` no `body` e impede a rolagem. A correção é uma regra `html body` no `app.css`.
- **CSP:** o `lib.module.js` carrega `sortablejs` e `imask` do unpkg, e a CSP bloqueia os dois. `FluentSortableList` e máscaras ficam proibidos.
- **Overlay global do Fluent:** prendia o Tab e foi desligado.
- **Charset:** `ReadAsStringAsync` lança exceção com `charset` inválido; a leitura passou a ser em bytes e UTF-8.
- **Falso sucesso:** resposta 2xx que não desserializa vira falha, para que o `index.html` de fallback do SWA não vire sucesso.
- **Gate local:** continua com falha intermitente de conexão SQL sob carga, em `SqlServerMigrationUpgradeTests` (mesmo risco do timeout 258 registrado na captura da E09).

### Processo e gate

- A revisão de arquitetura bloqueou o plano duas vezes antes de aprovar.
- O testador de etapa achou dois defeitos reais (charset e rolagem).
- A revisão final pediu 5 correções, todas resolvidas.
- Gate final: 1671 testes e cobertura de 89,09%.
- Por instrução do usuário, a revisão humana da E01 foi substituída pela decisão do orquestrador pela opção recomendada.

### Pendente para o usuário

Decisões (a) a (m) do handoff da etapa, entre elas: a versão 5.1.0 do Fluent, Fluent x nativo e a exclusão de cobertura dos parciais `*.g.cs` escritos à mão. O texto completo de cada uma está no handoff do repositório, que não li.

## Contexto

Fechamento da etapa E01 do roadmap `ramos-2-ui` no repositório corporativo BoletimDiario. Lembrete: nada no repositório pode citar o brain; esta captura existe só no vault.

## Origem

Projeto BoletimDiario, worktree `C:\Users\Caio\Desktop\repos\BoletimDiario\.worktrees\ramos-2-ui`, branch `roadmap/ramos-2-ui`, commits `9e9cbd1..e649074` (último: `e649074 docs: concluir a E01 da frente UI`), data 2026-11-23. Roadmap `docs/roadmap-ramos-2-ui.md`. Fonte: pedido e relato do orquestrador da sessão.

## Por que registrar

Preservar a decisão Fluent x nativo, as limitações do Fluent UI Blazor 5.1.0 (acessibilidade, CSP, rolagem) e as proibições de componentes para as próximas etapas da frente UI.

## Limitações e incertezas

- Não consultei o repositório, o roadmap, o handoff nem os commits; tudo vem do relato do orquestrador.
- As decisões (a) a (m) estão pendentes e não foram aceitas pelo usuário; a E01 seguiu a opção recomendada.
- Não integrada na main; hashes dependem do repositório local.

## Possíveis conexões

Captura anterior da sequência: [[2026-11-23 - BoletimDiario - fechamento da etapa E09 da frente Base - 5faedae8]]. Outras capturas pendentes do projeto: fechamento do lote E05 a E08 (45d78cbc), panorama do repositório (743c0ef7), decisão de arquitetura dos ramos Manutenção e Obras (637644d8), registro no brain - índice e decisões (83135f4d). Sem nota de projeto em `10 Projects/`. Temas sem nota: Fluent UI Blazor 5.1.0, acessibilidade WAI-ARIA em Blazor, CSP e dependências de CDN.
