---
type: capture
status: archived
created: 2026-11-18
capture_id: 86776ea1-07fd-4682-b36c-4312bf66cf9d
---
# ZenyHotelManager - atualização m6-operacao-fechamento revisão do arquiteto (E04 e E19 a E22)

## Conteúdo capturado

Resultado da revisão do roadmap M6 pelo `arquiteto` (skill `development-roadmap`, modo atualização), que cumpre a pauta pedida na captura do fim do lote E18–E03. Abaixo vai o texto novo ou alterado, separado por nota de tema afetada. Cada bloco diz se substitui ou complementa a nota.

### 1. Para a nota "ZenyHotelManager - Estado por marco" (complementa a subseção do M6)

- O M6 passa de 18 para **22 etapas**. Estado: E01, E02, E03, E10, E11 e E14 a E18 `#concluida`; E04 a E09, E12, E13 e E19 a E22 `#pendente`.
- **Divisão da E04 (H18 a, H21 a):**
  - A E04 manteve o ID e passou a se chamar "Máquina de estados, ações online e conclusão da tarefa".
  - A nova **E19**, "Comandos offline, conflito RN-22 e feed da camareira", depende da E04.
  - Os nomes E04a e E04b sugeridos no fim do lote não foram usados por dois motivos: o verificador `check_roadmap.py` só aceita `E` seguido de dígitos, e a skill não reutiliza nem renumera IDs.
- **Etapas novas de manutenção transversal**, no bloco "Manutenção transversal", que pela ordem do documento rodam antes da E04:
  - **E20**, "Entrada estrita no corpo, na query e no caminho, e `required` no contrato";
  - **E21**, "Erros de trava e logs restantes".
- **Etapa nova E22**, "Hora prevista de chegada e prioridade do early check-in". Depende de E03 e E20.
- **Dependências:**
  - E05 e E06 passaram a depender da E19.
  - O gate E12 depende de E06, E13, E14, E15, E16, E17, E18, E20, E21 e E22.
- **Revisão humana:** sim em E04, E19 e E20; não em E21 e E22.
- **Ordem esperada do próximo lote** (limite de 3 etapas):
  1. E20, que para na revisão humana;
  2. depois E21 e E04, parando na revisão humana da E04;
  3. depois E19.

### 2. Para o hub "ZenyHotelManager" (Estado, Próximos passos e Perguntas abertas)

- **Estado:** "M6 (22 etapas): E01, E02, E03, E10, E11 e E14 a E18 `#concluida`; demais `#pendente`".
- **Próximos passos:**
  - O usuário commita a revisão dos documentos, se quiser, e roda `claude --agent orquestrador`, que começa pela E20.
  - Avisar o front desktop quando a E20 entrar: `""` em UUID passa a dar `400`, e o SDK regenerado passa a exigir os campos `required`.
- **Perguntas abertas:**
  - A pauta do `arquiteto` do fim do lote E18–E03 está cumprida: divisão da E04, SPEC §8.3/§8.4, ARCHITECTURE §6.1, exceção D11, early check-in e pendências transversais.
  - Fica pendente para a sincronização do M8: mapear a hora de chegada das OTAs para a hora prevista da reserva (E22).

### 3. Decisões do usuário (H20)

Para "Estado por marco" e para as notas citadas em cada item. Vêm da entrevista do `arquiteto` em 2026-11-18, e todas seguiram a opção recomendada.

- **(a)** O early check-in entra numa etapa nova do M6, antes do gate (E22), porque a RF-GOV-03 é da Fase 1.
- **(b)** O `reservations` guarda a hora prevista de chegada, opcional, em hora local do hotel.
  - O early é derivado: é a chegada prevista antes do `checkInTime` da política.
  - A sugestão de distribuição põe o early primeiro e depois as chegadas por hora; entre as chegadas, as sem hora ficam por último.
- **(c)** As pendências transversais da E18 e da E01 rodam antes da E04 (E20 e E21).
- **(d)** O contrato marca `required` em todos os schemas de request com campo exigido pelo servidor. O `ERR` do oasdiff ("propriedade de request passou a ser obrigatória") é aceito uma única vez, na E20.

### 4. Decisões do `arquiteto` (H21, revisáveis; não confirmadas pelo usuário)

- Divisão E04/E19, com o motivo dos IDs registrado no item 1.
- Manutenção em duas etapas (E20 e E21), para que cada uma caiba em até 3 fatias.
- `40P01` e `55P03` que escapam de um caso de uso dão `409 CONCURRENT_UPDATE`, retentável e sem mensagem do banco. No offline, continua `COMMAND_FAILED`.
- `LocalTime` entra na leitura estrita (`HH:mm` ou `HH:mm:ss`).
- E05 e E06 dependem da E19.
- SPEC §8.3 corrigida: `HousekeepingTaskCompleted` não tem consumidor na Fase 1. O status da UH muda pela chamada síncrona à `RoomsApi`.

### 5. Para a nota "ZenyHotelManager - Convenções de API" (complementa)

- **Erros** (ARCHITECTURE §7, linha "Erros"):
  - Referência inexistente no corpo dá `400 …_UNKNOWN_…` (H16, decisão do usuário de 2026-11-17).
  - Referência existente que viola regra dá `422`.
  - Exceção confirmada pelo usuário (H19 c): quando a referência é validada contra um conjunto que depende da data (a escala), a ausência dá `422`. O único caso é `422 ASSIGNMENT_EMPLOYEE_NOT_SCHEDULED` (M6 E03, D11).
- **Concorrência:** `409 CONCURRENT_UPDATE` para `40P01`/`55P03` (a cumprir pela E21).
- **Contrato:** nos requests, o `required` é gerado do DTO, com a quebra única aceita na E20.
- **Datas e valores**, extensão a cumprir pela E20:
  - query e caminho aceitam só ISO-8601, com `400 VALIDATION_FAILED` apontando o parâmetro;
  - `StorableRange` é recusado também no corpo e nos parâmetros;
  - `LocalTime` passa a ter leitura estrita;
  - fracionário em campo inteiro e `""` em UUID dão `400 VALIDATION_FAILED` com `INVALID_FORMAT`.

### 6. Para a nota "ZenyHotelManager - Módulo housekeeping" (complementa a parte da futura E04)

**E04 (online):**
- Todas as transições da SPEC §8.4, inclusive `ASSIGNED → PENDING`, `REJECTED → IN_PROGRESS` e `REFUSED → ASSIGNED`.
- Instantes em ordem.
- Permissão de execução própria: `OWN` na Camareira, `ALL` na Governanta e no Gerente.
- Transição inválida dá `409`, no padrão `…_TRANSITION_NOT_ALLOWED`.
- O checklist usa a versão publicada vigente; a `ChecklistsApi` ganha essa consulta.
- `markClean` só com UH Suja. Com UH Limpa/Inspecionada, ou em tarefa de área, a UH não muda (H18 d).
- Recusa por não perturbe em UH vaga não chama `setServiceFlag`.
- A observação de ocupação ganha método na `RoomsApi`.
- `recordDone` corrigido.
- Evento `HousekeepingTaskCompleted`.
- Tópico `housekeeping`.
- Ordem de trava: tarefa → execução → UH.
- Armadilha: dar `OWN` a `housekeeping.tasks.read` vazaria a lista, o plano e o tópico. O precedente do `checklists` usa a permissão de execução nas fontes offline.

**E19 (offline):**
- Comandos `housekeeping.<verbo>-task`.
- `CLOCK_SKEW_EXCEEDED` é alerta: o comando é aplicado. Os instantes são `max(occurredAt corrigido, última transição)`.
- No iniciar, vale o `versionId` do checklist que está no aparelho.
- O histórico de posse é gravado na atribuição, na reatribuição, na retirada e no cancelamento.
- Conflito RN-22 da ex-dona: o comando é aplicado com alerta e registrado, inclusive as respostas do checklist, e a tarefa fica marcada. Há aviso com tipo novo no catálogo do `notifications`. Tarefa e UH não mudam.
- Quem nunca foi dona recebe `REJECTED`.
- Fonte `housekeeping-tasks`:
  - sem `notes` e sem dado de hóspede;
  - inclui tarefas abertas de datas anteriores;
  - manda tombstone quando a tarefa sai do escopo.

**SPEC §8.3 e ARCHITECTURE §6.1 (H19 b):**
- A governança não escuta `Reservation*`, `GuestCheckedIn` nem `GuestCheckInUndone`. Escuta só `GuestCheckedOut`, `RoomMoved` e `BusinessDateAdvanced`.
- A SPEC §8.4 registra `ASSIGNED → PENDING`: a tarefa é recolhida na republicação, e só se ainda não andou.

### 7. Para a nota "ZenyHotelManager - Módulo reservations (ciclo de vida, alocação, grupos e busca)" (complementa)

- Fica decidida a hora prevista de chegada (`expectedArrivalTime`, SPEC §8.2.6), a implementar pela E22.
- Mudar só a hora não muda preço, inventário nem alocação.

### 8. Para a nota "ZenyHotelManager - Docker, observabilidade e CI" (complementa)

A E21:
- troca o `OFF` do logger `JdbcTemplateStorageAccessor` do ShedLock por um filtro que descarta só os eventos com exceção;
- tira a mensagem do log de `OutboxMetrics`, `FileOrphanPurgeJob`, `ProvisionalReservations` e `InventoryHorizonJob`;
- captura a `JOSEException` em `FcmPushGateway.requestAccessToken`.

## Contexto

Sessão `claude --agent arquiteto` de 2026-11-18, com a skill `development-roadmap` no modo atualização, para cumprir a pauta deixada pelo fim do lote E18–E03 do M6.

Esta captura **complementa** as capturas pendentes abaixo. Quando divergirem sobre a pauta do `arquiteto` e o índice do M6, esta vale; em particular, os nomes E04a/E04b da captura do fim do lote foram substituídos por E04 e E19.

- [[2026-11-18 - ZenyHotelManager - atualização m6-operacao-fechamento fim do lote E18-E03 - af1936ea]] (`capture_id` af1936ea-7281-4cf4-b844-bc40f92f06dd), que pedia esta pauta
- [[2026-11-18 - ZenyHotelManager - atualização m6-operacao-fechamento E03 - 493d72a8]] (`capture_id` 493d72a8-ca6c-4287-87d7-34dd52154c9f)
- [[2026-11-18 - ZenyHotelManager - atualização m6-operacao-fechamento E02 - f7e6203c]] (`capture_id` f7e6203c-7ba7-4e92-be3d-8a8344202972)
- [[2026-11-18 - ZenyHotelManager - atualização m6-operacao-fechamento E01 (refação) - 3bd9134b]] (`capture_id` 3bd9134b-ce47-42ae-b409-5e8e182f322b)
- [[2026-11-17 - ZenyHotelManager - atualização m6-operacao-fechamento E18 (refação) - 6f1c16c9]] (`capture_id` 6f1c16c9-e829-439f-8fdd-15aec4417f56)

## Origem

- Projeto ZenyHotelManager, repositório `/home/caio/repos/ZenyHotelManager`, branch `main`, HEAD `f992696`.
- Arquivos alterados na árvore de trabalho (`git diff --stat`: 4 arquivos, 333 inserções, 52 remoções):
  - `docs/roadmaps/roadmap-m6-operacao-fechamento.md`: H17 a H21; "Contexto confirmado" renomeado para "Base técnica do próprio M6"; índice; seções E04, E19, E20, E21, E22, E05, E06, E08 e E12; definição global de pronto; histórico.
  - `docs/SPEC.md`: §8.2.6, §8.3 e §8.4.
  - `docs/ARCHITECTURE.md`: §6.1 e as linhas "Contrato", "Erros", "Concorrência" e "Datas e valores" da §7.
  - `docs/roadmaps/README.md`: M6 com 22 etapas e entrada no histórico.
- O conteúdo veio do pedido de quem despachou esta captura, que resumiu a sessão do `arquiteto`.

## Por que registrar

Para o curador atualizar o estado do M6 (22 etapas, nova ordem do lote), as decisões H20 (do usuário) e H21 (do `arquiteto`) e as notas de convenções de API, housekeeping, reservations e observabilidade. Assim, o próximo `orquestrador` começa pela E20 com a referência certa.

## Limitações e incertezas

- **As mudanças estão na árvore de trabalho, sem commit.** A HEAD `f992696` não as contém; o usuário decide o commit. Até lá, o texto nos documentos do repositório pode mudar ou ser descartado.
- O texto desta captura reproduz o resumo do despachante. Só conferi a lista de arquivos alterados (`git diff --stat`); não li cada trecho dos documentos.
- As decisões H21 são do `arquiteto` e revisáveis; não têm confirmação do usuário.
- Os textos propostos para o hub descrevem a mudança; a redação final é do curador.

## Possíveis conexões

- [[ZenyHotelManager]]
- [[ZenyHotelManager - Estado por marco]]
- [[ZenyHotelManager - Módulo housekeeping]]
- [[ZenyHotelManager - Convenções de API]]
- [[ZenyHotelManager - Sincronização offline]]
- [[ZenyHotelManager - Módulo reservations (ciclo de vida, alocação, grupos e busca)]]
- [[ZenyHotelManager - Docker, observabilidade e CI]]
- [[Decidir pendências do usuário por entrevista com opção recomendada]]
