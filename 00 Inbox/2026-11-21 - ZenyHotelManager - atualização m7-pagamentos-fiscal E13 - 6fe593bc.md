---
type: capture
status: inbox
created: 2026-11-21
capture_id: 6fe593bc-7b48-4c29-935b-5f3a6acd8a39
---
# ZenyHotelManager - atualização m7-pagamentos-fiscal E13

## Contexto

Resumo do agente: fechamento da E13 do M7 ("Métricas do fechamento no primeiro boot e Menores dos roteiros do gate", etapa de manutenção herdada do M6). O M7 começou em 2026-11-21 (primeiro lote, `claude --agent orquestrador`, limite de 5 etapas). A E13 está `#concluida` na branch `roadmap/m7-pagamentos-fiscal`, **sem merge na `main` até o fim do lote**. Esta captura traz o texto novo ou alterado de cada nota afetada e diz se substitui ou complementa. Complementa a captura `2026-11-21 - ZenyHotelManager - atualização m7-pagamentos-fiscal sincronização com o M6 - 99b9e258`, que não é equivalente (trata da sincronização do roadmap).

## Conteúdo capturado

### 1. `ZenyHotelManager - Estado por marco` e hub `ZenyHotelManager` (seção Estado): complementa

- Decisão: o M7 começou em 2026-11-21 (primeiro lote, limite de 5 etapas). A E13 está `#concluida` na branch `roadmap/m7-pagamentos-fiscal`, sem merge na `main` até o fim do lote. As demais etapas do M7 (E01 a E12) seguem `#pendente` no que esta captura cobre.
- Decisões do usuário na entrevista de abertura do lote (2026-11-21, todas pelas opções recomendadas), registradas nas hipóteses do roadmap:
  - **H2 (regra de três):** na E01, `payments` implementa o padrão de integração (porta e adaptador, classificação de falhas com resultado incerto, saneador, registro append-only sem texto livre, status por endpoint e `MeterBinder`, sem `HealthIndicator`, alerta por chamada direta a `notifications`) no próprio módulo, com o `fnrh` como referência e sem mexer nele; a extração para `shared` é decidida na E06 (`fiscal`, terceira integração), com três usos reais. Alternativas descartadas: extrair as peças puras já na E01 e migrar o `fnrh` (etapa maior, mexe em módulo homologado, abstração com dois exemplos); framework genérico com tabelas comuns em `shared` (conflita com o schema por módulo da §11).
  - **H3 (webhook = gatilho autenticado + confirmação pela consulta):** o endpoint do webhook fica numa cadeia de credencial de serviço (`ServiceCredentialRealm`, M5 E10, `Authorization: Bearer`), com um segredo por provedor gerado pelo servidor e guardado só como hash; sem ele, `401`. O corpo é só um aviso (txid): o pagamento só é registrado depois da consulta ao provedor pela porta, pelo mesmo caminho do polling. PSP que não envia header ganha um autenticador próprio no adaptador real (E09). Vale como padrão para `fiscal` (E06) e `distribution` (M8 E08); a E02 o fixa, com revisão humana. Alternativas descartadas: corpo assinado (HMAC) e confiável, que exige um esquema por provedor e dois caminhos de confirmação; mTLS no proxy, que amarra a segurança à infraestrutura e não se testa sem ela.
  - **H4 (Pix confirmado depois: turno aberto ou "a alocar"):** usa o turno guardado na cobrança se ainda estiver aberto; senão, o turno aberto do mesmo operador; se ele não tiver nenhum, a confirmação fica "a alocar" (intenção paga, pagamento ainda fora da conta), aparece na conta e nas pendências do fechamento, e quem tem `billing.payments.receive` a aloca no próprio turno aberto, com trilha. O turno fechado não muda e `billing.payment.cashier_shift_id` segue `NOT NULL`. Alternativas descartadas: pagamento integrado sem turno (muda o formato persistido e tira o Pix da conferência do turno); sempre o turno original, mesmo fechado (altera turno já conferido, contra a RN-03).
  - Também decidida em 2026-11-21 (H8, entrevista do arquiteto): a E13 foi criada antes da E01 para que as métricas de `payments` e `fiscal` já nasçam tratando "hotel ainda não criado" como "sem dado" e o `m7-roteiro.sh` nasça sobre a `lib-roteiro.sh` corrigida; os advisories do `osv-scanner` anteriores ao M7 ficam com a M8 E17.
- Resumo do agente (estado): `osv-scanner` 2.7.0 na E13: 0 Critical, 0 High, 2 Medium e 3 Low, todos anteriores ao M7 (M8 E17). Build oficial no `643c83c`: BUILD SUCCESSFUL, 4895 testes, 0 falhas.

### 2. `ZenyHotelManager - Módulo endofday`: complementa a parte das métricas

- Decisão (D1, como implementado, pela opção recomendada, revisável): o `EndOfDayMetrics.refresh` (leitura agendada, `zeny.endofday.metrics.refresh-interval`) roda normalmente; só uma `IllegalStateException` da leitura com `HotelApi.profile() == null` vira "sem dado" (sem log, leitura anterior mantida; os gauges ficam `NaN` até a primeira leitura válida). Qualquer outra falha vira `WARN` só com a classe da exceção, sem mensagem nem pilha, e sem consultar o perfil. O plano previa consultar o perfil antes; consultar no `catch` evita uma leitura a mais por ciclo e não muda o efeito.
- É o padrão das leituras agendadas que dependem do hotel (E01 `payments`, E06 `fiscal`); métricas que não dependem do hotel não consultam a `HotelApi`.
- Limitação aceita: com o hotel criado e não configurado (`profile()` nulo), uma `IllegalStateException` de outra origem também vira "sem dado". Um predicado próprio na `HotelApi` seria mais exato, mas muda a API do `hotel`.
- O `WARN` do `EndOfDayMetrics` no primeiro boot com banco novo sumiu dos gates m5 e m6 (0 ocorrência no log da `api`).

### 3. `ZenyHotelManager - Docker, observabilidade e CI` (seção do gate em `docker/gate/`): complementa

- A varredura (`leak_sweep`) de `secret` registra o valor cru e as formas escapadas pelo encoder JSON (`JsonValueWriter` do Spring Boot: `\"`, `\\`, controles em `\uXXXX` maiúsculo; `jq` com e sem `-a`). Prova: `Rua das Acácias` acusado só com `Acácias` no arquivo, e o inverso.
- `NON_JSON_ALLOWED` na `lib-roteiro.sh`: as linhas do log da `api` fora do JSON são redigidas, agrupadas e, fora da lista, reprovam o gate (antes só eram contadas); a varredura lê o log inteiro. (Decisão D4.)
- O `redact` passa a redigir do segredo mais longo para o mais curto.
- `log_review` usa o separador `\u001f` em vez de `@tsv` (sem dobrar barras e sem deslocar campo vazio).
- Trava atômica do workdir no `run-gate.sh` (`.gate.lock`, com pid, projeto e roteiro): a segunda execução no mesmo workdir sai com 2, sem tocar em nada, e imprime o `ps -p` e o `down -v` exatos, com `--env-file`. O `gate-env.sh` publica por `ln` e recusa env existente. Decisão D3: recusa, não separação por projeto (a saída do roteiro também ficaria em disputa).
- `ensure_tokens` não faz login em subshell (`BASH_SUBSHELL`): no `m7-roteiro.sh`, chame `poll` e `await_*` no nível de topo e leia o `GOT` (um login em subshell deixava refresh tokens fora da varredura).
- `m6-roteiro.sh` sem laço de espera próprio (usa o `poll`) e sem `RES_ID` global (a reserva da seção 4 virou `RES1_ID`; as funções `fnrh_*`/`await_fnrh_*` recebem o id por parâmetro).
- `fnrh-mock` usa o helper `toJson` do WireMock (sem escape HTML) nos três mapeamentos que copiam valor do pedido; prova com `docker run --rm` da imagem fixada, valor com `"` e `\`.
- Três autotestes sem Docker: `docker/gate/lib-selftest.sh` (31/0), `docker/gate/test/lib-edge-selftest.sh` (27/0) e `docker/gate/test/run-gate-selftest.sh` (42/0, `run-gate.sh` real com docker falso, inclusive TERM no meio). Devem rodar antes do `run-gate.sh`.
- A entrada do `EndOfDayMetrics` saiu da `WARN_ALLOWED` dos roteiros e da tabela "WARN e ERROR esperados" do `docker/gate/README.md`: o m5 agora espera 41 `WARN` (39 do PDFBox e 2 da FNRH) e o m6, 39 do PDFBox.
- Números dos gates da etapa: m5 no `a70a9ac`: 304 conferências, 0 falhas, 0 `ERROR`, sobras 0/0/0; m6 no `a70a9ac`: 313/0; m6 de novo no `63ecaba` (depois da mudança no `redact` e no `log_review`): 313/0, 39 `WARN` do PDFBox, 0 linhas fora do JSON, sobras 0/0/0. O m5 não foi rodado depois da correção do `redact`/`log_review` (ruling aceita pela revisão); a E12 deve rodar m5 e m6 de novo.
- Menores abertos do handoff, sem efeito no produto:
  - trava sem pid se um sinal chegar entre o `mkdir` e a gravação do pid (a execução seguinte recusa e diz como limpar);
  - comentário "com tab" velho em `lib-roteiro.sh` perto do `log_review`;
  - o cache da ordenação do `redact` não vale em subshell (só desempenho);
  - `runCatching` no ramo ISE pega `Throwable`;
  - KDoc de topo do `EndOfDayMetricsHotelMissingTest` fala só em "hotel não criado";
  - segredo com `\n` dá falso positivo e linha só de espaços ou `\r` conta como inesperada (os dois reprovam, nunca escondem);
  - `m5-roteiro.sh` ainda tem laços próprios e `RES_ID` global (fora do critério);
  - um `poll` entre obter e usar um token de aprovação pode renovar a sessão (não verificado).

### 4. `ZenyHotelManager - Testes de integração`: complementa

- `EndOfDayMetricsHotelMissingTest` e `EndOfDayMetricsHotelMissingEdgeTest`: testes de unidade com `ListAppender` do Logback. Cobrem hotel ausente sem `WARN` e gauges `NaN`, `DataAccessResourceFailureException` e `QueryTimeoutException` com hotel não configurado (continuam `WARN` só com a classe, sem a mensagem do banco), falha da própria `profile()` e o ramo ISE com perfil presente. Prova por mutação do testador: o ramo ISE com perfil presente falha com a mutação `onSuccess = { null }`.
- O boot com banco novo (que não se reproduz no banco compartilhado, onde o hotel já existe) foi provado por esses testes de unidade e pelos gates m5 e m6 com banco novo.

## Origem

- Repositório: ZenyHotelManager (`/home/caio/repos/ZenyHotelManager`, worktree `.worktrees/m7-pagamentos-fiscal`).
- Branch: `roadmap/m7-pagamentos-fiscal`; base da etapa `1aa135f`.
- Commits da E13: Task 1 `c50289b`, `7db5349`, `6f5ac4d`; Task 2 `3c0aa00`, `51db7d1`, `a70a9ac`; testador `643c83c`; correção do fim da etapa `63ecaba`; fechamento `33097ec` e `a4145af` (handoff).
- Arquivos lidos: `docs/roadmaps/roadmap-m7-pagamentos-fiscal.md` (seção E13 com o handoff, linhas H2, H3, H4 e H8 da tabela de hipóteses). O plano `docs/superpowers/plans/2026-11-21-m7-pagamentos-fiscal-e13.md` (2 fatias) é citado pelo handoff; o agente não o leu diretamente.
- Revisão final (`revisor-seguranca`): aprovado com ressalvas no `a70a9ac` (0 Crítico; I1, lacuna de teste do ramo ISE com perfil presente, levado ao testador); re-revisão de `a70a9ac..63ecaba` sem Crítico nem Importante. Revisão de arquitetura do plano dispensada (sem ADR, contrato, persistência, fronteira de módulo nem peça nova de runtime). Revisão humana: não.

## Por que registrar

Os padrões fixados aqui (métricas antes do hotel, gate com varredura escapada e trava, H2 a H4) são herdados pelas etapas E01, E02, E06, E12 e pela M8 E08.

## Limitações e incertezas

- O merge na `main` só acontece no fim do lote; até lá os commits existem só na branch `roadmap/m7-pagamentos-fiscal`.
- Os números e provas vêm do handoff do roadmap (texto do orquestrador); o escriba não reexecutou testes nem gates.
- O plano da etapa não foi lido, apenas citado pelo handoff.
- As decisões D1, D3 e D4 foram tomadas pela opção recomendada e são revisáveis pelo usuário.

## Possíveis conexões

[[ZenyHotelManager - Estado por marco]], [[ZenyHotelManager]], [[ZenyHotelManager - Módulo endofday]], [[ZenyHotelManager - Docker, observabilidade e CI]], [[ZenyHotelManager - Testes de integração]], [[ZenyHotelManager - Módulo fnrh]], [[ZenyHotelManager - Módulo billing (caixa, pagamentos, caução e encerramento)]].
