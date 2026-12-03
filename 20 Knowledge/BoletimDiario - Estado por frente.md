---
type: knowledge
status: processed
created: 2026-11-27
projects:
  - "[[BoletimDiario]]"
sources:
  - "[[2026-11-20 - BoletimDiario - fechamento do lote E05 a E08 da frente Base - 45d78cbc]]"
  - "[[2026-11-23 - BoletimDiario - fechamento da etapa E09 da frente Base - 5faedae8]]"
  - "[[2026-11-23 - BoletimDiario - fechamento da etapa E01 da frente UI - 255dc010]]"
  - "[[2026-11-24 - BoletimDiario - fechamento da etapa E02 da frente UI - 86e4bb31]]"
  - "[[2026-11-26 - BoletimDiario - fechamento da etapa E03 da frente UI - 55039965]]"
  - "[[2026-11-27 - BoletimDiario - fechamento da etapa E04 da frente UI - c8b5e2e8]]"
  - "[[2026-11-27 - BoletimDiario - bloqueio da etapa E05 da frente UI - 941e8de7]]"
  - "[[2026-11-27 - BoletimDiario - fechamento do lote da frente UI com E06 concluida - 55aaece9]]"
---
# BoletimDiario - Estado por frente

Andamento dos roadmaps das quatro frentes (DEC-FUN-066: Base → UI → Manutenção → Obras, um roadmap por frente): `docs/roadmap-ramos-1-base.md`, `docs/roadmap-ramos-2-ui.md`, `docs/roadmap-ramos-3-manutencao.md` e `docs/roadmap-ramos-4-obras.md`. Cada frente roda numa branch `roadmap/<slug>` com worktree em `.worktrees/<slug>`; no fim do lote, merge local na `main`; push é do usuário. Leia antes de planejar ou retomar uma etapa. O resumo do estado fica no hub [[BoletimDiario]]; aqui ficam os fechamentos de etapa, na ordem em que chegaram.

## Frente Base (`ramos-1-base`)

### E01 a E04

Nota do curador (conferido por `git`, só leitura, em 2026-11-27): sem captura. O merge local `ff3ac64` ("merge: E01–E04 da frente Base", 2026-11-20 03:08) está na `main`; o roadmap dá E01 (propagar as decisões de 19/11/2026 à documentação), E02 (varredura de incoerências), E03 (ramo da contratada) e E04 (atribuições de contratada por ramo no perfil) como `#concluida`.

### Lote E05 a E08 (2026-11-20)

Resumo do agente da captura (a partir do relato do orquestrador): em 2026-11-20 foram concluídas e integradas na main local as etapas E05 a E08 do roadmap `ramos-1-base`, merge `65759f8`, sem push.

- **E05** (escopo e negação por ramo nas rotas existentes): retomada de uma sessão interrompida. O testador de etapa completou os testes; a revisão final ficou limpa depois de ajustes de documentação.
- **E06** (alimentador para centro de trabalho): executada em dois planos. Parte 1: banco, entidade e catálogo. Parte 2: programação, execução, boletim, exportações, seed e auditoria. Motivo da divisão: cerca de 35 arquivos de produção acoplados pela compilação, contra o teto de 3 fatias de 12 arquivos por plano.
  - A migration de rename usa `sp_rename` para PK, FK e CHECK.
  - O sinônimo histórico de auditoria fica na Application (comparação sem diferenciar caixa; defeito achado pelo testador e corrigido).
  - A rota fica sem alias.
- **E07**: exclusão de execução só na janela [D-1, D] para operadores, com `podeExcluir` aditivo no DTO calculado no servidor; a Web falha fechada. US programada > 0 na criação; linhas legadas com 0 continuam legíveis.
- **E08** (gate integrado): teste de upgrade desde o schema anterior à frente com dados representativos; cenários E2E da frente; reconciliação documental. O testador achou um defeito anterior à frente (o `FalhaOperacao` gravava 500 quando a resposta era 404), corrigido.

Gate final: 1428 testes verdes (Domain 200, Application 449, Architecture 24, Integration 701, E2E 54). Cobertura: 88,86% global, 95,84% Domain, 92,85% Application. osv-scanner sem achados.

Decisões que esperavam o usuário (arquitetura/segurança), com a recomendação do agente: (1) leitura por id de recurso de outra contratada dava 404 sem evento, divergindo de DEC-FUN-011/RF-AUD-006 (recomendação: 403 com evento); (2) o Administrador podia mover recurso entre contratadas de ramos diferentes, contra o design §5.1 (recomendação: recusar). Detalhe em [[BoletimDiario - Identidade, autorização e isolamento]].

Lições de processo e de ambiente: [[BoletimDiario - Testes, gate e ambiente]] e [[BoletimDiario - Confidencialidade e registro no brain]].

Próximo passo indicado: revisão humana da frente Base, depois a frente UI (`docs/roadmap-ramos-2-ui.md`).

Limites: números e decisões vêm do relato do orquestrador; os documentos citados (DEC-FUN-011, RF-AUD-006, design §5.1) não foram consultados pelo agente da captura. Nota do curador: por `git`, `65759f8` é "merge: E05–E08 da frente Base (ramos-1-base)", de 2026-11-20 21:58.

### E09 — Decisões da revisão humana da frente Base (2026-11-23)

Resumo do agente da captura (a partir da seção E09 do roadmap e do plano `docs/superpowers/plans/2026-11-23-ramos-1-base-e09.md`): em 2026-11-23 a E09 foi concluída e integrada na main local. Ela implementa D1 a D4, decididas pelo usuário ao revisar a frente em 2026-11-20 (as duas decisões de segurança do lote E05 a E08). Conteúdo técnico, sondagem por módulo e oráculo residual em [[BoletimDiario - Identidade, autorização e isolamento]]; `SqlException` 258 e dívida de teste em [[BoletimDiario - Testes, gate e ambiente]].

- Revisão de arquitetura do plano: bloqueou na rodada 0 (4 achados Importantes: porta única sem alternativas, oráculo não declarado, critério de documentação contra a decisão do OperadorInterno, critérios sem comando) e aprovou com notas na rodada 1 (modelo opus).
- Execução em 3 fatias, cada uma com revisão limpa: Task 1 (`0746071`, leitura de membro, veículo e equipe), Task 2 (`fe22054`, programação, execução e filtro), Task 3 (`28de133` a `b056b8e`, ramo fixo, seed, pipeline, documentação). O testador acrescentou 15 casos de integração (`260a821`) sem achar defeito. Fechamento em `f4351d6`.
- Gate em `260a821` (container Linux): 1508 testes verdes (Domain 200, Application 486, Architecture 24, Integration 744, E2E 54); `dotnet format` limpo; cobertura de linhas global 88,89%, Domain 95,84%, Application 92,87%; `osv-scanner` sem achados. Nenhum teste de isolamento foi afrouxado; os que fixavam 404 mudaram por desenho para 403 exato.
- O lote está integrado na main local; o push fica com o usuário (relato do orquestrador, não consta no roadmap).
- Decisões (a) oráculo residual e (c) 403 do OperadorInterno: eram recomendações do roadmap, pendentes do usuário. Nota do curador: respondidas pelo usuário em 23/11/2026, por entrevista (commit `7e7ac1d`, já na `main`): oráculo auditado aceito e 403 da policy mantido.
- Próximo passo indicado: revisão humana da frente Base (a etapa a fecha de novo), depois a frente UI (`docs/roadmap-ramos-2-ui.md`).

Nota do curador (conferido por `git`, só leitura): os hashes `0746071`, `fe22054`, `28de133`, `b056b8e`, `260a821` e `f4351d6` existem, de 2026-11-23 entre 12:01 e 13:32, com os assuntos da captura; o merge na `main` é `183721d` ("merge: E09 da frente Base (ramos-1-base)", 13:33). Números do gate não conferidos.

## Frente UI (`ramos-2-ui`)

Padrão técnico e armadilhas: [[BoletimDiario - Web Blazor e Fluent UI]].

### E01 — Fundação Fluent UI, shell e componentes de padrão (2026-11-23)

Relato do orquestrador da sessão, sem reverificação pelo agente da captura: concluída na branch `roadmap/ramos-2-ui`, commits `9e9cbd1..e649074` (último: `e649074 docs: concluir a E01 da frente UI`). Ainda não integrada na main; o lote continua.

- A revisão de arquitetura bloqueou o plano duas vezes antes de aprovar.
- O testador de etapa achou dois defeitos reais (charset e rolagem).
- A revisão final pediu 5 correções, todas resolvidas.
- Gate final: 1671 testes e cobertura de 89,09%. O gate local continua com falha intermitente de conexão SQL sob carga, em `SqlServerMigrationUpgradeTests` (mesmo risco do timeout 258).
- Por instrução do usuário, a revisão humana da E01 foi substituída pela decisão do orquestrador pela opção recomendada.
- Pendente para o usuário: decisões (a) a (m) do handoff da etapa, entre elas a versão 5.1.0 do Fluent, Fluent × nativo e a exclusão de cobertura dos parciais `*.g.cs` escritos à mão. O texto completo de cada uma está no handoff do repositório, não lido pelo agente da captura.

Nota do curador (conferido por `git`, só leitura): a versão 5.1.0 e a fronteira Fluent × nativo foram confirmadas pelo usuário em 27/11/2026 (DEC-TEC-010, `124ca74`). As demais decisões de (a) a (m), entre elas a exclusão de cobertura dos `*.g.cs`, não foram conferidas.

### E02 — Migrar cadastros de estrutura (2026-11-24)

Relato do orquestrador da sessão, sem reverificação pelo agente da captura: concluída na branch `roadmap/ramos-2-ui`, commits `9526e75..4264404` (último: `4264404 docs: concluir a E02 da frente UI`). Ainda não integrada na main; o lote continua.

- A revisão de arquitetura foi dispensada; a revisão final conferiu a dispensa.
- A revisão final pediu duas correções: a classe CSS legada e a palavra "concorrência" no `Riscos:`.
- O testador de etapa acrescentou mais de 40 testes, entre eles o de API que nega a escrita de contratadas a quem não é Administrador, e não achou defeito de produção.
- Gate verde com 1796 testes e 90,12% de cobertura. A primeira execução teve 71 falhas de conexão SQL sob carga, defeito de ambiente.
- Para a E03: extrair o tratamento de erro, repetido 5 vezes nas páginas; decidir `RespectNullableAnnotations`; o limite de 100 opções nas listas é anterior à etapa.

Processo com as souls (trailers, testes do testador): [[BoletimDiario - Testes, gate e ambiente]].

### E03 — Migrar recursos operacionais (2026-11-26)

Relato do orquestrador da sessão, sem reverificação pelo agente da captura: concluída na branch `roadmap/ramos-2-ui`, commits `0d473a4..ab921a1` (último: `ab921a1 docs: concluir a E03 da frente UI`). Ainda não integrada na main; o lote continua.

- Membros, Veículos e Equipes migrados; os dois itens deixados pela E02 (tratamento de erro repetido e `RespectNullableAnnotations`) foram resolvidos.
- Defeito real achado pelo testador de etapa: "Criar versão" habilitado com opções falhas; corrigido.
- A revisão final pediu de volta a cobertura de forced-colors e rolagem do E2E e o risco "dado pessoal" no plano.
- A sessão foi interrompida pelo limite semanal da API e retomada dois dias depois, pelo mesmo agente e com o trabalho intacto no worktree.
- Gate verde com 2004 testes e 90,6% de cobertura. Uma execução anterior falhou por SQL sob carga, defeito de ambiente.

### E04 — Migrar Serviços programados (2026-11-27)

Relato do orquestrador da sessão, sem reverificação pelo agente da captura: concluída na branch `roadmap/ramos-2-ui`, commits `71bbb2f..b8795c6` (último: `b8795c6 docs: concluir a E04 da frente UI`). Ainda não integrada na main. O lote continua com a E05, a última do limite de 5 etapas.

- Página de 1.206 para cerca de 200 linhas; detalhes técnicos na nota da Web.
- Ocorrências de permissão: o classificador de permissões negou duas edições de teste (um filtro de exceção do Axe e um script que mudava asserções para remover o último alerta CSS legado da página). O orquestrador não repassou essas edições a outro agente. O alerta ficou como resíduo para a E07 e vai ao usuário.
- A revisão final pediu a prova dos diálogos sob a CSP de produção e a correção do catálogo; as duas foram feitas.
- Gate verde com 2119 testes e 91,34% de cobertura. Lição de gate: o gate pegou testes de filtro desatualizados que os recortes das fatias não rodavam; incluir `FiltrosWeb` nos recortes.

### E05 — Migrar Serviços executados: bloqueio na Task 1 (2026-11-27)

Relato do orquestrador da sessão, sem reverificação pelo agente da captura: a E05 ficou `#bloqueada` durante a Task 1. Ela encerrou o lote E01 a E05 da frente UI, a ser integrado na main local até a E04, sem push. Último commit conhecido na trilha: `59f5698 docs: registrar o bloqueio da E05 da frente UI`.

- **A negação:** o classificador de permissões do Claude Code negou ao desenvolvedor um script que editava três testes E2E existentes, necessários para migrar a página: tirar a rota do roteiro de filtros; trocar os seletores pela estrutura Fluent; checar o atributo `disabled` no lugar de `ToBeDisabled`.
- **A resposta do orquestrador:** não repassou nem contornou a edição. O trabalho pronto foi preservado numa branch local WIP, `roadmap/ramos-2-ui-e05-wip`, no commit `995f8b1`: cliente, filtros, grade e lista, com a página caindo de 1.144 para 897 linhas.
- **Por que bloquear em vez de seguir:** a E05 era a última do limite de 5 etapas, e nada mais do lote andava.
- **Desbloqueio:** (1) o usuário autoriza a edição desses testes; (2) a E05 recomeça da branch WIP, rebaseada na trilha.

Nota do curador (conferido por `git`, só leitura): `995f8b1` (01:47) e `59f5698` (01:48) existem; o merge local `a348e3b` ("merge: E01–E04 da frente UI (ramos-2-ui)", 2026-11-27 02:07) está na `main`. Às 10:36, `124ca74` registra no roadmap a decisão do usuário: o desenvolvedor pode trocar seletores e a forma de checar `disabled` em testes existentes, sem afrouxar asserção, com a revisora conferindo cada troca, e a autorização deve ir no prompt da execução; a E05 voltou a `#pendente`. O que veio depois está na subseção seguinte.

### Fim do lote: E05 bloqueada de novo e E06 concluída (2026-11-27)

Relato do orquestrador da sessão, sem reverificação pelo agente da captura. As capturas de E01 a E04 permanecem válidas.

**E05 (Serviços executados): bloqueada de novo, na Task 2.**

- **Negação:** o classificador de permissões do Claude Code ("[Undermining Oversight]") negou ao desenvolvedor a adaptação de testes existentes (caminho de reflexão e fonte lida, mesmas asserções).
- **Causa provável (relato, não confirmada):** a autorização do usuário estava no plano e no despacho, mas não no prompt da execução, e o classificador não a reconheceu.
- **Resposta do orquestrador:** não repassou a edição negada a outro agente.
- **Estado do código:** branch local `roadmap/ramos-2-ui-e05-wip`, commit `b7f3409`. A Task 1 tem revisão limpa; a Task 2 não foi revisada.
- **Para desbloquear**, o usuário escolhe uma de duas vias: pôr a autorização no próprio prompt da execução, ou autorizar que o testador faça essas adaptações.

**E06 (Boletim, Início e Acessos externos): concluída.**

- 3 fatias, cada uma com revisão limpa; revisão final aprovada após uma rodada.
- Acessos externos caiu de 1.057 para 175 linhas.
- Defeito real achado pelo testador da etapa: uma carga atrasada sobrescrevia a mais nova. Corrigido.
- Defeito antigo corrigido: o padrão hoje+30/+25 da revisão de acesso era sempre recusado pela API, que aceita no máximo 30 dias. O padrão passou a hoje+29/+24.
- Gate: 2311 testes verdes, cobertura global de 92,56%.

**E07 e integração.** E07 não é elegível, pois depende da E05. O lote parou ali. Integração: merge local na main, pendente de push pelo usuário.

Lições de processo e de ambiente (divisão desenvolvedor/testador, E2E de 20 min, `docker stop`): [[BoletimDiario - Testes, gate e ambiente]].

Nota do curador (conferido por `git`, só leitura, em 2026-11-27):

- O merge `0695e1a` ("merge: E06 da frente UI (ramos-2-ui)", 19:25) está na `main`. Depois, `cd63338` (20:15) integra a `main` remota, e a `main` local está igual à `origin/main` em `cd63338`: o push foi feito depois da captura (inferência do curador a partir das refs).
- Divergência de hash da captura: `b7f3409` (11:57) não descende de `995f8b1`; há 12 commits em `995f8b1..b7f3409`, e o roadmap da 3ª execução fala em cherry-picks de `3c1e9e2..b7f3409`. A branch WIP foi refeita, não só avançada.
- **Sem captura:** na ponta de `roadmap/ramos-2-ui` (`98f83fc`, 21:07), o roadmap dá a E05 `#em-andamento` numa 3ª execução "interrompida pelo usuário": as autorizações vieram no prompt (o testador adapta os testes existentes que a migração quebrar, inclusive os negados ao desenvolvedor, sem afrouxar asserção, e o desenvolvedor pode fazer o mesmo; `c1888f5`), o código da WIP entrou na trilha por cherry-pick (`524f5e1..c30607d`), com `ca9d73a` (11 testes da Task 2 adaptados) e `dc9339e` (`wip(test):`, E2E adaptados). O roadmap lista como não verificados o lote E2E `CriticalFlows|ShellCsp|FiltrosWeb`, o `dotnet format` e a estabilidade do `PaginaLegadaLonga_…`. Na `main`, a E05 segue `#bloqueada`.

## Proveniência

- 2026-11-27 — [[2026-11-20 - BoletimDiario - fechamento do lote E05 a E08 da frente Base - 45d78cbc]] (capture_id: 45d78cbc-fbef-40a1-b5ec-ebcc8a22a918): fechamento do lote E05 a E08 da frente Base, gate e decisões pendentes; E01 a E04 por conferência do curador.
- 2026-11-27 — [[2026-11-23 - BoletimDiario - fechamento da etapa E09 da frente Base - 5faedae8]] (capture_id: 5faedae8-7577-4038-aa3e-52d010c71a2c): fechamento da E09, processo e gate; respostas do usuário de 23/11 por conferência do curador.
- 2026-11-27 — [[2026-11-23 - BoletimDiario - fechamento da etapa E01 da frente UI - 255dc010]] (capture_id: 255dc010-b0bb-4451-8c30-0f0944bc5cbf): fechamento da UI E01, processo, gate e decisões (a) a (m); DEC-TEC-010 por conferência do curador.
- 2026-11-27 — [[2026-11-24 - BoletimDiario - fechamento da etapa E02 da frente UI - 86e4bb31]] (capture_id: 86e4bb31-eba0-4dcd-981e-86dc1dca05da): fechamento da UI E02, processo, gate e itens para a E03.
- 2026-11-27 — [[2026-11-26 - BoletimDiario - fechamento da etapa E03 da frente UI - 55039965]] (capture_id: 55039965-fab3-44c3-a891-8ce4ae2ea78f): fechamento da UI E03, revisão, interrupção e gate.
- 2026-11-27 — [[2026-11-27 - BoletimDiario - fechamento da etapa E04 da frente UI - c8b5e2e8]] (capture_id: c8b5e2e8-8a4d-4b00-a492-49786ed4d530): fechamento da UI E04, negações de permissão, revisão e gate.
- 2026-11-27 — [[2026-11-27 - BoletimDiario - bloqueio da etapa E05 da frente UI - 941e8de7]] (capture_id: 941e8de7-cb96-49d6-99d2-85119dc3663a): bloqueio da UI E05 na Task 1, branch WIP e desbloqueio; merge e decisão do usuário por conferência do curador.
- 2026-11-27 — [[2026-11-27 - BoletimDiario - fechamento do lote da frente UI com E06 concluida - 55aaece9]] (capture_id: 55aaece9-1878-4796-b523-01c4ca5a0dcf): segundo bloqueio da E05, E06 concluída, E07 inelegível e integração; push, hash da WIP e 3ª execução da E05 por conferência do curador.
