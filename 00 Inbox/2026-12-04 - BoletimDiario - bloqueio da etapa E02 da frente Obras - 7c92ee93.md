---
type: capture
status: inbox
created: 2026-12-04
capture_id: 7c92ee93-feaf-4d8b-8f9a-45a1257d944e
---

# BoletimDiario - bloqueio da etapa E02 da frente Obras

## Conteúdo

**Fatos (sessão `/dev:etapa` não interativa, aberta por `rodar_lotes.sh`, 03–04/12/2026):**

- E02 (Nota de obra) de `docs/roadmap-ramos-4-obras.md` foi implementada na branch `roadmap/ramos-4-obras` (commits `1caf3cd` plano, `152d7ff` domínio e Application, `81f8295` persistência e API, `d5b267b` Web e docs, `d919df5` handoff). Ficou `#bloqueada`, **sem merge na `main`**.
- Entregas: `NotaObra` e `FaseExecucaoObra` (rótulos só em `FaseExecucaoObraRotulos`), schema novo `obras` (`obras.NotasObra`, número único inclusive canceladas, CHECK de fase BIN2), policy nova `GestaoCarteiraObras`, rota `api/v1/obras/notas` (+ `fases` e `cancelamento`), tela `/obras/notas` no grupo Obras, ADR 0004.
- Revisão `dev:revisor`: aprovada com notas, sem Crítico. Importante (registrar para a E03/E04 as regras da nota que dependem de OS) foi resolvido nas notas do handoff. Menor, dívida: o CHECK `LEFT([Cliente], 1) <> N' '` em collation não binária pode recusar cliente que o domínio aceita (500).
- Bloqueio: os dois gates permitidos, ambos em `d5b267b`, ficaram vermelhos por um único teste de integração fora do diff cada (timeout ao abrir conexão SQL; `SqlServerMigrationUpgradeTests.AtribuicaoPerfil_Down_PartindoDaE04…` e `AuditoriaCentroTrabalhoTests.ConsultaAuditoria_FiltroCentroTrabalho…`), cada um verde isolado. O resto verde: Domain 284, Application 577, Arquitetura 24, E2E 184; cobertura Domain 96,43%, Application 93,97%.
- Desbloqueio: rodar `bash eng/gate-linux.sh` de novo no HEAD da branch com o Docker sem carga; com `GATE: VERDE`, marcar `#concluida` e fazer o merge. Correção definitiva sugerida: retry do 258/timeout de conexão e `Connect Timeout` maior na fixture.

**Decisões tomadas pelo agente (registradas no handoff para o usuário conferir):** número imutável; nota cancelada não se altera; leitura das notas só para Administrador e OperadorInterno; schema `obras` e policy própria; sem `Idempotency-Key` na criação; fase pelo nome exato do membro; cidades da tela vêm de `servicos-programados/opcoes`.

**Aprendizados (resumo do agente):**

- `dotnet-ef` roda no container Linux: `dotnet tool install dotnet-ef --version 10.0.11 --tool-path /tools`, com `ASPNETCORE_ENVIRONMENT=Testing`, `Authentication__Mode=LocalTest` e `ConnectionStrings__SqlServer` definidos; os arquivos gerados saem por `tar` no stdout.
- Python do Windows (Git Bash) grava CRLF em `open(..., 'w')` sem `newline=''`; o repositório é LF.
- Parâmetro `decimal` em SQL cru do EF (`ExecuteSqlInterpolated`) vai como decimal(18,2) e arredonda 10,001 para 10,00.
- CHECK `IN (...)` de enum gravado como texto aceita caixa diferente sem `COLLATE Latin1_General_100_BIN2`.
- O gate (~45 min) não cabe no limite de 10 min por comando da `dev:etapa`; rodou em segundo plano com notificação, como na E01.
- O limite de 2 gates por etapa combinado com o timeout SQL intermitente bloqueou uma etapa pronta: a flakiness do ambiente passou a custar etapas.

## Contexto e origem

Repositório `C:\Users\Caio\Desktop\repos\BoletimDiario`, branch `roadmap/ramos-4-obras`, handoff da E02 em `docs/roadmap-ramos-4-obras.md`.

## Por que registrar

Estado da frente Obras (E02 bloqueada sem merge) e pergunta de método: o lote vai parar em etapas prontas enquanto o timeout SQL do gate não for corrigido ou o limite de gates não aceitar falha de ambiente comprovada.

## Limitações

As falhas foram classificadas como ambiente porque passaram isoladas e estão fora do diff; não houve investigação da causa no Docker.
