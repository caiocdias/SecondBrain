---
type: capture
status: inbox
created: 2026-12-03
capture_id: 74a62c9b-6a10-460d-81db-18c49733eeb6
---
# ZenyHotelManager - migração para o repositório

## Conteúdo capturado

Resumo do agente: o conhecimento técnico do projeto [[ZenyHotelManager]] passou a viver no repositório, pela skill `brain:migrar-projeto`, com o ok do usuário em 2026-12-03.

### No repositório

Commit `8c1aa21` na `main` de `/home/caio/repos/ZenyHotelManager` ("docs: move project knowledge into the repository"), sem push; 84 arquivos (+3355/−91). Arquivos:

- `docs/platform/` (criado, 9 docs): `estrutura-de-modulos.md`, `api.md`, `persistencia.md`, `eventos-e-jobs.md`, `tempo-real.md`, `offline.md`, `testes.md`, `ambiente-e-build.md`, `docker-e-observabilidade.md`.
- `docs/modules/` (criado, 21 docs, um por módulo de código): `audit`, `billing`, `checklists`, `endofday`, `files`, `fnrh`, `frontdesk`, `guests`, `hotel`, `housekeeping`, `iam`, `maintenance`, `notifications`, `payments`, `printing`, `rates`, `reporting`, `reservations`, `rooms`, `shared` (kernel) e `staff`. Cada afirmação foi conferida contra o código; 735 referências `arquivo:linha` checadas.
- `docs/adr/0001` a `0026` (criados): decisões que estavam só nas notas e capturas. 0001 (referência técnica no repositório) e 0002 (execução de roadmaps com `/dev:etapa`) são decisões do usuário nesta sessão; 0012 (hash de idempotência com HMAC) está como Proposta. D1–D20 continuam na `docs/ARCHITECTURE.md` §2, que não foi reduzida a uma página por ser a fonte das seções citadas pela SPEC e pelos roadmaps.
- `.claude/rules/` (criado, 20 arquivos) e `.claude/verificacao.json` (rápida `./gradlew lint test --tests 'com.zeny.hotel.ModularityTest'`, gate `./gradlew build`).
- `CLAUDE.md` (reescrito, 69 linhas), `README.md` (5 remissões ao brain trocadas pelos docs), `docs/roadmaps/README.md` (regras 3 e 4, tabela "Referências antigas a notas de tema" e histórico), uma frase nos roadmaps M0 e M2 (falso positivo do `check_roadmap.py`) e um comentário do `application.yaml`.
- `.claude/settings.json`: saíram as duas entradas `load-brain.py` (`SessionStart` e `SubagentStart`), as únicas do arquivo.

Verificação: `./gradlew build` verde com 6511 testes e 0 falhas; `check-api-breaking.sh` sem mudança; `check_roadmap.py` do plugin `dev` sem erro nos 11 roadmaps.

Decisões do usuário nesta sessão: roadmaps pendentes executados com `/dev:etapa` (ADR 0002); referências antigas a notas nos roadmaps resolvidas por tabela de correspondência, sem reescrever os roadmaps.

### O que o repositório substitui (para a curadoria mover para `90 Archive/`)

Notas de `20 Knowledge/` (31):

- [[ZenyHotelManager - Ambiente, banco, chaves e build]]
- [[ZenyHotelManager - Arquitetura e estrutura de módulos]]
- [[ZenyHotelManager - Auditoria]]
- [[ZenyHotelManager - Convenções de API]]
- [[ZenyHotelManager - Docker, observabilidade e CI]]
- [[ZenyHotelManager - Estado por marco]]: estado e handoffs ficam nos roadmaps (`docs/roadmaps/`), não migrados como doc
- [[ZenyHotelManager - Eventos e jobs]]
- [[ZenyHotelManager - Hospedagem e recepção]]
- [[ZenyHotelManager - Módulo billing (caixa, pagamentos, caução e encerramento)]]
- [[ZenyHotelManager - Módulo billing (contas, roteamento e taxa de serviço)]]
- [[ZenyHotelManager - Módulo checklists]]
- [[ZenyHotelManager - Módulo endofday]]
- [[ZenyHotelManager - Módulo files]]
- [[ZenyHotelManager - Módulo fnrh]]
- [[ZenyHotelManager - Módulo guests]]
- [[ZenyHotelManager - Módulo housekeeping]]
- [[ZenyHotelManager - Módulo maintenance]]
- [[ZenyHotelManager - Módulo notifications]]
- [[ZenyHotelManager - Módulo printing]]
- [[ZenyHotelManager - Módulo rates]]
- [[ZenyHotelManager - Módulo reporting]]
- [[ZenyHotelManager - Módulo reservations (ciclo de vida, alocação, grupos e busca)]]
- [[ZenyHotelManager - Módulo reservations (inventário, disponibilidade e reservas)]]
- [[ZenyHotelManager - Módulo rooms]]
- [[ZenyHotelManager - Módulos hotel e staff]]
- [[ZenyHotelManager - Schemas, migrações e views de relatório]]
- [[ZenyHotelManager - Segurança, autenticação e autorização]]
- [[ZenyHotelManager - Sincronização offline]]
- [[ZenyHotelManager - Tempo real (SSE)]]
- [[ZenyHotelManager - Testes de integração]]
- [[ZenyHotelManager - Tipos do kernel]]

Capturas pendentes de `00 Inbox/` (45; o conteúdo durável está nos docs, ADRs e roadmaps do repositório):

- [[2026-11-21 - ZenyHotelManager - atualização m7-pagamentos-fiscal E13 - 6fe593bc]] (capture_id: 6fe593bc-7b48-4c29-935b-5f3a6acd8a39): só estado ou histórico (fica nos roadmaps)
- [[2026-11-21 - ZenyHotelManager - atualização m7-pagamentos-fiscal fim do lote E13-E01 - 688396cc]] (capture_id: 688396cc-7b59-4fca-a833-52c6dbabb7a3): só estado ou histórico (fica nos roadmaps)
- [[2026-11-21 - ZenyHotelManager - atualização m7-pagamentos-fiscal sincronização com o M6 - 99b9e258]] (capture_id: 99b9e258-7a99-4638-a0de-9d713ebdfaad): só estado ou histórico (fica nos roadmaps)
- [[2026-11-23 - ZenyHotelManager - atualização m7-pagamentos-fiscal E01 - 1985b140]] (capture_id: 1985b140-4d05-44fe-bd82-abdff4f8bd81)
- [[2026-11-23 - ZenyHotelManager - atualização m7-pagamentos-fiscal E02 - b393d9ac]] (capture_id: b393d9ac-5835-48a3-bfdf-40cd83f349d6)
- [[2026-11-23 - ZenyHotelManager - atualização m7-pagamentos-fiscal E14 - e9a1a4e4]] (capture_id: e9a1a4e4-28e5-49a5-9b88-46eef82aae41)
- [[2026-11-23 - ZenyHotelManager - atualização m7-pagamentos-fiscal fim do lote E01-E14-E02 - b6d03f8c]] (capture_id: b6d03f8c-4a73-48ab-8e7d-cac4d73d5520): só estado ou histórico (fica nos roadmaps)
- [[2026-11-24 - ZenyHotelManager - atualização m7-pagamentos-fiscal E15 - bb77521a]] (capture_id: bb77521a-400f-4ec5-9c9a-cf25520363a0)
- [[2026-11-26 - ZenyHotelManager - atualização m7-pagamentos-fiscal E16 - d130648d]] (capture_id: d130648d-1106-45f5-bb6e-1575db96f3f0)
- [[2026-11-26 - ZenyHotelManager - atualização m7-pagamentos-fiscal E17 - 9ac7e2b2]] (capture_id: 9ac7e2b2-ad06-47c8-9dcf-066917b686a0)
- [[2026-11-26 - ZenyHotelManager - atualização m7-pagamentos-fiscal fim do lote E15 (E16 em andamento) - 22f73763]] (capture_id: 22f73763-04ef-45f0-ae62-215fb72f342d): estado; a lição pessoal dela está em "O que continua no vault"
- [[2026-11-27 - ZenyHotelManager - atualização m7-pagamentos-fiscal E03 e fim do lote E16-E17-E21-E03 - 09d7faca]] (capture_id: 09d7faca-193b-42be-9578-5a1d424a52ec)
- [[2026-11-27 - ZenyHotelManager - atualização m7-pagamentos-fiscal E18 - 3f456463]] (capture_id: 3f456463-b8a5-4cda-bf64-666798a87963)
- [[2026-11-27 - ZenyHotelManager - atualização m7-pagamentos-fiscal E21 - 2a13f27f]] (capture_id: 2a13f27f-c73c-4522-9537-a99f91343a72)
- [[2026-11-27 - ZenyHotelManager - atualização m7-pagamentos-fiscal E22 - a907df40]] (capture_id: a907df40-a208-48e8-a7a7-ffe74ae22120)
- [[2026-11-27 - ZenyHotelManager - pedido do front PF-07 Tipos de limpeza ativos legíveis com housekeeping.tasks.request - 8f633aeb]] (capture_id: 8f633aeb-3962-422d-b46d-cb9edba26946): registrado como pedido em aberto no doc do módulo
- [[2026-11-27 - ZenyHotelManager - pedido do front PF-08 Inspeção aberta legível na leitura da tarefa de governança - 99226e39]] (capture_id: 99226e39-d085-4267-b5a8-7039d8de269d): registrado como pedido em aberto no doc do módulo
- [[2026-11-28 - ZenyHotelManager - atualização m8-restaurante-distribuicao E10 - 330fe325]] (capture_id: 330fe325-84c6-4800-8335-d041ce529e8f)
- [[2026-11-28 - ZenyHotelManager - atualização m8-restaurante-distribuicao E11 - b0bc7da6]] (capture_id: b0bc7da6-e112-4574-a7fc-70010d078e77)
- [[2026-11-28 - ZenyHotelManager - atualização m8-restaurante-distribuicao E14 - 1dc086aa]] (capture_id: 1dc086aa-aec8-4dfb-8be0-eb37054ea6de)
- [[2026-11-28 - ZenyHotelManager - atualização m8-restaurante-distribuicao E17 - 795c75c9]] (capture_id: 795c75c9-d04c-4e11-b088-d4732e0c26d7)
- [[2026-11-28 - ZenyHotelManager - atualização m8-restaurante-distribuicao E18 - bf5a22f7]] (capture_id: bf5a22f7-1baf-49d2-9910-d1cae0a246d4)
- [[2026-11-28 - ZenyHotelManager - atualização m8-restaurante-distribuicao E19 - 91cfab92]] (capture_id: 91cfab92-311a-4425-8352-92caac6ae82c)
- [[2026-11-28 - ZenyHotelManager - atualização m8-restaurante-distribuicao E20 - 07406884]] (capture_id: 07406884-89df-4e71-a97c-762a362b75da)
- [[2026-11-28 - ZenyHotelManager - pedido do front PF-09 Procedimento para limpar o banco da VPS depois do ensaio geral e fixar a data operacional da abertura - 965c10b4]] (capture_id: 965c10b4-9ad9-4ed4-bf6d-f8360ccb4ac4): atendido, procedimento em `docs/operacao/implantacao.md`
- [[2026-11-29 - ZenyHotelManager - atualização m7-pagamentos-fiscal E19 - 4b4db7e8]] (capture_id: 4b4db7e8-392d-42a2-ab98-9583eec9e7f9)
- [[2026-11-29 - ZenyHotelManager - atualização m7-pagamentos-fiscal E20 - 76fb98a9]] (capture_id: 76fb98a9-9288-485b-b9c1-30468a437b8b)
- [[2026-11-29 - ZenyHotelManager - atualização m7-pagamentos-fiscal E20 concluída - 43ca3a02]] (capture_id: 43ca3a02-bfe7-479d-a38d-827493162172): só estado ou histórico (fica nos roadmaps)
- [[2026-11-29 - ZenyHotelManager - atualização m8-restaurante-distribuicao E16 - bce09567]] (capture_id: bce09567-e692-42b7-aa15-99957cf93016)
- [[2026-11-29 - ZenyHotelManager - pedido do front PF-10 Número da UH e nome da área legíveis na ordem de serviço para o modelo Manutenção - f668b6c2]] (capture_id: f668b6c2-86d4-4de5-9b53-a0612ecfc2e4): registrado como pedido em aberto no doc do módulo
- [[2026-11-29 - ZenyHotelManager - pedido do front PF-11 PUT da configuração da FNRH sem o CPF padrão mantém o atual - ddef411e]] (capture_id: ddef411e-df91-4c9d-a531-bc91e37b53ac): registrado como pedido em aberto no doc do módulo
- [[2026-11-30 - ZenyHotelManager - atualização m7-pagamentos-fiscal E24 - 8788d322]] (capture_id: 8788d322-5051-4b2a-bec1-8a3c722dfd9b)
- [[2026-11-30 - ZenyHotelManager - pedido do front PF-12 Formas de recebimento integrado disponíveis para o cliente - 4341d6fe]] (capture_id: 4341d6fe-72b3-49d0-a746-7c08ccd5c265): registrado como pedido em aberto no doc do módulo
- [[2026-11-30 - ZenyHotelManager - pedido do front PF-13 Mock do provedor falso FAKE_PSP reaproveitável no docker-gate - 3185d9a0]] (capture_id: 3185d9a0-7f57-4633-bacf-44a9116c9db8): registrado como pedido em aberto no doc do módulo
- [[2026-12-01 - ZenyHotelManager - atualização m7-pagamentos-fiscal E04 - bba6ffb5]] (capture_id: bba6ffb5-c887-4211-933a-57cfce417288)
- [[2026-12-01 - ZenyHotelManager - atualização m7-pagamentos-fiscal E23 - a5238f8a]] (capture_id: a5238f8a-297b-4b44-aab2-64e779f4f2f7)
- [[2026-12-01 - ZenyHotelManager - atualização m7-pagamentos-fiscal E25 - 2208e974]] (capture_id: 2208e974-5bc7-4976-a539-76cd433c15f6)
- [[2026-12-01 - ZenyHotelManager - atualização m7-pagamentos-fiscal E26 - cdc24eb2]] (capture_id: cdc24eb2-bcd4-40d4-a0ec-b6542f75dbf3)
- [[2026-12-01 - ZenyHotelManager - atualização m8-restaurante-distribuicao tag de inauguração movida para 2f1b8bf - 86328a23]] (capture_id: 86328a23-4571-4e84-b657-03094da30e80): só estado ou histórico (fica nos roadmaps)
- [[2026-12-01 - ZenyHotelManager - atualização m8-restaurante-distribuicao tag de inauguração movida para db424c5 - 8ba3d8d7]] (capture_id: 8ba3d8d7-9c5b-4f7e-8325-ebdec42a6035): só estado ou histórico (fica nos roadmaps)
- [[2026-12-01 - ZenyHotelManager - pedido do front PF-14 Recebimento diz se entrou por um provedor integrado - 2fdb8679]] (capture_id: 2fdb8679-546e-4580-ba5c-f009408536d8): registrado como pedido em aberto no doc do módulo
- [[2026-12-02 - ZenyHotelManager - atualização m7-pagamentos-fiscal E27 - c9bb88a4]] (capture_id: c9bb88a4-4ed5-47b9-b445-b86a9bd26c58)
- [[2026-12-03 - ZenyHotelManager - atualização m7-pagamentos-fiscal E05 - 767badc0]] (capture_id: 767badc0-a9a9-4ab7-a171-a7ba7cb90273)
- [[2026-12-03 - ZenyHotelManager - atualização m7-pagamentos-fiscal E28 - 48caa0e5]] (capture_id: 48caa0e5-ebe4-45ba-9139-33a1e33c48b2)
- [[2026-12-03 - ZenyHotelManager - atualização m7-pagamentos-fiscal E29 - 942abc38]] (capture_id: 942abc38-a271-49ff-93dd-fca936e746f4)

As capturas `ZenyHotelManager-DesktopFront - …` são do projeto do front e já estão na captura [[2026-12-03 - ZenyHotelManager-DesktopFront - migração para o repositório - 7a1c5df7]]. Pedidos `PF-NN` novos do front continuam chegando pela Inbox (canal do ADR 0005 do front); do lado do servidor, os abertos ficam em "Pedidos em aberto" de cada `docs/modules/<módulo>.md`.

### O que continua no vault (pessoal ou entre projetos)

Resumo do agente: aprendizados que os agentes da migração acharam nas fontes e que valem para outros projetos. Não foram confirmados pelo usuário como convicção.

- Spring, Hibernate e transações: no Hibernate 7, travar entidade já carregada é `find` + `refresh(PESSIMISTIC_WRITE)`; escrever num `afterCommit` exige `REQUIRES_NEW`; autoinvocação pula o proxy de `@Transactional`; capturar exceção de bean `REQUIRED` dá `UnexpectedRollbackException`; depois da trava, reler do banco e não do contexto JPA.
- PostgreSQL: travar todas as linhas num só `SELECT … ORDER BY chave FOR UPDATE`; trava consultiva antes de `EXCLUDE` evita `40P01`; `FOR NO KEY UPDATE` quando outra transação insere filhos com FK; `FOR UPDATE` com JOIN só reavalia a linha travada; cursor por sequence perde linhas (usar `xid8` e `pg_snapshot_xmin`); SQL montado só com os filtros pedidos para não perder índice parcial; o pgjdbc grava `-infinity` para data anterior a `-4712-01-01`; contadores derivados refeitos da fonte, não por delta; provar concorrência forçando a ordem com `pg_blocking_pids`.
- Spring Modulith e ShedLock: o outbox só grava evento com ouvinte e mudar a forma dele quebra o reenvio; método com `@SchedulerLock` não devolve primitivo; Jackson lê decimal de `Map<String, Any?>` como `double` (dinheiro como texto).
- API e contratos: no oasdiff, enum de resposta que cresce é breaking (usar `x-extensible-enum`); `pattern` do OpenAPI precisa ser ECMA-262; `PUT` cujo `GET` mascara o campo deve manter o valor quando o campo vem ausente; resposta guardada por idempotência não leva dado pessoal; liberar a chave de idempotência em erro retentável de concorrência; timeout de leitura numa escrita é resultado incerto (conciliar antes de repetir).
- Segurança e dados: cifrar campos sensíveis num texto de tamanho fixo; fechamento cego sem recusa que dependa do esperado; injeção de fórmula em CSV neutralizada só nas colunas de texto; provar que um módulo só lê views com `SET ROLE`.
- Arquitetura: regra de três para extrair infraestrutura comum de integração; inverter dependência por porta no módulo de baixo; operação de outro módulo exposta como variante condicional; cache de domínios externos semeado na migração.
- Testes em banco compartilhado: medir por diferença e usar faixas de datas disjuntas; esperar o WireMock pela espera dele, nunca `sleep`.
- WSL, Docker e ferramentas: o `systemd-timesyncd` faz o relógio saltar; `search` com IP no `resolv.conf` atrasa a recusa de nome em ~40 s (`LOCALDOMAIN=" " RES_OPTIONS="timeout:1 attempts:1"`); sem `/mnt/wsl/docker-desktop` o `docker` some; `./gradlew --stop` mata daemons de outras sessões; `pgrep -f` casa a própria linha; bind mount de arquivo único fica no inode antigo depois de `git checkout`; checksums do Gradle se geram em `GRADLE_USER_HOME` limpo; o `osv-scanner` não vê lockfiles em worktree ignorado (`-L`); o Alertmanager não expande variáveis de ambiente; o Prometheus 3 recusa raspagem sem Content-Type; o Caddy manda `X-Forwarded-Host` com porta e sem `X-Forwarded-Port`; o escritor ECS do Spring Boot perde a linha com MDC `service`/`process`; o `ktlintFormat` converte escapes `\uXXXX`; num mapa de propriedade por variável de ambiente o Spring tira o `_` e a caixa da chave.
- Processo com agentes: reservar o modelo mais capaz para as revisões por causa do limite semanal (captura [[2026-11-26 - ZenyHotelManager - atualização m7-pagamentos-fiscal fim do lote E15 (E16 em andamento) - 22f73763]]); "revisão humana" delegada pela opção recomendada, com o humano só nas decisões de arquitetura; etapa acima do teto se divide em etapas novas; o `check_test_integrity.py` não acusou a remoção de um teste (lacuna da ferramenta); um hook de verificação rápida que roda `test` em paralelo a um `./gradlew build` do mesmo projeto apaga `build/test-results` e derruba o gate (aconteceu nesta sessão).
- O método [[Decidir pendências do usuário por entrevista com opção recomendada]], que o projeto aplica.

### Hub do projeto

Recomendação: o hub [[ZenyHotelManager]] vira uma nota curta: o que é (servidor PMS de um hotel de até 30 UHs, cliente desktop em [[ZenyHotelManager-DesktopFront]]), o estado em uma linha (M0 a M6 concluídos, M7 com 22 de 33 etapas, recorte de inauguração do M8 integrado, hotel em operação desde 2026-12-03; detalhes nos roadmaps), onde está o repositório (`/home/caio/repos/ZenyHotelManager`, com o `CLAUDE.md` como entrada) e os aprendizados pessoais acima. As seções "Notas do projeto", "Atualização por capturas", "Próximos passos" e "Perguntas abertas" do hub ficam superadas pelo repositório.

## Contexto

Sessão de agente externo no repositório do servidor, a pedido do usuário (`/brain:migrar-projeto`). O agente leu o hub e dividiu as 31 notas e as 45 capturas pendentes entre 9 agentes, que conferiram cada afirmação contra o código da `main` (`348dec5`) e escreveram os docs; o agente consolidou os ADRs, as regras, o `CLAUDE.md` e os READMEs.

## Origem

- Repositório `/home/caio/repos/ZenyHotelManager`, commit `8c1aa21` na `main`.
- Hub [[ZenyHotelManager]], notas `ZenyHotelManager - *` de `20 Knowledge/` e capturas listadas acima.

## Limitações e incertezas

- O gate leva 25 a 55 min nesta máquina, acima dos 10 min por comando que a skill `dev:etapa` espera; precisa de ajuste na skill ou no gate.
- Divergências achadas e não corrigidas (registradas nos docs, fora do escopo da migração): `docs/ARCHITECTURE.md` §3.1 lista arestas que o código não tem (`fiscal` no `billing`; `payments` e `fiscal` no `frontdesk`; `hotel` no `fnrh`; `payments` no `endofday`); o `koverVerify` não tem regra e não barra nada; o job `build` da CI tem 30 min de timeout; o aviso da LGPL do openhtmltopdf (D-E11-1) não está em `docs/operacao/`; o KDoc de `reservations/NightCharges.kt:29` cita a RN-11 errada; comentários velhos em `docker/compose.yaml:18` e `docker/compose.prod.yaml:1`.
- Decisões ainda pendentes do usuário, registradas nos ADRs como revisáveis ou proposta: ADR 0012 (HMAC na idempotência), U3 do ADR 0020 (concluir OS libera OOO sem aprovação), H10 do ADR 0014, ADR 0025 e ADR 0026 (decisões do orquestrador).

## Possíveis conexões

- [[ZenyHotelManager-DesktopFront]] e a captura irmã [[2026-12-03 - ZenyHotelManager-DesktopFront - migração para o repositório - 7a1c5df7]].
- [[Decidir pendências do usuário por entrevista com opção recomendada]].
