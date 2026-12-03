---
type: capture
status: archived
created: 2026-11-19
capture_id: cbcd0417-63ba-4c78-a9d6-b79812ea8b42
---
# ZenyHotelManager - atualização m6-operacao-fechamento E22 (hora prevista de chegada e early check-in)

## Contexto

Fechamento da E22 do M6 ("Hora prevista de chegada e prioridade do early check-in"), executada pelo orquestrador na branch `roadmap/m6-operacao-fechamento` do repositório `/home/caio/repos/ZenyHotelManager`.

- Commits `29d445e` (início, com a divisão da E09 pela H23) a `059cce4` (correção final da rodada 1); fechamento com o handoff em `1a19c36`. Não integrados na `main`; o merge vem no fim do lote.
- Complementa as capturas pendentes do M6 (esta vale sobre elas e sobre as notas no que tratar do mesmo assunto), em especial a "revisão do arquiteto (E04 e E19 a E22)" (origem da etapa, H17 e H20) e as de E02 e E03 (`ArrivalsByRoom`, `assignedRooms`, D3 da E03).
- Natureza do texto: resumo do escriba da seção "E22" e do "Evidências e handoff" de `docs/roadmaps/roadmap-m6-operacao-fechamento.md`, da hipótese H23 e do índice. Decisões D1, D2, D4 e D8 foram tomadas pela opção recomendada, são revisáveis e ainda não foram confirmadas pelo usuário. A H23 foi decidida pelo usuário.
- Plano: `docs/superpowers/plans/2026-11-19-m6-operacao-fechamento-e22.md` (2 fatias). Revisão de arquitetura aprovada com notas na rodada 1 (rodada 0 bloqueada por 4 Importantes: Task 1 sem a porta e o JDBC da consulta e acima de 12 arquivos; hora fora do retrato da história e da trilha; hora fora da exportação do titular, RF-HOS-07; troca do tipo de `arrivalsByRoom`, que quebraria o teste da E02). A ARCHITECTURE §6.1 passou a citar a hora prevista na releitura das chegadas.

## Conteúdo capturado

### 1. [[ZenyHotelManager - Módulo reservations (ciclo de vida, alocação, grupos e busca)]]: complementa

Resumo do agente, a partir do handoff:

- **Campo:** `expectedArrivalTime` (`LocalTime`, hora local do hotel, opcional) na criação (`ReservationRequest` da agrupadora, ou seja, em cada reserva), na alteração (`ReservationChangeRequest`) e nas respostas (`ReservationResponse` e `ReservationStateResponse` do histórico). Formato fora de `HH:mm`/`HH:mm:ss`: `400 VALIDATION_FAILED` no campo (regra da E20).
- **Coluna e migração:** `reservations.reservation.expected_arrival_time`, migração `V2026_11_19_1700` (coluna opcional, sem apagar dados).
- **D2 (decisão, opção recomendada):** na alteração, ausente ou `null` **apaga** a hora (substituição, como `specialRequests`). Alternativa descartada: "ausente mantém", que exigiria distinguir ausente de `null` só neste campo.
- **D3:** mudar só a hora não recalcula noites, não mexe em inventário nem em alocação e não passa pelo desconto. Vale também para a reserva `IN_HOUSE` e para a do pick-up.
- **D4 (decisão, opção recomendada):** a mudança entra em `ReservationFields.changed` e no retrato da história e da trilha; a hora entra na exportação do titular. O `ReservationChanged` sai com `changedFields = ["expectedArrivalTime"]`, sem campo novo no evento, e o `fnrh` registra um `UPDATE_RESERVATION`, como numa alteração só de `specialRequests`. Custo: um envio a mais à FNRH sem dado novo para ela; o `fnrh` poderia filtrar por `changedFields` (decisão do `arquiteto`).
- **D1:** a hora aceita segundos, ao contrário dos horários do `hotel`, que são em minuto inteiro.
- **D5:** pick-up, rooming list e walk-in não recebem a hora.
- **`ReservationsApi.expectedArrivalTimes(ids)`:** devolve só id e hora, sem permissão, trava nem dado de hóspede. Atrás dela há uma porta e o `JdbcReservationQueries`, com guarda de lista vazia no store.
- **Formatos:** a trilha grava `LocalTime.toString()` (`"10:30"`); a API e o histórico devolvem `"10:30:00"`.
- A view `report_reservations` não tem a coluna (a E09 decide). O mapeamento da hora das OTAs fica para o M8 (a hora é local do hotel; o M8 converte na entrada).

Esta seção **complementa** a nota (acrescenta o campo, as regras D2 a D4 e a porta); não substitui texto existente, salvo onde a nota listar os campos de alteração, que passam a incluir a hora.

### 2. [[ZenyHotelManager - Módulo housekeeping]]: complementa

- `ArrivalsByRoom.arrivalTimesByRoom(date)` devolve a **menor hora prevista por UH** (usa `ReservationsApi.expectedArrivalTimes`; ordem no fuso do hotel, `HotelApi.timezone()`). O `arrivalsByRoom` não mudou.
- `SuggestionTask` ganhou `arrivalTime` e `earlyCheckIn`, com `require` no `init` (coerência entre os dois campos; o texto exato da condição não consta do handoff).
- **Ordem nova da sugestão** (substitui a ordem só por chegadas da E03, que adiou o early pela H17): early (hora estritamente antes do `checkInTime` da política) → chegadas por hora → chegadas sem hora → demais tarefas; depois, prioridade, andar, local e id.
- **D8 (decisão, opção recomendada):** a chegada atrasada (tarefa de chegada de uma reserva com hora anterior ao `checkInTime`) também sai early.
- RN-13: o dado que a governança recebe não contém nome, documento nem contato; testado por assinatura da `expectedArrivalTimes` e pelo conjunto exato de chaves da resposta da sugestão.
- A governança continua sem escutar eventos de reserva (H19 b).

### 3. [[ZenyHotelManager - Estado por marco]]: substitui o estado do M6

- M6 passa a **23 etapas**: a E09 foi dividida em E09 e **E23** pela H23 (decisão do usuário, 2026-11-19, entrevista de abertura do lote E22-E23, pelas opções recomendadas): (a) E09 fica com views, painel do dia, relatórios de governança e manutenção, exportação CSV/XLSX e relatório de pendências; a E23 (dep. E09) fica com o snapshot `DailyStatistics` (`snapshotDailyStatistics`) e o arquivo dos PDFs da data (`archiveDayReports`, gravação pelo servidor na `FilesApi`, templates, índice e `GET /api/v1/reports/archive`); a E13 passa a depender da E23; (b) XLSX com **fastexcel** (`org.dhatim:fastexcel` na produção e `fastexcel-reader` só nos testes), pelo catálogo; (c) os PDFs arquivados, que trazem nome de hóspede, são **anexo sensível** do `files` (cifrados no bucket, servidos só pelo servidor com token e trilha), o que fecha a dúvida da H6.
- M6 E22 `#concluida`, só na branch do M6, sem merge na `main` (como E01, E02, E03, E04, E05, E06, E18 a E21 e E19). **17 etapas concluídas**: E01 a E06, E10, E11, E14 a E22 (E19 e E22 incluídas; conferido pelo índice).
- Pendentes (segundo o pedido): E07, E08, E09, E23, E13 e E12. Observação: no roadmap lido (worktree, `1a19c36`) a E07 já aparece `#em-andamento` no índice e no título da seção, então a E07 já foi iniciada; confirmar o estado real antes de integrar.
- Dependências: E12 depende de E06, E13, E14, E15, E16, E17, E18, E20, E21 e E22; E13 depende de E23 e E11.
- Definição global de pronto: a linha de governança está marcada (inclui "early check-in primeiro, pela hora prevista de chegada da reserva").
- Gate: `./gradlew build` em `322b3f6`, 1ª rodada com 1 falha intermitente em `SerproFnrhGatewayAttackTest` (sem diff na etapa em `fnrh`), que passou isolada; 2ª rodada `BUILD SUCCESSFUL`, 4613 testes, 0 falhas. Em `059cce4`: `BUILD SUCCESSFUL`, 4622 testes, 0 falhas.
- `check-api-breaking.sh`: sem `ERR` (só campos opcionais novos). `check_test_integrity.py --base 72f1217`: exit 0, sem apontamento. `osv-scanner` 2.7.1: 0 Critical, 0 High, 2 Medium e 3 Low, todos anteriores (commons-lang3 3.16.0 no buildscript, opentelemetry-api 1.62.0, logback-core 1.3.16); lockfiles sem mudança.
- Revisão final (`revisor-seguranca`, opus): aprovado com ressalvas, sem Crítico nem Importante, 6 Menores (3 de teste já cobertos pelo testador; `"10:30"` na trilha contra `"10:30:00"` na API; o aviso ao front; a hipótese do stub compartilhado da FNRH). Re-revisão escopada `322b3f6..059cce4` aprovada.
- Commits: Task 1 `3c4a451`; Task 2 `322b3f6`; testador `4882637` (13 testes novos em 4 classes: pick-up de bloqueio, exportação pela aprovação, trilha lida pela chave, RN-13 com conjunto exato de chaves, precedência do early, hora gravada pela API, porta com lista vazia); correção `059cce4`; fechamento `1a19c36`.
- Testes sem atacar: `AssignmentPlanEarlyArrivalTest` assume que o `checkInTime` não fica perto da meia-noite (padrão 14:00).
- Pauta do `arquiteto`: ver seção 6.

### 4. Hub [[ZenyHotelManager]], seção "Estado": substitui o texto do M6

Texto sugerido: "M6 (23 etapas; a E09 foi dividida em E09 e E23 pela H23, 2026-11-19): 17 `#concluida` (E01 a E06, E10, E11, E14 a E22), só na branch `roadmap/m6-operacao-fechamento`, sem merge na `main` nas etapas feitas depois da M5; pendentes E07, E08, E09, E23, E13 e E12. Decisões do usuário de 2026-11-19: XLSX com fastexcel; PDFs arquivados do fechamento como anexo sensível do `files`." Também em "Próximos passos": o item do `orquestrador` passa a "E07 e demais"; o `arquiteto` ganha a pauta da E22.

### 5. Avisos ao front desktop (acrescentar a "Próximos passos" do hub)

- A **alteração de reserva precisa reenviar `expectedArrivalTime`**, ou a hora é apagada (D2).
- A **criação aceita** o campo, em cada reserva da agrupadora.
- A **resposta e o histórico trazem `"HH:mm:ss"`**; entrada fora de `HH:mm`/`HH:mm:ss` dá `400 VALIDATION_FAILED`.

### 6. Nota para o arquiteto

- Falha intermitente em `SerproFnrhGatewayAttackTest.kt:171` (502 lido como `UNKNOWN_OUTCOME`), vista uma vez no gate em `322b3f6`, sem diff da etapa em `fnrh`; passou isolada. **Hipótese** da revisão final (não verificada): interferência do `FnrhTestServer` compartilhado, já que as alterações de reserva dos testes geram `UPDATE_RESERVATION`.
- Filtrar `UPDATE_RESERVATION` por `changedFields` no `fnrh` (custo da D4).
- Pick-up, rooming list e walk-in sem a hora (D5); `report_reservations` sem a coluna (E09); hora das OTAs no M8.

## Origem

- Projeto: ZenyHotelManager, `/home/caio/repos/ZenyHotelManager`, worktree `/home/caio/repos/ZenyHotelManager/.worktrees/m6-operacao-fechamento`, branch `roadmap/m6-operacao-fechamento`, commits `29d445e`..`1a19c36`.
- Arquivos: `docs/roadmaps/roadmap-m6-operacao-fechamento.md` (seção "E22", "Evidências e handoff", H17, H20, H23, índice e Definição global de pronto); plano `docs/superpowers/plans/2026-11-19-m6-operacao-fechamento-e22.md` (indicado no pedido; não lido pelo escriba).
- Pedido do orquestrador do lote, por subagente `brain-escriba`, em 2026-11-19.

## Por que registrar

A E22 muda a reserva (campo, coluna, trilha, evento e FNRH), a ordem da sugestão da governança e o contrato que o front desktop consome, e divide a E09 em duas etapas, com decisões do usuário (fastexcel, anexo sensível). A branch ainda não foi integrada.

## Limitações e incertezas

- Texto derivado do roadmap e do handoff; o plano, o código, a ARCHITECTURE e as notas de tema atuais não foram lidos, então o trecho exato que cada item substitui ou complementa nas notas não foi conferido, e o texto exato do `require` de `SuggestionTask` não consta do handoff.
- O merge na `main` ainda não aconteceu; commits e caminhos só existem na branch do worktree.
- A contagem de 17 concluídas vem do índice e do pedido; o estado `#em-andamento` da E07 no roadmap lido diverge de "pendente" do pedido.
- A hipótese sobre o `FnrhTestServer` é do revisor, sem prova.

## Possíveis conexões

- [[ZenyHotelManager - Módulo reservations (ciclo de vida, alocação, grupos e busca)]]
- [[ZenyHotelManager - Módulo housekeeping]]
- [[ZenyHotelManager - Módulo fnrh]]
- [[ZenyHotelManager - Estado por marco]]
- [[ZenyHotelManager]]
