---
type: capture
status: inbox
created: 2026-11-29
capture_id: 4b4db7e8-392d-42a2-ab98-9583eec9e7f9
---
# ZenyHotelManager - atualização m7-pagamentos-fiscal E19

## Contexto

Fechamento da E19 do M7 (pré-autorização e captura de cartão no TEF), oitavo lote da cadeia automática, na branch `roadmap/m7-pagamentos-fiscal`. Traz o texto novo ou alterado de cada nota afetada, com a indicação de que a captura substitui ou complementa. Segue o formato das capturas anteriores do projeto (por exemplo [[2026-11-29 - ZenyHotelManager - atualização m7-pagamentos-fiscal E20 concluída - 43ca3a02]]).

## Conteúdo capturado

Resumo do agente a partir do handoff da E19 e da H18 do roadmap `docs/roadmaps/roadmap-m7-pagamentos-fiscal.md` e da subseção "Pré-autorização TEF (M7 E19)" da §12.2 da `docs/ARCHITECTURE.md`.

### 1. Nota "ZenyHotelManager - Módulo billing (caixa, pagamentos, caução e encerramento)" (parte `payments`), complementa

Subseção nova, "Pré-autorização TEF (M7 E19)". Não substitui nada; entra depois do cartão TEF (E03) e antes do Smart POS (E18).

A pré-autorização de cartão no terminal TEF (a caução integrada) é um agregado próprio do `payments`, `payments.card_authorization`, e não uma intenção de pagamento: ela nunca publica `PaymentSucceeded`. Como o cartão TEF da E03, tudo é **reportado pelo cliente** (o servidor não fala com o terminal e não recebe número de cartão, RNF-10); todo reporte passa pelo `CardReport` (guarda de PAN da E21). Os reportes da pré-autorização e da liberação ficam em `payments.card_authorization_report` (*append-only*, idempotente por terminal, NSU e tipo `PRE_AUTHORIZATION` ou `RELEASE`).

Ciclo: `PENDING` → `AUTHORIZED` | `DECLINED` | `EXPIRED` → `CAPTURED` | `RELEASED`.

- **Pré-autorização.** `PaymentsApi.startCardAuthorization` grava a pré-autorização `PENDING` (de 0,01 a 1.000.000,00; só o TEF, o Smart POS é `422 CARD_AUTHORIZATION_MODE_NOT_SUPPORTED`) com a janela do reporte de 1 a 60 minutos. `reportCardAuthorizationResult` aprovado a deixa `AUTHORIZED` com os dados do terminal e a validade `zeny.payments.tef.pre-authorization-validity` (padrão `P7D`, de `P1D` a `P30D`); recusado, `DECLINED`; o aprovado com ela já final fica gravado como `DISCREPANCY`. A `AUTHORIZED` de validade passada é lida `EXPIRED`, sem escrita. O job `payments-tef-expiry` (já existente da E03) vence também a pré-autorização `PENDING` de janela passada, no mesmo lote e sob a trava dela (o aprovado que chega depois fica `DISCREPANCY`).
- **Captura.** `startCardCapture(id, amount, purpose)` trava a pré-autorização e cria uma intenção TEF `PENDING` comum (o `purpose` dado, o destino da pré-autorização, a validade `zeny.payments.tef.intent-validity`) ligada a ela por `payment_intent.card_authorization_id` (coluna fixa, nula em toda intenção que não é captura; `captureIntentId` da vista é a mais recente). O terminal reporta a captura por `reportCardResult` nessa intenção, com o contrato da E03: a transação é gravada com `kind = CAPTURE`. Aprovada com a intenção `PENDING`: a intenção confirma o capturado (`PaymentSucceeded` do valor capturado) e a pré-autorização passa a `CAPTURED`, com `capturedAmount` = o capturado e `releasedAmount` = o pré-autorizado menos o capturado (subtração de `Money`, sem arredondar: R$ 300,00 sobre R$ 500,00 libera R$ 200,00; a captura total libera zero). Recusada: a intenção falha e a pré-autorização segue `AUTHORIZED`, com nova captura possível. Aprovada com a intenção já final: a divergência `CARD_APPROVED_AFTER_FINAL` da E03, a pré-autorização intacta. `refundSupport` da intenção de captura é `NOT_SUPPORTED`, como o TEF (a E24 muda).
- **Uma captura só por pré-autorização integrada** (a caução manual do `billing` aceita várias, `PARTIALLY_CAPTURED`): a captura encerra a pré-autorização e libera a sobra. A E04 não faz captura em duas vezes no TEF.
- **Liberação.** `reportCardAuthorizationRelease(id, report)` trava só a pré-autorização. Aprovada numa `AUTHORIZED` (também a vencida pela validade) sem captura pendente: `RELEASED`, com `releasedAmount` = o pré-autorizado. Aprovada com uma captura pendente, ou com a pré-autorização fora de `AUTHORIZED` (inclusive a que o job venceu de `PENDING`): o terminal já liberou, então o reporte fica gravado como `DISCREPANCY` e a pré-autorização não muda (nunca `409`). Recusada: o reporte fica gravado e nada muda.
- **Concorrência.** Ordem das travas, intenção → pré-autorização: o reporte da captura trava a intenção e depois a pré-autorização; o início da captura, a liberação, o reporte da pré-autorização e a expiração travam só a pré-autorização. Duas capturas ao mesmo tempo dão uma intenção e um `409 CARD_CAPTURE_IN_PROGRESS`; o reporte da captura e a liberação ao mesmo tempo nunca deixam a pré-autorização `CAPTURED` e `RELEASED`. O banco repete a regra: índice único `payment_intent_card_capture_open_uk` (uma captura `PENDING` ou `SUCCEEDED` por pré-autorização) e `card_authorization_coherence_ck` (situação coerente com os valores).
- **Terminal + NSU é uma operação só.** O par terminal + NSU normalizado já gravado num tipo (venda ou captura em `payments.card_transaction`; pré-autorização ou liberação em `payments.card_authorization_report`) e reportado em outro é `409 CARD_REPORT_CONFLICT`, sem gravar nada (não desfaz no terminal). O replay exato no mesmo tipo segue idempotente. Assim o mesmo NSU nunca confirma duas intenções (dois `PaymentSucceeded`). Vale também no reporte de venda ou captura da E03.
- **Contrato por `code`, exaustivo** (o consumidor é a E04, que publica os endpoints). Início da captura, sem gravar nada, nesta ordem: `422 PAYMENT_TEF_NOT_ENABLED`; `400 PAYMENT_INTENT_INVALID` (valor não positivo); `422 CARD_AUTHORIZATION_EXPIRED` (a `AUTHORIZED` de validade passada, cuja liberação ainda vale, ou a `PENDING` que o job venceu); `409 CARD_AUTHORIZATION_NOT_ACTIVE` (pendente, inclusive a de janela do reporte passada que o job ainda não venceu, recusada, capturada ou liberada); `409 CARD_CAPTURE_IN_PROGRESS` (esperar o reporte da captura pendente ou o vencimento dela); `422 CARD_CAPTURE_EXCEEDS_AUTHORIZED`. Reporte da pré-autorização e da liberação (duas fases, H14 a): `200 RECORDED`, confirmar no terminal; `200 DISCREPANCY`, o reporte ficou gravado sem efeito (na pré-autorização, desfazer se ainda puder; na liberação, nada a desfazer); `200 DECLINED`, nada a confirmar; `422 CARD_AMOUNT_MISMATCH`, `400 PAYMENT_INTENT_INVALID` e `400 CARD_NUMBER_NOT_ACCEPTED`, nada gravado, desfazer; `409 CARD_REPORT_CONFLICT`, **não desfazer**, repetir o reporte original ou escalar (é o único `409` da liberação).
- **Renovação no TEF.** O servidor não renova um TEF reportado pelo cliente: renovar é uma pré-autorização nova, reportada pelo cliente, mais a liberação da antiga. A etapa 600 do fechamento (E04) lista as pré-autorizações perto do vencimento e alerta. Decisão da revisão de arquitetura (I5), pela opção recomendada; custo se errada: a E04 reabre o critério de renovação.
- **Alternativas descartadas.** A `PaymentIntent` com um tipo de operação (pré-autorizar × capturar), que faria `SUCCEEDED` significar "autorizado" e exigiria filtrar o `PaymentSucceeded` em todo listener; a `card_transaction` com `intent_id` anulável para guardar a pré-autorização, que mexeria no tipo e nos índices de uma tabela *append-only* que já tem linhas.
- **Custos aceitos.** (a) A captura aprovada depois do vencimento da intenção de captura fica só como divergência `CARD_APPROVED_AFTER_FINAL`, com a pré-autorização `AUTHORIZED`, até a E05 conciliar. (b) Uma captura por pré-autorização. (c) A liberação aprovada fora de `AUTHORIZED` (ou com captura pendente) fica como divergência até a E05. (d) A recusa do par em outro tipo é conferida por leitura: as tabelas não têm índice único comum, então dois reportes do mesmo par em tipos diferentes ao mesmo tempo podem ser gravados os dois; a E05 concilia. (e) No rollback da `api` para a versão anterior, a leitura de uma transação `CAPTURE` falha no `valueOf` do enum `CardTransactionKind` (migração só aditiva).
- **Configuração:** `zeny.payments.tef.pre-authorization-validity` (padrão `P7D`, de `P1D` a `P30D`); a E10 confere a validade do adquirente real e o NSU único por operação no TEF escolhido.
- **Migrações:** `payments/V2026_11_29_1200` e `payments/V2026_11_29_1300` (só aditivas; as de `card_authorization`/`card_authorization_report` e da captura: coluna `payment_intent.card_authorization_id`, tipo `CAPTURE` e o índice único). A maior migração da branch passa a ser `V2026_11_29_1300` (pasta `payments`).
- **Job (§13):** a linha do `payments-tef-expiry` passa a citar também a pré-autorização `PENDING` de janela passada. A linha "Renovação de pré-autorizações perto do vencimento" segue com a E04.
- **Para a E04:** a caução TEF integrada usa `startCardAuthorization`, `reportCardAuthorizationResult`, `cardAuthorization`, `startCardCapture` (o `purpose` da captura, o `target` da pré-autorização) e `reportCardAuthorizationRelease`; o `billing` liga a sua `CardPreAuthorization` (teto 1.000.000,00, validade até 90 dias; a integrada vai de `P1D` a `P30D`) a esta pelo id; a `PENDING` de janela vencida antes do job dá `409 CARD_AUTHORIZATION_NOT_ACTIVE` na captura.
- **Para a E05:** as divergências da pré-autorização e da liberação ficam só em `payments.card_authorization_report` (`outcome = DISCREPANCY`), sem `ConfirmationDiscrepancy` (que exige intenção); a corrida do mesmo par entre `card_transaction` e `card_authorization_report`.
- **Para a E23 e a E24:** o modelo da pré-autorização nasce aqui; o Smart POS precisa de evento para as transições assíncronas (que a E19 não tem) e `CARD_AUTHORIZATION_MODE_NOT_SUPPORTED` sai quando o modo `SMART_POS` entrar; o `refundSupport` da intenção de captura é `NOT_SUPPORTED` e a matriz (linha da devolução de cartão) passou a decisão à E24.

### 2. Nota "ZenyHotelManager - Testes de integração", complementa

- O heap dos testes (`Test` do Gradle, `build.gradle.kts`) subiu de 2g para **3g**. Motivo: o gate da E19 caiu duas vezes por `OutOfMemoryError` no executor de testes (5680 testes, enquanto a base passava com 5857 e o mesmo heap); sem vazamento da E19, a margem já era estreita: 16 contextos Spring de ~80 MB + ~0,5 GB do import do ArchUnit no `ExtensibleEnumContractTest` + Kover passam de 2 GB. O `build.gradle.kts` tem um comentário com a conta.
- Decisão pela opção recomendada: subir o heap em vez de otimizar já o `ExtensibleEnumContractTest`. Custo: esconde crescimento de memória da suíte. **Dívida:** otimizar esse teste (descobrir os campos com `@ExtensibleEnum` por reflexão, ou rodar o ArchUnit num `Test` sem contextos Spring) para devolver a margem.
- Teste que adianta o relógio compartilhado o devolve (`ahead { }` ou `finally`), para não vazar o tempo adiantado para os outros testes (corrigido nos testes da E19).

### 3. Nota "ZenyHotelManager - Estado por marco" (e a seção Estado do hub "ZenyHotelManager"), complementa

- M7: E19 `#concluida` em 2026-11-29 (oitavo lote, cadeia automática). Revisão final (`revisor-seguranca`, opus) pronta para merge com ressalvas: 0 Crítico, 1 Importante e 4 Menores, todos tratados (o Importante: o mesmo terminal+NSU aceito como venda e como captura; virou `409 CARD_REPORT_CONFLICT`). Gate `./gradlew build` no `01e5f5a`: BUILD SUCCESSFUL em 37m 5s, 5910 testes, 0 falhas; `check-api-breaking.sh` sem mudança (nada de web); `osv-scanner` sem issues.
- **H18** (decisão do orquestrador, por delegação do usuário, pela opção recomendada): a E19 foi **dividida em três**. A E19 fica com a pré-autorização e a captura no TEF, lado `payments`; a **E24** (nova) fica com o cancelamento e o estorno da venda de cartão com aprovação, nos dois modos, pela conta (`refundSupport` do cartão, cancelamento da order vencida no terminal, notas obrigatórias da E22 sobre `chargeStatus`/`held`), e leva o critério `403 APPROVAL_REQUIRED`; a **E23** (nova) fica com a pré-autorização, a captura e a liberação no Smart POS pela porta do terminal e pelo `FAKE_PSP`, reaproveitando a operação de cancelar a order da E24. A E04 e a E10 passam a depender também da E23 e da E24. O M7 passa a ter **24 etapas**. Motivo: cerca de sete fatias contra o teto de 3. Custo se errada: só organização.
- Dependências: E24 depende de E17 e E22 (`#pendente`); E23 depende de E19 e E24 (`#pendente`); E04 depende de E02, E03, E15, E16, E17, E18, E19, E22, E23 e E24; E05 de E02, E03, E18 e E22.
- Estado do M7 agora: 13 etapas `#concluida` (E13, E01, E14, E02, E15, E16, E17, E21, E03, E18, E22, E20, E19); E09, E10 e E11 `#bloqueada` (Q-05); pendentes E24, E23, E04, E05, E06, E07, E08 e E12. Próxima elegível: E24.
- Integração: merge local na `main` no fim do lote; o push é do usuário.
- Decisões da etapa para revisão do usuário (tomadas pela opção recomendada): renovação no TEF como pré-autorização nova + liberação; uma captura por pré-autorização integrada; terminal+NSU como operação única entre tipos; heap 3g em vez de otimizar já o teste.

## Origem

- Projeto: ZenyHotelManager, repositório `/home/caio/repos/ZenyHotelManager`, worktree `.worktrees/m7-pagamentos-fiscal`, branch `roadmap/m7-pagamentos-fiscal`.
- Commits da etapa: `441939d` (Task 1), `4ea2a72` e `12e9ab2` (Task 2 e matriz), `01e5f5a` (heap 3g e relógio), `7c29fb5` (testador), `3cbde10` (correção da revisão final), fechamento em `5d4e407`; divisão H18 e plano em `f845976..dac6b97`.
- Fontes lidas: handoff "E19 — Pré-autorização e captura de cartão no TEF" e H18 no roadmap `docs/roadmaps/roadmap-m7-pagamentos-fiscal.md`; subseção "Pré-autorização TEF (M7 E19)" da §12.2 de `docs/ARCHITECTURE.md`.

## Por que registrar

Para o curador integrar nas notas indicadas a pré-autorização TEF, o heap de 3g dos testes e o estado novo do M7 (E24 e E23 criadas, E19 concluída), e para sessões seguintes não tratarem a E19 como pendente nem refazerem a divisão.

## Limitações e incertezas

- Os nomes completos das migrações `V2026_11_29_1200` e `V2026_11_29_1300` (sufixo depois de `__`) não foram lidos; o conteúdo de cada uma foi inferido do handoff (agregado e reportes; captura ligada) e deve ser conferido no repositório.
- O SHA do merge local na `main` não consta (o orquestrador o informa no relatório do lote).
- O texto da §12.2 foi transcrito com pequenos cortes; a fonte de verdade é a `docs/ARCHITECTURE.md` da branch.
- O hash de idempotência sem chave (pergunta da E20) segue sem decisão do usuário.

## Possíveis conexões

[[ZenyHotelManager]], [[ZenyHotelManager - Estado por marco]], [[ZenyHotelManager - Módulo billing (caixa, pagamentos, caução e encerramento)]], [[ZenyHotelManager - Testes de integração]], [[ZenyHotelManager - Schemas, migrações e views de relatório]], [[ZenyHotelManager - Eventos e jobs]]
