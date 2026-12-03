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
# BoletimDiario - Testes, gate e ambiente

Como rodar e fechar o gate e o que costuma falhar por ambiente ou por permissão. Leia antes de planejar uma etapa, despachar testador ou desenvolvedor, ou investigar falha intermitente.

Suítes (retrato de 2026-11-19): Domain, Application, Architecture, Integration (Testcontainers + SQL Server) e E2E (Playwright + Axe); gate de cobertura de 85% global, em Domain e em Application (`eng/verify-coverage.ps1`). Ver [[BoletimDiario - Panorama do produto, domínio e stack]]. Números de cada gate: [[BoletimDiario - Estado por frente]].

## Ambiente

- Subagentes rodam testes só em container Linux (o Smart App Control bloqueia DLLs no Windows). (Base E05 a E08)
- E2E com timeout de 5 s ficam sensíveis à carga da máquina. (Base E05 a E08)
- O E2E inteiro leva cerca de 20 min e não cabe num comando de 10 min dos subagentes. (UI, fim do lote)
- O `docker stop` de um container órfão foi negado ao testador; o container tinha `--rm` e terminou sozinho. (UI, fim do lote)

## Falha intermitente de conexão SQL sob carga (`SqlException` 258)

Aprendizado de operação da E09 da frente Base (2026-11-23), do roadmap: sob a carga da suíte inteira, o provisionamento concorrente (código da E04) respondeu 500 intermitente (3 falhas em `ProvisionamentoPorRamoApiTests`; a classe isolada passa). Causa achada pelo testador: `SqlException` 258, tempo esgotado ao abrir a conexão; não é deadlock. O `EnableRetryOnFailure` não repete esse erro, e com Azure SQL Serverless (pausa e retomada) pode virar 500 em produção. Recomendação do roadmap: etapa futura para incluir o 258 no retry e aumentar o `Connect Timeout` da fixture de testes. Até lá o gate pode ter falhas intermitentes nessa classe.

Recorrências: na UI E01 (2026-11-23), falha intermitente de conexão SQL sob carga em `SqlServerMigrationUpgradeTests`; na UI E02 (2026-11-24), 71 falhas de conexão SQL sob carga na primeira execução do gate, defeito de ambiente; na UI E03 (2026-11-26), uma execução do gate falhou por SQL sob carga.

## Armadilhas de teste

- **Rowversion em testes:** o `System.Text.Json` serializa `+` como `+`. Em testes, o corpo deve ser comparado como JSON interpretado, não como texto. (UI E03)
- **Recortes das fatias:** o gate pegou testes de filtro desatualizados que os recortes das fatias não rodavam. Incluir `FiltrosWeb` nos recortes. (UI E04)
- **`fluent-button` e Axe/Playwright:** papel e `disabled` vêm por `ElementInternals`, que o Axe e o `GetByRole` não leem; ver [[BoletimDiario - Web Blazor e Fluent UI]].

## Permissões do classificador em edições de testes existentes

- UI E04 (2026-11-27): o classificador de permissões negou duas edições de teste: um filtro de exceção do Axe e um script que mudava asserções para remover o último alerta CSS legado da página. O orquestrador não repassou essas edições a outro agente; o alerta ficou como resíduo para a E07.
- UI E05, Task 1 (2026-11-27): negado ao desenvolvedor um script que editava três testes E2E existentes (tirar a rota do roteiro de filtros, trocar seletores pela estrutura Fluent, checar o atributo `disabled` no lugar de `ToBeDisabled`). A etapa bloqueou.
- Aprendizado de processo (resumo do agente da captura, a partir do relato): foi a terceira negação desse tipo no lote. As duas da E04 viraram um resíduo de CSS legado e um contorno sem filtro de Axe. As migrações de página quase sempre exigem trocar seletores em testes existentes. Vale decidir com antecedência a regra de permissão para essas edições, ou planejar que o testador faça a troca de seletores numa fatia própria.
- UI E05, Task 2 (2026-11-27): o classificador ("[Undermining Oversight]") negou ao desenvolvedor a adaptação de testes existentes (caminho de reflexão e fonte lida, mesmas asserções). Causa provável, segundo o relato e não confirmada: a autorização do usuário estava no plano e no despacho, mas não no prompt da execução.

### Divisão de papéis que evitou as negações (UI E06)

Lição de processo (relato do orquestrador): na E06, o desenvolvedor escreveu só código e testes novos; o testador adaptou os testes existentes quebrados antes da revisão. Nenhuma edição foi negada. Interpretação (do relato): isso evita o padrão de negações visto na E04 e na E05 (migrações de página exigem editar testes existentes) e é a alternativa já cogitada no bloqueio da E05.

Nota do curador (conferido por `git`, só leitura): a 3ª execução da E05 (`c1888f5`, 2026-11-27 20:19, sem captura) pôs a autorização no prompt e deixou o testador adaptar os testes existentes que a migração quebrar, inclusive os negados ao desenvolvedor, sem afrouxar asserção. Relação com o fluxo das souls: [[Souls - alma personalizada para cada agente de desenvolvimento]].

## Processo com as souls

- A soul do desenvolvedor não altera teste cujo commit é do testador; cada quebra de seletor nesses testes voltou ao testador. (UI E02)
- Um commit do desenvolvedor saiu com o bloco de trailers colado ao corpo, e o git não o reconheceu. Foi refeito com as mesmas árvores. (UI E02)

Nota do curador: na `main` (`cd63338`), `EnableRetryOnFailure` está em `src/BoletimDiario.Infrastructure/DependencyInjection.cs`; se o 258 já entrou na lista não foi conferido.

## Dívida de teste

- Da E09 da frente Base: fake que ignora o id na sondagem, andaime de SQL Server copiado, quatro helpers quase iguais.

## Proveniência

- 2026-11-27 — [[2026-11-20 - BoletimDiario - fechamento do lote E05 a E08 da frente Base - 45d78cbc]] (capture_id: 45d78cbc-fbef-40a1-b5ec-ebcc8a22a918): lições de ambiente do lote E05 a E08.
- 2026-11-27 — [[2026-11-23 - BoletimDiario - fechamento da etapa E09 da frente Base - 5faedae8]] (capture_id: 5faedae8-7577-4038-aa3e-52d010c71a2c): `SqlException` 258 sob carga e dívida de teste da E09.
- 2026-11-27 — [[2026-11-23 - BoletimDiario - fechamento da etapa E01 da frente UI - 255dc010]] (capture_id: 255dc010-b0bb-4451-8c30-0f0944bc5cbf): recorrência da falha SQL sob carga.
- 2026-11-27 — [[2026-11-24 - BoletimDiario - fechamento da etapa E02 da frente UI - 86e4bb31]] (capture_id: 86e4bb31-eba0-4dcd-981e-86dc1dca05da): recorrência da falha SQL e processo com as souls (testes do testador, trailers).
- 2026-11-27 — [[2026-11-26 - BoletimDiario - fechamento da etapa E03 da frente UI - 55039965]] (capture_id: 55039965-fab3-44c3-a891-8ce4ae2ea78f): recorrência da falha SQL e comparação de rowversion em testes.
- 2026-11-27 — [[2026-11-27 - BoletimDiario - fechamento da etapa E04 da frente UI - c8b5e2e8]] (capture_id: c8b5e2e8-8a4d-4b00-a492-49786ed4d530): recortes das fatias (`FiltrosWeb`) e as duas negações do classificador.
- 2026-11-27 — [[2026-11-27 - BoletimDiario - bloqueio da etapa E05 da frente UI - 941e8de7]] (capture_id: 941e8de7-cb96-49d6-99d2-85119dc3663a): terceira negação e aprendizado de processo sobre troca de seletores.
- 2026-11-27 — [[2026-11-27 - BoletimDiario - fechamento do lote da frente UI com E06 concluida - 55aaece9]] (capture_id: 55aaece9-1878-4796-b523-01c4ca5a0dcf): negação da Task 2 da E05, divisão de papéis da E06 e lições do ambiente (E2E de 20 min, `docker stop`).
