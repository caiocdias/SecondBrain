---
type: capture
status: archived
created: 2026-11-19
capture_id: 27e226dd-e4c5-4d42-9a04-dae7a516e8ad
---
# ZenyHotelManager - atualização m6-operacao-fechamento E20 (entrada estrita e required no contrato)

## Contexto

Fechamento da E20 do M6 ("Entrada estrita e `required` no contrato"), executada pelo orquestrador na branch `roadmap/m6-operacao-fechamento` do repositório `/home/caio/repos/ZenyHotelManager`.

- Commits `bc75aee` (início) a `c2c2ab9` (fechamento com o handoff). Não integrados na `main`; o merge vem no fim do lote.
- Complementa as capturas pendentes do M6 (valem sobre as notas; esta vale sobre elas no que tratar do mesmo assunto):
  - [[2026-11-17 - ZenyHotelManager - atualização m6-operacao-fechamento E18 (refação) - 6f1c16c9]] (capture_id `6f1c16c9`): a E20 fecha a regressão (e) e as pendências de entrada dela;
  - [[2026-11-18 - ZenyHotelManager - atualização m6-operacao-fechamento revisão do arquiteto (E04 e E19 a E22) - 86776ea1]] (capture_id `86776ea1`): origem da etapa (H20 c e d, H21).
- Natureza do texto: resumo do escriba do "Evidências e handoff" da seção "E20" de `docs/roadmaps/roadmap-m6-operacao-fechamento.md` e da H20 (linha "Cumprida pela E20"). As decisões (a) a (g) foram tomadas pela opção recomendada, são revisáveis, e a revisão humana da etapa foi substituída por autorização do usuário neste lote; ainda não foram confirmadas pelo usuário.
- Plano: `docs/superpowers/plans/2026-11-18-m6-operacao-fechamento-e20.md` (3 fatias). Revisão de arquitetura aprovada com notas na rodada 1 (rodada 0 bloqueada por 2 Importantes: o contrato já marcava `required` em propriedades com valor padrão, e havia schemas usados no request e na resposta).

## Conteúdo capturado

### 1. [[ZenyHotelManager - Convenções de API]]: complementa (subseção nova "Entrada estrita e `required` (M6 E20)", que vale sobre "Cursor e datas estritos" e sobre o texto literal de "Contrato" e de DTOs onde divergem)

**Corpo JSON estrito** (mapeador em `shared/infrastructure/json/StrictDateTimeJson.kt`, o mesmo da API e dos payloads offline)
- `LocalDate` e `Instant` fora do `StorableRange` dão `400 VALIDATION_FAILED` com `INVALID_FORMAT` no campo (offline: `REJECTED COMMAND_PAYLOAD_INVALID`). Fecha a regressão (e) da E18.
- `LocalTime` só aceita `HH:mm` ou `HH:mm:ss`.
- Número fracionário (inclusive `7.0` e notação científica) em `Int`, `Long` e `Short` dá `INVALID_FORMAT`. Inteiro em texto (`"7"`) segue aceito (D4). `Byte` e `BigInteger` ficam fora (nenhum DTO os usa).
- `""` ou texto em branco em `Int`, `Long`, `Short`, `Boolean` e UUID dá `INVALID_FORMAT`; o UUID só aceita a forma canônica de 36 caracteres (a forma base64 deixa de valer). Para "sem valor", omita o campo ou mande `null`.
- Primitivo Kotlin ausente ou `null` dá `REQUIRED` (antes `INVALID_FORMAT`). O reconhecimento depende do texto "Missing required creator property" do Jackson, preso pelo `RequiredRequestPropertiesApiTest`.

**Query e caminho** (`shared/web/StrictParameterFormats.kt`, conversão do Spring MVC, não do Jackson)
- Conversores estritos de `LocalDate` e `Instant` para todo `@RequestParam` e `@PathVariable`: só ISO e dentro do `StorableRange`; o resto dá `400` com o parâmetro em `errors[]`. Saiu o único `@DateTimeFormat`, que aceitava deslocamento.
- `?param=` vazio num parâmetro opcional segue "ausente" (D2).
- O período de query convertido em instante é limitado ao alcance do `timestamptz`, para não dar 500 entre `+294277` e o teto da data (I1 da revisão final).
- A regra "ISO + faixa" mora em dois lugares (Jackson e MVC); pauta do `arquiteto`.

**Regra do `required` nos dois sentidos** (`OpenApiCustomizer` `RequiredRequestProperties`, no `shared`; `RequiredRequestPropertiesContractTest` a prende para todos os schemas futuros)
- Um campo de request é `required` quando tem `@NotNull`, `@NotBlank` ou `@NotEmpty` no campo ou no getter, ou é propriedade Kotlin não anulável sem valor padrão. O resto não sai `required`.
- D1 (premissa da H20 d corrigida): o contrato já marcava `required` (111 dos 115 schemas de corpo), inclusive em propriedades com valor padrão. Resultado: nenhum `required` acrescentado e **34 retirados** (campos com valor padrão). A quebra única que a H20 d aceitava **não foi usada**; o oasdiff dá "Nenhuma mudança incompatível (nível ERR) em /api/v1".
- D5: schemas que alguma resposta alcança (17, entre eles `ChecklistSectionDto`, `ChecklistItemDto`, `ApplicabilityRuleDto`) não perdem `required`. Alternativas descartadas: separar os DTOs; aceitar o `ERR` de resposta.
- I3 refinada: nos DTOs **exclusivos** de alteração ou substituição, o valor padrão que sobrescreveria o estado gravado saiu e o campo ficou obrigatório: `TransactionCodeUpdateRequest.serviceChargeApplies`, `ReplaceChecklistAnswersRequest.answers`, `UpdateChecklistTemplateRequest.sections`/`applicability`, `PriceValuesRequest.children`, `RatePlanUpdateRequest.packageIds`, `ReservationChangeRequest.childAges`/`nightlyRates`, `RoomBlockChangeRequest.allocations`, `SchedulePatternRequest.weekdays`. O mesmo quando o domínio recusa o próprio padrão (continuam `required` como na `main`): `CreateChecklistTemplateRequest.sections`, `BookingRequest.reservations`, `RoomingListRequest.reservations`, `OverbookingLimitRequest.roomTypeIds`, `RoomBlockRequest.allocations`.
- DTOs compartilhados entre criação e alteração mantêm o padrão, e num `PUT` o campo omitido ainda é sobrescrito por ele: `CashPointRequest.blindClose`, `RoomTypeRequest`/`RoomRequest.featureIds`, `displayOrder`, `PackageRequest.includedInRate`, `GuestProfileRequest.vip`, `ChecklistRoutineRequest.weekdays`. Pauta do `arquiteto` (separar os DTOs).
- D3: o `nullable: true` dos campos obrigatórios ficou (tirá-lo seria outro `ERR`).
- **Padrão para DTOs novos (E04 em diante):** um campo opcional é anulável sem anotação ou tem valor padrão; num DTO só de alteração, o padrão não pode sobrescrever o estado.

**Códigos de erro que mudaram (avisar o front desktop)**
- `""` ou texto em branco em UUID, inteiro ou booleano: passa a `400 INVALID_FORMAT`.
- Forma base64 de UUID: deixa de ser aceita.
- Primitivo ausente ou `null`: de `INVALID_FORMAT` a `REQUIRED`.
- Data fora do `StorableRange` no corpo de `POST /end-of-day/runs`: de `409 END_OF_DAY_DATE_MISMATCH` a `400 INVALID_FORMAT` (o teto exato segue 409).
- Data ou instante fora da faixa em corpo, query ou caminho: `400` com o campo em `errors[]`.
- O SDK regenerado trata como opcionais os 34 campos com valor padrão.

**Menores:** `@param:` e `@field:` duplicados em `SyncCommandRequest`; um padrão solto `includedInRate = false` em `PackageResponse` (`rates/web/RatesDtos.kt:363`, resposta, sem efeito no contrato).

### 2. [[ZenyHotelManager - Sincronização offline]]: complementa (sobre o texto de "Relógio" e "Upload")

- O envelope do comando (`deviceClock` e `occurredAt`, marcados `@UnboundedInstant`) mantém o formato ISO estrito mas fica **fora da faixa** `StorableRange` do mapeador, para a checagem de plausibilidade os recusar **por comando** com `REJECTED DEVICE_TIME_INVALID`, como a §9 documenta, e não com `400` no lote (decisão (f)).
- Um instante além de `Instant.MAX` (erro de formato) segue `400 VALIDATION_FAILED` no lote, como na E18.
- O payload do comando com data ou instante fora da faixa (e os demais formatos estritos da seção 1) vira `REJECTED COMMAND_PAYLOAD_INVALID`, registrado e não descartado (RN-22). Teste: `OfflineSyncTest`.

### 3. [[ZenyHotelManager - Testes de integração]]: complementa

- O `TraceStoreTest` grava recados com setor inexistente no banco compartilhado e **não os apaga**. Listas de recados sem filtro quebram: o gate em `6b21dec` falhou por um teste que listava recados de outros testes. O `IllegalStateException` de `TraceReferences.views` só é alcançável por SQL ou store direto.
- Padrão reforçado: afirmar só sobre os próprios dados (filtrar por id ou setor criado no teste), nunca sobre o total de uma lista no banco compartilhado.
- Testes novos: `StrictDateTimeJsonApiTest` (`dueOn` do recado, `expiresAt` da pré-autorização, `checkInTime`), `StrictDateTimeJsonMapperTest` (sobre o `JsonMapper` do contexto, aninhado e em lista), `StrictParametersApiTest` (`traces`, `audit-entries`, `card-pre-authorizations/expiring`, `checklist-reports`, `/assignment-plans/{date}`, com `%2B` codificado), `RequiredRequestPropertiesContractTest`, `RequiredRequestPropertiesApiTest`. Testes que enviavam fracionário, `""` ou formato curto para entrada legítima mudaram junto, e dois do `endofday` ganharam a expectativa nova.
- O gate agora grava o SHA no arquivo (corrigido a partir desta etapa).

### 4. [[ZenyHotelManager - Estado por marco]] (subseção nova "M6 E20"): substitui o estado

- M6 E20 `#concluida`, só na branch do M6, sem merge na `main` (como E01, E02, E03 e E18). E21 era `#em-andamento` no roadmap.
- Gate: `./gradlew build` em `a256943`, 17m 22s, 4349 testes, 0 falhas, 0 ignorados. O primeiro gate (`6b21dec`) falhou em 3 testes (dois do `endofday` com expectativa anterior à E20 e o de recados); a tentativa seguinte foi interrompida por queda de energia e rodou de novo.
- oasdiff: sem `ERR` em `/api/v1`; contra a base `6a43f35`, o contrato perdeu 34 `required` e não ganhou nenhum.
- `osv-scanner` 2.7.1 com `-L`: 0 Critical/High, 2 Medium e 3 Low, os mesmos anteriores; lockfiles e catálogo sem mudança.
- `check_test_integrity.py --base 6a43f35`: exit 1 com 1 apontamento, `DEV_TESTE_DO_TESTADOR` em `6b7e8bb` (`StrictParametersApiTest`, comentário do 500 conhecido do `expiring` que deixou de valer), julgado justificado pela re-revisão. Por fatia, exit 0.
- Revisão final (`revisor-seguranca`, opus, `6a43f35..4e4e826`): "With fixes", 0 Crítico, 3 Importantes (I1: 500 por data de query convertida em instante; I2: UUID em branco virava `null`; I3: `required` tirado de campos cuja ausência redefine estado), corrigidos em `6b7e8bb` e `a256943`. Re-revisão escopada (sonnet, `4e4e826..a256943`): resolvidos, sem Crítico nem Importante novo.
- Cada fatia: desenvolvedor, verificação mecânica e `revisor-seguranca`, todas aprovadas. Commits: Task 1 `1ed50ce`, `98f52ad`; Task 2 `2fcaa68`, `4ec1e34`; Task 3 `2edfaac`, `6b21dec`; rodada 1 do fim da etapa `8a9ffd2`, `4e4e826`; testador da etapa `d034e4b`; correção da revisão final `6b7e8bb`, `a256943`.
- **Decisões para o usuário** (pela opção recomendada, revisáveis; revisão humana substituída por autorização do usuário neste lote): (a) D1, premissa corrigida e quebra não usada; (b) D5, schemas usados em resposta não perdem `required`; (c) I3 refinada (lista na seção 1); (d) D3, `nullable: true` fica; (e) mudança dos códigos de erro (seção 1); (f) envelope offline por comando; (g) D4, inteiro em texto segue aceito.
- H20 (d) fica "cumprida pela E20, sem usar a quebra".
- Pauta do `arquiteto`: separar os DTOs de alteração dos compartilhados (`CashPointRequest`, `RoomTypeRequest`, `RoomRequest`, `PackageRequest`, `GuestProfileRequest`, `ChecklistRoutineRequest`); o `nullable: true` dos obrigatórios (D3); o `TraceStoreTest` e o recado órfão; a regra ISO + faixa em dois lugares; a dependência do texto do Jackson.

### 5. Hub [[ZenyHotelManager]] ("Próximos passos"): acrescenta

- **Avisar o front desktop (M6 E20):** os códigos de erro que mudaram (seção 1: `""` em UUID, inteiro e booleano dá `400 INVALID_FORMAT`; primitivo ausente dá `REQUIRED`; data fora da faixa em `POST /end-of-day/runs` dá `400`) e os **34 campos** que deixaram de ser `required` no contrato (o SDK regenerado os trata como opcionais). Complementa o aviso da E18 (`""` em data ou instante opcional).
- Texto sugerido para o item de etapas: M6 (`orquestrador`): E21, E04 e demais; `arquiteto`: pauta da E20 (Estado por marco).

## Origem

- Projeto: ZenyHotelManager, `/home/caio/repos/ZenyHotelManager`, worktree `/home/caio/repos/ZenyHotelManager/.worktrees/m6-operacao-fechamento`, branch `roadmap/m6-operacao-fechamento`, commits `bc75aee`..`c2c2ab9`.
- Arquivo: `docs/roadmaps/roadmap-m6-operacao-fechamento.md` (seção "E20", "Evidências e handoff", e a linha H20); ARCHITECTURE §7 ("Contrato", "Datas e valores", "Concorrência") e §11 (StorableRange) como citadas pelo handoff.
- Pedido do orquestrador do lote, por subagente `brain-escriba`, em 2026-11-19.

## Por que registrar

A E20 muda o contrato de entrada de toda a API (formatos estritos, códigos de erro, `required`) e define o padrão de DTO que as etapas E04 em diante seguem, e a branch ainda não foi integrada. O front desktop precisa ser avisado.

## Limitações e incertezas

- Texto derivado do handoff e da H20; o código e a ARCHITECTURE não foram relidos pelo escriba (as linhas §7 e §11 foram só citadas pelo handoff). Dos notas de tema, foram lidas só a parte inicial de Convenções de API e de Sincronização offline; Estado por marco e Testes de integração não foram abertas.
- O merge na `main` ainda não aconteceu; commits e caminhos só existem na branch do worktree.
- Nomes de testes e arquivos vêm do handoff, sem verificação no repositório.
- O handoff tinha o campo "Capturas do brain" ainda como marcador (`CAPTURA_E20`) ao ser lido.

## Possíveis conexões

- [[ZenyHotelManager - Convenções de API]]
- [[ZenyHotelManager - Sincronização offline]]
- [[ZenyHotelManager - Testes de integração]]
- [[ZenyHotelManager - Estado por marco]]
- [[ZenyHotelManager - Módulo endofday]]
- [[ZenyHotelManager]]
