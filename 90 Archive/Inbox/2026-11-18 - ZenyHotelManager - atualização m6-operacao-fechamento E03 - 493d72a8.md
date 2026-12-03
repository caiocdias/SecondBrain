---
type: capture
status: archived
created: 2026-11-18
capture_id: 493d72a8-ca6c-4287-87d7-34dd52154c9f
---
# ZenyHotelManager - atualização m6-operacao-fechamento E03

Captura de fechamento da etapa E03 (distribuição sugerida e publicação) do M6. Cada item diz qual nota de tema afeta e se complementa ou substitui. Complementa as capturas pendentes irmãs [[2026-11-17 - ZenyHotelManager - atualização m6-operacao-fechamento E18 (refação) - 6f1c16c9]], [[2026-11-18 - ZenyHotelManager - atualização m6-operacao-fechamento E01 (refação) - 3bd9134b]] e [[2026-11-18 - ZenyHotelManager - atualização m6-operacao-fechamento E02 - f7e6203c]]; as três valem junto com esta sobre as notas de tema.

## Conteúdo capturado

Resumo do agente, a partir do handoff da E03, da H17 e do plano da etapa (origem abaixo). Os "como" e "por quê" são os registrados nesses documentos.

### 1. Nota "ZenyHotelManager - Módulo housekeeping" (complementa)

Acrescentar a seção nova **"Distribuição: AssignmentPlan (M6 E03)"** com o texto abaixo.

**Algoritmo** (`AssignmentSuggester`, em `housekeeping/domain`; função pura, ids próprios `AttendantId`; heurística gulosa e determinística, não ótima):

1. Ordena as tarefas por chegada (desc), prioridade (desc), andar em ordem natural (números como números, depois texto, depois sem andar), número da UH ou nome da área e id.
2. Distribui os andares inteiros, do maior total de créditos para o menor, cada um para a camareira menos carregada (desempate por nome e depois id).
3. Rebalanceia: se a diferença entre a mais e a menos carregada passar do maior crédito de uma tarefa, move tarefas de crédito > 0, a de menor crédito primeiro, da mais para a menos carregada, até cumprir o limite. O término é provado pela queda da soma dos quadrados das cargas; termina também com créditos 0.
4. A ordem de execução de cada camareira segue a do passo 1.

Garantia: a diferença de créditos entre a mais e a menos carregada nunca passa do maior crédito de uma tarefa; se a distribuição gulosa dos andares inteiros já cumpre o limite, nenhum andar é dividido. Todas as áreas valem 0 crédito (D2 da E02); o grupo "sem andar" vai inteiro para uma camareira, sem custo (efeito conhecido). DND tira só a `STAYOVER` da UH no momento da sugestão (ela segue `PENDING`; a governanta pode acrescentá-la no ajuste). A chegada é recalculada na sugestão pelo `ArrivalsByRoom` (vale a recalculada, não a gravada). Early check-in adiado (H17, abaixo).

**Extrações da dívida da E02:** `application/ArrivalsByRoom.kt`, `application/HousekeepingAudit.kt` (saiu de `CleaningTypesService.kt`) e `application/HousekeepingConfiguration.kt` (`@Configuration` dos beans do módulo, inclusive o tópico de tempo real). O log da faxina programada pulada por tipo ou local inválido passou a `INFO`.

**Tabelas e migrações** (schema `housekeeping`):

- `V2026_11_18_1100` (cria `assignment_plan` e `assignment_plan_item`), `V2026_11_18_1101` (grants ao papel da aplicação) e `V2026_11_18_1102` (`assigned_employee_id` e `assignment_position` em `housekeeping_task`, nulos em `PENDING`, com CHECK de coerência).
- `assignment_plan`: `id` UUID, `business_date` único, status `DRAFT` ou `PUBLISHED`, `version`, carimbos, `published_at` e `published_by`; o banco recusa DELETE (planos nunca são apagados). `assignment_plan_item`: `plan_id`, `task_id` único por plano, `employee_id` nulável e `position`; aceita DELETE.

**Rotas** (`/api/v1/assignment-plans/{date}`):

- `POST …/suggest`: corpo com `employeeIds` opcional (subconjunto dos escalados, senão `422`); refaz o rascunho inteiro; exige `If-Match` quando o plano já existe (`428`/`412`); depois de publicado, volta a `DRAFT` e as tarefas só mudam na próxima publicação.
- `GET`: exige `housekeeping.tasks.read`.
- `PATCH` (com `If-Match`): move tarefa de camareira, acrescenta qualquer tarefa elegível (inclusive gerada depois da sugestão) e remove itens do rascunho (`remove` é diferente de "sem camareira"; remover tarefa fora do plano é ignorado em silêncio, como o contrato documenta).
- `POST …/publish` (com `If-Match`).
- Versão no `ETag`. A versão é comparada sob trava da linha do plano (`SELECT … FOR UPDATE`); a criação usa `INSERT … ON CONFLICT DO NOTHING` seguido do `FOR UPDATE`. Falha otimista numa tarefa durante a publicação dá `412`, nunca `500`.
- Recusas: `422 ASSIGNMENT_PLAN_DATE_INVALID`, `422 ASSIGNMENT_EMPLOYEE_NOT_SCHEDULED`, `422 ASSIGNMENT_TASK_NOT_ASSIGNABLE`, `400 ASSIGNMENT_UNKNOWN_TASK`, `404` no `PATCH` antes de existir plano; data malformada dá `400`. Trilha: `housekeeping.assignment-plan.suggest`, `.adjust` e `.publish` (a publicação registra a camareira antes e depois de cada tarefa alterada, só por ids).
- `GET /housekeeping-tasks` e o `GET` da tarefa passaram a expor `assignedEmployeeId` e `assignmentPosition`.

**Janela de datas e conteúdo do plano (D2):** a data do plano vai da data operacional até +7 dias; fora disso ou fora do `StorableRange` dá `422 ASSIGNMENT_PLAN_DATE_INVALID`. O plano de uma data que ficou para trás fica congelado (`suggest`, ajuste e publicação dão `422`). O plano da data operacional leva as tarefas `PENDING` ou `ASSIGNED` com `business_date` até essa data, inclusive as de datas anteriores (D4 da E02); o plano de data futura leva só as tarefas da própria data.

**Quem recebe tarefas (D1):** colaboradores na escala da data do setor `DepartmentKey.HOUSEKEEPING` (`StaffApi.daySchedule`); a publicação reconfere a escala. O `employeeIds` do `suggest` tira governanta e supervisoras; o ajuste manual aceita qualquer escalado. Sem o setor de governança (carga do `staff`), é `IllegalStateException` (invariante quebrada, sem código no contrato).

**Publicação e retirada (D7), tarefa que já andou, aviso:**

- Grava `assigned_employee_id`, `assignment_position` e `ASSIGNED`; a tarefa publicada sem camareira e a **retirada** voltam a `PENDING` (`ASSIGNED → PENDING`). Retirada, só neste sentido: tarefa `ASSIGNED`, dentro do conteúdo do plano pela D2 e ausente do rascunho. Tarefa de outra data fora do conteúdo do plano não é retirada.
- Tarefa em `IN_PROGRESS`, `PAUSED`, `AWAITING_INSPECTION`, `REJECTED`, `DONE`, `REFUSED` ou `CANCELLED` não entra na sugestão nem no ajuste (`422`) e nunca é tocada na publicação: item dela com a mesma camareira é ignorado (inclusive a diferença de posição); item que a daria a outra camareira recusa a publicação inteira (`422 ASSIGNMENT_TASK_NOT_ASSIGNABLE`, ids em `errors[]`, nada gravado); fora do rascunho, não conta como retirada.
- Aviso: `notifications.task-assigned`, uma notificação por camareira com mudança (tarefa incluída ou removida em relação ao que estava atribuído; quem saiu da escala também é avisado). Republicação sem mudança não avisa ninguém. Detalhes do texto no item 4.
- A resposta da publicação (`PublishResult`) traz a versão, a contagem de avisados e os "não avisados" (id e motivo `NO_USER` ou `NOT_DELIVERED`). O `housekeeping` não sabe se o usuário está inativo; vale só o retorno do `notify`.

**Tópico, permissão e decisões:** ver itens 3 e 5. Decisões D1 a D12 (todas do orquestrador sob a autorização noturna do usuário, pela opção recomendada da revisão de arquitetura, revisáveis):

- D1: quem recebe tarefas (escala do setor de governança; `employeeIds` opcional; colaborador sem usuário recebe tarefas mas não aviso).
- D2: janela e conteúdo do plano, acima.
- D3: chegada recalculada; early adiado (H17).
- D4: DND tira só a `STAYOVER`.
- D5: algoritmo guloso não ótimo.
- D6: o `suggest` refaz o rascunho inteiro; o `PATCH` acrescenta e remove. Alternativa descartada: `suggest` que preserve as atribuições vigentes (melhoria futura).
- D7: `ASSIGNED → PENDING` para a tarefa retirada, extensão da SPEC §8.4 que o `arquiteto` ainda deve registrar. "Refused → Assigned" (nova tentativa) fica com a E04.
- D8: aviso com a data e só números de UH e nomes de área.
- D9: tópico de tempo real `housekeeping`.
- D10: permissão `housekeeping.assignments.manage`.
- D11: exceção à H16 (colaborador inexistente e colaborador fora da escala dão o mesmo `422 ASSIGNMENT_EMPLOYEE_NOT_SCHEDULED`, porque a validação é pela escala; tarefa inexistente continua `400 ASSIGNMENT_UNKNOWN_TASK`). O motivo foi reescrito na revisão final: a premissa original ("`StaffApi` não busca por id") caiu com `StaffApi.employees(ids)`, e a exceção foi mantida por simplicidade.
- D12: a posição publicada fica gravada na tarefa, para o app da camareira (E04) manter a ordem mesmo depois de um novo `suggest`.

**H17 (decidida pelo orquestrador em 2026-11-18, autorização noturna do usuário, opção recomendada da revisão de arquitetura):** a prioridade de early check-in da RF-GOV-03 fica adiada. O `reservations` não guarda pedido de early nem hora prevista de chegada; a E03 cumpre "chegadas e early vêm primeiro" só para as chegadas. O `arquiteto` decide a etapa que leva o dado ao `reservations` e devolve o early à sugestão. Impacto: uma UH com early pedido é distribuída como chegada comum.

**Notas para a E04** (do handoff):

- Um rascunho com tarefa `DONE` ou `CANCELLED` dada a outra camareira recusa a publicação inteira; decidir se esse item deve ser ignorado.
- Endurecer o CHECK `ASSIGNED ⇒ camareira`.
- Desempatar por posição e depois id (uma tarefa que andou pode repetir a posição).
- Ligar `mark_offline_change` em `housekeeping_task`.
- Publicar as mensagens de tarefa no tópico `housekeeping`.
- Montar o feed das tarefas abertas de datas anteriores, com a data no cursor (adiado pela E03; a lista `GET /housekeeping-tasks` hoje filtra `business_date = :date`).
- Extrair `AssignmentPlanPublication` do `AssignmentPlansService` (cerca de 520 linhas).
- A resposta da publicação não lista as "retiradas" e a governanta não as vê no rascunho; o `422` de escala na publicação não traz o `employeeId` em `errors[]`.
- `employeeIds: []` deixa tudo sem camareira, e o contrato não diz isso.
- Não há teste de colaborador inativo escalado.
- O `HousekeepingTaskSchemaTest` (E02) ainda grava `PENDING` antigas no banco compartilhado.
- Menores aceitos: `If-Match` em branco dá `428` também na criação (consistente com o projeto); N+1 em `rooms.area` e `rooms.status` na sugestão.

### 2. Nota "ZenyHotelManager - Módulos hotel e staff" (complementa)

`StaffApi.employees(ids)`: nova, busca em lote de colaboradores por id, **sem permissão** (quem chama se autoriza). Nasceu da rodada 1 da Task 3 (ruling), para avisar quem saiu da escala entre a sugestão e a publicação. O `housekeeping` usa também `StaffApi.departments()` e `daySchedule`.

### 3. Nota "ZenyHotelManager - Tempo real (SSE)" (complementa)

Tópico novo `housekeeping`, com a permissão `housekeeping.tasks.read` (inscrição sem ela dá `403 PERMISSION_DENIED`). Mensagem `housekeeping.assignment-plan` com o payload padrão do `shared` (`type`, `id` do plano, `version`). Só a publicação do plano publica; `suggest` e `PATCH` não. O tópico é um bean registrado na `HousekeepingConfiguration` (`HousekeepingRealtime.TOPIC`) e está listado na ARCHITECTURE §10. A E04 reaproveita o tópico para as mensagens das tarefas.

### 4. Nota "ZenyHotelManager - Módulo notifications" (complementa)

Primeiro uso real do tipo `task-assigned` (`NotificationsTypes.TASK_ASSIGNED`, do catálogo do M2): quem avisa é o caso de uso de publicação do `housekeeping`, que passa a depender de `notifications` (o `notifications` não escuta eventos de negócio). Uma notificação por camareira com mudança. Título "Suas tarefas de DD/MM mudaram". Texto só com números de UH e nomes de área incluídos e removidos (nunca dado de hóspede), truncado em "e mais N" para caber no limite de 1000 caracteres do `notify`. "Não avisados": o colaborador sem usuário vinculado (`NO_USER`) ou cujo `notify` não produziu notificação, por exemplo painel desligado nas preferências ou usuário que não recebe (`NOT_DELIVERED`); a resposta da publicação os lista por id e motivo.

### 5. Nota "ZenyHotelManager - Segurança, autenticação e autorização" (complementa)

Permissão nova `housekeeping.assignments.manage` (D10): só escopo `ALL`, não sensível, nos modelos Gerente e Governanta. Sem ela, `suggest`, `PATCH` e `publish` dão `403` antes de qualquer recusa de estado. A leitura do plano exige `housekeeping.tasks.read` (a mesma do tópico `housekeeping`). A atribuição só vale para quem está escalado.

### 6. Nota "ZenyHotelManager - Schemas, migrações e views de relatório" (complementa)

Schema `housekeeping`: tabelas `assignment_plan` e `assignment_plan_item` e as colunas `assigned_employee_id` e `assignment_position` em `housekeeping_task` (migrações `V2026_11_18_1100..1102`, acima). A última migração agora é `V2026_11_18_1102`; **a próxima precisa de versão posterior a ela** (`outOfOrder` desligado). `DatabaseRolesTest` foi atualizado.

### 7. Nota "ZenyHotelManager - Testes de integração" (complementa)

- **Planos que toleram dados alheios:** o banco compartilhado recebe avanços de data e gera tarefas para o hotel inteiro, e os planos nunca são apagados (a janela só tem 8 datas). Os testes de plano afirmam só sobre as próprias UHs, colaboradores e tarefas; quando o plano da data já existe, fazem `GET` e mandam `If-Match`; restringem as camareiras com `employeeIds` às do próprio teste; o plano da data operacional só é usado sem publicar; nunca contam `audit.audit_entry`, tarefas ou notificações de forma global.
- **Criação de plano no banco isolado:** os casos que exigem data sem plano (o primeiro `suggest`, que cria o plano, e a corrida de criação) rodam no banco isolado do fechamento (`@EndOfDayIntegrationTest`, com `EndOfDayTestRuns.settle(context)`), escolhem a primeira data da janela sem plano e falham com mensagem clara se não houver nenhuma.
- **`@Timeout(SEPARATE_THREAD)`** nos testes do algoritmo, para laço potencialmente infinito (com a thread normal, o timeout não interrompe um laço que não responde); a rodada 1 da Task 1 acrescentou isso e os casos de fronteira.
- **Queda de energia no meio da Task 2:** derrubou a máquina; a Task 2 foi refeita do zero, sem perda (nada commitado se perdeu).
- Determinismo das corridas: latch ou `pg_blocking_pids`, sem `sleep` cego. O teste de tempo real (`AssignmentPlanRealtimeTest`) usa contexto `RANDOM_PORT` próprio, como o `RealtimeStreamTest`. O setor de governança ausente só tem teste de unidade, com `StaffApi` falsa.

### 8. Nota "ZenyHotelManager - Estado por marco" (subseção nova "M6 E03") e hub "ZenyHotelManager" (substitui o estado)

- **Estado do M6:** E01, E02, E03, E10, E11 e E14 a E18 `#concluida`. Próxima elegível: **E04** (execução da tarefa online e offline; revisão humana: sim). E03 só na branch `roadmap/m6-operacao-fechamento`; o merge na `main` acontece no fim do lote.
- **Commits:** `fb9591a` (início e plano) a `41d9dcc`, com o fechamento em `ef23bc0`.
- **Gate:** `./gradlew build` em `41d9dcc` verde, 4309 testes, 0 falhas, 0 ignorados (em `13b2730`, antes da correção final: 4304). oasdiff sem `ERR` (o contrato só cresceu); `osv-scanner` 0 Critical/High; `check_test_integrity.py` exit 0.
- **Revisão de arquitetura do plano:** aprovada com notas na rodada 2 (rodada 0 bloqueada por 12 Importantes, rodada 1 por 2). Revisão final: "With fixes", só 3 Menores, corrigidos, re-revisão aprovada.
- **Decisões revisáveis:** D1 a D12 e H17 (item 1).
- **Pauta do `arquiteto`:** registrar a D7 na SPEC §8.4; registrar a D11 como exceção à H16; levar o early check-in ao `reservations` (H17); resolver a divergência da D6 da E02 com a SPEC §8.3 e a ARCHITECTURE §6.1.
- Hub, "Próximos passos": a revisão humana da E04 vem depois dela; a E03 não tem revisão humana.

## Contexto

Fechamento da E03 do M6 do ZenyHotelManager, executada pelo orquestrador na branch `roadmap/m6-operacao-fechamento` (worktree do repositório), conforme o protocolo do roadmap e a regra de atualização por capturas do `CLAUDE.md` do projeto. O texto desta captura é resumo do agente sobre o handoff e o plano; as decisões D1 a D12 e H17 são do orquestrador sob autorização noturna do usuário (não foram confirmadas pelo usuário).

## Origem

- Projeto: ZenyHotelManager (`/home/caio/repos/ZenyHotelManager`); worktree `/home/caio/repos/ZenyHotelManager/.worktrees/m6-operacao-fechamento`.
- `docs/roadmaps/roadmap-m6-operacao-fechamento.md`: seção "E03", bloco "Evidências e handoff", e a hipótese H17.
- `docs/superpowers/plans/2026-11-18-m6-operacao-fechamento-e03.md` (plano, decisões D1-E03 a D12-E03, revisão de arquitetura).
- Commits `fb9591a`..`41d9dcc` e fechamento `ef23bc0`, branch `roadmap/m6-operacao-fechamento`.

## Por que registrar

O curador integra estas mudanças nas notas de tema e no Estado do hub quando o usuário processar a Inbox; o hook do projeto lista as capturas pendentes e as faz valer sobre as notas enquanto isso.

## Limitações e incertezas

- Os commits existem só na branch `roadmap/m6-operacao-fechamento` até o merge local na `main` no fim do lote; push é do usuário.
- Os `capture_id` completos das capturas irmãs não foram lidos aqui; elas são referenciadas pelo nome e pelo identificador curto.
- Não li as notas de tema do brain nem o código: os textos a acrescentar vêm só do handoff e do plano; o curador deve ajustar a redação ao formato de cada nota.
- Os números de linhas e de testes citados vêm do handoff (contagem dos XML do JUnit), sem nova execução.

## Possíveis conexões

[[ZenyHotelManager]], [[ZenyHotelManager - Módulo housekeeping]], [[ZenyHotelManager - Módulos hotel e staff]], [[ZenyHotelManager - Tempo real (SSE)]], [[ZenyHotelManager - Módulo notifications]], [[ZenyHotelManager - Segurança, autenticação e autorização]], [[ZenyHotelManager - Schemas, migrações e views de relatório]], [[ZenyHotelManager - Testes de integração]], [[ZenyHotelManager - Estado por marco]].
