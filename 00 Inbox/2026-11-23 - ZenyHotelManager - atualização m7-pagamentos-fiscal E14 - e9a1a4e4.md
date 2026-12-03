---
type: capture
status: inbox
created: 2026-11-23
capture_id: e9a1a4e4-28e5-49a5-9b88-46eef82aae41
---
# ZenyHotelManager - atualização m7-pagamentos-fiscal E14

## Contexto

Resumo do agente: fechamento da E14 do M7 ("Envio de pedidos ao provedor"). Está `#concluida` em 2026-11-23, no segundo lote do M7, na branch `roadmap/m7-pagamentos-fiscal` (commit `b08c78b`, "Fecha a E14 do M7 e divide a E02 em E02 e E15 (H10)"), **sem merge na `main` até o fim do lote**. Complementa a captura `2026-11-23 - ZenyHotelManager - atualização m7-pagamentos-fiscal E01 - 1985b140` (a E14 nasceu da divisão da E01, H9; o que a captura da E01 listava como "Fica para a E14" está aqui). Nesta etapa a H10 também dividiu a E02: a **E02** fica com o lado `payments` e a **E15** (nova) com o lado `billing`. Esta captura traz o texto novo ou alterado de cada nota afetada e diz se substitui ou complementa.

## Conteúdo capturado

### 1. `ZenyHotelManager - Estado por marco` e hub `ZenyHotelManager` (seção Estado): complementa a linha do M7 (e a da captura da E01)

- M7 (pagamentos integrados e fiscal): E13, E01 e **E14 `#concluida`** (E14 em 2026-11-23), todas só na branch `roadmap/m7-pagamentos-fiscal`; merge na `main` no fim do lote.
- **H10 (2026-11-23):** a E02 foi dividida. **E02** (Pix no provedor: cobrança pela `PaymentsApi`, webhook por credencial de serviço com confirmação pela consulta, polling, expiração, `retry`/`dismiss` dos pedidos) mantém a revisão humana do webhook; a etapa nova **E15** (Pix na conta: recebimento na conta e no sinal, turno da H4 ou "a alocar", pendência do fechamento, devolução com aprovação) depende da E02, e a **E04** passa a depender de E02, E03 e E15.
- **Próxima etapa: E02** (dependências E01 e E14 `#concluida`). Depois: E15 e E03; E04, E05, E06 a E08 `#pendente`; E09, E10 e E11 `#bloqueada` (Q-05, Q-13, Q-02/Q-03); E12 gate.
- Build oficial no `cace3af`: BUILD SUCCESSFUL in 22m 20s, 5096 testes, 0 falhas (no `e7d485c`: 24m 28s, 5074 testes). `check-api-breaking.sh` sem `ERR`. `check_test_integrity.py --base 7ca0c65` sem apontamento. `osv-scanner` 2.7.1: 0 Critical, 0 High, 2 Medium e 3 Low, todos anteriores ao M7 (M8 E17).

### 2. `ZenyHotelManager - Módulo billing (caixa, pagamentos, caução e encerramento)`, parte `payments`, na seção "Integração com provedores" proposta na captura da E01: complementa

**Pedidos de escrita ao provedor** (`payments.provider_request`; padrão da ARCHITECTURE §12 e do `fnrh`, com dois caminhos de envio, job e envio direto, daí a tomada atômica):

- **Um pedido por recurso:** operação (criar cobrança, devolver, iniciar operação de terminal), provedor, intenção, devolução, referência idempotente **derivada da intenção ou da devolução** (o `enqueue` deriva do que está gravado, não do que o chamador passa) e repetida em toda tentativa. Situação `PENDING → SENT | FAILED | DISMISSED`, tentativas, próxima tentativa, id remoto e código da última falha.
- **Tomada com prazo (compare-and-set em transação própria, antes da chamada):** `claim_token`, `claimed_until` e `claimed_environment`. Substitui o `reconciling_until` previsto na D4 do plano da E01. O prazo cobre job e envio direto: ninguém concilia nem reenvia enquanto a escrita de outro ainda pode estar no ar.
- **Marca de escrita em curso que só some com prova** (resposta do provedor ou conciliação conclusiva). Com a marca presente, o envio **concilia pela consulta antes de repetir**; conciliação ambígua falha fechado; conciliação abandonada é retomada depois do prazo, sem segunda criação. Timeout de leitura numa escrita é resultado incerto (`UNKNOWN_OUTCOME`): nada é reenviado sem conciliar ou repetir a mesma referência.
- **`retry` preserva a marca** (o reenvio continua conciliando). **`dismiss` só de `FAILED`** (refina a D4 da E01, que listava `PENDING → DISMISSED`; como no `fnrh`). Transição inválida: `409 PAYMENT_REQUEST_INVALID_TRANSITION`; ambos exigem `payments.integration.manage` (`403` sem ela) e são auditados. São de **domínio e serviço**; os endpoints ficam na E02.
- **Backoff:** `1 min × 2^(n−1)` até `1 h`; `FAILED` na 8ª tentativa. **Falha permanente conta a tentativa** (como no `fnrh`); falha local (sem configuração, desligado) não conta e nada sai.
- **Gravação do resultado condicionada ao token**, num bean próprio (`PaymentRequestRecorder`, `@Audited payments.request.send`, ator sistema): quem perdeu a tomada não grava.
- **Alerta** (`PaymentRequestAlerts`): `notifications.integration-failure` depois do commit, a quem tem `payments.integration.manage` (modelos Gerente e Financeiro); o resultado fica gravado mesmo se o alerta falhar. Nada de texto do provedor no alerta nem na trilha.
- **API de domínio:** `PaymentRequests.enqueueCharge` e `enqueueRefund` (sem `enqueue` para terminal até a E03); `retry`/`dismiss`; `PaymentRequestSender` (`send(id)` e `sendDue`), `ProviderRequestHandlers` (um handler por operação; só há o de criação de cobrança, via `pixCharges(code)`). `sendDue` busca só pedidos de **provedores com conexão** (`dueIds`) e **isola cada provedor**: a leitura de conexão que lança não derruba o lote (defeito achado pelo testador, corrigido no `2cf922b`). Exceção de `connections.current(code)` virou `INTERNAL_ERROR` (Menor M1 da Task 3 da E01).
- **Status e métrica:** o `GET /api/v1/payment-providers/{code}/status` ganha as contagens `requests` por situação e `inFlight`, que conta **só `PENDING` e `FAILED`**. Métrica `zeny_payments_provider_requests{provider,status}`; a série `in_flight` **se sobrepõe às situações** (documentado, sem renomear).
- **Propriedades** `zeny.payments.requests.*` (`PaymentsProperties.Requests`), validadas **só no boot**.
- **Contrato de tempo do adaptador (ARCHITECTURE §12.2, custos aceitos):** a chamada inteira da escrita (autenticação, retries internos, redirecionamentos) cabe em `connect-timeout + read-timeout` contados **da tomada**; senão o prazo da tomada cresce. A E09 deve cumprir.
- **Custo aceito:** um `PENDING` de provedor desligado de vez não pode ser encerrado por `dismiss` (só `FAILED`); fica visível no status e na métrica.

### 3. `ZenyHotelManager - Eventos e jobs`: complementa

- Job **`payments-requests-send`** (ShedLock `PT1H`, intervalo de 1 min): chama `sendDue`, só para provedores com conexão, isolado por provedor. Consta na ARCHITECTURE §13. Além do job, há o envio direto logo depois do commit de quem enfileira (a E02 chama `send(id)` depois que a transação retorna, nunca em `afterCommit`); o teste concorrente prova uma única chamada de criação quando job e envio direto disputam o mesmo pedido.

### 4. `ZenyHotelManager - Arquitetura e estrutura de módulos`: complementa

- Aresta **`payments → notifications`** entra no `PaymentsModule` (`allowedDependencies`) e no `ModularityTest` (já constava na tabela §3.1 da ARCHITECTURE). `payments` agora depende de `shared` e `notifications`; segue sem depender de `billing`, `frontdesk` nem `pos`. A ARCHITECTURE §12.2 ganha "pedidos de escrita ao provedor", o contrato de tempo do adaptador e os custos aceitos.

### 5. `ZenyHotelManager - Schemas, migrações e views de relatório`: complementa (altera "última migração")

- Migração nova na pasta `payments`: `V2026_11_23_1000__create_payment_provider_requests.sql` (tabela `payments.provider_request`). **A última migração agora é `payments/V2026_11_23_1000`** (a da captura da E01, `payments/V2026_11_21_1300`, deixa de ser a última).
- Menores abertos: o trigger não fixa `attempts = 0` e `last_failure` nulo na saída do `FAILED`; o banco não confere provedor e referência contra a intenção (só a aplicação deriva); o `CHECK` de `remote_ref` precisa ser alargado para o id `ORD…` do Mercado Pago na E03.

### 6. Decisões para o usuário (tomadas e revisáveis)

- **H10 (delegada pelo usuário em 2026-11-23, "pode substituir a revisão humana pela opção recomendada"):** E02 dividida em E02 (`payments`) e E15 (`billing`); E04 passa a depender da E15. Alternativa descartada: E02 inteira com 5 ou 6 fatias. Até a E15, a E02 não emite `PaymentSucceeded` com alvo do `billing` (o `PaymentSucceededListener` ainda falha de propósito, H1).
- Rulings do orquestrador (E14): `dismiss` só de `FAILED` (custo acima); prazo único de tomada no lugar do `reconciling_until` (pela revisão de arquitetura); falha permanente conta a tentativa; `inFlight` só de `PENDING`/`FAILED`, com a série `in_flight` sobreposta às situações; `dueIds` só de provedores com conexão, isolado por provedor; contrato de tempo do adaptador na §12.2.
- Notas para as próximas etapas: **E02:** `enqueueCharge` na transação que cria a intenção e `send(id)` depois do retorno; estender `ProviderWriteResult` com QR e copia-e-cola, gravados no `PaymentRequestRecorder.sent` na mesma transação do `SENT`; **obrigatório, com teste:** o envio confere intenção `PENDING` e devolução `REQUESTED` (`REQUEST_INVALID`, só no caminho de escrita; hoje uma devolução `FAILED` local com pedido `PENDING` ainda é enviada); falha de gravação persistente hoje consulta para sempre sem `FAILED` nem alerta (contar como `INTERNAL_ERROR` ou alertar depois de N); a leitura do status com contagens também alimenta os gauges da E01 (uma consulta a mais por raspagem). **E03:** handler e `enqueue` de `START_TERMINAL_OPERATION` (uma operação sem handler ocuparia o lote); alargar o `CHECK` do `remote_ref`. **E09:** cumprir o contrato de tempo; `NotFound` só com prova do provedor; confirmar se um segundo `PUT /cob/{txid}` é idempotente; passar ao adaptador o ambiente da tomada (hoje lido duas vezes). Menores da re-revisão: alinhar o KDoc de `ProviderCapability` com a §12.2 (prazo contado desde a tomada); blindar `PaymentRequestSendDueIsolationTest` e o `sendDue` do `PaymentRequestSenderTest` contra o lote de 50 com o relógio compartilhado adiantado; KDoc de `UNAVAILABLE` ainda diz "esgotada".

## Origem

- Repositório: ZenyHotelManager (`/home/caio/repos/ZenyHotelManager`, worktree `.worktrees/m7-pagamentos-fiscal`), branch `roadmap/m7-pagamentos-fiscal`, commit `b08c78b`, ainda não integrado na `main`.
- Commits da E14 (`483aa2f..cace3af`, correções e fechamento): plano `c431c50`, `27a8fdb`, `7ca0c65`; Task 1 `e58fd73`, `a73ca6d`, `e73c561`; Task 2 `dafbe9b`, `d11fb0a`, `ef62fc2`; Task 3 `258a5e7`, `f54654f`, `e7d485c`; fim da etapa `08a37f6`, `121b4e9`, `cace3af` (testador), `2cf922b`, `f11ac1c` (correção); fechamento e H10 em `b08c78b`.
- Arquivos lidos pelo escriba: `docs/roadmaps/roadmap-m7-pagamentos-fiscal.md` (hipóteses H8 a H10, índice, seção E14 inteira com o handoff, início da E02). Plano `docs/superpowers/plans/2026-11-23-m7-pagamentos-fiscal-e14.md`, `docs/ARCHITECTURE.md` §12.2 e §13, o código de `payments/` e a migração **não foram lidos diretamente** (a ferramenta de busca não estava disponível ao escriba); o que se diz deles vem do handoff e da descrição do orquestrador. Nomes de classes, propriedades e métrica seguem o pedido.
- Revisões: arquitetura do plano aprovada com notas na rodada 1 (`revisor-arquitetura`); a rodada 0 bloqueou com 1 Crítico (marca de escrita sem prazo: o job conciliava e podia reenviar um pedido cuja escrita direta ainda estava no ar) e 5 Importantes, corrigidos. Fatias pelo `revisor-seguranca` aprovadas na primeira. Revisão final (`7ca0c65..e7d485c`) aprovada com ressalvas (0 Crítico, 2 Importantes resolvidos: teste da conciliação abandonada; contrato de tempo na §12.2). Testador de etapa: 1 defeito de produção (corrigido), redespachado uma vez sem defeito novo. Re-revisão (`e7d485c..cace3af`) sem Crítico nem Importante. Revisão humana: não.

## Por que registrar

A E02, a E03, a E09 e o gate E12 herdam estes contratos (pedido idempotente com tomada com prazo, conciliação antes de repetir, contrato de tempo do adaptador, alerta por `notifications`, regra de `dismiss`). O curador precisa integrá-los às notas de `payments`, eventos e jobs, arquitetura e schemas, e atualizar o estado do M7.

## Limitações e incertezas

- O merge na `main` só ocorre no fim do lote; até lá os commits existem só na branch.
- Números, provas e decisões vêm do handoff (texto do orquestrador); o escriba não reexecutou testes, build nem gates, e não conferiu código, migração, plano nem ARCHITECTURE. Detalhes como o nome exato das colunas, os valores padrão de `zeny.payments.requests.*` e o texto da §12.2 não foram verificados.
- A seção 2 complementa a seção "Integração com provedores" proposta na captura da E01; onde integrar fica com o curador.
- Decisões marcadas "ruling" foram tomadas pela opção recomendada e são revisáveis pelo usuário.

## Possíveis conexões

[[ZenyHotelManager - Estado por marco]], [[ZenyHotelManager]], [[ZenyHotelManager - Módulo billing (caixa, pagamentos, caução e encerramento)]], [[ZenyHotelManager - Eventos e jobs]], [[ZenyHotelManager - Arquitetura e estrutura de módulos]], [[ZenyHotelManager - Schemas, migrações e views de relatório]], [[ZenyHotelManager - Módulo fnrh]], [[ZenyHotelManager - Módulo notifications]], [[ZenyHotelManager - Auditoria]], [[ZenyHotelManager - Segurança, autenticação e autorização]].
