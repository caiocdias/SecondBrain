---
type: capture
status: inbox
created: 2026-11-29
capture_id: bce09567-e692-42b7-aa15-99957cf93016
---
# ZenyHotelManager - atualização m8-restaurante-distribuicao E16 (expurgo dos dados sensíveis da FNRH)

## Conteúdo capturado

Resumo do agente, a partir do handoff da E16 no roadmap do M8. Cada item abaixo traz o texto novo ou alterado de uma nota de tema e diz se **substitui** ou **complementa** um trecho dela. As decisões D-E16-n estão em "Decisões para o usuário".

### 1. [[ZenyHotelManager - Módulo guests]]

**Substitui** a última frase do item "Anonimização" (em "Direitos do titular"): "o **expurgo dos dados sensíveis da FNRH é da M8 E16**, exigido no gate de inauguração (decisão do usuário, R4). Ainda não existe no código." Texto novo: "O expurgo dos dados sensíveis da FNRH (M8 E16, concluída em 2026-11-29) existe no código; ver a subseção abaixo."

**Substitui** também, no item "Dados sensíveis da FNRH", a frase de que o dado só sai pela anonimização manual: ele também sai pelo expurgo por prazo.

**Complementa** a subseção "Descrição de gênero e expurgo (revisão dos roadmaps, 2026-11-06)" (bloco "M8 E16"), que descrevia o desenho; agora está implementado. Subseção nova sugerida: "Expurgo dos dados sensíveis (M8 E16, 2026-11-29)":

- **Portas** em `guests/GuestsRetention.kt` (raiz do módulo, no padrão de `GuestActiveStayCheck`; o `guests` não depende de `reservations` nem de `fnrh`, conferido pelo `ModularityTest`):
  - `GuestStayHistory`: informa o último check-out e a reserva futura do hóspede; implementada por `reservations`.
  - `GuestFnrhPurgeHold`: informa se há submissão da FNRH que retém o expurgo; implementada por `fnrh`.
- **Coluna** `guests.guest.sensitive_data_recorded_at`, gravada quando os dados sensíveis são definidos; a anonimização manual a limpa junto com `sensitive_data`. Migração `V2026_11_28_2000__add_guest_sensitive_data_recorded_at.sql` (aditiva).
- **Serviço e job:** `GuestSensitiveDataPurgeService` e `GuestSensitiveDataPurgeJob` (semanal, ShedLock `guests-sensitive-data-purge`). Modos `OFF`, `SIMULATE` e `PURGE`; a variável do host é `ZENY_GUESTS_SENSITIVE_DATA_PURGE_MODE`. Prazo padrão de 30 dias (Q-07, configurável) e teto das submissões `FAILED`/`INVALID` (`fnrh-hold-cap`, 30 dias depois do vencimento). Os nomes exatos das propriedades de configuração estão em `application.yaml` e na ARCHITECTURE §13 do repositório (não conferidos aqui).
- **Regra do prazo (D-E16-1):** o `guests` não conhece o fuso do hotel, então o prazo é calculado em instantes: o maior entre o último check-out e `sensitive_data_recorded_at`, mais 30 dias. Perfis anteriores à coluna usam `created_at`. Reserva futura não retém (D-E16-2). A descrição de gênero (M5 E15) segue o mesmo prazo (D-E16-3). Hóspede hospedado, ou com submissão a enviar ou em nova tentativa, não é expurgado e entra na execução seguinte em que a condição acabar.
- **Trilha:** `guests.sensitive-data-purge.run` (uma entrada por execução, só contagens, sem dado pessoal) e `guests.sensitive-data-purge.simulate`.
- **Simulação:** `GET /api/v1/guests/sensitive-data-purge/simulation`, permissão `guests.purge.simulate` (só `ALL`, sugerida ao modelo do Gerente; roles já criadas precisam recebê-la à mão). Lista contagens sem escrever.
- **Concorrência:** o expurgo trava o perfil com `FOR UPDATE` na mesma ordem da anonimização. `PUT /{id}/sensitive-data` concorrente com o expurgo termina em `OptimisticLockingFailureException`, sem perda silenciosa.
- **Testes:** `GuestSensitiveDataPurgeTest`, `GuestSensitiveDataPurgeApiTest`, `GuestSensitiveDataPurgeAttackTest` (9 testes do testador), `FnrhSensitiveDataPurgeEndToEndTest`, `FnrhGuestPurgeHoldTest`, `ComposeProductionPurgeModeTest`.

**Complementa** o item "Permissões" (lista `GuestsPermissions`): acrescentar `guests.purge.simulate` (só Gerente no modelo). `PermissionCode` não aceita hífen, por isso o nome. **Complementa** o item "Trilha" com as duas ações novas.

### 2. [[ZenyHotelManager - Módulo fnrh]]

**Complementa** a seção de envio assíncrono e da fila por reserva:

- `FnrhGuestPurgeHold` (implementa `GuestFnrhPurgeHold`): olha a **cabeça da fila de submissões de cada reserva** do titular (a submissão da FNRH é por reserva, não por hóspede). `PENDING` e em nova tentativa retêm. `FAILED`/`INVALID` retêm só até o teto (`fnrh-hold-cap`); passado o teto, o dado sai e a submissão continua na lista de pendências da FNRH. **Sem integração configurada, nada retém** (D-E16-4: com a FNRH desligada a submissão fica `PENDING` para sempre, E19, e reter impediria qualquer expurgo).
- **Complementa** a lacuna do `REQUIRED` (M5 E07 e E15): o retorno do hóspede expurgado, validado localmente, acusa `person.race`/`REQUIRED`, que o envio leva como o erro neutro `person.sensitiveData`/`INVALID_VALUE` (decisão de privacidade do M5), mais `person.genderDescription`/`REQUIRED`. A deficiência nula não é exigida. Sem erro de decifragem (teste `returning purged guest gets REQUIRED without decrypt error`).
- Consequência (D-E16-4): quando a FNRH for ligada, as submissões antigas de hóspedes já expurgados vão a `INVALID` por dado obrigatório ausente.

### 3. [[ZenyHotelManager - Módulo reservations (ciclo de vida, alocação, grupos e busca)]]

**Complementa** a seção da API pública e das portas implementadas por `reservations` (junto a `GuestActiveStayCheck`):

- `ReservationsGuestStayHistory` implementa `GuestStayHistory` (último check-out e reserva futura por hóspede).
- `ReservationsApi.reservationIdsOfGuests(guestIds)` (novo): ids das reservas dos hóspedes (titular), usada pelo `fnrh` para achar as filas a olhar. Não conhece o `guests` além do id.

### 4. [[ZenyHotelManager - Eventos e jobs]]

**Complementa** a lista de jobs agendados: `guests-sensitive-data-purge` (ShedLock), semanal, `fixedDelay` com `interval: P7D` e `initial-delay` (todo `@Scheduled` do projeto é `fixedDelay`, sem cron). Não roda em paralelo; reexecutar não muda nada.

### 5. [[ZenyHotelManager - Docker, observabilidade e CI]]

**Complementa** a seção de métricas e alertas. Gauges novos: `zeny.guests.sensitive-data.purge.held{reason}` (retidos, por motivo), `...purge.past-cap` (expurgados depois do teto), `...purge.failed` (execução que falhou) e `...purge.last-run` (instante da última execução). Alertas novos: `ZenyGuestSensitiveDataPurgeFailed`, `ZenyGuestSensitiveDataPurgeNotRunning`, `ZenyGuestSensitiveDataPurgedPastCap` (fica disparado até a execução semanal seguinte) e o de retido além do prazo. Teste das regras: `docker/prometheus/test/run-rules-test.sh` (OK). Também `docker/prod/run-tls-test.sh` ganhou pré-voo novo, que só passou em `bash -n`; rodar antes de implantar.

### 6. [[ZenyHotelManager - Ambiente, banco, chaves e build]]

**Complementa** a lista de variáveis de ambiente: `ZENY_GUESTS_SENSITIVE_DATA_PURGE_MODE` (`OFF`, `SIMULATE` ou `PURGE`). Padrão `SIMULATE` no profile `prod` e no override de produção (D-E16-7); só apaga dado com `PURGE`, ligado por configuração do host (`ProductionProfileApiTest` e `ComposeProductionPurgeModeTest`). Procedimento (simular, revisar, ligar, voltar) em `docs/operacao/implantacao.md`, seção "Expurgo dos dados sensíveis da FNRH". O dado expurgado continua nos backups até a retenção deles vencer, e a primeira execução em `PURGE` depois de uma restauração o reaplica (`docs/operacao/backup-e-restauracao.md`).

### 7. [[ZenyHotelManager - Segurança, autenticação e autorização]]

**Complementa** o catálogo de permissões: `guests.purge.simulate` (só `ALL`, não sensível, sugerida ao modelo do Gerente; roles já criadas a recebem à mão, ver `implantacao.md`).

### 8. [[ZenyHotelManager - Schemas, migrações e views de relatório]]

**Complementa** a lista de migrações do `guests`: `V2026_11_28_2000__add_guest_sensitive_data_recorded_at.sql`, que acrescenta `sensitive_data_recorded_at` a `guests.guest` (aditiva, compatível com a restrição de produção; perfis anteriores caem em `created_at`). Nenhuma view `report_*` mudou.

### 9. [[ZenyHotelManager - Estado por marco]] e o hub [[ZenyHotelManager]]

**Complementa** (e atualiza o "Estado" do hub):

- M8 E16 `#concluida` em 2026-11-29. Com ela, o recorte de inauguração (03/12/2026) terminou: a segunda leva (E20, E18, E17, E14 e E16) está toda `#concluida`.
- Tag anotada local `inauguracao-2026-12-03` criada no commit de merge do lote da E16 na `main` (`git rev-list -n 1 inauguracao-2026-12-03`), sem push; a build de 03/12 sai dela. Gate no commit de código: `./gradlew build` com 5808 testes, 0 falhas; `check-api-breaking.sh` sem mudança `ERR`; `osv-scanner` sem achados.
- Revisão do usuário antes de implantar (lista "Revisões antes de implantar" do `docs/roadmaps/README.md`): rodar a simulação, ler a entrada semanal `guests.sensitive-data-purge.run` da trilha, conferir as contagens e só então definir `ZENY_GUESTS_SENSITIVE_DATA_PURGE_MODE=PURGE` no host; rodar também `docker/prod/run-tls-test.sh`. Prazo-limite original de 2026-12-20 cumprido.
- Concluído o recorte, a "Escolha" do M8 volta à ordem do documento; E01–E08, E12 e E15 exigem M7 E01–E08 `#concluida` (hoje E04–E08 do M7 seguem pendentes).
- Dívida registrada: o testador não atacou a corrida real com check-in e mesclagem (possível deadlock entre o `FOR UPDATE` do expurgo e a trava do `reservations`); a mesclagem pela API mexendo em `recorded_at` e o check-out parcial ponta a ponta não foram atacados; `GuestSensitiveDataPurgeTest` zera o dado sensível de todos os perfis do banco de teste no `@BeforeEach`; o teste ponta a ponta chama o serviço, não o job.

## Decisões para o usuário

Tomadas pela opção recomendada, revisáveis; nenhuma de arquitetura espera resposta.

- **D-E16-1:** prazo contado do maior entre o último check-out e a gravação do dado (`sensitive_data_recorded_at`). Perfis anteriores à coluna usam `created_at`: ao ligar `PURGE`, os com mais de 30 dias saem na primeira execução.
- **D-E16-2:** reserva futura não retém (minimização; o dado é pedido de novo na chegada). Alternativa: reter até a chegada.
- **D-E16-3:** a descrição de gênero (M5 E15) segue o mesmo prazo.
- **D-E16-4 (I5 da revisão de arquitetura):** com a FNRH não configurada, nenhuma submissão retém. Contra: ao ligar a FNRH, as submissões antigas desses hóspedes vão a `INVALID`. Alternativa: tratar como `CAPPED` e aceitar 60 dias.
- **D-E16-4 (segunda, mesmo código no handoff):** cabeça `FAILED`/`INVALID` retém a reserva inteira só até o teto (`fnrh-hold-cap`, 30 dias depois do vencimento); passado o teto, o dado sai e a submissão segue nas pendências da FNRH.
- **D-E16-7:** produção nasce em `SIMULATE` (o job conta e grava na trilha toda semana, sem apagar).
- Permissão nova `guests.purge.simulate`, só `ALL`, sugerida ao modelo do Gerente.
- Ajustes ao código na sincronização: prazo em instantes (o `guests` não conhece o fuso); `interval: P7D` no lugar de cron; permissão sem hífen.

## Contexto

Fechamento da etapa E16 do M8 (expurgo da raça/cor e da deficiência da FNRH, RN-19, Q-07) na branch `roadmap/m8-restaurante-distribuicao`. Revisão de arquitetura (`revisor-arquitetura`): aprovado com notas. Revisão final (`revisor-seguranca`): aprovado com ressalvas, 0 Crítico, corrigidas em `abad0c6`.

## Origem

- Projeto ZenyHotelManager, worktree `/home/caio/repos/ZenyHotelManager/.worktrees/m8-restaurante-distribuicao`, branch `roadmap/m8-restaurante-distribuicao`, commits `28c8209..79ab03a` (código até `5e34041`; fechamento em `79ab03a`).
- Roadmap: `docs/roadmaps/roadmap-m8-restaurante-distribuicao.md`, seção "E16 — Expurgo dos dados sensíveis da FNRH" (linhas 960 a 1045), com o handoff em "Evidências e handoff".
- Plano: `docs/superpowers/plans/2026-11-28-m8-restaurante-distribuicao-e16.md` (decisões D-E16-1 a 8; não relido por esta captura, os dados vêm do handoff).
- Repositório: ARCHITECTURE §13 (`guests-sensitive-data-purge`) e `docs/operacao/implantacao.md`, seção "Expurgo dos dados sensíveis da FNRH" (citados no handoff; não lidos diretamente).

## Por que registrar

O curador consolida estas mudanças nas notas de tema listadas; sem isso, a nota do `guests` continua dizendo que o expurgo não existe.

## Limitações e incertezas

- Só a nota `ZenyHotelManager - Módulo guests` foi lida no vault; nas demais notas o trecho a complementar está indicado pelo assunto da seção, e o curador localiza o ponto exato.
- Não foram lidos o plano, a ARCHITECTURE §13 nem `implantacao.md`; os nomes das propriedades de configuração (prazo, teto, `initial-delay`) e dos testes vêm do handoff. Os dois itens "D-E16-4" aparecem assim no handoff original (um deles provavelmente é D-E16-5).
- A tag `inauguracao-2026-12-03` e o hash do merge não foram conferidos por esta captura; o handoff manda consultar `git rev-list -n 1 inauguracao-2026-12-03`.

## Possíveis conexões

[[ZenyHotelManager]], [[ZenyHotelManager - Módulo guests]], [[ZenyHotelManager - Módulo fnrh]], [[ZenyHotelManager - Estado por marco]], [[2026-11-28 - ZenyHotelManager - atualização m8-restaurante-distribuicao E19 - 91cfab92]] (FNRH desligada e pendências agrupadas).
