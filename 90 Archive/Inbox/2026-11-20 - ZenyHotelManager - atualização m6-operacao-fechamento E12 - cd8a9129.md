---
type: capture
status: archived
created: 2026-11-20
capture_id: cd8a9129-3735-422c-a1de-d1765e65d474
---
# ZenyHotelManager - atualização m6-operacao-fechamento E12 (gate do M6 e fim da Fase 1)

## Conteúdo capturado

Resumo do agente: a E12 fechou o gate do M6 e a Fase 1 da SPEC. Cada bloco abaixo diz qual nota de tema é afetada e se o texto substitui ou complementa a nota. O curador integra; esta captura apenas propõe. Onde esta captura trata do mesmo assunto que as capturas anteriores do M6 (E18 a E23 e "fim do lote"), vale esta, por ser a mais nova.

### 1. `ZenyHotelManager - Estado por marco` (substitui o item do M6; complementa o resto)

Substitui o item do M6 pelo texto abaixo. Os demais marcos ficam como estão.

- **M6 (Operação diária e fechamento): concluído, e a Fase 1 da SPEC encerrada, em 2026-11-21 (data do histórico do roadmap), salvo a revisão humana da E12.** As 23 etapas estão `#concluida` na branch `roadmap/m6-operacao-fechamento` (E01 a E23, com a E04 dividida na E19, a E09 na E23 e as manutenções E15 a E18, E20 e E21). O gate foi verificado no commit `c34e733`; o merge na `main` vem no fim do lote e o push fica com o usuário.
- **Evidência do gate:**
  - Cópia limpa do commit `9775ed1` (`git archive`, `GRADLE_USER_HOME` novo, `--no-daemon --no-build-cache`): `clean build` e `clean test`, **4885 testes, 0 falhas, 0 erros, 0 pulados**; lockfiles sem diferença; `check-api-breaking.sh main` (oasdiff) sem `ERR` em `/api/v1`; `osv-scanner` com 0 Critical e 0 High.
  - Compose do M6 a partir da cópia limpa: **313 conferências, 0 falhas**. Compose do M5 rodado de novo com o roteiro atual: **304 conferências**.
  - Gate do projeto no HEAD do lote `c34e733`: `BUILD SUCCESSFUL in 24m 32s`, 4885 testes, 0 falhas.
  - `check_test_integrity.py --base 23ce09a`: exit 0, sem apontamentos. Revisão final do `revisor-seguranca` (opus): aprovada com ressalvas, sem Crítico nem Importante, nas duas passagens.
  - O alerta do fechamento (`alerts.yaml`) passou no `promtool` na E10 (8 regras) e não mudou desde `53fc97a`; esta máquina não tem `promtool`.
- **Cenário da Fase 1 provado** pelo `MilestoneM6EndToEndTest` e pelo roteiro do compose: reserva com hora prevista de chegada, check-in, fechamento (diária uma vez por noite, as 11 etapas, snapshot e PDF `DAY_REPORT` da data, rotinas de checklist do novo dia), tarefa de permanência gerada, distribuída, executada offline e inspecionada, check-out com saldo zero, tarefa de saída, submissões FNRH de check-in e check-out (só a FNRH em WireMock).
- **Pendências herdadas, com o desbloqueio:**
  - **M5 E09** (homologação da FNRH), `#bloqueada` pela Q-12: o hotel obter o Cadastur e a credencial da FNRH; cobrada pelo gate de inauguração (M8 E13), antes da operação real.
  - **M8 E18**: entrega a uma pessoa dos alertas do fechamento (`ZenyEndOfDayFailed`, `ZenyEndOfDayNotRun`); as regras já existem.
  - Q-12 e as demais questões abertas da SPEC §10 seguem no `docs/roadmaps/README.md`.
- **Decisões para o usuário do lote E23–E12** (tomadas pelo orquestrador pela opção recomendada, sob a autorização do usuário, e revisáveis):
  - E12: a permanência (`STAYOVER`) não exige inspeção (D5 da E01), então no cenário a UH chega a Inspecionada pela inspeção voluntária da E05; a biblioteca comum dos roteiros foi extraída agora (`lib-roteiro.sh`); `endOfDayTime` 06:00 no roteiro para o fechamento automático não vencer durante o gate; o `WARN` do `EndOfDayMetrics` no boot com banco novo fica como Menor de produção (recomendado: manutenção).
  - E23: PDF arquivado é anexo sensível mesmo sem nome de hóspede (as views não publicam nome; a premissa da H23 c não se confirmou); finalidade só do servidor (`serverOnly`); lista do arquivo devolve ids, não URLs (o download sai pelo `files`); ADR pela receita `ROOM` dos lançamentos; sem endpoint HTTP do snapshot (KPIs são do M10); sem trilha própria para snapshot e índice.
  - E13: terceira operação na aresta `endofday -> reporting` (`endOfDayPendingItems`), contra a letra da nota da etapa e a favor do escopo (o `arquiteto` ajusta o texto); pendências também com `endofday.runs.read` (subconjunto sem saldo, sem nome de ponto de caixa, sem `lastFailure`); etapa própria `end-of-day-pending` (950); FNRH sem integração (Q-12) gera uma pendência por submissão acumulada em cada fechamento, sem limite (recomendado tratar no M8); datas fechadas antes do deploy ficam sem snapshot e sem PDF.
  - DNS do WSL nos gates: o `resolv.conf` da máquina (`search Home 8.8.8.8`) leva 40 s para recusar nome inexistente e quebra o `SerproFnrhGatewayAttackTest`; os gates rodam com `LOCALDOMAIN=" " RES_OPTIONS="timeout:1 attempts:1"` no processo. Corrigir o resolvedor da distro fica com o usuário.
- **Próximo passo:** revisão humana da E12 (a etapa tem "Revisão humana: sim") e, depois do merge, sincronizar o roadmap do M7 com o código (regra 2 de `docs/roadmaps/README.md`). Para o M7: a etapa `card-pre-authorizations` (600) do fechamento segue `NOT_APPLICABLE` até a renovação; as pendências de notas rejeitadas (RF-FEC-04) entram em `ReportingApi.endOfDayPendingItems` quando o `fiscal` existir; o gate do M7 será `run-gate.sh ... m7` com um `m7-roteiro.sh` sobre a `lib-roteiro.sh` e a sua `WARN_ALLOWED`, e o teste do marco no padrão do `MilestoneM6EndToEndTest`.

### 2. Hub `ZenyHotelManager`, seção "Estado" (substitui o item do M6 e o fim do item do M5)

Texto novo do item:

- M0 a M5 concluídos (M5 em 2026-11-12, gate E12, merge `ab8b406`), salvo a E09 do M5 `#bloqueada` (Q-12, cobrada no M8 E13). **M6 concluído em 2026-11-21, e com ele a Fase 1 da SPEC, salvo a revisão humana da E12:** as 23 etapas `#concluida` na branch `roadmap/m6-operacao-fechamento`, gate verificado em `c34e733` (cópia limpa `9775ed1`: 4885 testes, 0 falhas; compose do M6 com 313 conferências, 0 falhas), com o merge na `main` ao fim do lote. Próximo passo: revisão humana da E12 e sincronizar o M7. Detalhes em [[ZenyHotelManager - Estado por marco]]. Esta atualização é proposta por captura; quem a integra ao hub é o curador, ao processar a Inbox.

### 3. `ZenyHotelManager - Docker, observabilidade e CI` (complementa, com a parte do gate)

Texto novo para a seção do gate em `docker/gate/`:

- **Gate do M6:** `docker/gate/m6-roteiro.sh` (16 seções: cenário, arquivo e PDF, pendências, painel, governança, CSV e XLSX, OS com OOO e aprovação, achado e dano, fechamento de D2 com caixa aberto, varredura e revisão do log). `docker/gate/lib-roteiro.sh` é a biblioteca comum aos dois roteiros (m5 e m6) e concentra os controles de segredo e de varredura, para não divergirem. Chamada: `run-gate.sh <workdir> <porta> [projeto] [m5|m6]`. O roteiro roda num banco novo (`down -v` antes e depois). O `docker/gate/README.md` traz o roteiro do M6 e a tabela dos `WARN` esperados.
- **Lista `WARN_ALLOWED` por roteiro:** o gate exige `ERROR` igual a 0 no log da `api` e reprova quando aparece um `WARN` fora da lista do roteiro. O gate lista os WARN e ERROR distintos do log antes da varredura e conta valores distintos.
- **WARN esperados (resumo do agente):**
  - PDFBox, fonte substituta: 39 ocorrências no gate do M6, 13 por `DAY_REPORT` (o fechamento arquiva 3 relatórios; também aparece nos testes de integração).
  - `EndOfDayMetrics` no boot com banco novo: 1 ocorrência (ver o bloco 5).
  - Queda da FNRH no roteiro do M5: esperada pelo cenário de falha do mock; a lista exata está no `docker/gate/README.md` do M5 e não foi relida para esta captura.
- **`run-gate.sh` recusa com saída 2 quando o `docker` falha** (por exemplo, o `docker ps` de `leftovers`), em vez de seguir até o `down -v`. O download do PDF no roteiro só segue a URL do próprio servidor.
- Resultado no worktree depois da rodada final: m6 com 313 conferências e 0 falhas, m5 com 304, ambos com 0 `ERROR` e sobras 0/0/0 (contêineres, volumes e redes).
- Tempo dos gates nesta máquina: de 21 a 31 min ociosa e até 54 min com outra sessão; use `timeout 3600`, o resolvedor ajustado (ver acima) e um Gradle ou `docker build` por vez.

### 4. `ZenyHotelManager - Testes de integração` (complementa)

- **`MilestoneM6EndToEndTest`** fica na raiz do pacote de testes, como os dos marcos anteriores, e é o teste de gate do M6. Roda com `@EndOfDayIntegrationTest` (banco próprio `zeny_endofday`, o caminho próprio da H10) e com as **etapas reais** do fechamento, em dois fechamentos manuais; operadores pelos modelos de role; só as submissões FNRH da própria reserva, em WireMock; relógio (`MutableClock`) devolvido no `finally`.
- **Padrão de limpeza com cada passo protegido:** o teste termina com a limpeza em passos independentes, cada um dentro do seu próprio `runCatching`/guarda, para a falha de um não impedir os seguintes (relógio devolvido, turno de caixa fechado, `EndOfDayTestRuns.settle()`), e as pendências do teste são conferidas também pela UH, não só pela data.
- **Inspeção voluntária na permanência:** como o tipo `STAYOVER` não exige inspeção, o cenário leva a UH a Inspecionada pela inspeção voluntária (E05); a inspeção pela tarefa só aparece na saída. Afirmar a UH Suja depois do fechamento da data D1.
- Os testes do testador da etapa cobrem o check-out antes do pagamento recusado sem gravar nada, a diária contra o preço literal (e não contra a mesma função de produção) e a lista inteira das chamadas à FNRH.

### 5. `ZenyHotelManager - Módulo endofday` (complementa; Menor de produção)

- **WARN do `EndOfDayMetrics` no boot com banco novo:** o `refresh` agendado roda antes de o hotel existir e cai em `IllegalStateException`, registrando um `WARN`. Os gauges ficam `NaN` por até 30 s, e o alerta (`for: 5m`) não dispara. Sem efeito no fechamento. É um Menor de produção para manutenção: recomendado dar atraso inicial ao `refresh` ou tratar "hotel não criado" como "sem dado", sem `WARN`. Entra na lista `WARN_ALLOWED` do gate enquanto não for corrigido.
- O fechamento real tem 11 etapas (100 a 1000, com `daily-statistics` 800, `end-of-day-reports` 900 e `end-of-day-pending` 950); o cenário da Fase 1 confere o snapshot, o `DAY_REPORT` e as pendências da data.

## Contexto

Fecho da E12, etapa de gate do M6 (Operação diária e fechamento) no ZenyHotelManager. Publicada pelo escriba a pedido do orquestrador, conforme a regra de atualização do `CLAUDE.md` do projeto. A data de criação desta captura (2026-11-20) é a do relógio da máquina; o histórico do roadmap registra a conclusão como 2026-11-21.

## Origem

- Projeto: ZenyHotelManager, repositório `/home/caio/repos/ZenyHotelManager`, worktree `/home/caio/repos/ZenyHotelManager/.worktrees/m6-operacao-fechamento`, branch `roadmap/m6-operacao-fechamento`, commit `310a8af` (gate verificado em `c34e733`; cópia limpa `9775ed1`).
- `docs/roadmaps/roadmap-m6-operacao-fechamento.md`: handoff "E12 — Gate do marco M6 e fim da Fase 1" (em "Evidências e handoff"), "Definição global de pronto" e a entrada de 2026-11-21 do histórico de revisões; também as notas de handoff da E13 e da E23 para as decisões citadas.
- `docs/roadmaps/README.md` do mesmo commit (conclusão do M6 e da Fase 1).
- Dados do pedido do orquestrador (lista de notas afetadas e figuras de conferências).

## Por que registrar

O curador consolida o estado do M6, o gate em `docker/gate/` e o padrão do teste de marco nas notas de tema; o próximo marco (M7) parte daqui.

## Limitações e incertezas

- Não li `docker/gate/README.md` (o pedido o dava como opcional): a lista exata dos `WARN` do roteiro do M5 (queda da FNRH) não foi conferida e a contagem de 3 relatórios arquivados por fechamento é inferida de "39 WARN, 13 por `DAY_REPORT`".
- O texto do bloco 4 sobre `runCatching` por passo descreve o padrão "cada passo protegido" a partir do handoff ("limpeza protegida"); o detalhe de implementação não foi relido no código.
- Não vi o texto atual das notas `Estado por marco`, `Docker, observabilidade e CI`, `Testes de integração` e `Módulo endofday`; por isso os blocos dizem "substitui" ou "complementa" sem posições exatas. O curador decide onde encaixar.
- Os merges na `main` e a revisão humana da E12 ainda não aconteceram no momento desta captura.
- Os caminhos do worktree são locais e podem sumir depois do merge.

## Possíveis conexões

- [[ZenyHotelManager]]
- [[ZenyHotelManager - Estado por marco]]
- [[ZenyHotelManager - Docker, observabilidade e CI]]
- [[ZenyHotelManager - Testes de integração]]
- [[ZenyHotelManager - Módulo endofday]]
- Capturas do mesmo marco: E13 (`a78fbc91`) e E23 (`c0ccfce5`).
