---
type: capture
status: inbox
created: 2026-11-29
capture_id: 76fb98a9-9288-485b-b9c1-30468a437b8b
---
# ZenyHotelManager - atualização m7-pagamentos-fiscal E20

## Contexto

Captura de atualização do fim da etapa E20 (Token de cartão para garantia) do roadmap M7, publicada pelo escriba a pedido do orquestrador. A etapa está `#bloqueada` só pelo gate final (ambiente). O código está completo e revisado, mas **na branch `roadmap/m7-pagamentos-fiscal`, fora da `main`, até um gate verde**. A `main` não mudou neste lote (segue em `1772346`). Próxima etapa elegível: E19 (não depende da E20; a E12 depende).

Toda afirmação abaixo sobre código, API, migrações e job vale "na branch, fora da `main` até o gate verde". O curador deve integrá-la às notas com essa ressalva e atualizá-la quando uma captura posterior registrar o merge.

## Conteúdo capturado

### 1. Nota "ZenyHotelManager - Estado por marco" e hub "ZenyHotelManager" (complementa; atualiza a linha do M7)

Resumo do agente a partir do handoff da E20 no roadmap:

- M7 E20 `#bloqueada` **só pelo gate final**, que caiu duas vezes por ambiente no HEAD `70a73de`: (1) o PostgreSQL do Testcontainers recusou conexão (`Connection to localhost:51082 refused`), 18 falhas só no pacote `persistence`; (2) OOM do executor de testes (`Gradle Test Executor 2 FAILED ... OutOfMemoryError`), com 5627 testes, 0 falhas e 1 ignorado até cair. Pela regra do orquestrador, falha de ambiente roda de novo uma vez e, repetindo, bloqueia a etapa.
- No `33c2661` o gate deu BUILD SUCCESSFUL (5844 testes, 0 falhas, 28m 46s). Até o `70a73de` entraram só 14 linhas de produção (a guarda do token) e testes.
- Revisão final aprovada com notas (`revisor-seguranca`): 0 Crítico, 0 Importante, 5 Menores (o Menor 1 corrigido). Revisão de arquitetura do plano aprovada com notas na rodada 2.
- Ação de desbloqueio (no roadmap): rodar `LOCALDOMAIN=" " RES_OPTIONS="timeout:1 attempts:1" timeout 3600 ./gradlew build --no-daemon` no HEAD da branch com a máquina sem outro Gradle. Verde: marcar `#concluida`, preencher as evidências e fazer o merge local na `main`, conferindo antes que as migrações seguem acima da maior da `main`. OOM de novo: subir o `maxHeapSize` do `Test` de 2g para 3g (recomendado) ou baixar `spring.test.context.cache.maxSize`.
- A `main` (M8) já foi integrada na branch (`fe8cb8a`, sem conflito) antes do gate.
- Estado do roadmap: HEAD da branch `c35f557`.

### 2. Nota "ZenyHotelManager - Módulo billing (caixa, pagamentos, caução e encerramento)", parte `payments` (complementa)

Texto novo (na branch, fora da `main` até o gate verde):

- **`CardToken`** em `payments.card_token`: guarda o token do provedor e o titular **cifrados em campo** (`FieldCipher`, AES-GCM com id da chave), bandeira, 4 últimos, validade (`expiry_month` 1 a 12, `expiry_year` 2000 a 2099), provedor e ambiente (um token de homologação não serve em produção) e dono opaco `RESERVATION` + id (o `payments` não conhece `reservations`). Nunca PAN nem CVV.
- Situação `ACTIVE` → `REMOVED` | `PURGED`, sempre sob a trava da linha (`FOR UPDATE` e nova conferência): uma transição vence; a outra dá `409 CARD_TOKEN_NOT_ACTIVE` (API) ou é ignorada (job). Token e titular só existem em `ACTIVE` (`CHECK` de coerência). Trigger: dono, provedor, ambiente, bandeira, 4 últimos, validade e criação não mudam; removido ou expurgado não volta a `ACTIVE`. `DELETE` recusado por trigger (decisão: o padrão das tabelas do `payments`, em vez de `REVOKE`). Não é pagamento, então a RN-03 não se aplica.
- **`PaymentsApi`**: `registerCardToken`, `cardTokens(owner)` (do mais novo ao mais antigo), `removeCardToken(owner, id)` (outro dono: `404 CARD_TOKEN_NOT_FOUND`; já removido ou expurgado: `409 CARD_TOKEN_NOT_ACTIVE`), mais `scheduleCardTokenPurge(owner, endedAt)` e `cancelCardTokenPurge(owner)`. `CardTokenView` **nunca traz o token**; o titular só vem em `ACTIVE`. Não confere permissão e não chama o provedor. O provedor é o de `zeny.payments.card-provider` com conexão; senão `422 PAYMENT_CARD_PROVIDER_NOT_CONFIGURED`. Até a E10 só o `FAKE_PSP` emite token; um hotel só com TEF não guarda token (alternativas para a E10 decidir estão na ARCHITECTURE §12.2).
- **Guarda de PAN do token** (`NewCardToken.refuseCardNumbers`): apaga todo `-`, `_`, `.` e `:` e recusa qualquer sequência de 13 ou mais dígitos seguidos como PAN (`400 CARD_NUMBER_NOT_ACCEPTED`), mesmo sem passar no Luhn (ex.: `1234567_890123`). **Falha fechada**: custo aceito é um token legítimo do provedor com 13+ dígitos entre separadores ser recusado até a E10 conferir o formato real. Titular: 1 a 100 caracteres, só letras, espaço e `.'-`; parecido com cartão dá `CARD_NUMBER_NOT_ACCEPTED`, outro dígito dá `400 PAYMENT_CARD_TOKEN_INVALID`. Validade não vencida no fuso do hotel (vale até o fim do mês). Formato do token `^[A-Za-z0-9_.:-]{8,255}$`.
- **Expurgo pela finalidade (retenção LGPD, decisão D3 do plano, revisável pelo usuário):** fim da reserva + `P30D` (`zeny.payments.card-tokens.retention-after-end`, para multa de no-show e chargeback do M8), com a validade do cartão (fim do mês, fuso do hotel) + `P30D` (`zeny.payments.card-tokens.retention`) como teto. A remoção pelo operador apaga na hora. Alternativas descartadas: remoção imediata no fim da reserva; só a validade como âncora.
- **Job `payments-card-token-purge`** (ShedLock, `lockAtMostFor` `PT10M`, `zeny.payments.card-tokens.purge.interval` `PT1H`, `batch-size` 50): token `ACTIVE` com `purge_after` ou teto vencido vira `PURGED`, com token e titular apagados, isolado por token, trilha com ator sistema.
- Trilhas: `payments.card-token.register`, `.remove`, `.schedule-purge`, `.cancel-purge`; retrato sem token nem titular. Aresta nova `payments → hotel` (fuso da validade, pela `HotelApi`).
- Dívida (Menores abertos): letra como separador (`4111x1111x1111x1111`) passa pela guarda (E10, com o formato real); a listagem decifra o titular, então um token com chave fora do anel quebra a leitura do dono (M8 E15, rotação passa a re-cifrar `payments.card_token`).

### 3. Nota "ZenyHotelManager - Módulo reservations (ciclo de vida, alocação, grupos e busca)" (complementa)

Na branch, fora da `main` até o gate verde:

- Endpoints novos (`ReservationCardTokensController`): `GET /api/v1/reservations/{id}/card-tokens` (`reservations.reservations.read`); `POST /api/v1/reservations/{id}/card-tokens` (`reservations.reservations.manage`, `Idempotency-Key`, `201`, corpo estrito `CardTokenRequest { token, brand, last4, holderName, expiryMonth, expiryYear }`); `POST /api/v1/reservations/{id}/card-tokens/{tokenId}/remove` (`reservations.reservations.manage`, `Idempotency-Key`). Sem `DELETE`. As respostas de escrita não trazem o titular (a resposta guardada pela `Idempotency-Key` por 24 h não o leva); só o `GET` traz, em `ACTIVE`. Nenhum token do provedor em resposta alguma.
- `409 RESERVATION_CARD_TOKEN_NOT_ALLOWED` para reserva `CHECKED_OUT`, `CANCELLED` ou `NO_SHOW` no registro; inexistente: `404 RESERVATION_NOT_FOUND`. Listagem e remoção valem em qualquer situação.
- Serviço `ReservationCardTokens` (`@Audited` `reservations.card-token.register` e `.remove`, retrato sem token nem titular). **Ordem de trava: reserva, depois tokens** (o registro trava a reserva contra o fim simultâneo).
- Ouvinte dos próprios eventos de fim de reserva (`ReservationCancelled`, `GuestCheckedOut`, `ReservationMarkedNoShow`) que chama `PaymentsApi.scheduleCardTokenPurge(RESERVATION + id, instante do evento)`, idempotente; `ReservationReactivated` chama `cancelCardTokenPurge`. Como o ouvinte é assíncrono e sem ordem garantida, ele decide pela **situação atual** da reserva, relida, e não pelo evento. Nenhuma mudança na garantia (`GuaranteeMethod`); a cobrança sobre o token fica para a E04 ou o M8.
- Dívida: no no-show o prazo usa `event.markedAt`, porque a reserva não grava o instante do no-show; um no-show de ciclo anterior reentregue fora de ordem daria prazo mais cedo. Gravar o instante quando o M8 mexer na multa.
- Aresta nova `reservations → payments` (H16, decisão do usuário).

### 4. Nota "ZenyHotelManager - Arquitetura e estrutura de módulos" (complementa a tabela de dependências)

Na ARCHITECTURE §3.1 da branch (fora da `main` até o gate verde): `payments` passa a depender de `shared`, `notifications` e **`hotel`** (Plataforma, regra por camadas); `reservations` passa a depender também de **`payments`** (H16). Ambas entram no `ModularityTest` (`allowed` e `publicApis`) e nos KDoc dos módulos. §8.3 passa a listar o token e o titular entre os campos cifrados e na pendência de rotação da M8 E15; §12.2 ganha a subseção "Token de cartão para garantia (M7 E20)"; §13 ganha o job `payments-card-token-purge`.

### 5. Nota "ZenyHotelManager - Schemas, migrações e views de relatório" (complementa)

Migrações novas da branch, na pasta `payments` (aditivas): `V2026_11_29_1000__create_card_tokens.sql` e `V2026_11_29_1100__require_no_end_actor_on_active_card_tokens.sql`. Foram renumeradas (`1f17d73`) a partir de `V2026_11_27_1600` e `_1700`, que ficavam abaixo da `V2026_11_27_1800` da `main` (M8 E19, em produção desde 2026-12-03) e fariam o Flyway recusar a validação. Agora ficam acima da maior migração da `main` (`V2026_11_28_2000`), sem mudar o conteúdo. **Regra do marco:** toda migração nova da branch tem versão acima da maior da `main`; no fechamento do lote, o merge da `main` na branch confere isso (`git diff --name-only main...HEAD -- src/main/resources/db/migration`) antes do gate, e de novo antes do merge final. Os nomes antigos continuam citados no roadmap e no plano da M8 E19 como histórico.

### 6. Nota "ZenyHotelManager - Testes de integração" (complementa)

- A verificação de fatia que não roda o pacote `billing` deixou passar a lista PCI de chaves `card*` do `billing/PaymentsApiTest`: schema novo de cartão precisa entrar nessa lista (o primeiro gate da E20 falhou nisso e foi corrigido no `33c2661`, com os 4 schemas do token). Vale para qualquer schema com chave `card*`.
- OOM intermitente do executor de testes, com heap de 2g e cache de 16 contextos (`build.gradle.kts`; histórico na M3 E05/E06), agravado quando outra sessão roda Gradle na máquina ao mesmo tempo. Falha de conexão recusada pelo container do Testcontainers também ocorreu. Mitigação proposta no roadmap: `maxHeapSize` de 3g (recomendado) ou menos contextos em cache; rodar o gate sem outro Gradle ativo.

## Pergunta aberta ao usuário (não bloqueia o M7)

**"O hash de idempotência deve passar a ter chave?"** Origem: apontamento da revisora fora do diff da E20, no `shared`. O hash de idempotência é SHA-256 sem chave sobre o corpo inteiro (`IdempotencyFilter.kt`, por volta das linhas 116 e 312-331) e fica guardado 24 h, inclusive na recusa `400 CARD_NUMBER_NOT_ACCEPTED`. Quem tem acesso ao banco e conhece o resto do corpo pode recuperar por força bruta o PAN recusado; o PCI DSS 3.5.1.1 pede hash com chave.

- (a) **(Recomendado)** HMAC-SHA-256 com uma chave do servidor no hash do corpo, numa etapa de manutenção do `shared` (M8 E15, junto da rotação de chaves). Fecha o requisito para todo corpo guardado. Custa uma chave nova no ambiente e mudar um formato interno (as chaves de 24 h em curso perdem o replay uma vez).
- (b) Liberar a `Idempotency-Key` e não guardar o hash na recusa de PAN. Mais barato, mas só cobre esse caminho.
- (c) Aceitar como risco documentado.

Decisão: nenhuma ainda; aguarda o usuário.

## Origem

- Projeto: ZenyHotelManager, repositório `/home/caio/repos/ZenyHotelManager`, worktree `/home/caio/repos/ZenyHotelManager/.worktrees/m7-pagamentos-fiscal`, branch `roadmap/m7-pagamentos-fiscal`, HEAD `c35f557`.
- `docs/roadmaps/roadmap-m7-pagamentos-fiscal.md`, seção "E20 — Token de cartão para garantia" (Bloqueios, Evidências e handoff, Dívida, Decisões para o usuário).
- `docs/superpowers/plans/2026-11-27-m7-pagamentos-fiscal-e20.md` (Goal, Architecture, Decisões do plano D1 a D5, Revisão de arquitetura).
- `docs/ARCHITECTURE.md`: tabela §3.1, "Token de cartão para garantia (M7 E20)" e `payments-card-token-purge`. Esta captura se baseia no que o pedido do orquestrador descreve sobre esses trechos e no roadmap e no plano; as seções da ARCHITECTURE não foram relidas linha a linha pelo escriba.
- Commits da etapa: início `afdb956`; Task 1 `855ae1e`, `2798fd1`, `9ecbfda`, `60b8519`; Task 2 `916974a`, `de06f52`, `8d30ff7`, `dc386c5`; Task 3 `501a689`, `3203c06`, `9492904`, `cb96054`; renumeração `1f17d73`; lint `c6897d2`; merge da `main` `fe8cb8a`; gate e fechamento `33c2661`, `f0c16cf`, `70a73de`; bloqueio `c35f557`.

## Por que registrar

Atualiza o brain (estado do M7, módulos `payments` e `reservations`, arquitetura, migrações e testes) com o que a E20 entregou na branch e com o bloqueio de ambiente, para que sessões seguintes não tratem a E20 como integrada na `main`. Leva ao usuário a pergunta de segurança sobre o hash de idempotência.

## Limitações e incertezas

- A E20 não está na `main`; se o gate passar e o merge ocorrer, uma captura posterior deve registrar isso.
- Números de linha citados do `IdempotencyFilter.kt` vêm do handoff do roadmap e não foram conferidos no código pelo escriba.
- Esta captura não substitui nenhuma nota: complementa as indicadas. Não há captura equivalente da E20 na Inbox (busca por "E20" feita; só existe a da M8 E20, outro roteiro).

## Possíveis conexões

[[ZenyHotelManager]], [[ZenyHotelManager - Estado por marco]], [[ZenyHotelManager - Módulo billing (caixa, pagamentos, caução e encerramento)]], [[ZenyHotelManager - Módulo reservations (ciclo de vida, alocação, grupos e busca)]], [[ZenyHotelManager - Arquitetura e estrutura de módulos]], [[ZenyHotelManager - Schemas, migrações e views de relatório]], [[ZenyHotelManager - Testes de integração]], [[ZenyHotelManager - Eventos e jobs]], [[ZenyHotelManager - Segurança, autenticação e autorização]]
