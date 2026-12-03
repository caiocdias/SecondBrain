---
type: project
created: 2026-11-27
sources:
  - "[[2026-11-19 - BoletimDiario - registro no brain - índice e decisões - 83135f4d]]"
  - "[[2026-11-19 - BoletimDiario - panorama do repositório e regra de não citar o brain - 743c0ef7]]"
---
# BoletimDiario

## Objetivo

Sistema web corporativo para cadastrar a estrutura operacional das contratadas, programar serviços de distribuição elétrica, registrar a execução e consultar a produção diária consolidada (o boletim). .NET 10, Azure SQL, Blazor WASM e Azure Container Apps.

Repositório local: `C:\Users\Caio\Desktop\repos\BoletimDiario` (worktrees em `.worktrees/`). Docs principais: `docs/especificacao-funcional.md`, `docs/arquitetura-proposta.md`, `docs/registro-decisoes.md` (DEC-FUN, DEC-SEG, DEC-TEC, PEN-FUN), `docs/identidade-autorizacao.md` e os roadmaps `docs/roadmap-ramos-1-base.md` a `docs/roadmap-ramos-4-obras.md`.

## Confidencialidade

**Nada no repositório pode citar, mencionar ou insinuar o brain**, nem descrever essa regra (decisão do usuário, 2026-11-19). Por isso os itens 3 e 4 da verificação da `development-roadmap` (hook no `.claude/settings.json` do repositório e `CLAUDE.md` enxuto) **não se aplicam**: deixariam vestígios. Este hub chega por hook de usuário (`~/.claude/hooks/boletim_confidencial.py`), que também bloqueia escritas que citem o brain: se bloquear, reescreva sem a menção; nunca o contorne. Roadmaps e handoffs ficam autocontidos. Detalhes e máquina nova: [[BoletimDiario - Confidencialidade e registro no brain]].

## Estado

- Frente Base: **concluída**, E01 a E09 `#concluida` (merges locais `ff3ac64`, `65759f8`, `183721d`, até 2026-11-23). Isolamento por 403 auditado com oráculo 403×404 aceito pelo usuário em 23/11 (por `git`, sem captura).
- Frente UI: E01 a E04 e E06 `#concluida` (Fluent UI Blazor 5.1.0, DEC-TEC-010), merges locais `a348e3b` e `0695e1a` (2026-11-27). E05 bloqueou duas vezes (classificador negou editar testes existentes); E07 depende dela. Por `git`, sem captura: `main` já no remoto (`cd63338`); na ponta de `roadmap/ramos-2-ui` (`98f83fc`) a E05 está `#em-andamento`, 3ª execução interrompida pelo usuário.
- Frentes Manutenção (4 etapas) e Obras (9 etapas; E09 `#bloqueada` por PEN-FUN-022): `#pendente`. Detalhes em [[BoletimDiario - Estado por frente]].
- Git: roadmap na branch `roadmap/<slug>` com worktree em `.worktrees/`; merge local na `main` no fim do lote; push é do usuário. Lote limitado a 5 etapas.

## Notas do projeto

Em `20 Knowledge/`. Leia a nota do tema antes de mexer no código dele.

- [[BoletimDiario - Confidencialidade e registro no brain]]: regra, hooks, termos bloqueados, limites. Antes de escrever no repositório ou reconfigurar a máquina.
- [[BoletimDiario - Panorama do produto, domínio e stack]]: domínio, regras, stack, estrutura, CI/CD (retrato de 2026-11-19).
- [[BoletimDiario - Ramos Manutenção e Obras]]: design de 19/11/2026 (DEC-FUN-051 a 067, DEC-SEG-010, DEC-TEC-008/009). Antes de planejar etapa de qualquer frente.
- [[BoletimDiario - Estado por frente]]: fechamentos de etapa, gates e decisões. Antes de planejar ou retomar etapa.
- [[BoletimDiario - Identidade, autorização e isolamento]]: escopo por contratada e ramo, 403 auditado, sondagem. Antes de mexer em autorização ou criar recurso escopado.
- [[BoletimDiario - Testes, gate e ambiente]]: container Linux, SQL intermitente, E2E, negações do classificador. Antes de planejar etapa ou investigar gate.
- [[BoletimDiario - Web Blazor e Fluent UI]]: padrão da Web, Fluent × nativo, armadilhas do Fluent 5.1.0. Antes de criar ou migrar página.

## Atualização por capturas

Sessões no repositório são agentes externos e não editam estas notas. O fechamento de etapa vai ao brain só por captura em `00 Inbox/` (`BoletimDiario - fechamento da etapa Eyy da frente <Frente>`), nunca pelo repositório. O hook lista as capturas pendentes: leia-as, pois valem sobre estas notas. O curador as integra nas notas de tema e neste Estado.

## Próximos passos

- UI: retomar a E05 da ponta da trilha (não verificados: E2E `CriticalFlows|ShellCsp|FiltrosWeb`, `dotnet format`, `PaginaLegadaLonga_…`); depois a E07. Em migração de página, o testador adapta os testes existentes e a autorização vai no prompt da execução.
- Depois: frente Manutenção (`docs/roadmap-ramos-3-manutencao.md`).
- Etapa futura recomendada: incluir o `SqlException` 258 no retry e aumentar o `Connect Timeout` da fixture (risco de 500 com Azure SQL Serverless).

## Perguntas abertas

- Registro: mover o script do hook para o vault (estrutural) e opção "registro sem artefatos no repositório" na `development-roadmap`, não decididas; Codex não é coberto.
- UI E04: resíduo do último alerta CSS legado (edição de teste negada), para a E07.
- UI E01: decisões (a) a (m) sem confirmação conhecida, salvo versão e fronteira (DEC-TEC-010); entre elas, excluir da cobertura os `*.g.cs` escritos à mão.
- Revisão humana da frente Base pedida pela E09: sem registro de encerramento.
- PEN-FUN-022: listas oficiais de fase e tipo de OS (bloqueia só Obras em produção).

## Proveniência

- 2026-11-27 — [[2026-11-19 - BoletimDiario - panorama do repositório e regra de não citar o brain - 743c0ef7]] (capture_id: 743c0ef7-9b7c-488a-a518-146d695ac5cf): objetivo, repositório e regra de confidencialidade; nota criada a pedido do usuário (captura-índice 83135f4d e decisão do lote).
- 2026-11-27 — [[2026-11-19 - BoletimDiario - registro no brain - índice e decisões - 83135f4d]] (capture_id: 83135f4d-24df-42d5-ab4c-51db5d422cd1): pedido de criação do hub, exceção aos itens 3 e 4 da `development-roadmap`, fluxo por capturas e perguntas abertas.
- 2026-11-27 — [[2026-11-19 - BoletimDiario - decisão de arquitetura ramos Manutenção e Obras - 637644d8]] (capture_id: 637644d8-0a93-46f2-bde3-31beec51a4a2): linha do índice e ordem das frentes.
- 2026-11-27 — [[2026-11-20 - BoletimDiario - fechamento do lote E05 a E08 da frente Base - 45d78cbc]] (capture_id: 45d78cbc-fbef-40a1-b5ec-ebcc8a22a918): Estado da frente Base e Próximos passos.
- 2026-11-27 — [[2026-11-23 - BoletimDiario - fechamento da etapa E09 da frente Base - 5faedae8]] (capture_id: 5faedae8-7577-4038-aa3e-52d010c71a2c): frente Base concluída e retry do 258 (Próximos passos).
- 2026-11-27 — [[2026-11-23 - BoletimDiario - fechamento da etapa E01 da frente UI - 255dc010]] (capture_id: 255dc010-b0bb-4451-8c30-0f0944bc5cbf): Estado da UI E01 e linha do índice da Web.
- 2026-11-27 — [[2026-11-24 - BoletimDiario - fechamento da etapa E02 da frente UI - 86e4bb31]] (capture_id: 86e4bb31-eba0-4dcd-981e-86dc1dca05da): Estado da UI E02.
- 2026-11-27 — [[2026-11-26 - BoletimDiario - fechamento da etapa E03 da frente UI - 55039965]] (capture_id: 55039965-fab3-44c3-a891-8ce4ae2ea78f): Estado da UI E03.
- 2026-11-27 — [[2026-11-27 - BoletimDiario - fechamento da etapa E04 da frente UI - c8b5e2e8]] (capture_id: c8b5e2e8-8a4d-4b00-a492-49786ed4d530): Estado da UI E04 e resíduo de CSS legado (Perguntas abertas).
- 2026-11-27 — [[2026-11-27 - BoletimDiario - bloqueio da etapa E05 da frente UI - 941e8de7]] (capture_id: 941e8de7-cb96-49d6-99d2-85119dc3663a): bloqueio da UI E05 e integração até a E04.
- 2026-11-27 — [[2026-11-27 - BoletimDiario - fechamento do lote da frente UI com E06 concluida - 55aaece9]] (capture_id: 55aaece9-1878-4796-b523-01c4ca5a0dcf): Estado e Próximos passos após o lote da UI (E06 concluída, E05 bloqueada de novo); push e 3ª execução da E05 por conferência do curador.
