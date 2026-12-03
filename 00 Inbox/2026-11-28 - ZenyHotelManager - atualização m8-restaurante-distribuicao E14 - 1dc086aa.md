---
type: capture
status: inbox
created: 2026-11-28
capture_id: 1dc086aa-aec8-4dfb-8be0-eb37054ea6de
---
# ZenyHotelManager - atualização m8-restaurante-distribuicao E14

## Conteúdo capturado

Resumo do agente (escriba) a partir do pedido do orquestrador da etapa, que relata o conteúdo do plano, de `docs/ARCHITECTURE.md`, do `README.md`, de `docs/operacao/implantacao.md` e de `docker/compose.yaml` na branch. Cada item diz qual nota afeta e qual trecho substitui ou complementa. O curador consolida.

### 1. Nota [[ZenyHotelManager - Ambiente, banco, chaves e build]]

**Substitui** os itens "Variáveis", "Criação do papel" e "Dívida para o M8 (E14)" do parágrafo "Banco e os dois papéis" (e a frase "os dois papéis" do parágrafo de abertura e do título do parágrafo). **Complementa** o item "Banco antigo". A dívida do M1 E04 (decidida em 2026-10-14) está resolvida.

Texto novo, **três papéis**:

- **Superusuário do cluster:** `ZENY_DB_ADMIN_USERNAME`/`ZENY_DB_ADMIN_PASSWORD` (é o `POSTGRES_USER` do `db`). Usado só pelo `db`, pelo `backup`/pgBackRest e por `docker/backup/compose.restore.yaml`. Nunca chega à `api` nem ao `migrate`.
- **Dono dos schemas:** `ZENY_DB_MIGRATION_USERNAME`/`ZENY_DB_MIGRATION_PASSWORD`. Tem `NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS`, `CONNECT, CREATE, TEMPORARY` no banco e `CREATE` no schema `public` (por isso cria as extensões `pg_trgm` e `btree_gist`). Não é dono do banco. Criado por `docker/postgres/initdb/05-create-migration-role.sh` (primeira inicialização do volume). Só o container `migrate` o recebe.
- **Papel da aplicação:** `ZENY_DB_*`, só na `api`. Criado por `10-create-app-role.sh`, como antes. Passa a ter `SELECT`, e só isso, em `shared.flyway_schema_history` (migração `V2026_11_28_1900`), necessário ao `validate()` do Flyway. Isto **substitui** o item da nota de Schemas que diz que o histórico do Flyway "fica só com o dono" (ver item 3).
- **Modo do Flyway** `zeny.flyway.mode` (`ZENY_FLYWAY_MODE`):
  - `validate` (padrão): o Flyway usa o DataSource da aplicação e ignora `spring.flyway.user`; migração pendente impede a partida; uma migração mais nova já aplicada é tolerada (permite rollback da `api`).
  - `migrate`: no profile `local`, de modo que `bootRun` e os testes migram no boot como antes; `PostgresInitializer` e `EndOfDayDatabaseInitializer` fixam `migrate`.
- **Banco antigo** (volume criado com o dono dos schemas igual ao superusuário): só `down -v` ou recriar o banco. O `migrate` recusa dono superusuário, sai com 1 e aponta o README.
- Build: `springBoot.mainClass = ZenyHotelApplicationKt` fixado (há duas `main`).
- Em produção, o `DatabaseRoleGuard` continua valendo para a `api`; o dono dos schemas deixa de ser superusuário.

### 2. Nota [[ZenyHotelManager - Docker, observabilidade e CI]]

**Complementa** o item "`docker/compose.yaml`" e o item "Variáveis" de "Docker e compose" (substitui neles: "o `db` usa `ZENY_DB_MIGRATION_*` como `POSTGRES_USER`/`POSTGRES_PASSWORD`" e "o `api` recebe `ZENY_DB_*` e `ZENY_DB_MIGRATION_*`").

- `db`: `POSTGRES_USER`/`POSTGRES_PASSWORD` vêm de `ZENY_DB_ADMIN_*`.
- Serviço novo **`migrate`**, de uso único: mesma imagem da `api`; `entrypoint` `java -cp /app/app.jar com.zeny.hotel.shared.infrastructure.persistence.MigrationMain`; `restart: "no"`; `pull_policy: never`; recebe só `ZENY_DB_URL`, `ZENY_DB_MIGRATION_*` e o nome `ZENY_DB_USERNAME`. O log é texto INFO, sem senha e sem o DETAIL do servidor (`logServerErrorDetail=false`; a conexão do ponto de entrada de migração também o desliga).
- `api`: `depends_on: migrate: service_completed_successfully`, `ZENY_FLYWAY_MODE: validate`, **sem** `ZENY_DB_MIGRATION_*`.
- Pré-voo do compose: recusa nomes de papel iguais dois a dois (admin, dono dos schemas, aplicação) e trata `ZENY_DB_ADMIN_PASSWORD` como segredo.
- Testes e gates: o teste TLS confere o `migrate` com saída 0 e o `docker inspect` da `api` (sem as credenciais do dono); as varreduras de vazamento dos gates incluem o `migrate`.
- **Atualização em produção** (`docs/operacao/implantacao.md`, passo 4): `$DC run --rm --no-deps migrate` com a tag nova antes do `up -d`; a `api` anterior segue no ar durante a migração; com saída diferente de 0, parar. **Rollback:** não voltar para uma tag anterior à E14 num banco já com três papéis.

### 3. Nota [[ZenyHotelManager - Schemas, migrações e views de relatório]]

**Complementa** o item `ModuleSchemasFlywayCustomizer`/histórico único e **substitui** a linha "O histórico do Flyway (`shared.flyway_schema_history`) fica só com o dono" (agora o papel da aplicação tem `SELECT` nele, e só isso).

- Em produção o Flyway não roda mais no boot da `api`: roda no container `migrate`, com o dono não superusuário, configurado por `ZenyFlywayConfiguration.apply`, a mesma configuração da aplicação (`defaultSchema shared`, schemas por pasta, placeholder `app_role`).
- A `api` valida (`validate`); nos profiles `local` e nos testes o boot ainda migra.

### 4. Notas [[ZenyHotelManager - Estado por marco]] e hub [[ZenyHotelManager]]

**Complementa** o estado do M8.

- M8 E14 `#concluida` em 2026-11-28 (recorte de inauguração, segunda leva; resta a E16). Commits da etapa `5546f86..a6490ec` na branch `roadmap/m8-restaurante-distribuicao`, integrados na `main` por merge local em seguida.
- Revisão de arquitetura: aprovada com notas. Revisão final: With fixes (0 Crítico; 1 Importante, corrigido: o procedimento de atualização). Gate `./gradlew build`: 5751 testes, 0 falhas. `osv-scanner` sem achados.
- Dívidas: autoteste de shell dos caminhos de erro do `05-create-migration-role.sh`; `ProductionProfileApiTest` deixa `CONSOLE_LOG_STRUCTURED_FORMAT=ecs` gravado na JVM (risco de ordem de testes, pré-existente).
- **Revisão do usuário antes de implantar:** o procedimento de migração em `docs/operacao/implantacao.md` e no checklist mínimo (lista "Revisões antes de implantar").

## Contexto

Fechamento da etapa E14 do M8 (migrações fora da `api`, três papéis do banco), conforme a regra do `CLAUDE.md` do projeto: captura `ZenyHotelManager - atualização <slug> Eyy` ao fim de cada etapa.

## Origem

- Projeto ZenyHotelManager, repositório `/home/caio/repos/ZenyHotelManager`, worktree `.worktrees/m8-restaurante-distribuicao`, branch `roadmap/m8-restaurante-distribuicao`, commits `5546f86..a6490ec` (último: `a6490ec`).
- Fontes indicadas pelo orquestrador: `docs/superpowers/plans/2026-11-28-m8-restaurante-distribuicao-e14.md`; `docs/ARCHITECTURE.md` §11 ("Três papéis"/Flyway) e §15.1; `README.md` (seção do banco); `docs/operacao/implantacao.md` (Atualização passo 4 e Rollback); `docker/compose.yaml` (serviços `migrate`, `api`, `db`).
- Os fatos vieram da mensagem do orquestrador; o escriba leu as notas do vault para apontar os trechos, não releu o código.

## Por que registrar

Atualiza a referência do brain: o texto das notas de ambiente, Docker e schemas ainda descreve dois papéis, Flyway no boot da `api` e a "Dívida para o M8 (E14)".

## Limitações e incertezas

- Não conferi os arquivos do repositório; o conteúdo é o relatado pelo orquestrador. Nomes de variáveis, migração e classes devem ser tomados como informados.
- Os trechos "substitui" foram identificados pelas notas lidas: Ambiente (lida inteira) e as primeiras linhas de Docker e Schemas. Não li as demais seções de "Atualizações por capturas" dessas duas notas, nem a nota Estado por marco, então pode haver outras menções a dois papéis ou ao Flyway no boot que o curador deva revisar.

## Possíveis conexões

[[ZenyHotelManager]], [[ZenyHotelManager - Ambiente, banco, chaves e build]], [[ZenyHotelManager - Docker, observabilidade e CI]], [[ZenyHotelManager - Schemas, migrações e views de relatório]], [[ZenyHotelManager - Estado por marco]].
