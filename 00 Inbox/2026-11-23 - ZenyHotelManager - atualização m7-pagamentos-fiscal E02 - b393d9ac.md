---
type: capture
status: inbox
created: 2026-11-23
capture_id: b393d9ac-5835-48a3-bfdf-40cd83f349d6
---
# ZenyHotelManager - atualização m7-pagamentos-fiscal E02

## Contexto

Resumo do agente: fechamento da E02 do M7 ("Pix no provedor: cobrança, confirmação e expiração"). Está `#concluida` em 2026-11-23, no segundo lote do M7, na branch `roadmap/m7-pagamentos-fiscal` (commit `51c6097`, "Fecha a E02 do M7: Pix no provedor concluído"), a ser integrado na `main` por merge local logo depois. Complementa as capturas `2026-11-21 ... E13`, `2026-11-23 ... E01 - 1985b140` e `2026-11-23 ... E14 - e9a1a4e4`. Depois da H10, a E02 ficou só com o lado `payments`; o recebimento na conta, o turno (H4) e a devolução com aprovação são da E15 (`billing`). Esta captura traz o texto novo ou alterado de cada nota afetada e diz se substitui ou complementa.

## Conteúdo capturado

### 1. `ZenyHotelManager - Estado por marco` e hub `ZenyHotelManager` (seção Estado): complementa a linha do M7

- M7 (pagamentos integrados e fiscal): **E13, E01, E14 e E02 `#concluida`** (E02 em 2026-11-23). Merge do lote na `main` em 2026-11-23 (local; push pendente do usuário).
- **Próxima elegível: E15** (Pix na conta; depende da E02) **ou E03** (cartão; depende de E01 e E14). E04 depende de E02, E03 e E15; E05 de E02 e E03; E06 de E02. E09, E10 e E11 seguem `#bloqueada` (Q-05, Q-13, Q-02/Q-03); E12 é o gate.
- Build oficial no `1496255`: BUILD SUCCESSFUL in 27m 4s, 5196 testes, 0 falhas (no `f7032e0`: 24m 44s, 5171). `check-api-breaking.sh` sem `ERR`. `check_test_integrity.py --base 9f5569a` sem apontamento. `osv-scanner` 2.7.1: 0 Critical, 0 High, 2 Medium e 3 Low, todos anteriores ao M7 (M8 E17).

### 2. `ZenyHotelManager - Módulo billing (caixa, pagamentos, caução e encerramento)`, parte `payments`, seção "Integração com provedores" (proposta na captura da E01, complementada na da E14): complementa

**Cobrança Pix**

- API em `PaymentsApi`: `startPixCharge` (a **intenção é criada pelo domínio**, com o provedor Pix selecionado e `expiresAt`; `enqueueCharge` na mesma transação), `sendPixCharge` (envio direto depois que a transação retorna, nunca em `afterCommit`) e `pixCharge` (leitura: txid, copia-e-cola, vencimento, situação). Intenção que já não está `PENDING` não gera cobrança no provedor.
- `payments.pix_charge`: **append-only**; grava txid, copia-e-cola, vencimento e `endToEndId` com o `SENT` do pedido (o `ProviderWriteResult` da E14 foi estendido e é gravado no `PaymentRequestRecorder.sent`, na mesma transação). O copia-e-cola é **validado só na gravação**; a consulta de confirmação o ignora, para nunca perder um pagamento por causa do QR.
- `payments.pix_charge_check`: controla a verificação periódica, com cadência `max(30 s, min(idade/10, 30 min))` e `requested_at`.

**Confirmação, expiração e divergências**

- **Confirmação só pela consulta** ao provedor (`PixChargeChecks.check`), pelo mesmo caminho para webhook e polling; o corpo do webhook nunca confirma. Webhook e polling simultâneos geram uma única confirmação e um único `PaymentSucceeded`.
- **Expiração só com prova** (consulta ao provedor), inclusive para pedido nunca enviado, e **respeitando o ambiente da marca** do pedido (correção da revisão final: a prova `404` ignorava o ambiente). Confirmação posterior a uma cobrança expirada vira divergência (`PAID_AFTER_EXPIRY`), não é descartada.
- **Divergências deduplicadas** por intenção, tipo e `endToEndId`, com índice único. Intenção `PENDING` com `AMOUNT_MISMATCH` ou `DUPLICATE_END_TO_END_ID` **sai da verificação automática** e fica `PENDING`, sem expirar, até a conciliação (E05); as duas listas de tipos (Kotlin e SQL) mudam juntas (teste as amarra).
- Verificação de envio: o envio confere intenção `PENDING` e devolução `REQUESTED` (`REQUEST_INVALID`, só no caminho de escrita); `succeededAt` limitado a `[createdAt, now]`; `ConfirmationOutcome.Unchanged` tratado.
- A E02 **não emite `PaymentSucceeded` com alvo do `billing`** até a E15 (o `PaymentSucceededListener` ainda falha de propósito, H1).

**Job e API**

- Job `payments-pix-checks` (polling com cadência, ShedLock; também verifica vencidas antes de `expire`). O job de envio e o de polling não disputam a marca: o de polling só consulta.
- API dos pedidos ao provedor: `GET /api/v1/payment-provider-requests…` (lista) e `POST` de `retry` e `dismiss` (regras da E14: `dismiss` só de `FAILED`; `409 PAYMENT_REQUEST_INVALID_TRANSITION`), todos com `payments.integration.manage` (`403` sem ela) e auditados.

### 3. `ZenyHotelManager - Segurança, autenticação e autorização`: complementa

**Padrão do webhook de entrada (ARCHITECTURE §8.1 e §12; decisão H3 com a revisão humana da E02)**

- Realm próprio `payments-webhook`, sobre o `ServiceCredentialRealm` da M5 E10, no prefixo `/api/v1/payments/webhooks/`. Credencial `paymentsWebhookToken` com prefixo `zpw_`, gerada pelo servidor, guardada só como **SHA-256 único** (`webhook_credential_id` na configuração do provedor); troca e `clear-credentials` com `payments.settings.manage` e trilha. A geração/troca devolve o segredo **uma vez**, com `201` e `Cache-Control: no-store`, **sem `@Idempotent`** (para não guardar o segredo na resposta idempotente).
- `403` por integração (credencial de um provedor não serve a outro). Sem credencial válida: `401`, sem efeito. O realm consta no `SecurityConfiguration` e no `ApiSecurityTest` como exceção explícita por realm.
- **Corpo estrito:** `txid` opcional de 1 a 35 caracteres (como na API Pix do BCB); desserialização estrita, `txid` só como texto (número ou booleano é recusado, sem coerção do Jackson); até 50 itens; `413` acima de 16 KiB, **só na aplicação** (o Caddy não limita; nota para a E12). Item sem `txid` de cobrança é ignorado e o lote responde `204`; lixo continua `400`.
- `204` **sem revelar existência** da cobrança. O corpo é só um aviso: a confirmação vem sempre da consulta.
- **Aviso assíncrono:** o webhook enfileira a verificação num executor qualificado e responde logo (nada de 50 consultas na requisição); se o aviso se perder, o job `payments-pix-checks` cobre (fallback). Um aviso que chega durante uma verificação no ar fica para a cadência.
- Ressalva da revisão final: o transporte por `Authorization: Bearer` é a hipótese frágil. E06, M8 E08 e E09 devem **conferir o esquema de autenticação do terceiro** antes de copiar o padrão; autenticação real (mTLS, assinatura) mexe na cadeia do `shared`.

### 4. `ZenyHotelManager - Eventos e jobs`: complementa

- Job **`payments-pix-checks`** (polling Pix com cadência e verificação de vencidas), junto de `payments-requests-send` (E14). Consta na ARCHITECTURE §13.
- Executor **`paymentsPixChecksExecutor`**, qualificado, usado pelo aviso assíncrono do webhook; **não tira o `applicationTaskExecutor`** (bean primário preservado). `destroyMethod = "close"` espera a fila no desligamento (Menor).

### 5. `ZenyHotelManager - Schemas, migrações e views de relatório`: complementa (altera "última migração")

- Migrações novas em `payments`: `V2026_11_23_1100`, `V2026_11_23_1200`, `V2026_11_23_1250`, `V2026_11_23_1300` e `V2026_11_23_1350` (tabelas `pix_charge` e `pix_charge_check`, índice único das divergências, credencial do webhook; os nomes completos dos arquivos não foram conferidos pelo escriba). **A última migração agora é `payments/V2026_11_23_1350`** (a da captura da E14, `payments/V2026_11_23_1000`, deixa de ser a última).
- Menor: a migração da E02 falharia num banco local de desenvolvimento que já tenha divergências repetidas (recriar o banco).

### 6. Decisões para o usuário (tomadas e revisáveis)

- **Revisão humana da E02 delegada ao orquestrador** (instrução do usuário em 2026-11-23: "pode substituir a revisão humana pela opção recomendada após uma consideração das opções"). **Padrão do webhook adotado** como descrito no item 3, com a ressalva do transporte por `Bearer`. Revisável pelo usuário.
- **H10** (E02 dividida, E15 criada): decisão delegada, registrada na captura da E14.
- Rulings: `txid` do webhook opcional (1 a 35); copia-e-cola validado só onde é gravado; divergências deduplicadas e intenção `PENDING` segurada fora da verificação automática; expiração só com prova, inclusive pedido nunca enviado, e respeitando o ambiente da marca; limite de corpo só na aplicação; métricas de webhook e de verificação adiadas para a E12.
- Notas para as próximas etapas: **E15:** `startPixCharge` na transação do `billing` e `sendPixCharge` depois que ela retorna; QR só com a cobrança `PENDING`; não há evento de vencimento (ler `pixCharge().status`); verificar a devolução no provedor e tratar confirmação ou falha de devolução em estado final como divergência; mostrar ao operador a intenção segurada por divergência. **E05:** tratar a intenção `PENDING` segurada. **E09:** `SENT` + `NOT_FOUND` na consulta fica `PENDING` (confirmar o expurgo do PSP real); `NotFound` só com prova. **E12:** limite de corpo no Caddy, métricas de webhook e de verificação, `log.debug` do Jackson no `ApiExceptionHandler` pode citar trecho do corpo. Menores adiados: pedido de cobrança vencida sem envio vira `FAILED` e alerta quando a conexão volta; a prova `404` não leva o ambiente em que a consulta saiu (corrida de duas trocas de ambiente); testes marcados deixam pedidos `PENDING` com marca no banco compartilhado.

## Origem

- Repositório: ZenyHotelManager (`/home/caio/repos/ZenyHotelManager`, worktree `.worktrees/m7-pagamentos-fiscal`), branch `roadmap/m7-pagamentos-fiscal`, commit `51c6097`, ainda não integrado na `main` no momento da captura (merge local logo depois).
- Commits da E02 (`b08c78b..1496255` e fechamento): plano `4120999`, `4d391d1`, `4a5ee70`, `9f5569a`; Task 1 `ab25b89`, `28145e5`; Task 2 `ffcf9d2`, `2ffe1b3`, `5a64f0a`; Task 3 `f8da3ac`, `a354f14`, `f7032e0`; fim da etapa `728367c`, `165e6ec`, `3ea9c06`, `60e581e`, `1496255`; fechamento `51c6097`.
- Arquivos lidos pelo escriba: `docs/roadmaps/roadmap-m7-pagamentos-fiscal.md` (hipóteses H3, H4, H9, H10, índice, seção E02 inteira com o handoff, início da E15). O plano `docs/superpowers/plans/2026-11-23-m7-pagamentos-fiscal-e02.md` (D1 a D9), a ARCHITECTURE §8.1, §12, §12.2 e §13, o código e as migrações **não foram lidos diretamente**; o que se diz deles vem do handoff e da descrição do orquestrador.
- Revisões: arquitetura do plano aprovada com notas na rodada 2 (a rodada 0 bloqueou com 8 Importantes e a rodada 1 com 1); fatias pelo `revisor-seguranca` (Task 1 na primeira, Tasks 2 e 3 após 1 rodada); revisão final (`9f5569a..f7032e0`) aprovada com ressalvas, 0 Crítico, 1 Importante corrigido; testador de etapa com 10 testes e, no redespacho, 1 defeito (`txid` coagido pelo Jackson) corrigido no `1496255`; re-revisão sem Crítico nem Importante.

## Por que registrar

A E15, a E05, a E06, a E09, a M8 E08 e o gate E12 herdam estes contratos (cobrança Pix, confirmação só pela consulta, padrão do webhook de entrada, divergências, expiração com prova). O curador precisa integrá-los às notas de `payments`, segurança, eventos e jobs e schemas, e atualizar o estado do M7.

## Limitações e incertezas

- O merge na `main` ainda não tinha ocorrido quando esta captura foi escrita; push é do usuário.
- Números, provas e decisões vêm do handoff e do pedido do orquestrador; o escriba não reexecutou testes, build nem gates e não conferiu código, migrações, plano nem ARCHITECTURE. Os nomes completos dos arquivos de migração e os detalhes de classes seguem o pedido e podem divergir em minúcias.
- A seção 2 complementa a seção "Integração com provedores" proposta nas capturas da E01 e da E14; onde integrar fica com o curador.
- Decisões marcadas "ruling" ou delegadas foram tomadas pela opção recomendada e são revisáveis pelo usuário.
- Nenhum segredo é registrado aqui; só o prefixo `zpw_` do formato do token.

## Possíveis conexões

[[ZenyHotelManager - Estado por marco]], [[ZenyHotelManager]], [[ZenyHotelManager - Módulo billing (caixa, pagamentos, caução e encerramento)]], [[ZenyHotelManager - Segurança, autenticação e autorização]], [[ZenyHotelManager - Eventos e jobs]], [[ZenyHotelManager - Schemas, migrações e views de relatório]], [[ZenyHotelManager - Módulo fnrh]], [[ZenyHotelManager - Módulo notifications]], [[ZenyHotelManager - Auditoria]].
