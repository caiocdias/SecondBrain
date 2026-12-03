---
type: capture
status: inbox
created: 2026-11-23
capture_id: b6d03f8c-4a73-48ab-8e7d-cac4d73d5520
---
# ZenyHotelManager - atualização m7-pagamentos-fiscal fim do lote E01-E14-E02

## Contexto

Resumo do agente: fim do segundo lote do M7 (2026-11-23), na branch `roadmap/m7-pagamentos-fiscal`, último commit `51c6097` ("Fecha a E02 do M7: Pix no provedor concluído"). O lote parou no limite de 3 etapas. Complementa as capturas do primeiro lote (`2026-11-21 ... E13`, `... fim do lote E13-E01 - 688396cc`, `... sincronização com o M6 - 99b9e258`) e as capturas das etapas deste lote.

## Conteúdo capturado

### 1. `ZenyHotelManager - Estado por marco` e hub `ZenyHotelManager` (seção Estado): complementa

- **Etapas concluídas no lote:** E01 (retomada do WIP do primeiro lote, interrompido a pedido do usuário em 2026-11-21), **E14** (envio de pedidos ao provedor) e **E02** (Pix no provedor). Estado do M7: E13, E01, E14 e E02 `#concluida`.
- **H10 (2026-11-23):** divisão da E02 (lado `payments` fica na E02; lado `billing` vira a etapa nova **E15**, que depende da E02; a E04 passa a depender de E02, E03 e E15). Decisão delegada pelo usuário ao orquestrador (opção recomendada). Decisão H9 (divisão da E01 e criação da E14) é de 2026-11-21 e foi do usuário.
- **Instrução do usuário (2026-11-23):** "pode substituir a revisão humana pela opção recomendada" (revisão humana delegada ao orquestrador, que a aplicou na E02 e na H10). As decisões continuam revisáveis.
- **Capturas publicadas no lote:** `2026-11-23 - ZenyHotelManager - atualização m7-pagamentos-fiscal E01 - 1985b140`, `... E14 - e9a1a4e4`, `... E02 - b393d9ac` e esta de fim de lote.
- **Merge:** local na `main` em 2026-11-23, push pendente do usuário (o commit de merge não constava no pedido).
- **Próxima etapa elegível:** E15 (depende da E02) ou E03 (depende de E01 e E14). Depois: E04, E05, E06 a E08 `#pendente`; E09, E10 e E11 `#bloqueada` (Q-05, Q-13, Q-02/Q-03); E12 gate.
- **Pendências que atravessam etapas (donos):**
  - **E05:** intenção `PENDING` segurada por divergência (`AMOUNT_MISMATCH`/`DUPLICATE_END_TO_END_ID`), hoje sem tela nem fluxo.
  - **E09:** autenticação real do webhook (mTLS, assinatura; mexe na cadeia do `shared`), `NOT_FOUND` do PSP real (`SENT` + `NOT_FOUND` fica `PENDING`; `NotFound` só com prova), contrato de tempo do adaptador (ARCHITECTURE §12.2).
  - **E12:** limite de corpo no Caddy, métricas de webhook e de verificação, coerção de escalares do Jackson nos outros DTOs (a E02 só blindou o `txid` do webhook) e `log.debug` do `ApiExceptionHandler` (pode citar trecho do corpo).
  - Herdadas de antes: M8 E17 (advisories do `osv-scanner`: 2 Medium e 3 Low anteriores ao M7, 0 Critical e 0 High).

## Origem

- Repositório: ZenyHotelManager (`/home/caio/repos/ZenyHotelManager`, worktree `.worktrees/m7-pagamentos-fiscal`), branch `roadmap/m7-pagamentos-fiscal`, commit `51c6097`.
- Fonte: resumo do orquestrador no pedido de publicação e o handoff da E02 em `docs/roadmaps/roadmap-m7-pagamentos-fiscal.md` (lido pelo escriba).

## Por que registrar

Dá ao curador o estado do M7 ao fim do lote, as decisões delegadas e o dono de cada pendência que atravessa etapas, para atualizar o estado por marco e o hub.

## Limitações e incertezas

- O commit de merge na `main` não foi informado; a captura registra só "merge local na `main` em 2026-11-23, push pendente do usuário".
- O escriba não reexecutou testes nem gates; os detalhes técnicos das etapas estão nas capturas de cada uma.

## Possíveis conexões

[[ZenyHotelManager - Estado por marco]], [[ZenyHotelManager]].
