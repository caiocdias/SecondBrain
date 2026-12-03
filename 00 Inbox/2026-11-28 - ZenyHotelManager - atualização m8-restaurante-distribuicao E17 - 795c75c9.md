---
type: capture
status: inbox
created: 2026-11-28
capture_id: 795c75c9-d04c-4e11-b088-d4732e0c26d7
---
# ZenyHotelManager - atualização m8-restaurante-distribuicao E17

## Contexto

Fechamento da etapa E17 do roadmap `m8-restaurante-distribuicao` (supply chain, osv-scanner, checksums do Gradle e propagação W3C de tracing). Cada item abaixo diz qual nota do brain complementa ou substitui e qual trecho. O curador consolida quando o usuário processar a Inbox.

## Origem

- Projeto: ZenyHotelManager. Repositório: `/home/caio/repos/ZenyHotelManager`. Branch: `roadmap/m8-restaurante-distribuicao`.
- Commits: `fc543ec..3b93f10` (último: `3b93f10`, "Corrige a revisão final da E17: geração reproduzível dos checksums, vetor do tracestate e docs do osv-scanner"). Integração na `main` por merge local logo depois; sem push.
- Data: 2026-11-28. Texto fornecido pelo orquestrador da etapa (resumo do agente com base na execução da E17).

## Conteúdo capturado

### 1. Nota `ZenyHotelManager - Ambiente, banco, chaves e build`

Complementa as seções "Spring Boot 4.1.2 e restrições de versão" e "Supply chain na M6 E17". **Substitui** a lista de resíduos do scanner "2 Medium e 3 Low".

**Restrições novas** (são pisos, cada uma com condição de saída no `gradle/libs.versions.toml`):

- `opentelemetry` 1.67.0 pela plataforma `io.opentelemetry:opentelemetry-bom` em `implementation(platform(...))`. Alinha a família `io.opentelemetry` inteira (api, common, context, extension-trace-propagators, sdk, sdk-common, sdk-logs, sdk-metrics, sdk-trace). Sai quando o Spring Boot trouxer >= 1.67.0. O `io.opentelemetry.semconv` segue 1.41.1.
- `commons-lang3` 3.20.0 como restrição `classpath` no `buildscript` (o plugin do Spring Boot 4.1.2 traz o 3.16.0 via spring-boot-buildpack-platform -> commons-compress). Sai quando o plugin trouxer >= 3.18.0.
- `logback-core` e `logback-classic` 1.5.38 como restrição na configuração `ktlint` (o ktlint-cli 1.8.0 traz 1.3.16). O `slf4j-api` do ktlint subiu sozinho para 2.0.17. Sai quando o ktlint-cli trouxer o logback >= 1.5.34. O ktlint segue analisando (provado com violação temporária).

**Scanner na data** (osv-scanner 2.7.1, `-L gradle.lockfile -L buildscript-gradle.lockfile`, 430 + 74 pacotes): **No issues found** (0 vulnerabilidades). Saíram GHSA-ccrj-gw8r-854m, GHSA-j288-q9x7-2f5v, GHSA-jhq6-gfmj-v8fx, GHSA-p47f-322f-whfh e GHSA-qqpg-mvqg-649v. Fecha o risco aceito da decisão M5 E14 (a).

**`osv-scanner.toml` na raiz:** sem exceções ativas. Exceção só como `[[IgnoredVulns]]` com `id`, `reason` (quem aceitou e por quê) e `ignoreUntil` (prazo). O osv-scanner carrega esse arquivo sozinho quando está ao lado dos lockfiles, com ou sem `--config`.

**Verificação de checksums do Gradle ligada** (`gradle/verification-metadata.xml`, sha256, sem PGP, `verify-metadata` true, confiança sem checagem só para `-sources.jar` e `-javadoc.jar`; 678 componentes). Convenção nova: toda mudança de dependência ou plugin roda no mesmo commit:

- `./gradlew dependencies --write-locks` **e**
- `GRADLE_USER_HOME="$(mktemp -d)" ./gradlew --write-verification-metadata sha256 help` (em home limpa: com cache quente faltam .module/pom e só o docker build quebra).

Revise o diff: entrada nova = artefato novo; sha256 diferente para a mesma versão é alerta, não atualização; o modo de escrita não remove entradas velhas. Para testar uma versão antiga localmente, a verificação recusa o grafo (comportamento esperado).

### 2. Nota `ZenyHotelManager - Docker, observabilidade e CI`

Complementa a seção de CI.

- Workflow novo `.github/workflows/dependency-scan.yml`: osv-scanner 2.7.1 baixado do release oficial com sha256 conferido (`sha256sum --check --strict`); roda em push na `main`, PR, toda segunda 09:00 UTC (`cron: "0 9 * * 1"`) e `workflow_dispatch`; `permissions: contents: read`; falha com qualquer vulnerabilidade fora do `osv-scanner.toml`. Para atualizar o scanner, troque versão e sha256 juntos.
- Ainda não rodou no GitHub: dispare por `workflow_dispatch` depois do push. Agendamento sem atividade pode ser desligado pelo GitHub após 60 dias.
- A imagem (`docker/Dockerfile`) também verifica os checksums, porque o contexto inclui `gradle/`.
- Decisões M5 E13 (c) (scanner fora do CI) e (d) (checksums para depois) foram **invertidas** pela E17 (ruling do orquestrador, revisável pelo usuário).
- Tracing: testes novos `TracingPropagationTest` e `TracingPropagationAttackTest` (em `src/test/kotlin/com/zeny/hotel/shared/`): propagação W3C pela ponte do Micrometer, `traceparent` inválido/duplicado/ausente, `tracestate` hostil perto e acima de 8 KiB (Tomcat), e guarda de versão que lê o `Implementation-Version` dos jars `io.opentelemetry` em runtime (exige >= 1.67.0 e alinhados). O caminho real do Boot (filtro de observação e MDC nos logs) segue sem teste de integração (dívida).

### 3. Nota `ZenyHotelManager - Estado por marco`

Complementa o M8.

- E17 `#concluida` em 2026-11-28 (recorte de inauguração, segunda leva: E20, E18 e E17 concluídas; próximas do recorte: E14 e E16).
- Revisão final da `revisor-seguranca` (opus): With fixes, 0 Crítico, 2 Importantes corrigidos numa rodada.
- Gate em `3b93f10`: `./gradlew build` -> BUILD SUCCESSFUL in 29m 49s, 5727 testes, 0 falhas (a execução anterior no mesmo HEAD teve 1 falha instável em `FnrhIntegrationLogAttackTest`, que passou 3/3 isolado); oasdiff `No changes detected`.
- O gate leva 25-30 min nesta máquina: use limite de 45 min.

### 4. Dívida registrada

- `FnrhIntegrationLogAttackTest` ("each outcome leaves exactly one table row and one log line") instável: HTTP 403 sem a linha de log capturada, uma vez em ~5 gates.
- O caso com o vetor real do GHSA no `TracingPropagationTest` não foi provado vermelho na 1.62.0.
- Recomendado ao usuário instalar `actionlint` e `zizmor`.

## Por que registrar

Atualizar a referência técnica do projeto no brain com as restrições de versão, a nova convenção de checksums, o workflow de scan e o estado do M8.

## Limitações e incertezas

- Os números (pacotes, componentes, testes, tempos) vêm do relato do orquestrador; não os reverifiquei no repositório.
- O workflow `dependency-scan.yml` ainda não rodou no GitHub.
- A inversão das decisões M5 E13 (c) e (d) é ruling do orquestrador, pendente de revisão do usuário.

## Possíveis conexões

- [[ZenyHotelManager]]
- [[ZenyHotelManager - Ambiente, banco, chaves e build]]
- [[ZenyHotelManager - Docker, observabilidade e CI]]
- [[ZenyHotelManager - Estado por marco]]
- [[ZenyHotelManager - Módulo fnrh]]
