---
type: capture
status: inbox
created: 2026-11-28
capture_id: b0bc7da6-e112-4574-a7fc-70010d078e77
projects:
  - "[[ZenyHotelManager]]"
---
# ZenyHotelManager - atualização m8-restaurante-distribuicao E11

## Conteúdo capturado

Resumo do agente (fonte: bloco "Evidências e handoff" da E11 em `docs/roadmaps/roadmap-m8-restaurante-distribuicao.md`, seção "E11 — Ambiente de produção na nuvem (VPS)", e a lista de arquivos novos ou alterados informada pelo orquestrador). A E11 do M8 fechou `#concluida` em 2026-11-28 na branch `roadmap/m8-restaurante-distribuicao`, commit de fechamento `02b4176`; a integração na `main` por merge local vem a seguir. Pertence ao recorte de inauguração (03/12/2026). Esta captura complementa a de E10 ([[2026-11-28 - ZenyHotelManager - atualização m8-restaurante-distribuicao E10 - 330fe325]]) e não a substitui.

### 1. Nota `ZenyHotelManager - Docker, observabilidade e CI` (complementa e substitui)

Complementa com:

- **Override de produção** `docker/compose.prod.yaml`, usado junto de `docker/compose.yaml` (composição de produção: base + produção). Exige `ZENY_VERSION` (imagens versionadas; o rollback é voltar a tag; o build é na VPS ou local com `docker save`/`docker load`). Exige Compose >= 2.24.4. A composição publica só 80/tcp e 443/tcp, ambas do `proxy`; passa à `api` exatamente 18 chaves de ambiente; todos os serviços rodam com rotação de log.
- **Proxy de produção** (Caddy): `docker/caddy/Caddyfile.prod`, com `docker/caddy/routes.caddy` (rotas compartilhadas, também usadas pelo `docker/caddy/Caddyfile` de desenvolvimento, ambos alterados). TLS automático; o emissor do certificado vem de variável (`ZENY_TLS_ISSUER`; `internal`, a CA interna do Caddy, só no harness de teste; em produção, Let's Encrypt; o procedimento manda usar o staging do Let's Encrypt no primeiro teste). HTTP/3 desligado (nenhuma porta UDP). HSTS de 1 ano, sem `includeSubDomains` nem `preload`. Redirecionamento HTTP para HTTPS. SSE (`/api/v1/stream`) pelo proxy sem buffer. Log de acesso ligado em JSON, sem query string e sem cabeçalhos; o mesmo filtro vale para o `http.log.error` e para o log padrão do `reverse_proxy` (o IP do cliente fica no log). O `/actuator/prometheus` segue respondendo 404 no proxy.
- **`docker/prod/smoke-test.sh`** (15 itens, por HTTPS sem `-k`): redirecionamento HTTP para HTTPS, readiness `UP`, HSTS, login, `event: ready` e `: heartbeat` do SSE pelo proxy; Swagger, `/v3/api-docs`, `/actuator/prometheus`, `/actuator/health`, `/actuator/env` e `/actuator/heapdump` sem 200. A senha do smoke é lida por `read -rs`.
- **Harness TLS local** `docker/prod/run-tls-test.sh` com `docker/prod/compose.tls-local.yaml` (projeto Compose próprio, `compose.yaml` + `compose.prod.yaml` + `compose.tls-local.yaml`): 8 conferências da composição e 73 do roteiro. Confere também que nenhuma busca de hóspede vaza query string ou `X-Amz-Signature` em nenhum serviço, inclusive com a `api` parada (502). Deixa as tags locais `zeny-hotel-manager:tls-test` e `zeny-postgres:tls-test` como cache (remoção em `docs/operacao/implantacao.md`).
- **`docker/prod/preflight.sh`**: conferência prévia que recusa configuração de teste no `.env` de produção (CA interna, `backup-target-local`, destino de backup local ou privado, segredos de desenvolvimento, `ZENY_PAYMENTS_*` e `ZENY_FNRH_*`).
- **Restauração na VPS**: `docker/backup/compose.restore.yaml` ganhou a composição do trio (base + produção + restauração), com `ZENY_POSTGRES_IMAGE` e readiness por HTTPS; `docker/backup/restore-files.sh` passa a respeitar `ZENY_BACKUP_S3_URI_STYLE`.
- **Profile `prod` da aplicação** (conferido por `ProdProfileConfigurationTest`, sem as fontes de ambiente): provedor falso desligado, `pix-provider` e `card-provider` vazios, TEF desligado, sem terminais Smart POS, springdoc desligado, actuator só com `health` e `prometheus`, sem log de acesso do Tomcat, logs ECS. A FNRH não tem chave em configuração; o harness confere pela API que ela segue sem configuração (`configured` e `enabled` falsos).
- Documentos novos: `docs/operacao/implantacao.md` (instalação, atualização, verificação com a idade da última cópia no bucket, rollback, monitor externo do host e contingência 4G), `docs/operacao/checklist-inauguracao-minima.md` (o que o usuário faz e o que o sistema não faz em 03/12; base do checklist completo do gate E13) e `docs/operacao/backup-e-restauracao.md` ampliado (destino na nuvem, imutabilidade, restauração na VPS). ARCHITECTURE: D20 na §2, §15.1 a §15.3 e §18; SPEC: Q-06 decidida.

Substitui:

- Na descrição do `proxy` ("Caddy, só HTTP ... em `127.0.0.1:80`") e na frase "O TLS público entra no M8": vale só para o `compose.yaml` de desenvolvimento; em produção o TLS público entrou na E11, em 80 e 443.
- Na captura de E10, a nota "o estilo de URI está fixo em `path`" e "a decisão de imutabilidade fica para a E11": o estilo de URI agora é a variável `ZENY_BACKUP_S3_URI_STYLE` (`path` ou `host`), e a imutabilidade foi decidida (seção 2 de decisões abaixo).
- Continua pendente: entrega de alertas e alerta de backup atrasado (E18); até lá, o monitor externo do host descrito em `docs/operacao/implantacao.md`.

### 2. Nota `ZenyHotelManager - Ambiente, banco, chaves e build` (complementa)

- **`idle_in_transaction_session_timeout=60s`** nas sessões do pool da aplicação, definido no `options` do Hikari em `src/main/resources/application.yaml` (parâmetro de partida da conexão, como o `lock_timeout` de 10 s); não é configuração do servidor, então pgBackRest, Flyway e sessões manuais ficam de fora. Testes: `DatabaseSessionSettingsTest` (`1min` e `lock_timeout` `10s`) e `IdleInTransactionTimeoutTest` (a sessão ociosa é encerrada e o pool volta a entregar conexão válida).
- **`docker/.env.prod.example`**: modelo do `.env` de produção (novo; `docker/.env.example` também foi alterado). Segredos só por variáveis do host ou Docker secrets, nunca no repositório nem no override; inclui `ZENY_FCM_*` junto dos demais, `ZENY_VERSION` (obrigatória no override) e as variáveis de destino do backup, sempre conferidas pelo `docker/prod/preflight.sh`.
- **Variáveis novas do backup**: `ZENY_BACKUP_S3_URI_STYLE` (`path` ou `host`; define o estilo de URI do S3 da nuvem) e `ZENY_BACKUP_FILES_S3_*` (credencial e destino próprios do espelho de anexos, com recuo para `ZENY_BACKUP_S3_*` quando ausentes). `docker/compose.yaml` ficou parametrizado por elas. Complementa a lista de variáveis da captura de E10.
- Configuração do PostgreSQL de produção: além do timeout acima, nada foi ajustado (memória e conexões nos padrões da imagem, adequados a ~30 usuários); revisar com os números da E12.
- Risco registrado pelo testador: `DayReportsArchive.archiveOne` (módulo `reporting`, no fechamento do dia) renderiza o PDF e envia ao MinIO dentro de uma transação `REQUIRES_NEW`; se passar de 60 s, a sessão cai e o fechamento falha, sem corrupção, e repete. Sugerido mover a renderização e o envio para fora da transação numa etapa futura.

### 3. Nota `ZenyHotelManager - Sincronização offline` (complementa, seção "Cursor sem perda")

O limite de produção citado na seção "Cursor sem perda" agora existe: `idle_in_transaction_session_timeout=60s` nas sessões do pool (ver item 2). Uma transação ociosa por mais de 60 s é encerrada pelo servidor, o que limita o tempo em que uma transação aberta pode segurar o cursor.

Interpretação do agente: a ligação com o cursor segue o que a nota já dizia ("o limite de produção"); o texto exato da seção não foi relido aqui, e o curador confere a redação ao integrar.

### 4. Nota `ZenyHotelManager - Estado por marco` e o hub (seção Estado) (complementa)

- M8: **E10 e E11 `#concluida`**, ambas no recorte de inauguração de 03/12/2026. Próxima etapa do recorte: **E19** (pendências da FNRH agrupadas). As demais etapas do M8 seguem `#pendente`, para depois da inauguração.
- Gate `./gradlew build` no `ccb1447`: BUILD SUCCESSFUL, 5686 testes, 0 falhas (24 min); `api/openapi.yaml` sem diferença desde `e252453`; o commit de fechamento `02b4176` só muda o roadmap. `osv-scanner`: 0 Critical, 0 High (2 Medium, 3 Low, iguais à E10). `check_test_integrity.py`: sem apontamento.
- Revisões: `revisor-arquitetura` aprovado com notas (rodada 0, sem Crítico); `revisor-seguranca` aprovado com ressalvas (0 Crítico, 3 Importantes e 4 Menores, corrigidos em `ccb1447`).
- **Pendente do usuário (validação obrigatória):** o smoke test contra a VPS, a partir das 12:00 de 03/12/2026, pelo `docs/operacao/implantacao.md`; o resultado deve ser registrado no handoff da E11. Sem ele, a etapa não está validada em produção real. A E11 tem "Revisão humana: sim".
- Risco aceito do recorte: E14 (migrações fora da `api`), E15 (re-cifragem) e E18 (entrega de alertas) ficam para depois da inauguração; a `api` ainda tem as credenciais `ZENY_DB_MIGRATION_*`, não há re-cifragem e nenhum alerta chega a uma pessoa. Compensação: monitor externo simples do host, a cargo do usuário.

### 5. Decisões do usuário (tomadas pela opção recomendada, revisáveis)

- Hospedagem registrada como **D20** na ARCHITECTURE §2 (a "D2" do roadmap colidiria com a D2 da linguagem); SPEC Q-06 decidida (servidor na VPS, decisão do usuário de 2026-11-27).
- Imutabilidade do backup: versionamento nos buckets do repositório e do espelho, expiração das versões não correntes em 30 dias e credenciais do pgBackRest e do espelho sem `s3:DeleteObjectVersion`, `PutBucketVersioning`, `PutLifecycleConfiguration` e `PutBucketPolicy`. Object Lock descartado (depende do provedor e briga com o `expire` do pgBackRest e o `--remove` do espelho). A configuração no provedor é do usuário (checklist).
- `idle_in_transaction_session_timeout=60s` só nas sessões do pool da aplicação, não no servidor.
- Proxy de produção: HTTP/3 desligado, HSTS de 1 ano sem `includeSubDomains` nem `preload`, log de acesso JSON sem query string e sem cabeçalhos.
- Imagens versionadas por `ZENY_VERSION`, obrigatória no override.
- `docker/prod/preflight.sh` recusa configuração de teste no `.env` de produção.

## Contexto

Fechamento da etapa E11 do M8 do ZenyHotelManager, executada pelo orquestrador em lote, conforme a regra do projeto de publicar a captura `ZenyHotelManager - atualização <slug> Eyy` no fim de cada etapa que muda o descrito no brain.

## Origem

- Projeto: ZenyHotelManager, repositório `/home/caio/repos/ZenyHotelManager` (worktree `/home/caio/repos/ZenyHotelManager/.worktrees/m8-restaurante-distribuicao`).
- Branch `roadmap/m8-restaurante-distribuicao`, commit de fechamento `02b4176`; commits da etapa: `d6f319a`, `0f5c9f0`, `36f138d`, `e3d0e89`, `5608000`, `fd3caee`, `85397ee`, `7665c4b`, `ccb1447`.
- Arquivo: `docs/roadmaps/roadmap-m8-restaurante-distribuicao.md`, seção "E11 — Ambiente de produção na nuvem (VPS)", bloco "Evidências e handoff". Plano: `docs/superpowers/plans/2026-11-28-m8-restaurante-distribuicao-e11.md`.
- Data: 2026-11-28.

## Por que registrar

Os temas Docker, ambiente, offline e estado por marco mudam com a E11; o curador consolida quando o usuário processar a Inbox. Sessões seguintes devem ler esta captura antes de mexer em produção, proxy, backup ou `.env`.

## Limitações e incertezas

- Os detalhes de arquivos (Caddyfile, compose, scripts) vêm do handoff e da lista informada, não de leitura do conteúdo desses arquivos pelo escriba; nomes de variáveis além dos citados no handoff estão em `docker/.env.prod.example`.
- A integração na `main` ainda não aconteceu no momento desta captura.
- Nenhum smoke test foi executado contra a VPS real; só o harness TLS local com CA interna.
- A redação exata das seções "Cursor sem perda" e do hub não foi relida; o curador confere.

## Possíveis conexões

[[ZenyHotelManager]], [[ZenyHotelManager - Docker, observabilidade e CI]], [[ZenyHotelManager - Ambiente, banco, chaves e build]], [[ZenyHotelManager - Sincronização offline]], [[ZenyHotelManager - Estado por marco]], [[2026-11-28 - ZenyHotelManager - atualização m8-restaurante-distribuicao E10 - 330fe325]]
