---
type: capture
status: inbox
created: 2026-11-28
capture_id: 330fe325-84c6-4800-8335-d041ce529e8f
projects:
  - "[[ZenyHotelManager]]"
---
# ZenyHotelManager - atualização m8-restaurante-distribuicao E10

## Conteúdo capturado

Resumo do agente (fonte: handoff da E10 no roadmap M8, `docs/operacao/backup-e-restauracao.md` e `docker/.env.example`). A E10 do M8, "Backup contínuo e restauração testada", fechou `#concluida` em 2026-11-28 na branch `roadmap/m8-restaurante-distribuicao` e foi integrada na `main` por merge local nesta mesma sessão (merge local na `main` em 2026-11-28, ver `git log`). Pertence ao recorte de inauguração (03/12/2026); a próxima etapa do recorte é a E11 (produção na VPS).

### 1. Nota `ZenyHotelManager - Docker, observabilidade e CI` (complementa e substitui)

Complementa com:

- Serviços novos em `docker/compose.yaml`:
  - `backup`: sidecar do `db` (volume de dados somente leitura e socket compartilhados, sem servidor TLS do pgBackRest). Faz a base completa na subida, se não houver nenhuma, e uma por dia às `ZENY_BACKUP_FULL_HOUR` (UTC, padrão 3). O healthcheck só diz que a primeira base existe.
  - `storage-mirror`: `mc mirror --watch --overwrite --remove` do bucket de anexos para o bucket de espelho do destino, versionado, com expiração das versões não correntes em `ZENY_BACKUP_FILES_NONCURRENT_DAYS` (padrão 30). Recusa o `--remove` com origem vazia e destino cheio e, depois da recusa, segue sem `--remove` até o `mc` sair.
  - Destino simulado, só em desenvolvimento, no profile Compose `backup-target-local` (ligado por `COMPOSE_PROFILES` no `docker/.env`): `backup-target` (segundo MinIO com TLS e CA própria), `backup-target-certs` (gera a CA e o certificado na primeira subida) e `backup-target-init` (cria buckets, usuário, versionamento e expiração).
- Imagem própria do `db`, `zeny-postgres` (`docker/postgres/Dockerfile`): `postgres:18` mais pgBackRest 2.60.1 do repositório PGDG (assinado), `ARG PGBACKREST_VERSION`. O `db` roda com `archive_mode=on` e `archive_timeout` configurável (ver nota 2).
- `docker/gate/compose.gate.yaml` ajustado para a tag `:gate` do `db`; `docker/gate/gate-env.sh` e `docker/gate/lib-roteiro.sh` com os serviços da varredura de segredos e o `DC` parametrizados.
- `docker/storage/init-storage.sh` cria, de forma opcional, o usuário de leitura do espelho (`ZENY_STORAGE_MIRROR_*`), sem escrita.
- Scripts em `docker/backup/`: `run-backup-test.sh` (teste ponta a ponta), `backup-roteiro.sh`, `roteiro-guard.sh`, `compose.restore.yaml` (serviços de uso único `restore-db` e `restore-files`; o `db` restaurado sobe com `archive_mode=off`), `compose.restore-local.yaml` (só do teste: põe o projeto restaurado na rede do projeto de origem), `restore-db.sh`, `restore-files.sh` e os autotestes em `docker/backup/test/`.
- Regras do `run-backup-test.sh`: roda em projeto Compose próprio (a restauração, num segundo projeto `<projeto>-restore`), derruba os dois por `trap` no fim (`down -v`) e tem guardas contra apagar o que não for dele; a seção destrutiva do roteiro tem guarda própria, `roteiro-guard.sh`. Uso: `docker/backup/run-backup-test.sh <workdir fora do repositório> <porta> [projeto]` (~10 min; precisa da porta e da seguinte livres, Docker, `curl`, `jq` e `openssl`). Periodicidade: mensal, a cada mudança de versão do PostgreSQL ou do pgBackRest, depois de mudança em `docker/backup/`, `docker/postgres/` ou `ZENY_BACKUP_*`, e ao menos uma vez com dados reais antes da inauguração.

Substitui:

- A frase "O `backup` e o TLS público entram no M8": o `backup` entrou na E10; o TLS público continua na E11.
- O item "Serviço `backup` (M8 E10): a criar" das "Pendências do M8": está feito.
- Ainda pendente: métrica e alerta de backup atrasado (idade da última base e do último WAL) ficaram para a E18; até lá, a verificação diária manual está em `docs/operacao/backup-e-restauracao.md`.

### 2. Nota `ZenyHotelManager - Ambiente, banco, chaves e build` (complementa)

- Variáveis novas no `docker/.env` (todas comentadas no `docker/.env.example`):
  - Sem padrão (vazias, o compose não sobe e nomeia a variável): `ZENY_BACKUP_CIPHER_PASS`, `ZENY_BACKUP_S3_ACCESS_KEY`, `ZENY_BACKUP_S3_SECRET_KEY`, `ZENY_STORAGE_MIRROR_ACCESS_KEY`, `ZENY_STORAGE_MIRROR_SECRET_KEY`.
  - Com padrão de desenvolvimento: `ZENY_BACKUP_S3_ENDPOINT` (`backup-target`), `_PORT` (9000), `_BUCKET` (`zeny-backup`), `_REGION` (`us-east-1`), `ZENY_BACKUP_S3_CA_FILE` (`/zeny/certs/ca.crt`; vazia = CAs do sistema, `/etc/ssl/certs/ca-certificates.crt`), `ZENY_BACKUP_FILES_BUCKET` (`zeny-files-mirror`), `ZENY_BACKUP_FILES_NONCURRENT_DAYS` (30), `ZENY_BACKUP_ARCHIVE_TIMEOUT` (300, aceita 1 a 3600; o `db` e o `backup` recusam 0, 3601, 7200 e `abc`), `ZENY_BACKUP_FULL_HOUR` (3), `ZENY_BACKUP_RETENTION_FULL` (7).
  - Só desenvolvimento: `COMPOSE_PROFILES=backup-target-local`, `ZENY_BACKUP_TARGET_ROOT_USER` e `ZENY_BACKUP_TARGET_ROOT_PASSWORD`.
- Um `docker/.env` anterior à E10 precisa dessas variáveis: o `config` falha nomeando as obrigatórias, e sem `COMPOSE_PROFILES` e `ZENY_BACKUP_S3_CA_FILE` o arquivamento falha (README). Os comandos `sed` de geração de segredos estão no cabeçalho do `.env.example`.
- Chaves que precisam ficar fora do servidor (cofre de senhas do responsável e cópia offline, conferida a cada teste de restauração): `ZENY_ENCRYPTION_KEYS` (todo o anel, com `ZENY_ENCRYPTION_ACTIVE_KEY_ID`), `ZENY_JWT_KEYS` (e `ZENY_JWT_ACTIVE_KEY_ID`), `ZENY_BACKUP_CIPHER_PASS` (perdida, o repositório inteiro fica inutilizável; a senha não se troca num repositório existente) e a credencial do destino com o endpoint; a `api` do ambiente novo também precisa das mesmas senhas dos papéis do banco (`ZENY_DB_*`, que ficam dentro do banco restaurado).
- `db`: `archive_mode=on` e `archive_timeout` vindo de `ZENY_BACKUP_ARCHIVE_TIMEOUT`; o `archive_command` envia cada segmento de WAL ao repositório pgBackRest.

### 3. Notas `ZenyHotelManager - Estado por marco` e "Estado" do hub `ZenyHotelManager` (complementa)

- M8 E10 `#concluida` em 2026-11-28 na branch `roadmap/m8-restaurante-distribuicao`, no recorte de inauguração (03/12/2026); próxima etapa do recorte: E11. Integrada na `main` por merge local na `main` em 2026-11-28, ver `git log` (o SHA do merge não era conhecido na captura).
- Evidências: gate `./gradlew build` no `4268fb8`: BUILD SUCCESSFUL em 36m22s, 5679 testes, 0 falhas (o gate final roda no commit de fechamento; `api/`, `src/` e lockfiles sem mudança desde `82046a6`, contrato intacto). `docker/backup/run-backup-test.sh`: 188 conferências, 0 falhas, em 6m25s (no `8330e58`) e 7m13s (no `4268fb8`). RPO medido: segmento arquivado em ~306 s com `archive_timeout=300`, sem `pg_switch_wal()`. Restauração em ponto no tempo em 34 s (47 s no `4268fb8`; limite 14400 s), num segundo projeto, sem os volumes originais, com contagens e `flyway_schema_history` iguais, CPF cifrado lido e anexos comum e sensível baixados com o mesmo sha256. Autotestes sem Docker: 102 casos do testador, 0 vermelhos. `osv-scanner`: 0 Critical, 0 High, 2 Medium e 3 Low, iguais ao M7.
- Revisões: plano com revisão de arquitetura (`revisor-arquitetura`) aprovada com notas, sem Crítico; revisão final (`revisor-seguranca`) aprovada com ressalvas, 0 Crítico, 3 Importantes e 5 Menores, corrigidos em `8330e58`.
- Commits da etapa: `8771fcf`, `504d093` (plano), `7fdc125`, `75852f7`, `1a47d0f`, `41a1c37`, `86b1cee`, `926d8ac`, `4268fb8`, `2642381`, `8330e58`; fechamento `2686ec4`.
- Documento novo de operação: `docs/operacao/backup-e-restauracao.md` (o que se copia, verificação diária manual, restauração em ponto no tempo, só dos anexos, depois de restaurar, expurgo, periodicidade, riscos, chaves fora do servidor). ARCHITECTURE §15.1 e §15.3 foram atualizadas pela etapa.

### 4. Decisões do handoff e notas para as próximas etapas (complementa as notas 1 e 2 e o handoff do M8)

Decisões (tomadas pela opção recomendada, revisáveis pelo usuário):

- H7: **pgBackRest** 2.60.1 do PGDG, não WAL-G; imagem própria `zeny-postgres` para o `db`.
- Topologia: `backup` como sidecar do `db`, sem servidor TLS do pgBackRest.
- Destino simulado no profile `backup-target-local`, ligado por `COMPOSE_PROFILES`; em produção (E11) basta não ligar o profile e apontar `ZENY_BACKUP_S3_*` para o S3 da nuvem.
- Espelho com `mc mirror --watch --remove` e versionamento, expiração das versões não correntes em 30 dias; o dado expurgado fica até 7 bases no backup e 30 dias no espelho.
- Políticas S3 ampliadas para o `mc mirror --watch`: `s3:ListenBucketNotification` no usuário de leitura da origem; `s3:GetBucketVersioning` e `s3:ListBucketVersions` no usuário do destino.
- Uma credencial só do destino, com `DeleteObject`, para o pgBackRest e o espelho: risco documentado (quem tomar o host apaga o repositório); a imutabilidade fica para a E11.

Notas:

- **E11:** apontar `ZENY_BACKUP_S3_ENDPOINT`/`_PORT`/`_BUCKET`/`_REGION`/`_ACCESS_KEY`/`_SECRET_KEY` para o S3 da nuvem e tirar `backup-target-local` de `COMPOSE_PROFILES`. O estilo de URI está fixo em `path` (`PGBACKREST_REPO1_S3_URI_STYLE`) e pode precisar virar variável. Ligar Object Lock ou versionamento com retenção no bucket do repositório e separar as credenciais do pgBackRest e do espelho; configurar versionamento e expiração do bucket do espelho. Guardar as chaves fora do servidor (nota 2). Rodar `docker/backup/run-backup-test.sh` na VPS antes de abrir. Até a E18, conferir a idade da última cópia na verificação diária.
- **E16:** atualizar o trecho "Expurgo" do documento de backup quando o job entrar; hoje a reaplicação do expurgo depois de restaurar é manual, pelos fluxos de `guests` e `files`.
- **E18:** alerta de idade da última base e do último WAL; o healthcheck do `backup` só confirma a primeira base.
- O passo "depois de restaurar" (nova base completa na nova linha do tempo, religar o arquivamento) está documentado, mas o script não o exercita. O tempo medido (34 a 47 s) é de uma base de ~30 MB: medir de novo com dados reais.

## Contexto

Fechamento de etapa de roadmap, publicado pelo orquestrador (sessão no repositório, agente externo do vault), conforme a regra "Atualização" do `CLAUDE.md` do projeto. Cada trecho acima diz qual nota do brain complementa ou substitui; o curador consolida quando o usuário processar a Inbox.

## Origem

- Projeto: ZenyHotelManager, worktree `/home/caio/repos/ZenyHotelManager/.worktrees/m8-restaurante-distribuicao`, branch `roadmap/m8-restaurante-distribuicao`.
- Handoff: `docs/roadmaps/roadmap-m8-restaurante-distribuicao.md`, seção "E10 — Backup contínuo e restauração testada", bloco "Evidências e handoff".
- `docs/operacao/backup-e-restauracao.md` e `docker/.env.example`, lidos integralmente.
- Commit mais recente da etapa: `2686ec4` ("Fecha a E10 do M8"). Data da captura: 2026-11-28.

## Limitações e incertezas

- O SHA do merge na `main` não existe nesta captura; consultar `git log`.
- Nesta captura, `compose.yaml`, `docker/backup/`, `docker/gate/`, `docker/storage/init-storage.sh`, o trecho de backup do `README.md` e ARCHITECTURE §15.1 e §15.3 não foram relidos: o que se diz deles vem do handoff e do documento de backup. Detalhes de serviço (por exemplo, o papel exato de `backup-target-init`) seguem a descrição do handoff.
- Não verifiquei o texto atual das notas do brain citadas; os trechos "substitui" seguem a indicação do orquestrador.
- Nenhum segredo registrado: as variáveis acima aparecem só por nome ou por padrão de desenvolvimento público.

## Possíveis conexões

- [[ZenyHotelManager]]
- [[ZenyHotelManager - Docker, observabilidade e CI]]
- [[ZenyHotelManager - Ambiente, banco, chaves e build]]
- [[ZenyHotelManager - Estado por marco]]
