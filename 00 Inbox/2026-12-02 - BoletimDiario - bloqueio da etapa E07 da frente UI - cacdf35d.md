---
type: capture
status: inbox
created: 2026-12-02
capture_id: cacdf35d-6133-42fc-bbfb-a55c76ff170d
---
# BoletimDiario - bloqueio da etapa E07 da frente UI

## Conteúdo capturado

Fatos relatados pelo orquestrador da sessão (não interativa, 1 etapa), sem verificação independente por este agente.

**Estado**
- A E07 da frente UI (remover o legado visual e fechar o gate da UI; Revisão humana: sim) ficou `#bloqueada` na trilha `roadmap/ramos-2-ui`. Nada foi integrado na `main`.
- Commits: `8103339` (início), `c8abe5c` (plano `docs/superpowers/plans/2026-12-02-ramos-2-ui-e07.md`), `6ceea20` e `f9fa5f1` (Task 1), `6a0714e`, `1b8f1f3` e `0c30253` (Task 2), `f0d5a06` (bloqueio no roadmap).
- Revisão de arquitetura dispensada; `Riscos:` nenhum; a revisão final não rodou porque o gate ficou vermelho.

**Task 1**
- CSS e JS legados sem uso removidos: `app.css` de 1.778 para ~1.230 linhas; `openDialog` e `table-focus.js` removidos.
- O alerta legado de Serviços programados foi para o `EstadoConteudo` (erro das opções) e o `ResultadoService` ("Aguarde…"). Isso fecha o resíduo de CSS legado da E04.
- A guarda `CssLegadoWebTests` exige que toda classe e toda propriedade customizada do `app.css` seja usada na Web.

**Task 2**
- Varredura `FrenteUiPlaywrightTests`: Administrador, OperadorInterno, OperadorContratada e operador de duas atribuições × cada link do menu × 1440×900, 768×1024, 390×844 e zoom de 200%; Axe, overflow e filtros recolhidos; cerca de 2 min.
- `FiltrosWebPlaywrightTests` (vazio) removido.
- RNF-016 lista 12 seções e RNF-017 descreve a `GradeDados`.

**Gate em 4 rodadas**
1. `dotnet format` (espaço em branco).
2. 127 E2E com falha de bind de porta: o fixture `E2EEnvironment` não subiu (corrida do `GetFreePort` entre coleções paralelas).
3. Overflow real achado pela varredura: `span.visually-hidden` absoluto escapava de `.grade-dados__rolagem`; corrigido com `position: relative`. Também `UpgradeFrenteBaseBordasTests` com timeout SQL.
4. Em `0c30253`, a paginação de Serviços programados não entra no viewport depois da roda do mouse no teste de refluxo.

**Hipótese (não verificada):** `position: relative` com `overflow-x: auto` cria cerca de 1px de rolagem vertical que prende a roda do mouse.

**Desbloqueio previsto:** trocar a tag para `#em-andamento`; corrigir a contenção sem rolagem vertical (`overflow-y: hidden`/`clip` ou `position: relative` na célula), com teste de pior caso determinístico; depois gate verde, revisão final e revisão humana.

**Ambiente**
- O commit do desenvolvedor foi negado uma vez pelo classificador e passou ao citar na mensagem a autorização do usuário.
- Um trailer `Soul:` separado do `Co-Authored-By` por linha em branco não é lido pelo git.
- O hook de confidencialidade barra comandos que redirecionam saída para o repositório quando o caminho do script das souls aparece no comando.

**Próximo:** retomar a E07; depois, a frente Manutenção.

## Contexto

Sessão de orquestração de roadmap no repositório BoletimDiario, uma etapa (E07 da frente UI). Esta captura é posterior à captura de fechamento da E05 da frente UI (2026-12-02, `13ff6c0d`) e trata de uma etapa seguinte.

## Origem

- Projeto: BoletimDiario, `C:\Users\Caio\Desktop\repos\BoletimDiario`, worktree `.worktrees/ramos-2-ui`, branch `roadmap/ramos-2-ui`.
- Commits listados acima; plano `docs/superpowers/plans/2026-12-02-ramos-2-ui-e07.md`.
- Relato do orquestrador, em 2026-12-02.

## Por que registrar

Permite ao curador atualizar o Estado da frente UI e as notas de testes e Web: E07 bloqueada, causa do gate vermelho, desbloqueio e armadilhas de ambiente (corrida de porta no E2E, contenção de overflow na grade).

## Limitações e incertezas

- Causa da rodada 4 é hipótese, não confirmada.
- Os commits e arquivos não foram reverificados por este agente.
- A situação pós-E05 na ponta da trilha deve ser conferida pelo curador junto à captura `13ff6c0d`.

## Possíveis conexões

- [[BoletimDiario]]
- [[BoletimDiario - Estado por frente]]
- [[BoletimDiario - Testes, gate e ambiente]]
- [[BoletimDiario - Web Blazor e Fluent UI]]
