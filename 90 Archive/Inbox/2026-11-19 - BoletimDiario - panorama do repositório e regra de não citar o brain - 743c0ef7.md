---
type: capture
status: archived
created: 2026-11-19
capture_id: 743c0ef7-9b7c-488a-a518-146d695ac5cf
---

# BoletimDiario - panorama do repositório e regra de não citar o brain

## Conteúdo capturado

### Decisão do usuário (2026-11-19)

Opinião/decisão explícita do usuário, parafraseada: o Second Brain não deve ser citado nem mencionado em nenhum local do repositório BoletimDiario, e essa própria ordem também não pode estar descrita no repositório. Ler e escrever sobre o projeto no brain é permitido; a existência do brain não pode vazar para o repositório (arquivos, docs, AGENTS.md, commits, branches, PRs).

Verificação feita pelo agente em 2026-11-19: `git grep` por "second brain", "obsidian", "vault", "brain" e "00 Inbox" não encontrou nenhuma menção no repositório (só "vault" como group ID de Key Vault no Bicep). O repo não tem pasta `.claude/`.

### Resumo do agente: o que é o projeto

- **Finalidade**: sistema web para cadastrar a estrutura operacional das contratadas, programar serviços, registrar no máximo uma execução ativa por programação e consultar a produção diária consolidada, o boletim. O vocabulário é de distribuição elétrica: alimentadores, manobras, US (unidade de serviço). O ambiente Azure é corporativo, com assinatura `CEMIG-DEVSECOPS-DEV`.
- **Perfis** (app roles do Entra): `Administrador`, `OperadorInterno`, `OperadorContratada`.
  - Usuários externos entram só via B2B corporativo, por tenant ou domínio aprovado. A concessão vale no máximo 30 dias, com revisão até o 25º dia e sem renovação automática.
  - O `OperadorContratada` fica isolado pela contratada do seu perfil local.
  - A autorização usa `tid`, `oid`, role, perfil ativo lido do SQL sem cache e contratada. O e-mail nunca é chave de autorização.
- **Domínio**:
  - Contratada, com contrato de 10 dígitos.
  - Polo e Cidade, com código `EX-` + 3 ou 4 dígitos; a cidade pertence a 1 polo.
  - Atendimento contratada↔polo.
  - Alimentador: catálogo global.
  - Membro, Veículo e Equipe, com líder e composição versionada em `EquipeVersao`.
  - ServicoProgramado, ServicoExecutado (0..1 ativo, com snapshots de manobras e manobras adicionais), Boletim (read model com export XLSX/PDF) e Auditoria (imutável, com trigger SQL).
- **Regras-chave**:
  - Programar em `[D, D+30]` no fuso `America/Sao_Paulo`, com relógio injetável.
  - A data da execução é igual à data programada. Operadores executam só programações de D-1 e D; o Administrador executa qualquer data.
  - Sem execução, a programação passa a `NaoExecutada` em P+2.
  - Nota com 8 ou 10 dígitos e ordem com 10. Nota + data + contratada duplicadas geram aviso que o usuário confirma.
  - Escritas idempotentes: payload diferente com a mesma chave devolve 409.
  - US em `decimal(18,3)`, com `0 <= executada <= programada`. Execução parcial exige observação.
- **Stack**:
  - .NET 10, ASP.NET Core com Controllers, EF Core 10, Azure SQL serverless (SQL Server em container local, nunca SQLite).
  - Blazor WASM + MSAL na Static Web App.
  - API no Azure Container Apps Consumption. Container Apps Jobs (`Jobs:Mode` = `Migration`, que também faz reset e seed SLPA). Azure Functions é proibido.
  - APIM e Front Door/WAF são obrigatórios em produção e ficam desligados no DEV.
- **Estrutura**:
  - Projetos: `src/BoletimDiario.{Domain,Application,Infrastructure,Api,Jobs,Web}`.
  - Application organizada em fatias por caso de uso, com `I*Repositorio` para escrita e `IConsulta*` para consultas. Não usa MediatR nem AutoMapper.
  - API com 14 controllers em `api/v1/*`.
  - Testes: Domain, Application, Architecture, Integration (Testcontainers + SQL Server) e E2E (Playwright + Axe).
  - Gate de cobertura de 85% global, em Domain e em Application (`eng/verify-coverage.ps1`).
- **Roadmap**: o vigente é `docs/roadmap-evolucao-servicos-alimentadores-ui.md`. As etapas E01–E08 estão todas `#concluida` (07/09/2026) e não há próxima etapa local. Seguem abertas pendências externas: B2B/Entra real, MFA/Conditional Access, SAST corporativo (CodeQL bloqueado), DAST autenticado, retenção/LGPD e SLO.
- **CI/CD**:
  - Azure Pipelines com os stages `ContinuousIntegration` → `InfrastructureAsCode` → `DeployDev`, automático em `main`, com `pr: none`.
  - Segurança: Trivy (SCA, secrets, IaC e imagens), SBOM CycloneDX, NuGet Audit.
  - Guardrails em `eng/*.ps1`, cada um com o seu `test-*.ps1`.
  - IaC em Bicep "existing-first": o parâmetro `existingResourceIds` evita recriar VNet, CAE e PEs.
  - Desde out/2026 o DEV usa o resource group `RG-BOLETIM-DEV` e a service connection `SC-BOLETIM-DEV` (Workload Identity Federation). Os commits recentes são quase todos correções de CVEs HIGH apontados pelo Trivy.
- **Carga SLPA**: seed da planilha SLPA.xlsx (3 polos, 86 locais, 92 alimentadores) em `src/BoletimDiario.Jobs/SeedSlpa.json`. É idempotente e roda por parâmetro `seedSlpa` no pipeline.

### Interpretação do agente: pontos de atenção encontrados

- `AGENTS.md` cita `docs/roadmap-desenvolvimento.md`, que não existe.
- Vários docs ainda citam o RG legado `rg-boletim-dev`, e nenhum menciona `RG-BOLETIM-DEV`.
- Há um arquivo vazio versionado `ago(2h)` na raiz, provavelmente acidental.
- `tmp/pytest-zph-*` versiona cerca de 143 arquivos de outro projeto Python ("zeny"). A pasta não está no `.gitignore`.
- As branches `codex/*` indicam que parte do trabalho foi feita com Codex.
- `PoliticasAutorizacao.cs` mantém policies legadas (`ConsultaServicos`, `GestaoServicos`, `AdministracaoFechamento`).

## Contexto

Sessão do Claude Code iniciada no repositório para conhecer o projeto. O usuário pediu explicitamente para aprender sobre o repositório e estabeleceu a regra de não citar o brain.

## Origem

- Projeto: BoletimDiario, em `C:\Users\Caio\Desktop\repos\BoletimDiario`, branch `main`, commit `cf653a1` (Merged PR 35633, 2026-11-06).
- Fontes lidas: `README.md`, `AGENTS.md`, `docs/registro-decisoes.md` (v1.8), `docs/especificacao-funcional.md`, `docs/roadmap-evolucao-servicos-alimentadores-ui.md`, `docs/identidade-autorizacao.md`, `docs/inventario-azure-dev.md`, `docs/carga-inicial-slpa.md`, `pipelines/`, `infra/`, `eng/` e `src/`.

## Por que registrar

- Ter contexto do projeto para sessões futuras sem reler cerca de 6 mil linhas de docs.
- Preservar a regra de confidencialidade entre o brain e este repositório corporativo.

## Limitações e incertezas

- O panorama é um resumo do agente, em parte produzido por um subagente de leitura, e não foi revisado pelo usuário.
- Os números de testes e de cobertura (853 testes; 87,29% global, 94,37% Domain e 92,23% Application) vêm dos handoffs do roadmap e não foram reexecutados.
- O conteúdo depende do repositório local; nenhum arquivo foi copiado.

## Possíveis conexões

- Outros projetos do usuário com o mesmo fluxo de roadmap e agentes: ZenyProjectHandler, ZenyHotelManager.
