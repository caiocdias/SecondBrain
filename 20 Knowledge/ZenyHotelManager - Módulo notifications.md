---
type: knowledge
status: processed
created: 2026-10-22
projects:
  - "[[ZenyHotelManager]]"
sources:
  - "[[2026-10-22 - ZenyHotelManager - Módulo notifications - 29724dad]]"
  - "[[2026-11-13 - ZenyHotelManager - atualização m6-operacao-fechamento E10 - 1e4f709b]]"
---
# ZenyHotelManager - Módulo notifications

Referência técnica do projeto [[ZenyHotelManager]]: notify, catálogo de tipos, preferências, painel, tempo real, dispositivos e FCM.

Texto literal do `CLAUDE.md` do repositório, linhas 250–259, no commit `a6c0f03` (2026-10-22), escrito pelos agentes que executaram as etapas M0 E01 a M5 E03; integrado sem resumo nem reescrita. Referências como "SPEC", "ARCHITECTURE §x", "RF-…", "RN-…", "Hn" e "Mx Ey" apontam para `docs/SPEC.md`, `docs/ARCHITECTURE.md` e `docs/roadmaps/` do repositório; menções a uma seção (por exemplo, seção "Transições de hospedagem") apontam para outra parte do antigo `CLAUDE.md`, hoje numa das notas de tema listadas no hub. Mudanças posteriores chegam por capturas "ZenyHotelManager - atualização Mx Ey" (fluxo no hub).

---

- **Notificações e push** (RF-NOT-01 e 02, SPEC §8.2.18, ARCHITECTURE §3.1, §10 e §12, H7 e H9, M2 E09; módulo `notifications`, camada Plataforma, `allowedDependencies = ["shared", "iam"]`, do `iam` só a `IamApi`; persistência por `JdbcClient` em `infrastructure/JdbcNotifications.kt`, migração `notifications/V2026_10_16_1740__create_notifications.sql`):
  - **Como um módulo notifica:** injete `NotificationsApi` (raiz do `notifications`) e, **no próprio caso de uso de escrita**, chame `notify(tipo, título, texto, NotificationRecipients(users = …, permissions = …))` (atalhos `NotificationRecipients.user(id)` e `.withPermission(código)`). Roda na transação de quem chama: a transação desfeita não notifica ninguém; o painel e o SSE recebem depois do commit; o push sai depois, assíncrono pelo outbox, e **uma falha do FCM nunca desfaz a transação de quem notificou**. Destinatários: os usuários dados (inexistente ou inativo é ignorado) e os usuários ativos com cada permissão como permissão efetiva no momento (`IamApi.usersWithPermission`: a união das roles ativas, só com permissões vigentes; o Administrador recebe todas), sem repetir ninguém e sem os usuários de `except` (M3 E07: quem causou o aviso, como o operador que fechou o próprio turno com diferença). O primeiro disparo de produção é o da diferença de caixa do `billing` (M3 E07); o segundo, a realocação por OOO do `reservations` (M4 E10, `reservations.reallocation-required`, do listener de `OutOfOrderChanged`). Auditada (`notifications.notification.create`, sem título nem texto); não checa permissão. Título até 120 e texto até 1000 caracteres; tipo fora do catálogo, permissão que nenhum módulo declara ou texto fora dos limites é erro de programação (`IllegalArgumentException`). **Nunca ponha dado pessoal de hóspede no título ou no texto** (nome, documento, contato; espírito da RN-13, decisão do usuário em 2026-10-16): eles vão ao painel e ao push, que passa pelo Google e aparece na tela de bloqueio; use o número da UH, da tarefa ou da OS. O `notifications` nunca escuta eventos de módulos de negócio (§3.1).
  - **Catálogo de tipos** (`NotificationTypes.kt`): `NotificationType(NotificationTypeCode("<módulo>.<nome-kebab>"), descrição, mandatory)` num `object : ModuleNotificationTypes`, publicado como bean numa `@Configuration` de `application` (como as permissões); o `NotificationTypeCatalog` recusa o boot com código fora do módulo, repetido ou módulo declarado duas vezes. Um código publicado não muda. Os sete de RF-NOT-01 são do próprio `notifications` (`NotificationsTypes`, decisão do usuário em 2026-10-16), para os módulos futuros usarem: `notifications.task-assigned`, `room-released`, `inspection-rejected`, `urgent-work-order`, `low-stock`, `integration-failure` e `end-of-day-pending`; **obrigatórios no painel**: `integration-failure` e `end-of-day-pending` (o push continua desligável).
  - **Preferências** (RF-NOT-02, `notifications.notification_preference`): por usuário e tipo, `inApp` e `push`; sem linha, os dois ligados. Painel desligado: nada é criado para o tipo (nem push), salvo tipo obrigatório; push desligado: só o painel (conferido no `notify` e de novo no envio). `GET /api/v1/notification-preferences` lista todos os tipos do catálogo (com `description` e `mandatory`); `PUT` define os tipos enviados (os outros ficam), sem `If-Match` (define o valor): tipo desconhecido `400 UNKNOWN_NOTIFICATION_TYPE`, tipo repetido ou push sem painel `400 NOTIFICATION_PREFERENCE_INVALID` (o banco repete em `CHECK`), painel desligado num obrigatório `422 NOTIFICATION_TYPE_MANDATORY`. Auditado (`notifications.preference.update`).
  - **Painel** (`NotificationsController`, tag `notifications`): `GET /api/v1/notifications` (cursor, da mais nova; `?unread=true`), `GET …/unread-count`, `GET …/{id}` (`ETag`), `POST …/{id}/read` (idempotente) e `POST …/read-all` (`{read: n}`). **Sem permissão** (decisão do usuário em 2026-10-16): cada um vê só as próprias, e a de outro usuário responde `404 NOTIFICATION_NOT_FOUND`. A notificação nunca é apagada (sem expurgo no M2). Leitura auditada (`notifications.notification.read`, `read-all`).
  - **Tempo real:** o tópico **pessoal** `notifications` (`NotificationsRealtime.TOPIC`, sem permissão), com a mensagem `notifications.notification` (`id` = a notificação, `version` = a versão dela) ao criar e ao ler, sempre com `owners = {destinatário}`.
  - **Dispositivos de push** (`notifications.push_device`, SPEC §8.2.18): `POST /api/v1/push-devices` (`platform` `ANDROID`/`IOS`/`WEB` e `token` do FCM) registra o aparelho na **sessão de dispositivo corrente** (201; o mesmo token e plataforma já ativos na sessão, 200 com o existente; sessão revogada, `401 UNAUTHENTICATED`, porta `DeviceSessionStatus`); uma sessão e um token têm no máximo um dispositivo ativo (índices únicos parciais): um token novo na sessão, ou o mesmo token noutra sessão (de qualquer usuário: o aparelho trocou de mãos), desativa o anterior (`REPLACED`). `GET /api/v1/push-devices` (os próprios, cursor, `?active=`) e `POST …/{id}/deactivate` (`USER`; de outro usuário `404 PUSH_DEVICE_NOT_FOUND`). Sem permissão, sem `DELETE`. O token fica **cifrado** pelo `FieldCipher` (a unicidade usa o SHA-256 dele, `token_sha256`), nunca volta pela API nem vai à trilha ou ao log. Auditados `notifications.push-device.register`, `deactivate` e `discard` (o sistema, com o motivo).
  - **Envio** (`application/PushDispatch.kt`): o `notify` publica o evento interno `NotificationPushRequested` (só o id) na transação, **só** com o push configurado, a preferência de push ligada e algum dispositivo ativo do destinatário. O `PushDispatchListener` (`@ApplicationModuleListener`) confere de novo a preferência e, para cada dispositivo ativo: sessão que a `IamApi.activeSessionsOf` não devolve (revogada ou vencida) → desativado `SESSION_ENDED`, sem envio; já registrado em `notifications.push_delivery` (*append-only*, gravado numa transação própria) → pulado; senão envia pela porta `PushGateway`: entregue → `DELIVERED`; token recusado → dispositivo `INVALID_TOKEN` (cada desativação pelo `PushDeviceDiscards`, `REQUIRES_NEW`, auditada com ator sistema), sem nova tentativa; falha temporária → segue para os outros e no fim lança `PushDeliveryPostponed`: a publicação fica `FAILED` e o outbox a reenvia com o backoff e o abandono da E12, sem mandar de novo a quem já recebeu. O log leva só ids e o resultado.
  - **FCM HTTP v1** (`infrastructure/FcmPushGateway.kt`, H7, decidida pelo usuário em 2026-10-16; cliente próprio com `RestClient` e o Nimbus, sem dependência nova): `zeny.notifications.push.fcm.credentials` = `ZENY_FCM_CREDENTIALS`, o JSON da conta de serviço em base64 (`project_id`, `client_email`, `private_key` PKCS#8, `private_key_id`, `token_uri`); vazia, o adaptador fica desligado (`enabled` falso) e nada vai ao outbox; ilegível, o boot falha sem mostrar a chave. O access token sai do grant `jwt-bearer` (JWT RS256 assinado pela conta de serviço, escopo `firebase.messaging`, `aud` = `token_uri`) e fica em cache até 1 min antes de vencer (401 no envio o descarta). A mensagem vai a `POST {endpoint}/v1/projects/{project_id}/messages:send` com `notification {title, body}`, `data {type, notificationId}` e `android.priority HIGH`. Erros (`FcmErrors`): `UNREGISTERED`, `SENDER_ID_MISMATCH` e `INVALID_ARGUMENT` → token inválido; o resto (`UNAVAILABLE`, `INTERNAL`, `QUOTA_EXCEEDED`, `THIRD_PARTY_AUTH_ERROR`, `PERMISSION_DENIED`, resposta sem JSON, falha de rede) → temporário. `endpoint` (`https://fcm.googleapis.com`), `connect-timeout` (5 s) e `read-timeout` (10 s) configuráveis. O projeto Firebase do hotel ainda não existe: a primeira entrega real fica para quando houver (pendência operacional).
  - **Testes:** `NotificationsApiTest` (painel só do destinatário, leitura, cursor, rollback, recusas do `notify`, auditoria sem o texto, destinatários por permissão exatos com a permissão só de teste de `src/test/kotlin/notificationsexample/`, sessões ativas da `IamApi`, preferências e obrigatórios, dispositivos e o token cifrado), `NotificationsPushTest` (com o FCM no WireMock, `FcmTestServer`: envio com o token OAuth e o JWT conferidos, cache do token, token não registrado, erro temporário reenviado pelo job do outbox com o `MutableClock` sem reenviar a quem já recebeu, sessão revogada, preferência de push desligada, falha de rede e 403 sem desfazer quem notificou), `NotificationsPushDisabledTest` (contexto padrão, sem credencial: nada vai ao outbox), `NotificationsDomainTest` (catálogo, preferências, conta de serviço e classificação dos erros) e o tópico pessoal no `RealtimeStreamTest`. As duas primeiras compartilham o contexto (`NotificationsTestConfiguration`: o adaptador do FCM apontado para o WireMock num bean `@Primary` de `PushGateway`, a permissão e o tipo de exemplo); a conta de serviço de teste é gerada na JVM (nenhuma credencial no repositório). WireMock (`wiremock-standalone`, versão no catálogo) é dependência só de teste.


## Atualizações por capturas

Texto das capturas de atualização publicadas pelo orquestrador dos lotes no repositório, integrado sem resumo nem reescrita. Vale sobre o texto literal acima quando trata do mesmo assunto. As notas do curador estão marcadas como tal.

### Primeiro disparo de `integration-failure` (M5 E08; auditoria da M5 E12, 2026-11-12)

Origem: [[2026-11-12 - ZenyHotelManager - atualização m5-recepcao-fnrh E12 - 2c135bbf]] (auditoria G10).

- **Primeiro disparo de `integration-failure` (M5 E08):** `FnrhSubmissionRecorder` chama `NotificationsApi.notify(INTEGRATION_FAILURE, "Falha no envio à FNRH", "Reserva <código>: <operação> — <falhou | dados inválidos>", NotificationRecipients.withPermission(fnrh.submissions.manage))` depois do commit, em transação própria; só o código da reserva e rótulos fixos entram no texto (`fnrh/application/FnrhSubmissionRecorder.kt:127`). O `fnrh` passa a depender do `notifications` (`FnrhModule.kt:18`). O `printing` **não** depende do `notifications`: sem alerta de falha de impressão (decisão (d) do usuário na revisão humana da E10).
- Envio à FNRH em [[ZenyHotelManager - Módulo fnrh]]; impressão em [[ZenyHotelManager - Módulo printing]].

### Aviso de pendência do fechamento do dia (M6 E10, 2026-11-13)

Origem: [[2026-11-13 - ZenyHotelManager - atualização m6-operacao-fechamento E10 - 1e4f709b]] (item 5).

- Primeiro uso de produção do tipo `notifications.end-of-day-pending` (obrigatório no painel), pelo `EndOfDayIssues` do `endofday`, para quem tem `endofday.runs.read`; a chamada e o texto estão em [[ZenyHotelManager - Módulo endofday]] ("Pendências").

### Primeiro uso de `task-assigned`: publicação do plano da governança (M6 E03, 2026-11-18)

Origem: [[2026-11-18 - ZenyHotelManager - atualização m6-operacao-fechamento E03 - 493d72a8]] (item 4; resumo do agente a partir do handoff e do plano; D8 do orquestrador, revisável). Publicação em [[ZenyHotelManager - Módulo housekeeping]] ("Distribuição: AssignmentPlan (M6 E03)").

- Primeiro uso real do tipo `task-assigned` (`NotificationsTypes.TASK_ASSIGNED`, do catálogo do M2): quem avisa é o caso de uso de publicação do `housekeeping`, que passa a depender de `notifications` (o `notifications` não escuta eventos de negócio). Uma notificação por camareira com mudança. Título "Suas tarefas de DD/MM mudaram". Texto só com números de UH e nomes de área incluídos e removidos (nunca dado de hóspede), truncado em "e mais N" para caber no limite de 1000 caracteres do `notify`. "Não avisados": o colaborador sem usuário vinculado (`NO_USER`) ou cujo `notify` não produziu notificação, por exemplo painel desligado nas preferências ou usuário que não recebe (`NOT_DELIVERED`); a resposta da publicação os lista por id e motivo.

*Nota do curador (conferência por `git` em 2026-11-27, só leitura, no `41d9dcc`):* `notifications/NotificationTypes.kt` declara `TASK_ASSIGNED = NotificationTypeCode("notifications.task-assigned")` ("Tarefa atribuída a você"); `AssignmentPlansService.kt` o usa e monta o título `"Suas tarefas de ${date.format(DAY_MONTH)} mudaram"`; `HousekeepingModule.kt` declara `notifications` nas dependências.

### FCM: falha da assinatura sem mensagem (M6 E21, 2026-11-19)

Origem: [[2026-11-19 - ZenyHotelManager - atualização m6-operacao-fechamento E21 - 52521260]] (item 5; resumo do agente (escriba) do handoff da E21; decisão (c) do orquestrador, revisável).

- `FcmPushGateway.requestAccessToken`: a `JOSEException` de `SignedJWT.sign` e a `RuntimeException` da montagem da asserção são capturadas e viram o `TemporaryFailure` que já existia, sem a mensagem nem material de chave no log (só a cadeia de classes, `ExceptionClasses.chain`). O aviso segue o caminho de falha que o módulo já tem.
- Ponto de injeção: o parâmetro `signerFactory` do construtor, público (decisão (c)). Teste: `FcmPushGatewayTest`.

*Nota do curador (conferência por `git` em 2026-11-27, só leitura, no `9dd7012`):* existem `notifications/infrastructure/FcmPushGateway.kt` e `FcmPushGatewayTest.kt`; o corpo não foi lido.

### Tipo `housekeeping.task-conflict`, declarado pelo módulo (M6 E19, 2026-11-19)

Origem: [[2026-11-19 - ZenyHotelManager - atualização m6-operacao-fechamento E19 - a4e860e6]] (item 3; resumo do agente (escriba) do handoff e do plano da E19). Complementa o catálogo de tipos. O conflito está em [[ZenyHotelManager - Módulo housekeeping]] ("Execução offline e conflito RN-22 (M6 E19)").

- Tipo `housekeeping.task-conflict`, **declarado pelo próprio módulo** em `HousekeepingNotificationTypes` e publicado como bean numa `@Configuration` do `housekeeping` (precedentes `ReservationsNotificationTypes`, `BillingNotificationTypes`); `notifications/NotificationTypes.kt` não foi tocado. Isto complementa a lista de tipos do catálogo (`task-assigned`, `room-released`, `inspection-rejected`, `urgent-work-order`, `low-stock`, `integration-failure`, `end-of-day-pending`), que passa a ter mais um.
- O `NotificationsApiTest` **fixa a lista exata** de tipos de aviso: cada tipo novo declarado por módulo entra nela (o gate ficou vermelho em `0801003` por isso; corrigido em `d5cb695`). Destinatários por permissão (`NotificationRecipients`): `housekeeping.assignments.manage`.

*Nota do curador (conferência por `git` em 2026-11-27, só leitura, no `9dd7012`):* `housekeeping/HousekeepingNotificationTypes.kt` declara `TASK_CONFLICT = NotificationTypeCode("housekeeping.task-conflict")`; `d5cb695` é "Acrescenta o tipo de aviso do housekeeping à lista do catálogo no teste das preferências".

### Primeiros emissores de `room-released` e `inspection-rejected` (M6 E05, 2026-11-19)

Origem: [[2026-11-19 - ZenyHotelManager - atualização m6-operacao-fechamento E05 - 43fe5d8e]] (item 3; resumo do agente (escriba) do handoff e do plano da E05; D5 e D6, decisão (a) do orquestrador, revisável). O aviso de UH liberada está em [[ZenyHotelManager - Módulo housekeeping]] ("Inspeção e liberação da UH (M6 E05)").

Os tipos `room-released` (RF-NOT-01) e `inspection-rejected`, que já constavam do catálogo sem emissor, passam a ser emitidos pelo `housekeeping`:
- `room-released`: destinatários por permissão `housekeeping.tasks.read`, menos quem agiu; só na passagem não pronta -> pronta.
- `inspection-rejected`: a camareira atribuída (por usuário, via `StaffApi`), com a UH e a contagem de itens.

Ambos sem dado de hóspede. Nesta etapa nenhum tipo novo foi criado no catálogo (`NotificationsApiTest`, que fixa a lista exata, não mudou por isso, segundo o handoff, que não o cita). A própria captura diz que esta última afirmação é inferência do escriba.

*Nota do curador (conferência por `git` em 2026-11-27, só leitura, no `9dd7012`):* `RoomReleaseNotices.kt` e `HousekeepingInspections.kt` citam `notifications.room-released` e `notifications.inspection-rejected`; o `NotificationsApiTest` não foi lido.

### Tipo `housekeeping.lost-found-expired` (M6 E06, 2026-11-19)

Origem: [[2026-11-19 - ZenyHotelManager - atualização m6-operacao-fechamento E06 - 877344cc]] (item 6; resumo do agente (escriba) do handoff e do plano da E06). Precedente: `housekeeping.task-conflict` da E19, acima. O job que avisa está em [[ZenyHotelManager - Eventos e jobs]].

- Tipo novo, do próprio `housekeeping`: `housekeeping.lost-found-expired`. Destinatários: quem tem `housekeeping.lostfound.manage`; uma vez por item vencido; só id, UH ou área e data em que foi achado; sem texto livre nem dado de hóspede. Entra na lista exata do `NotificationsApiTest`.

*Nota do curador (conferência por `git` em 2026-11-27, só leitura, no `9dd7012`):* `HousekeepingNotificationTypes.kt` declara `LOST_FOUND_EXPIRED = NotificationTypeCode("housekeeping.lost-found-expired")`.

---

## Proveniência

- 2026-10-22 — [[2026-10-22 - ZenyHotelManager - Módulo notifications - 29724dad]] (capture_id: 29724dad-1187-4a9a-8781-f2652c064c0d): texto literal do `CLAUDE.md` do repositório ZenyHotelManager (linhas 250–259, commit `a6c0f03`), integrado sem alteração; o tipo Knowledge em `20 Knowledge/` foi escolhido pelo usuário no processamento.
- 2026-11-15 — [[2026-11-12 - ZenyHotelManager - atualização m5-recepcao-fnrh E12 - 2c135bbf]] (capture_id: 2c135bbf-8248-4987-a617-dcb3fa94c0a5): primeiro disparo de `integration-failure` pelo `fnrh` e o `printing` sem aresta para o `notifications` (G10), em "Atualizações por capturas" (seção criada).
- 2026-11-15 — [[2026-11-13 - ZenyHotelManager - atualização m6-operacao-fechamento E10 - 1e4f709b]] (capture_id: 1e4f709b-7bbd-4c39-9725-1926aef1ca98): primeiro uso de produção do tipo `notifications.end-of-day-pending` (item 5 da captura).
- 2026-11-27 — [[2026-11-18 - ZenyHotelManager - atualização m6-operacao-fechamento E03 - 493d72a8]] (capture_id: 493d72a8-ca6c-4287-87d7-34dd52154c9f): primeiro uso de `task-assigned` pela publicação do plano da governança (item 4 da captura); nota do curador com a conferência por `git`.
- 2026-11-27 — [[2026-11-19 - ZenyHotelManager - atualização m6-operacao-fechamento E21 - 52521260]] (capture_id: 52521260-781d-465d-9991-c873f2c57f20): `JOSEException` e falha da montagem da asserção capturadas no FCM e `signerFactory` público (item 5 da captura), na subseção nova "FCM: falha da assinatura sem mensagem (M6 E21)"; nota do curador com a conferência por `git`.
- 2026-11-27 — [[2026-11-19 - ZenyHotelManager - atualização m6-operacao-fechamento E19 - a4e860e6]] (capture_id: a4e860e6-db23-408b-93cf-971ec88d0151): tipo `housekeeping.task-conflict` declarado pelo módulo e lista exata do `NotificationsApiTest` (item 3 da captura), na subseção nova "Tipo `housekeeping.task-conflict`, declarado pelo módulo (M6 E19)"; nota do curador com a conferência por `git`.
- 2026-11-27 — [[2026-11-19 - ZenyHotelManager - atualização m6-operacao-fechamento E05 - 43fe5d8e]] (capture_id: 43fe5d8e-211c-42fa-86ba-ac59160bb200): primeiros emissores de `room-released` e `inspection-rejected`, pelo `housekeeping` (item 3 da captura), na subseção nova "Primeiros emissores de `room-released` e `inspection-rejected` (M6 E05)"; nota do curador com a conferência por `git`.
- 2026-11-27 — [[2026-11-19 - ZenyHotelManager - atualização m6-operacao-fechamento E06 - 877344cc]] (capture_id: 877344cc-c11a-4746-bb4e-acf32fcf7e8c): tipo `housekeeping.lost-found-expired` (item 6 da captura), na subseção nova "Tipo `housekeeping.lost-found-expired` (M6 E06)"; nota do curador com a conferência por `git`.
