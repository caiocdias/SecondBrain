---
type: capture
status: inbox
created: 2026-11-28
capture_id: bf5a22f7-1baf-49d2-9910-d1cae0a246d4
projects:
  - "[[ZenyHotelManager]]"
---
# ZenyHotelManager - atualização m8-restaurante-distribuicao E18

## Conteúdo capturado

Resumo do agente (fonte: handoff da E18 em `docs/roadmaps/roadmap-m8-restaurante-distribuicao.md` e diffs `2c4519e..cb71083` do repositório, lidos por trecho). A E18 ("Coleta e entrega de alertas") fechou `#concluida` em 2026-11-28 na branch `roadmap/m8-restaurante-distribuicao`, commits `2c4519e..cb71083` (o último é `cb71083`, "Fecha a E18 do M8: alertas de backup e de fechamento entregues por e-mail"); o merge local na `main` será feito neste lote. Esta captura complementa as de E10 ([[2026-11-28 - ZenyHotelManager - atualização m8-restaurante-distribuicao E10 - 330fe325]]), E11 ([[2026-11-28 - ZenyHotelManager - atualização m8-restaurante-distribuicao E11 - b0bc7da6]]), E19 ([[2026-11-28 - ZenyHotelManager - atualização m8-restaurante-distribuicao E19 - 91cfab92]]) e E20 ([[2026-11-28 - ZenyHotelManager - atualização m8-restaurante-distribuicao E20 - 07406884]]) e não as substitui, salvo onde dito.

### 1. Nota `ZenyHotelManager - Docker, observabilidade e CI` (complementa a seção de alertas/observabilidade e a de compose; substitui qualquer frase de que "nenhum alerta é entregue" ou de que o Prometheus/Alertmanager ainda não existem no compose)

**Serviços novos em `docker/compose.yaml`, sem porta publicada (`expose` apenas):**
- `prometheus` (`prom/prometheus:v3.16.0`): raspa a cada 30 s a `api` (job `api`, `http://api:8080/actuator/prometheus`, que o proxy continua recusando com 404) e o `backup` (job `backup`, `backup:9188/metrics`); avalia `docker/prometheus/alerts.yaml`; retenção de 15 dias no volume `prometheus-data`. Configuração em `docker/prometheus/prometheus.yml` (`fallback_scrape_protocol: PrometheusText0.0.4` no job `backup`, porque o `busybox httpd` não manda Content-Type e o Prometheus 3 recusaria a raspagem). Sem `depends_on` de saúde da `api` ou do `backup`: um destino S3 fora na primeira subida não pode calar os alertas.
- `alertmanager` (`prom/alertmanager:v0.35.1`): entrega por e-mail SMTP. Fica só na rede nova `alerting` (compartilhada com o `prometheus`; a rede não é `internal`, porque precisa alcançar o SMTP externo; o isolamento é a `api` e os demais serviços não estarem nela). A configuração é gerada na partida por `docker/alertmanager/alertmanager-entrypoint.sh` a partir das `ZENY_ALERT_*`: o entrypoint valida as variáveis (recusa valor com aspas, quebra de linha, `#` ou `{{`; a mensagem nomeia a variável, nunca o valor) e grava a senha SMTP só num arquivo de modo 600 no tmpfs `/run/zeny-alert` (recusa diretório que não seja tmpfs), nunca no volume `alertmanager-data`. Motivo: o Alertmanager não expande variáveis de ambiente na configuração. Instância única, sem cluster. Fora do override de produção, sem `ZENY_ALERT_EMAIL_TO` ele sobe sem entrega e avisa no log (só desenvolvimento).
- Volumes novos `prometheus-data` e `alertmanager-data`; rede `alerting`.

**Métricas do backup:** coletor em shell (`docker/postgres/backup-metrics.sh`, instalado pela imagem `docker/postgres/Dockerfile`) servido por `busybox httpd` no próprio serviço `backup`, porta 9188 (`expose`). Métricas: `zeny_backup_last_full_completion_timestamp_seconds`, `zeny_backup_wal_last_archived_timestamp_seconds`, `zeny_backup_wal_last_failed_timestamp_seconds`, `zeny_backup_wal_ready_count`, `zeny_backup_wal_oldest_ready_timestamp_seconds`, `zeny_backup_collect_success`, `zeny_backup_metrics_collected_timestamp_seconds`. Decisão: o coletor fica no `backup` e não na `api`, porque uma métrica na `api` lhe daria a credencial do repositório de backup, contra a direção da E14. Descartados: `postgres_exporter` (não lê `pgbackrest info`), `pgbackrest_exporter` e `node-exporter` (imagens de terceiros a mais), Pushgateway (a *staleness* é a errada: a métrica velha continua "viva").

**Regras de alerta (`docker/prometheus/alerts.yaml`):**
- Grupo novo `zeny-backup` (RNF-07: RPO 1 h, uma base completa por dia), com as gravações `zeny:backup_last_full_age_seconds` e `zeny:backup_wal_last_archived_age_seconds` e os alertas: `ZenyBackupDown` (alvo `backup` fora, 2 min), `ZenyBackupFullTooOld` (base completa com mais de 26 h = 93600 s), `ZenyBackupFullMissing` (backup de pé por 2 h sem nenhuma base completa), `ZenyBackupWalArchiveFailing` (última falha do `archive_command` mais nova que o último WAL arquivado, 10 min), `ZenyBackupWalArchiveStuck` (segmento `.ready` esperando há mais de 1 h; mede o `.ready` mais velho, não a idade do último arquivado, para o banco ocioso não alarmar), `ZenyBackupMetricsStale` (duas condições com o mesmo nome, distintas pelo rótulo `cause`: `collection_stalled`, coleta parada há mais de 15 min, e `read_failing`, `zeny_backup_collect_success == 0` por 15 min).
- Grupo novo `zeny-api` com `ZenyApiDown` (alvo `api` fora ou ausente, 5 min).
- Os grupos `zeny-outbox` e `zeny-end-of-day` (M2/M6 E10) já existiam e passam a ter quem os avalie e entregue; o comentário do `zeny-end-of-day` agora diz que a entrega é do Alertmanager.
- Nenhum alerta leva dado pessoal: só contagens, durações e nomes técnicos.

**Testes:**
- `docker/prometheus/test/run-rules-test.sh` (`promtool check rules` + testes de unidade em `docker/prometheus/test/alerts-test.yaml`) → `SUCCESS`.
- `docker/alertmanager/run-alert-test.sh` (+ `compose.alert-test.yaml`): compose isolado com Mailpit (`axllent/mailpit:v1.34.0`, só no teste). Parar o `backup` → `ZenyBackupDown` no Mailpit em ~204–216 s; fechamento impedido → `ZenyEndOfDayNotRun` pela regra real em ~109–129 s (com `ZENY_ENDOFDAY_TRIGGER_CATCHUPWINDOW=PT1M` só no override de teste e `endOfDayTime` gravado 70 min antes do relógio; o harness recusa rodar entre 00:00 e 01:15 de São Paulo). Inclui o caso negativo do AUTH (senha errada → `535 5.7.8` do Mailpit, nada entregue) e varredura de segredo/dado pessoal em corpo dos e-mails e logs (0 ocorrências). Última execução: `alertas por e-mail: 56/56 OK`, sem sobras de contêineres, volumes ou redes.
- Selftests de shell: `docker/alertmanager/test/alertmanager-entrypoint-selftest.sh` e `-extra-selftest.sh` (89/89 no extra), `docker/backup/test/backup-metrics-selftest.sh` (41/0) e `backup-metrics-extra-selftest.sh` (28/28), `docker/prod/test/preflight-selftest.sh` (213/0).
- `docker/prod/run-tls-test.sh` ganhou a conferência de que o `config -q` do override de produção recusa a ausência de cada `ZENY_ALERT_*`, de que só o `proxy` publica 80/443 e a seção 4b (anexo sensível baixado pela URL devolvida, pelo `Caddyfile.prod`, mesmo sha256, com `Host` de porta estranha).
- `docker/backup/run-backup-test.sh` voltou a 193/0 (a regressão do anexo sensível, 193/2 em `2c4519e`, vinha da E20; ver `X-Forwarded-Port`).

**`X-Forwarded-Port` no Caddy:** `docker/caddy/routes.caddy` (importado também pelo `Caddyfile.prod`, portanto vale em produção) passa a mandar `header_up X-Forwarded-Port {http.request.port}` na rota geral para `api:8080`. Motivo: o Caddy manda `X-Forwarded-Host` com a porta mas não `X-Forwarded-Port`; sem ele, o `RemoteIpValve` do Tomcat (E20, `forward-headers-strategy: native`) perdia a porta e a URL de download do anexo sensível saía errada (`http://localhost/…` num proxy fora de 80/443). Efeito: a porta vem do cabeçalho `Host` do cliente, mas só entra na URL devolvida a quem pediu (provado na seção 4b do teste TLS); vazia em domínio sem porta (o Tomcat ignora o valor vazio). Complementa o item de cabeçalhos do proxy da captura E20.

**Monitor externo e heartbeat (`docs/operacao/implantacao.md`, seções "Alertas" e "Monitor externo"):** o Alertmanager roda dentro da VPS, então o monitor externo continua necessário para a VPS inteira fora do ar e para o caminho do alerta quebrado. Novo heartbeat do caminho do alerta, no mesmo cron do host: só envia o sinal se `prometheus` e `alertmanager` respondem `/-/ready` e `alertmanager_notifications_failed_total` não passou do valor guardado em `/var/tmp/zeny-notif-failed` (comparação com `-le`). Depois de um reinício do Alertmanager o contador zera; falhas logo depois só aparecem quando ele passa do valor guardado, e o alerta de teste mensal (`amtool alert add ZenyAlertTest …`, primeiro dia do mês) continua sendo a prova da entrega. A mesma seção traz: configuração do destino com exemplo Gmail e senha de app, silêncio de manutenção (`amtool silence add/query/expire`), consulta de alertas e regras por `exec` e túnel SSH para a interface web. A verificação pós-implantação passa a incluir `prometheus` e `alertmanager` em `$DC ps` e os alvos `api up` e `backup up`; Atualização e Rollback recriam também `prometheus` e `alertmanager` com `--force-recreate` (bind mounts de arquivo único); a lista de arquivos do checkout que têm de ser do mesmo commit inclui `docker/prometheus/prometheus.yml`, `alerts.yaml` e `docker/alertmanager/alertmanager-entrypoint.sh`. `docs/operacao/backup-e-restauracao.md` troca a "verificação diária, manual, até a E18" por "alertas e conferência semanal". A E18 saiu dos riscos aceitos do recorte (`docs/operacao/implantacao.md` e `docs/operacao/checklist-inauguracao-minima.md`); restam E14 e E15.

**Gate:** `./gradlew build` no HEAD `a01e886` → `BUILD SUCCESSFUL in 26m 46s`, 5708 testes, 0 falhas, 0 pulados. O gate leva cerca de 26–27 min nesta máquina (a primeira execução nesse HEAD estourou o limite de 30 min em `:test`, sem falha, e foi repetida com 45 min); planeje o limite de tempo com folga. `.github/scripts/check-api-breaking.sh main` → `No changes detected`. `osv-scanner` 2.7.1 nos lockfiles: 0 Critical, 0 High; imagem `prom/prometheus:v3.16.0` com 2 High (GO-2026-5264, lido como pseudo-versão `0.0.0-…+dirty`: falso positivo, a v3.16.0 é o módulo 0.316.0, acima da 0.305.2 corrigida) e `prom/alertmanager:v0.35.1` com 0 Critical e 0 High.

### 2. Nota `ZenyHotelManager - Ambiente, banco, chaves e build` (complementa; acrescenta as variáveis de alerta e o pré-voo)

- Variáveis `ZENY_ALERT_EMAIL_TO` (lista separada por vírgula, sem espaço depois da vírgula), `ZENY_ALERT_EMAIL_FROM`, `ZENY_ALERT_SMTP_HOST` (`host:porta`), `ZENY_ALERT_SMTP_USERNAME`, `ZENY_ALERT_SMTP_PASSWORD` e `ZENY_ALERT_SMTP_REQUIRE_TLS` (padrão `true`), documentadas em `docker/.env.example` e `docker/.env.prod.example`.
- No `docker/compose.prod.yaml`, as cinco primeiras são obrigatórias (`${VAR:?…}`: sem destino o profile de produção não sobe, para não haver alerta perdido em silêncio) e `ZENY_ALERT_SMTP_REQUIRE_TLS` é fixada em `"true"`. No compose base o destino é opcional.
- A senha SMTP vai **entre aspas simples** no `.env` (o Compose interpreta `$`); o Alertmanager apara os espaços das pontas (o entrypoint avisa no log), então senha que começa ou termina com espaço não funciona. Ela existe só no `.env` (modo 600), num arquivo de modo 600 no tmpfs do contêiner e no ambiente do contêiner do Alertmanager criado pelo Compose: por isso **aparece em `docker inspect`** e em `docker compose config` sem `-q`. Não cole a saída em chat, issue ou e-mail; use `config -q` para validar.
- `docker/prod/preflight.sh` reprova `ZENY_ALERT_EMAIL_TO`, `_EMAIL_FROM`, `_SMTP_HOST`, `_SMTP_USERNAME` e `_SMTP_PASSWORD` ausentes ou vazios, e `ZENY_ALERT_SMTP_REQUIRE_TLS` definida e diferente de `true`. A senha SMTP não passa pelo mínimo de 16 caracteres (só não pode ser vazia).

### 3. Nota `ZenyHotelManager - Estado por marco` e o hub (seção Estado) (complementa)

- M8 E18 `#concluida` em 2026-11-28. Recorte de inauguração, segunda leva: E20 e E18 concluídas; próximas, nesta ordem, E17, depois E14 e E16. Merge na `main` a ser feito neste lote; nenhum push.
- Alerta (também na captura E20): `opentelemetry-api` GHSA-ccrj-gw8r-854m, aceito só até a operação real (03/12/2026); a E17 precisa entrar antes ou o usuário renova o aceite.
- ARCHITECTURE: §15.1 (diagrama e texto da composição de produção) e §16 (alertas e decisões da etapa) foram atualizados com o que está acima.

### 4. Decisões revisáveis do handoff (já tomadas; o usuário pode revisar)

- **Canal: e-mail SMTP** (nativo do Alertmanager, sem fornecedor novo). Contra: o e-mail pode ir ao spam ou demorar; trocar por Telegram ou webhook custa cerca de uma fatia, só no entrypoint do Alertmanager.
- **Imagens oficiais fixadas aceitas** (`prom/prometheus:v3.16.0`, `prom/alertmanager:v0.35.1`, `axllent/mailpit:v1.34.0` só no teste): os High do Prometheus são falso positivo e os `Unknown` vêm de dependências Go num serviço sem porta pública. Contra: CVE real no Prometheus interno; mitigação: trocar a tag numa atualização.
- **`X-Forwarded-Port` no Caddy**, fora do plano original, como descrito acima.
- **Heartbeat do caminho do alerta com `-le`**, como descrito acima.

### 5. Dívida registrada no handoff

- `CardNumbers.mask` mascara no log um UUID que passa no Luhn (o id do pedido some do log de vez em quando); o teste `PaymentRequestAlertsTest` agora confere a forma mascarada, sem mudar a produção.
- A autenticação SMTP com o servidor real só é provada pelo alerta de teste na VPS (o Mailpit só oferece LOGIN sem TLS, e o PLAIN do Go falha sem TLS uma tentativa de vez em quando).
- Os comandos de silêncio, de consulta aos alvos, do túnel SSH e o heartbeat da documentação não rodaram numa VPS.
- O Menor M5 da revisão final não entrou na rodada de correção. `docs/operacao/backup-e-restauracao.md` ainda tem `docker compose` sem `-f` fora do escopo da E20 (ver captura E20).
- Revisão final: `revisor-seguranca` bloqueou só pelo gate (C1, teste instável do M7, sem defeito de código); o gate ficou verde, sem re-revisão escopada. Não atacado pelo testador na primeira passada: `run-alert-test.sh` e `run-tls-test.sh` (rodados pelo desenvolvedor e na correção).
- Para a próxima etapa: o alerta de falha da E16 e os das integrações entram pelo mesmo caminho (regra em `docker/prometheus/alerts.yaml`, entrega pelo Alertmanager).

## Contexto

Fechamento da etapa E18 do M8 do ZenyHotelManager, conforme a regra do projeto de publicar a captura `ZenyHotelManager - atualização <slug> Eyy` no fim de cada etapa que muda o descrito no brain.

## Origem

- Projeto: ZenyHotelManager, repositório `/home/caio/repos/ZenyHotelManager` (worktree `.worktrees/m8-restaurante-distribuicao`), branch `roadmap/m8-restaurante-distribuicao`, commits `2c4519e..cb71083`.
- Fonte: handoff da E18 no roadmap do M8 e diffs de `docker/compose.yaml`, `docker/compose.prod.yaml`, `docker/caddy/routes.caddy`, `docker/prometheus/prometheus.yml`, `docker/prometheus/alerts.yaml`, `docker/prod/preflight.sh`, `docs/operacao/implantacao.md` e `docs/ARCHITECTURE.md`, lidos em 2026-11-28.

## Por que registrar

Os temas Docker/observabilidade, ambiente e estado por marco mudam com a E18; o curador consolida quando o usuário processar a Inbox. Sessões seguintes devem ler esta captura antes de mexer em alertas, no compose de produção, no Caddy, no pré-voo ou no procedimento de implantação.

## Limitações e incertezas

- Os números de testes, tempos e contagens (56/56, 89/89, 5708 testes, 26m 46s etc.) vêm do handoff e não foram reexecutados por mim. Não li `alertmanager-entrypoint.sh`, `backup-metrics.sh` nem os harnesses; descrevi o que consta no handoff, nos comentários do compose e na documentação.
- Não li o texto atual das notas de Docker, Ambiente e Estado por marco; os trechos "complementa/substitui" seguem a indicação do orquestrador e o curador confere a redação.
- O SHA do merge na `main` ainda não existe; nenhum push foi feito.

## Possíveis conexões

[[ZenyHotelManager]], [[ZenyHotelManager - Docker, observabilidade e CI]], [[ZenyHotelManager - Ambiente, banco, chaves e build]], [[ZenyHotelManager - Estado por marco]], [[ZenyHotelManager - Módulo endofday]], [[2026-11-28 - ZenyHotelManager - atualização m8-restaurante-distribuicao E10 - 330fe325]], [[2026-11-28 - ZenyHotelManager - atualização m8-restaurante-distribuicao E11 - b0bc7da6]], [[2026-11-28 - ZenyHotelManager - atualização m8-restaurante-distribuicao E20 - 07406884]]
