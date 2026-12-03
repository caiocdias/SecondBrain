---
type: capture
status: inbox
created: 2026-12-03
capture_id: 6ce5b955-ecd9-4f44-b30d-0954a081a43c
projects:
  - "[[BoletimDiario]]"
---
# BoletimDiario - migração para o repositório

## Conteúdo capturado

Fato: em 2026-12-03 o conhecimento técnico do BoletimDiario passou a viver no repositório, pela skill `brain:migrar-projeto`, conferido contra o código da `main` (`db81769`).

### Commit e arquivos no repositório

- Commit: `c5d8583` na `main` (`docs: move project knowledge into the repository`), sem push.
- Criados:
  - `CLAUDE.md` (42 linhas; aponta para `AGENTS.md`, que continua com as regras obrigatórias);
  - `docs/ARCHITECTURE.md` (projetos e fronteiras, fluxos, testes, entrega, riscos conhecidos);
  - `docs/modules/identidade-isolamento.md` (403 auditado × 404, sondagem por módulo, oráculo aceito, armadilhas);
  - `docs/modules/web.md` (regras e armadilhas do Fluent 5.1.0 com `arquivo:linha`; o catálogo `docs/ui-componentes.md` continua a referência);
  - `docs/modules/testes.md` (como rodar em container Linux, falhas de ambiente, armadilhas e dívida);
  - `docs/adr/README.md`, `docs/adr/0001-sondagem-de-dono-por-modulo.md`, `docs/adr/0002-verificacao-local-em-container-linux.md` (as decisões de produto, segurança e plataforma continuam em `docs/registro-decisoes.md`; o ADR não as duplica);
  - `.claude/verificacao.json` (`rapida`: `bash eng/check-linux.sh`; `gate`: `bash eng/gate-linux.sh`);
  - `.claude/rules/web.md` e `.claude/rules/testes.md`;
  - `eng/check-linux.sh` e `eng/gate-linux.sh`: versões dos scripts de teste em container que viviam sem versionamento no worktree, agora independentes do caminho.
- Alterado: `AGENTS.md` (uma frase apontando para `docs/ARCHITECTURE.md`, `docs/modules/` e `docs/adr/`).
- `.claude/settings.json` não existia no repositório; não havia hook a remover.
- Validação: verificação rápida verde (75 s, 710 testes); gate completo verde em `db81769` com o mesmo código (Domain 200, Application 486, Arquitetura 24, Integração 1548, E2E 172; cobertura global 93,28%, Domain 95,84%, Application 92,87%; 36 min); `check_roadmap.py` OK nos quatro roadmaps vigentes (`roadmap-ramos-1` a `4`). O roadmap histórico `docs/roadmap-evolucao-servicos-alimentadores-ui.md` (todo `#concluida`, anterior ao formato da skill) dá 11 erros estruturais e não foi alterado.

### Substituído pelo repositório (para a curadoria mover a `90 Archive/`)

Notas de `20 Knowledge/`:

- [[BoletimDiario - Estado por frente]] → estado e handoffs nos roadmaps `docs/roadmap-ramos-*.md`.
- [[BoletimDiario - Identidade, autorização e isolamento]] → `docs/modules/identidade-isolamento.md`, ADR 0001, `docs/identidade-autorizacao.md`.
- [[BoletimDiario - Panorama do produto, domínio e stack]] → `docs/ARCHITECTURE.md` e docs existentes (os "pontos de atenção" de 2026-11-19 já estavam resolvidos ou ficaram de fora).
- [[BoletimDiario - Ramos Manutenção e Obras]] → design `docs/superpowers/specs/2026-11-19-ramos-manutencao-obras-design.md` e `docs/registro-decisoes.md` §2.5 (exceto o aprendizado de processo, abaixo).
- [[BoletimDiario - Testes, gate e ambiente]] → `docs/modules/testes.md` e ADR 0002 (exceto o processo, abaixo).
- [[BoletimDiario - Web Blazor e Fluent UI]] → `docs/modules/web.md` e `docs/ui-componentes.md`.

Capturas de `00 Inbox/` (o conteúdo técnico já está nos roadmaps e em `docs/modules/`):

- [[2026-12-02 - BoletimDiario - fechamento da etapa E05 da frente UI - 13ff6c0d]] (capture_id: 13ff6c0d-e0e6-409f-a7f4-3dd7937d1ab3)
- [[2026-12-02 - BoletimDiario - bloqueio da etapa E07 da frente UI - cacdf35d]] (capture_id: cacdf35d-6133-42fc-bbfb-a55c76ff170d)
- [[2026-12-03 - BoletimDiario - fechamento da etapa E07 da frente UI - f813b953]] (capture_id: f813b953-00e3-4cfc-b13e-8cb40ce65821)

### Fica no vault (pessoal ou vale para outros projetos)

- [[BoletimDiario - Confidencialidade e registro no brain]] inteira: regra, hooks de usuário e limites não podem ir ao repositório.
- Processo com agentes, das notas de testes e das capturas: divisão desenvolvedor escreve código e testes novos / testador adapta testes existentes; autorização do usuário no próprio prompt da execução evita a negação do classificador (inclusive em commit); trailer separado do `Co-Authored-By` por linha em branco não é lido pelo git; revisão humana substituída pela do orquestrador por instrução do usuário (UI E01 e E07).
- Ambiente desta máquina: hook de confidencialidade barra redirecionar saída quando o comando cita o caminho de scripts do vault ou das souls (imprimir e gravar à parte); `soul_guard.py` falhou com o alias `python3` do WindowsApps sem conversão de caminho MSYS (4ª e 5ª execuções da UI E05).
- Do design dos ramos: entrevista com opção recomendada (o usuário divergiu só em "um login nos dois ramos") e o valor do builder check em invariantes de saldo e contagem ([[Decidir pendências do usuário por entrevista com opção recomendada]], [[Souls - alma personalizada para cada agente de desenvolvimento]]).

### Hub

Interpretação do agente, para a curadoria: [[BoletimDiario]] deve virar nota curta: o que é; estado em uma linha (frentes Base e UI concluídas, Manutenção liberada, Obras pendente com E09 bloqueada por PEN-FUN-022); repositório em `C:\Users\Caio\Desktop\repos\BoletimDiario` (`CLAUDE.md` e `docs/ARCHITECTURE.md` como entrada); aprendizados pessoais acima; link para a nota de confidencialidade.

## Contexto

Sessão externa no repositório, `/brain:migrar-projeto`. Fontes lidas: hub, as 7 notas `20 Knowledge/BoletimDiario - *` e as 3 capturas pendentes. Cada fato levado ao repositório foi conferido no código (por exemplo, `EnableRetryOnFailure` sem o 258 em `DependencyInjection.cs:42`; `HostStartupRetry` e `WaitForApiAsync` no fixture E2E; `NegacaoIsolamento.cs`; a policy `GestaoRecursosOperacionais` sem o OperadorInterno).

## Origem

- Projeto BoletimDiario, `C:\Users\Caio\Desktop\repos\BoletimDiario`, `main`, commit `c5d8583`.

## Por que registrar

Dispara o arquivamento das notas técnicas do projeto e a redução do hub, conforme "Projetos com repositório" em `99 System/AI/processing.md`.

## Limitações e incertezas

- Números de gate antigos (por etapa) não foram levados ao repositório; continuam só nos handoffs dos roadmaps.
- A afirmação "asserções do Playwright no timeout padrão de 5 s são sensíveis à carga" vem da nota de testes (frente Base) e foi conferida só em parte (padrão do Playwright e classes com `SetDefaultTimeout(30000)`).

## Possíveis conexões

- [[BoletimDiario]]
- [[BoletimDiario - Confidencialidade e registro no brain]]
