---
type: capture
status: inbox
created: 2026-12-08
capture_id: b8cd5202-95c8-40f0-84cf-0fd2999f73db
---

# BoletimDiario - fechamento da etapa E09 da frente Obras e entrega no DEV

## Conteúdo

**Fatos (sessão interativa `/dev:etapa`, 07 e 08/12/2026):**

- A E09 (listas oficiais de fase e tipo de OS, DEC-FUN-068, PEN-FUN-022 resolvida) de `docs/roadmap-ramos-4-obras.md` está `#concluida`, integrada na `main` por merge local (`9c6bba6`). Com ela **as quatro frentes (Base, UI, Manutenção, Obras) estão concluídas**.
  - Fases: só `Fase13`, `Fase14`, `Fase15` (valor e rótulo iguais aos provisórios). Tipos: `Unica` ("Única") e `Provisoria` ("Provisória"); o valor wire do tipo mudou (`Tipo01`… → `Unica`/`Provisoria`).
  - Migration `20261207180000_AplicarListasOficiaisObrasE09` escrita à mão: recusa com `THROW 51070` listando notas e OS fora das listas oficiais, sem converter; `Down` recusa com `51071` se houver OS com tipo oficial.
  - Gate verde em `43dfbb2` (Domain 379, Application 658, Arquitetura 24, Integração 1796, E2E 196; cobertura 94,06%). `dev:revisor`: aprovado com notas, só um Menor (mensagem do 51070 corta em 2048 caracteres).
- O usuário fez o push e a entrega no DEV passou no **run 107500** (pipeline 1024, commit `6f9169e`, 08/12): CI, IaC e entrega governada verdes; migration job `Succeeded`; Blazor publicado em `https://agreeable-tree-0c666770f.1.azurestaticapps.net`; API `ca-boletim-api-dev…brazilsouth.azurecontainerapps.io`.
- O reset do banco DEV **não** foi necessário: o DEV estava em `db81769` e Manutenção/Obras nunca tinham ido a DEV, então as tabelas de Obras estavam vazias e o 51070 não disparou.
- Até a entrega verde, quatro runs falharam:
  - 107363 e 107488: guardrail de governança da service connection (`eng/verify-azure-devops-governance.ps1`).
  - 107381: E2E instável de diálogo; o retry do stage falha porque o artefato já existe, então é preciso enfileirar run novo.
  - 107481: teste de integração instável por código de cidade `EX-dddd` duplicado.
  - Correções nos commits `29c9c1d`, `1a5143e` (guardrail, com o teste `eng/test-verify-azure-devops-governance.ps1` rodando no job de IaC) e `d691f46` (teste sonda códigos livres).

**Aprendizados:**

- Desde 03/12/2026 o token do Build Service recebe da API de service endpoints uma **visão restrita com o próprio id da conexão no campo `name`**. O guardrail comparava o nome e reprovava; agora nome igual ao id cai na exigência de checkpoint aprovado. A primeira hipótese (resposta XML/HTML) estava errada: só o log do run 107488 mostrou a forma real.
- O retry de stage no Azure DevOps não serve para esse pipeline (publicação de artefato não é idempotente); o certo é enfileirar um run novo na `main` pela REST (`POST builds` com definition 1024).
- **Push bloqueado por Conditional Access (VS403463):** a credencial do GCM é recusada mesmo depois do `az login`. Contorno que funcionou: push com bearer token do `az` (`git -c http.extraHeader="Authorization: Bearer $(az account get-access-token --resource 499b84ac-1321-427f-aa17-267ca6975798 --query accessToken -o tsv)" push origin main`). Sugestão permanente não testada: `credential.msauthUseBroker true` e `credential.azreposCredentialType oauth`.
- Docker Desktop precisa ser aberto manualmente depois de reiniciar a máquina antes de `eng/check-linux.sh`/`gate-linux.sh`.
- O smoke test do DEV sempre avisa que o agente hospedado não alcança a API (Container Apps Environment interno); é esperado.

**Pendências para o usuário:**

- A service connection `SC-BOLETIM-DEV` está com `allPipelines` autorizado (feito por um admin em 19/10). O guardrail só não reprova porque o token não vê os metadados. O certo é um admin trocar por autorização explícita do pipeline 1024.
- Testar no DEV: o Administrador vê os dois ramos sem atribuição. Para testar como `OperadorContratada` é preciso um usuário B2B com atribuição Obra e/ou Manutenção.
- Dívida Menor da E09: truncamento da mensagem do 51070.

## Contexto e origem

Repositório `C:\Users\Caio\Desktop\repos\BoletimDiario`, `main` em `6f9169e` (no remoto). Handoff completo na seção E09 do roadmap; a visão restrita está documentada em `docs/infraestrutura-como-codigo.md` (Governança do pipeline).

## Por que registrar

Fecha o programa das quatro frentes e marca a primeira entrega de Manutenção e Obras no DEV. O curador deve atualizar o Estado (todas as frentes concluídas, DEV em `6f9169e`) e registrar o contorno do push e a armadilha da visão restrita da service connection.

## Limitações

Nenhum teste manual no DEV foi feito por esta sessão; a entrega foi confirmada só pelo pipeline (migration job e smoke tests). As decisões (a) a (c) do handoff da E09 não foram confirmadas explicitamente pelo usuário.
