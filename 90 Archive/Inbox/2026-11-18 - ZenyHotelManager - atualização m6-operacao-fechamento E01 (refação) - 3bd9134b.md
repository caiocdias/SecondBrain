---
type: capture
status: archived
created: 2026-11-18
capture_id: 3bd9134b-ce47-42ae-b409-5e8e182f322b
---
# ZenyHotelManager - atualização m6-operacao-fechamento E01 (refação)

## Contexto

Resumo do agente: a execução anterior da E01 (2026-11-16) se perdeu junto com a branch local `roadmap/m6-operacao-fechamento` quando a distro do WSL foi trocada (H15). A nota `ZenyHotelManager - Módulo housekeeping` e a subseção "M6 E01" do `ZenyHotelManager - Estado por marco` descrevem commits que não existem mais (`2471691`..`0d3eba1`, `e2a8e65`) e migrações `V2026_11_15_*` que foram substituídas pelas `V2026_11_17_1000..1003`.

A E01 foi refeita a partir da `main` `5e06f16`, na branch `roadmap/m6-operacao-fechamento` (worktree `.worktrees/m6-operacao-fechamento`), nos commits `327f897`..`83a5839`, com fechamento em `5dbd2b4`. O merge na `main` acontece no fim do lote.

Esta captura **substitui ou complementa** o texto das capturas anteriores da E01 e das notas de tema, conforme cada item abaixo. Onde divergem, vale esta. Capturas relacionadas:

- captura irmã, da E18 refeita no mesmo lote: [[2026-11-17 - ZenyHotelManager - atualização m6-operacao-fechamento E18 (refação) - 6f1c16c9]] (capture_id 6f1c16c9-e829-439f-8fdd-15aec4417f56);
- captura anterior da E01, da execução perdida: [[2026-11-16 - ZenyHotelManager - atualização m6-operacao-fechamento E01 - dd5e01e3]] (dd5e01e3), citada pela captura irmã como já arquivada; esta a substitui.

## Conteúdo capturado

Fonte dos fatos: o bloco "Evidências e handoff" da seção "E01" e a hipótese H16 de `docs/roadmaps/roadmap-m6-operacao-fechamento.md`, e o plano `docs/superpowers/plans/2026-11-17-m6-operacao-fechamento-e01.md`, ambos na branch `roadmap/m6-operacao-fechamento`.

### 1. Nota `ZenyHotelManager - Módulo housekeeping` (SUBSTITUI as seções que mudaram)

**Arquivos**

- Módulo `com.zeny.hotel.housekeeping`, camada Operação, com `allowedDependencies = ["shared", "hotel", "rooms", "checklists"]` (subconjunto da linha §3.1 da ARCHITECTURE, sem aresta nova). Usa `rooms` e `checklists` só pelas APIs públicas.
- Quatro migrações em `src/main/resources/db/migration/housekeeping/`:
  - `V2026_11_17_1000__create_cleaning_types.sql`;
  - `V2026_11_17_1001__grant_cleaning_types_to_app_role.sql`;
  - `V2026_11_17_1002__create_scheduled_cleanings.sql` (inclui o trigger `cleaning_type_system_key_never_changed`);
  - `V2026_11_17_1003__grant_scheduled_cleanings_to_app_role.sql`.
- `ChecklistTemplateSummary` (pacote público do `checklists`) e `ScheduledCleaningCommand` na `application` do `housekeeping`.
- Arquivos de produção do plano: `HousekeepingModule.kt`, `HousekeepingPermissions.kt`, `HousekeepingTypes.kt`, `domain/CleaningType.kt`, `domain/ScheduledCleaning.kt`, `application/CleaningTypesService.kt`, `application/ScheduledCleaningsService.kt`, `infrastructure/CleaningTypePersistence.kt`, `infrastructure/ScheduledCleaningPersistence.kt`, `web/CleaningTypesController.kt` e `web/ScheduledCleaningsController.kt`.

**Banco**

- Tabelas `cleaning_type`, `cleaning_type_credit` e `scheduled_cleaning`. `cleaning_type.checklist_template_id` não tem FK entre schemas.
- Trigger `refuse_delete` nas duas tabelas que só se desativam (`cleaning_type` e `scheduled_cleaning`); o papel da aplicação mantém DELETE só em `cleaning_type_credit`, porque o `PUT` substitui os créditos.
- A `key` estável da carga inicial (`system_key`) é imutável em três níveis: `updatable=false` na entidade, o índice único parcial `cleaning_type_system_key_uk` (onde `system_key` não é nulo; a E02 busca o tipo pela `key` por ele) e o trigger `cleaning_type_system_key_never_changed`, que mora na migração 1002 e não foi movido para a 1000/1001 por causa do checksum.
- `scheduled_cleaning`: CHECK de exatamente um local (`room_id` ou `area_id`) e índice único parcial `scheduled_cleaning_active_uk`, com `NULLS NOT DISTINCT WHERE active`, que garante uma faxina ativa por (local, tipo).
- Carga D5: `CHECKOUT`, `STAYOVER`, `TOUCH_UP`, `DEEP_CLEAN` e `PRE_ARRIVAL` ativos e `TURNDOWN` inativo (H9, Q-14). O código de cada um é igual à `key`. Os testes nunca alteram os seis tipos da carga.

**API**

- `/api/v1/cleaning-types`: `GET` com cursor (`code`, `id`) e filtro `active`; `GET /{id}` com `ETag`; `POST` (`201`, `Location`, `ETag`); `PUT` com `If-Match`; `/deactivate` e `/reactivate`. A resposta traz `key` (`x-extensible-enum`) e `missingCreditRoomTypeIds` (D6: tipo ativo sem crédito para um tipo de UH ativo; calculado na leitura; crédito para tipo de UH desativado é aceito). O enxoval nulo (`linenChangeEveryNights`) significa "sem regra de troca por noites, troca só a pedido", e a descrição do campo no contrato diz isso.
- `/api/v1/scheduled-cleanings`: `GET` com cursor (`nextDueOn`, `id`) e filtro `active`; `GET /{id}`; `POST`; `PUT`, que muda só `cleaningTypeId` e `frequencyDays`; `/deactivate` e `/reactivate`. Nenhuma das duas APIs tem `DELETE`.

**Regras (H16 no lugar da D8)**

- **H16** (decidida pelo usuário em 2026-11-17, opção recomendada): referência inexistente no corpo (tipo de UH, modelo de checklist, local, tipo de limpeza) dá `400` com código `…UNKNOWN_…`, o padrão do projeto (`UNKNOWN_FOLIO`, `UNKNOWN_GUEST`, `UNKNOWN_RATE_PLAN`). Substitui a D8 da execução perdida e o `422` do critério original da E01. Referência existente que fere regra continua `422` (contexto de modelo incompatível, inativa, não publicada).
- D1: vínculo opcional (`0..1`) ao modelo de checklist, que precisa ser do contexto `HOUSEKEEPING` e estar ativo e publicado **só no momento do vínculo novo**; um modelo desativado ou despublicado depois continua vinculado e a leitura não falha. Na E04, a precedência é: vínculo ativo e publicado, depois `ChecklistsApi.resolveTemplate(HOUSEKEEPING, …cleaningTypeId…)`, depois sem checklist.
- D7: `nextDueOn = lastDoneOn + frequencyDays` ou, sem `lastDoneOn`, a data operacional (`HotelApi.currentBusinessDate()`).
- **Reativação** da faxina mantém o `nextDueOn` antigo e **confere tipo e local ativos** (regra nova desta execução, decisão do orquestrador na revisão do plano, que acrescenta um `422` ao `/reactivate`). O `PUT` que troca o tipo exige tipo ativo mesmo com a faxina inativa.
- **`credits` obrigatório** no corpo do tipo de limpeza (regra nova desta execução): omitido dá `400 REQUIRED`; `[]` explícito remove os créditos. Antes, um `PUT` sem `credits` apagava os créditos em silêncio.
- **Piso do `lastDoneOn`:** `StorableRange.MIN_DATE` (`-4712-01-01`; o pgjdbc gravaria antes disso como `-infinity`). Abaixo dele dá `400 VALIDATION_FAILED`, com `lastDoneOn` no campo (`INVALID_VALUE`). `lastDoneOn` posterior à data operacional dá `422 SCHEDULED_CLEANING_LAST_DONE_IN_FUTURE`.
- Faixas: prioridade 1 a 5; enxoval 1 a 60 noites ou nulo; `credits` 1 a 100; até 200 créditos por corpo; `frequencyDays` 1 a 365. Nomes recusam NUL (`400 HOUSEKEEPING_DATA_INVALID`).
- Concorrência: trava sempre na ordem faxina, depois tipo (`FOR NO KEY UPDATE`, porta `CleaningTypeStore.forUpdate`). Desativar tipo com faxina ativa dá `422 CLEANING_TYPE_HAS_ACTIVE_SCHEDULES`; nunca sobra faxina ativa em tipo inativo (testes de corrida determinísticos por `pg_blocking_pids`).
- `ScheduledCleaning.recordDone(date)` nunca faz o `lastDoneOn` voltar (a E04 o usa).
- Fica com a E02: o N de "UH vaga há N dias" da pré-chegada e o que gerar para um tipo da carga desativado.

**Códigos de erro com status** (os `…UNKNOWN_…` passam a 400)

| Código | Status |
|---|---|
| `CLEANING_TYPE_UNKNOWN_ROOM_TYPE` | 400 (era 422 na execução perdida) |
| `CLEANING_TYPE_UNKNOWN_CHECKLIST_TEMPLATE` | 400 |
| `SCHEDULED_CLEANING_UNKNOWN_LOCATION` | 400 |
| `SCHEDULED_CLEANING_UNKNOWN_CLEANING_TYPE` | 400 |
| `CLEANING_TYPE_CREDIT_DUPLICATED` | 400 |
| `SCHEDULED_CLEANING_LOCATION_INVALID` (os dois locais ou nenhum) | 400 |
| `HOUSEKEEPING_DATA_INVALID` (nome com NUL) | 400 |
| `CLEANING_TYPE_CODE_ALREADY_IN_USE` | 409 |
| `SCHEDULED_CLEANING_ALREADY_EXISTS` | 409 |
| `CLEANING_TYPE_CHECKLIST_CONTEXT_INCOMPATIBLE` | 422 |
| `CLEANING_TYPE_CHECKLIST_TEMPLATE_INACTIVE` | 422 |
| `CLEANING_TYPE_CHECKLIST_TEMPLATE_NOT_PUBLISHED` | 422 |
| `CLEANING_TYPE_INACTIVE` | 422 |
| `CLEANING_TYPE_HAS_ACTIVE_SCHEDULES` | 422 |
| `SCHEDULED_CLEANING_LOCATION_INACTIVE` | 422 |
| `SCHEDULED_CLEANING_LAST_DONE_IN_FUTURE` | 422 |

Prioridade, enxoval, `credits` e `frequencyDays` fora de faixa e mais de 200 créditos dão `400` no campo. Sem `If-Match`, `428`; `ETag` velho, `412`.

**Testes** (lista nova, em `src/test/kotlin/com/zeny/hotel/housekeeping/`, mais os de outros módulos)

- `CleaningTypesApiTest`, `CleaningTypesChecklistLinkTest`, `CleaningTypesBoundaryTest`, `CleaningTypesChecklistLinkRefusalTest`;
- `ScheduledCleaningsApiTest`, `ScheduledCleaningsAttackTest`, `ScheduledCleaningDomainTest`, `ScheduledCleaningsTypeLockTest`, `ScheduledCleaningsTypeSwapLockTest`;
- `HousekeepingInputParsingAttackTest`, `HousekeepingPermissionsTest`, `HousekeepingSchemaTest`;
- fora do módulo: `AuthorizationTest` (grants dos modelos de papel), `DatabaseRolesTest` (`cleaning_type` e `scheduled_cleaning` em `NO_DELETE_TABLES`), `ModularityTest` (igualdade exata das dependências) e os testes do `checklists` para `template(id)`.
- Os testes do desenvolvedor deixam faxinas ativas e válidas em UHs reais do banco compartilhado, que a varredura das vencidas da E02 vai encontrar.

**Notas para a E02 e a E04** (do handoff)

- E02: falta a porta `byKey(CleaningTypeKey)` (o índice já existe); decidir o que gerar para um tipo da carga desativado (`TURNDOWN`); filtrar `active` e ignorar local inativo ou inexistente, porque o `rooms` não desativa faxinas; não gerar uma tarefa por dia enquanto houver uma aberta; decidir o N de "UH vaga há N dias"; garantir chegada acima de permanência com prioridades editadas; testes do desenvolvedor deixam faxinas ativas em UHs reais do banco compartilhado.
- E04: `ScheduledCleaning.recordDone(date)` não atualiza `updatedAt` (a versão sobe), não confere se a faxina está ativa e não limita `date` ao `StorableRange`.
- Menores aceitos: a data operacional é lida sem trava na criação e no `PUT` da faxina; uma consulta por tipo de UH novo no corpo (até 200); validação dupla no `update` do tipo; nome qualificado repetido em `ChecklistsApi`/`ChecklistTemplates.kt`; constantes de documentação e `HousekeepingAudit` espalhados (separar na E02); nos testes, `blockedOnCleaningType` é genérico e há `.ok()` em `finally`.

### 2. Nota `ZenyHotelManager - Módulo checklists` (COMPLEMENTA)

- `ChecklistsApi.template(id: ChecklistTemplateId): ChecklistTemplateSummary?`, nova. Devolve `ChecklistTemplateSummary(id, context, active, published)` (`published` = tem versão publicada) ou `null` se o modelo não existe. Serve ao vínculo do tipo de limpeza (D1) e fica no pacote público do `checklists`.
- Ela revela existência, contexto e estado de um modelo a quem tem `housekeeping.config.manage` (impacto baixo, registrado pelo handoff).

### 3. Nota `ZenyHotelManager - Convenções de API` (COMPLEMENTA)

- `PageCursor.string` recusa chave com NUL com `400 INVALID_CURSOR`, em todas as listas por texto. Antes davam 500. (Entrou na Task 1 por ruling, no lugar de uma guarda local do `housekeeping`.)
- Pendências transversais para o `arquiteto` (manutenção tipo E18), achadas na E01:
  - o leitor JSON global trunca número fracionário em campo inteiro (`frequencyDays: 7.5` vira 7, `credits: 1.5` vira 1);
  - `""` num UUID opcional vira `null`, então um `PUT` com `checklistTemplateId: ""` remove o vínculo em silêncio;
  - `40P01` (deadlock) e `55P03` (`lock_timeout`) viram 500 no `ApiExceptionHandler` (exemplos: `PUT`s cruzados de faxinas no mesmo local; `reactivate` do tipo concorrendo com a desativação, que dá 412 sem `If-Match`);
  - o contrato do projeto não marca `required` nos schemas de request (só em texto), então o SDK gera esses campos como opcionais.

### 4. Nota `ZenyHotelManager - Schemas, migrações e views de relatório` (SUBSTITUI "Schema `housekeeping`")

- As migrações do schema `housekeeping` são `V2026_11_17_1000..1003` (nomes e conteúdo no item 1, "Arquivos" e "Banco"), e não as `V2026_11_15_*` da execução perdida. O padrão de ordem e grants é o do `endofday` (`create_*`, depois `grant_*_to_app_role`).
- **A próxima migração precisa de versão posterior a `V2026_11_17_1003`** (`outOfOrder` desligado). Nesta branch a E18 não acrescentou migração.

### 5. Nota `ZenyHotelManager - Segurança, autenticação e autorização` (COMPLEMENTA)

- Permissões novas `housekeeping.config.read` e `housekeeping.config.manage`, só de escopo `ALL`, não sensíveis, definidas no objeto `HousekeepingPermissions` (`PermissionDefinition.templates`, como em `ChecklistsPermissions.kt`) e expostas pelo `@Bean ModulePermissions` no `application`, sem editar `iam` nem `shared`. Entram nos modelos **Gerente** e **Governanta**.
- A autorização (`authz.require` na `application`) vem antes de qualquer checagem que revele estado: antes de `404`, `409`, dos `400 …UNKNOWN_…` e dos `422`, que revelariam se um tipo de UH, modelo ou local existe.
- **Ordem observada:** um corpo malformado (por exemplo `"credits":[null]`) dá `400` antes de `403`, porque a validação de forma do Jackson e do Bean Validation vem antes da permissão. Isso não revela estado.
- Trilha (`@Audited`, retrato só da configuração): `housekeeping.cleaning-type.<create|update|deactivate|reactivate>` e `housekeeping.scheduled-cleaning.<create|update|deactivate|reactivate>`.

### 6. Nota `ZenyHotelManager - Estado por marco`, subseção "M6 E01", e hub `ZenyHotelManager` (SUBSTITUEM)

- **E01 `#concluida` de novo**, na branch `roadmap/m6-operacao-fechamento`. Os commits `2471691`..`0d3eba1` e `e2a8e65` da subseção antiga não existem mais.
- Plano: `docs/superpowers/plans/2026-11-17-m6-operacao-fechamento-e01.md`, 3 fatias. Revisão de arquitetura (`revisor-arquitetura`, opus): aprovada com notas na rodada 1; a rodada 0 foi bloqueada por 4 Importantes (o `ModularityTest` da Task 1 dependia de usos das Tasks 2 e 3; critérios sem comando; Áreas e dependência da Task 3 incompletas; `Riscos:` sem a migração e sem piso para o `lastDoneOn`), corrigidos em `6878467`. Notas Menores da rodada 1: N1 (a conferência do local ativo na reativação é regra nova, vai ao handoff) e N2 (a Task 2 entra no risco de parsing).
- Commits (de `327f897`, início e plano, a `83a5839`; fechamento `5dbd2b4`): Task 1 `fe971a7` e `4da1643` (desenvolvedor), `5e49b34` (testador, `AuthorizationTest`), `a8de977` (rodada 1: `@NotNull` nos créditos e frase do `PUT`); Task 2 `978c668`; Task 3 `72c3602`; testador da etapa `df82fad`; correção final `83a5839` (`credits` obrigatório).
- Revisões: Task 1 com 1 Importante (item `null` em `credits`; o Jackson Kotlin já recusa com 400, o `@NotNull` ficou como defesa, com teste; re-revisão aprovou); Tasks 2 e 3 aprovadas só com Menores. Revisão final (`revisor-seguranca`, opus, `c312b25..72c3602`): "Ready to merge? Yes", 0 Crítico, 0 Importante. Rodada única de correção do Menor 1 (`PUT` sem `credits` apagava os créditos) e re-revisão escopada (`72c3602..83a5839`, com os testes do testador) aprovada.
- Gate: `./gradlew build` em `83a5839` com BUILD SUCCESSFUL em 15m 9s, **4170 testes, 0 falhas, 0 ignorados** (contagem dos XML do JUnit); antes da correção, em `72c3602`, 4157 testes, 0 falhas. oasdiff: sem breaking change, o contrato só ganhou caminhos e schemas. Scanner `osv-scanner` 2.7.1 (426 + 74 pacotes): 0 Critical/High, 2 Medium e 3 Low, todos anteriores à etapa; lockfiles e catálogo sem mudança. `check_test_integrity.py --base c312b25` com exit 0, também em cada fatia.
- **Próxima elegível: E02** (depende de E01 e E11, ambas `#concluida`). No hub, a linha "Estado" deve passar a dizer: M6 com E01, E10, E11 e E14 a E18 `#concluida` e as demais `#pendente`; E18 e E01 só na branch do M6, sem merge na `main`; e "Próximos passos" aponta E02 e demais, com a pauta do `arquiteto` abaixo.
- Decisões para o usuário (tomadas pela opção recomendada, revisáveis): **H16** (decidida pelo usuário: `400 …UNKNOWN_…`); herdadas da execução perdida, sem confirmação: D1 (vínculo `0..1`), D5 (valores da carga), o limite de 200 créditos e a reativação que mantém o `nextDueOn` antigo; **novas nesta execução:** a reativação da faxina confere também se o local está ativo (acrescenta um `422` ao `/reactivate`), e `credits` passou a ser obrigatório no corpo do tipo (omitido dá `400`; `[]` remove os créditos); ordem observada "corpo malformado dá 400 antes de 403".
- Pauta do `arquiteto` (manutenção transversal, como a E18): as quatro pendências do item 3 (fracionário truncado, `""` em UUID, `40P01`/`55P03` virando 500, `required` ausente nos schemas de request) e a nota sobre `ChecklistsApi.template` revelar existência de modelo.
- Capturas do brain da E01: esta; ela substitui `dd5e01e3`.

## Origem

- Projeto: ZenyHotelManager (repositório local `/home/caio/repos/ZenyHotelManager`, worktree `/home/caio/repos/ZenyHotelManager/.worktrees/m6-operacao-fechamento`, branch `roadmap/m6-operacao-fechamento`).
- Arquivos: `docs/roadmaps/roadmap-m6-operacao-fechamento.md` (seção "E01", bloco "Evidências e handoff", e hipóteses H15 e H16) e `docs/superpowers/plans/2026-11-17-m6-operacao-fechamento-e01.md`.
- Commits da E01: `327f897`..`83a5839`, fechamento `5dbd2b4`, sobre a `main` `5e06f16`.
- Pedido: orquestrador do lote, em 2026-11-18, ao `brain-escriba`.

## Por que registrar

O hub e as notas de tema do projeto citam commits e migrações da execução perdida; esta captura deixa o curador consolidar o texto novo sem depender da conversa que o originou.

## Limitações e incertezas

- Resumo do agente a partir do roadmap e do plano; não reli o código, os commits nem as notas do brain atuais. Por isso cada item diz se substitui ou complementa, e o curador confere as seções exatas das notas.
- O merge na `main` ainda não aconteceu: `327f897`..`5dbd2b4` só existem na branch do worktree até o fim do lote.
- A lista de arquivos de produção vem das "Áreas tocadas" do plano; a lista de testes vem do handoff e do plano. Pode haver testes de apoio não citados.
- A captura da E02 (`Capturas do brain: ver a linha seguinte, preenchida no início da E02`) é do próprio roadmap; não há outra publicada para a E01 além desta.

## Possíveis conexões

- [[ZenyHotelManager]] (hub)
- [[ZenyHotelManager - Módulo housekeeping]]
- [[ZenyHotelManager - Módulo checklists]]
- [[ZenyHotelManager - Convenções de API]]
- [[ZenyHotelManager - Schemas, migrações e views de relatório]]
- [[ZenyHotelManager - Segurança, autenticação e autorização]]
- [[ZenyHotelManager - Estado por marco]]
