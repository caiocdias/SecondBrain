---
type: capture
status: archived
created: 2026-11-20
capture_id: 35eb7be8-46be-4ffe-b3bf-4fd5b645a88a
---
# ZenyHotelManager - atualização m6-operacao-fechamento E12 (revisão humana)

## Conteúdo capturado

Complemento da captura [[2026-11-20 - ZenyHotelManager - atualização m6-operacao-fechamento E12 - cd8a9129]] (`capture_id` cd8a9129-3735-422c-a1de-d1765e65d474). **Prevalece sobre o trecho dela que diz "salvo a revisão humana"** e sobre o "próximo passo" dela. O curador integra; esta captura apenas propõe.

Decisões do usuário em 2026-11-20, na entrevista do fim do lote (E23 a E12), todas pelas opções recomendadas (linha H24 de "Hipóteses e decisões em aberto" do roadmap do M6):

- (a) A aresta `endofday -> reporting` fica com **três** operações da `ReportingApi`: snapshot, arquivo e `endOfDayPendingItems`. O `arquiteto` ajusta o texto da nota da E13.
- (b) `GET /api/v1/reports/archive` **continua sem URL assinada na lista**; o download sai pelo `files`, com trilha.
- (c) O ruído das pendências `FNRH_SUBMISSION_PENDING`, quando a FNRH está sem integração (Q-12), é tratado no **M8**, agrupando por tipo enquanto a FNRH estiver desligada. O `arquiteto` inclui isso no M8.
- (d) A **revisão humana da E12 foi aprovada**. Com isso, o M6 e a Fase 1 da SPEC estão concluídos, sem ressalva pendente.

Estado novo: merge local na `main` em `93b3124` (merge: E23, E13 e E12), seguido do `8450920` (registro das decisões do usuário e da aprovação do gate E12). O push fica com o usuário. Próximo passo: sincronizar o roadmap do M7 com o código.

### 1. `ZenyHotelManager - Estado por marco` (substitui o item do M6 da captura anterior no trecho abaixo)

- O M6 e a Fase 1 estão **concluídos, com a revisão humana da E12 aprovada** em 2026-11-20 (o histórico do roadmap registra a conclusão como 2026-11-21). O merge na `main` é local, em `93b3124`, seguido do `8450920`; o push fica com o usuário.
- As decisões "tomadas pelo orquestrador" sobre a E13 e a E23 ficam confirmadas pelo usuário nos pontos (a) e (b) acima; o ruído de pendências da FNRH vai ao M8 (ponto c).
- Próximo passo: sincronizar o roadmap do M7 com o código (regra 2 de `docs/roadmaps/README.md`).

### 2. Hub `ZenyHotelManager`, seção "Estado" (substitui o trecho "salvo a revisão humana da E12" e o próximo passo)

- Onde o texto proposto na captura anterior diz "salvo a revisão humana da E12" e "Próximo passo: revisão humana da E12 e sincronizar o M7", leia: M6 concluído e Fase 1 encerrada, revisão humana da E12 aprovada, merge local na `main` em `93b3124` e `8450920` (sem push); próximo passo: sincronizar o roadmap do M7 com o código.

### 3. `ZenyHotelManager - Módulo endofday` (complementa)

- A aresta `endofday -> reporting` tem três operações da `ReportingApi`: snapshot, arquivo e `endOfDayPendingItems` (decisão a).
- A lista do arquivo (`GET /api/v1/reports/archive`) devolve ids, sem URL assinada; o download é pelo `files`, com trilha (decisão b).
- Com a FNRH sem integração (Q-12), cada submissão acumulada gera uma pendência `FNRH_SUBMISSION_PENDING` em cada fechamento; o agrupamento por tipo, enquanto a FNRH estiver desligada, fica para o M8 (decisão c).

## Contexto

Registro das decisões do usuário no fim do lote E23-E12 do M6 do ZenyHotelManager, publicado pelo escriba a pedido do orquestrador, conforme a regra de atualização do `CLAUDE.md` do projeto.

## Origem

- Projeto: ZenyHotelManager, repositório `/home/caio/repos/ZenyHotelManager`, worktree `/home/caio/repos/ZenyHotelManager/.worktrees/m6-operacao-fechamento`, branch `roadmap/m6-operacao-fechamento`.
- Fonte: linha H24 de "Hipóteses e decisões em aberto" em `docs/roadmaps/roadmap-m6-operacao-fechamento.md`, commit `8450920` (já na `main` local, sem push).
- Decisões do usuário em 2026-11-20 (entrevista do fim do lote), repassadas no pedido do orquestrador.

## Por que registrar

A captura da E12 afirmava a conclusão "salvo a revisão humana" e deixava as decisões (a) a (c) como do orquestrador; o curador precisa do estado final e das decisões confirmadas ao integrar o estado, o hub e a nota do `endofday`.

## Limitações e incertezas

- Não reli o roadmap: o conteúdo vem do pedido do orquestrador, que cita a linha H24.
- Não vi o texto atual das notas afetadas; os blocos dizem "substitui" ou "complementa" sem posições exatas.
- Os ajustes do `arquiteto` (texto da nota da E13 e inclusão no M8) ainda não foram verificados como feitos.
- O caminho do worktree é local e pode sumir depois do merge.

## Possíveis conexões

- [[ZenyHotelManager]]
- [[ZenyHotelManager - Estado por marco]]
- [[ZenyHotelManager - Módulo endofday]]
- Capturas do mesmo marco: E12 (`cd8a9129`), E13 (`a78fbc91`) e E23 (`c0ccfce5`).
