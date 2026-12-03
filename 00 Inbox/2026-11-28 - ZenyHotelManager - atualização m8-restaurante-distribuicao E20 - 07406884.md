---
type: capture
status: inbox
created: 2026-11-28
capture_id: 07406884-89df-4e71-a97c-762a362b75da
projects:
  - "[[ZenyHotelManager]]"
---
# ZenyHotelManager - atualização m8-restaurante-distribuicao E20

## Conteúdo capturado

Resumo do agente (fonte: relato do orquestrador sobre a E20 do M8, "Correções da verificação independente de 28/11"). A E20 fechou `#concluida` em 2026-11-28 na branch `roadmap/m8-restaurante-distribuicao`, commits `af43dc8..d9aa78c` (o último é `d9aa78c`, "Aplica a revisão final da E20 ao procedimento de implantação"); o merge local na `main` vem a seguir. Esta captura complementa as de E10 ([[2026-11-28 - ZenyHotelManager - atualização m8-restaurante-distribuicao E10 - 330fe325]]), E11 ([[2026-11-28 - ZenyHotelManager - atualização m8-restaurante-distribuicao E11 - b0bc7da6]]) e E19 ([[2026-11-28 - ZenyHotelManager - atualização m8-restaurante-distribuicao E19 - 91cfab92]]) e não as substitui, salvo onde dito.

### 1. Nota `ZenyHotelManager - Módulo endofday` (complementa "Contrato de etapa" e "Transições auditadas")

- `EndOfDayRunTransitions.complete` (o único chamador de `handler.execute`, via `EndOfDayEngine`) abre a transação da etapa com `EndOfDayRunRepository.limitIdleInTransaction("30min")`, que executa `set_config('idle_in_transaction_session_timeout', '30min', true)`: efeito de `SET LOCAL`, desfeito no commit ou rollback, sem vazar para a conexão devolvida ao pool (a assinatura e o KDoc foram conferidos no código). O `lock_timeout` de 10 s continua valendo dentro da etapa.
- Motivo: a transação externa da etapa fica ociosa enquanto os itens rodam em `REQUIRES_NEW` (`EndOfDayItems`). Com os 60 s das demais sessões (M8 E11), uma etapa com dado real que passasse disso seria derrubada em toda nova tentativa.
- Decisão: teto de 30 min, não 0 (sem limite). O teto derruba uma transação presa e assim solta a trava `FOR NO KEY UPDATE` de `endofday.run` e o horizonte do snapshot offline.
- Testes: `EndOfDayIdleTransactionTest` (desenvolvedor) e `EndOfDayIdleTransactionAttackTest` (testador: retentativa, não vazamento no pool, `lock_timeout` de 10 s, motor real), ambos com `@EndOfDayIntegrationTest`.
- Relação com o risco da E11 (`DayReportsArchive.archiveOne` em `REQUIRES_NEW` passando de 60 s): o relato da E20 trata só da transação externa da etapa; o risco do `archiveOne` não foi dado como resolvido.

### 2. Nota `ZenyHotelManager - Ambiente, banco, chaves e build` (complementa o item `idle_in_transaction_session_timeout=60s` da captura E11)

- O 60 s do `options` do Hikari vale para as sessões do pool, exceto na transação da etapa do fechamento, que o eleva a 30 min por `SET LOCAL` (item 1).
- Perfil `prod`: `server.forward-headers-strategy: native` (Tomcat `RemoteIpValve`, que confia só em IP privado; a `api` não publica porta). Depende de o Caddy sobrescrever os `X-Forwarded-*` enviados pelo cliente, o que é o padrão sem `trusted_proxies`. `framework` foi descartado porque o `ForwardedHeaderFilter` confia em qualquer origem. Efeito visível: a URL do anexo sensível (`FilesController.serverUrl`) sai em `https://`. Registrado na ARCHITECTURE §15.

### 3. Nota `ZenyHotelManager - Segurança, autenticação e autorização` (complementa)

- O HSTS do Spring Security foi desligado nas duas cadeias (`SecurityConfiguration.proxyOwnsHsts`). O dono do `Strict-Transport-Security` é o Caddy (`docker/caddy/Caddyfile.prod`, `max-age=31536000`, sem `includeSubDomains`, como na captura E11). Motivo: com `forward-headers-strategy: native` o Spring passaria a emitir um segundo HSTS, com `includeSubDomains`. Teste: `HstsOwnedByProxyTest`.

### 4. Nota `ZenyHotelManager - Docker, observabilidade e CI` (complementa a captura E11; `docs/operacao/`)

- `docker/prod/run-tls-test.sh` verde: 73 conferências, 0 falhas (smoke 15/0).
- `docs/operacao/implantacao.md` ajustado:
  - requisitos: VPS com pelo menos 4 GB de RAM (a construção usa `-Xmx2g`), instalação do Docker, `dig`/`nmap` ou alternativas, NTP;
  - `$DC` definido na Instalação; o build das imagens passa a ser passo da Instalação, depois do `.env`;
  - Atualização e Rollback: `git fetch` + `git checkout <commit>` antes de construir; `up -d --no-build` (tag ausente falha em vez de reconstruir da árvore atual com a tag antiga); depois `up -d --no-build --force-recreate proxy storage-mirror storage-init`, porque bind mount de arquivo único fica no inode antigo depois do checkout;
  - troca de senha do admin com comandos concretos (`read -rs`, `--data-binary @-`, sem segredo em argv);
  - seção nova "Depois do ensaio geral": recriar os volumes do `db` e do `storage`; criar **dois buckets novos** para o backup e o espelho (caminho `/pgbackrest` e stanza `zeny` são fixos no compose; o bucket não deixa apagar versões); primeiro boot de novo; data operacional da abertura (nasce = hoje no fuso do hotel; recriar no dia da abertura e conferir `GET /api/v1/hotel/business-date`).
- `docs/operacao/backup-e-restauracao.md`: verificação diária e "Depois de restaurar" passam a usar o `docker/compose.prod.yaml`. Dívida: o documento ainda tem `docker compose` sem `-f` fora desse escopo ("Antes de começar" passo 4, "Restauração só dos anexos" e `MC=`).

### 5. Nota `ZenyHotelManager - Sincronização offline` (complementa "Cursor sem perda", junto da captura E11)

- A transação da etapa do fechamento tem xid desde o `FOR NO KEY UPDATE` em `endofday.run`; portanto, enquanto dura, segura o horizonte (`pg_snapshot_xmin`) e atrasa o download offline de todas as fontes, por até 30 min (o teto do item 1). Fora dessa transação, o limite de produção segue os 60 s.

### 6. Nota `ZenyHotelManager - Estado por marco` e o hub (seção Estado) (complementa)

- M8 E20 `#concluida` em 2026-11-28. Próximas do recorte de inauguração (2ª leva): E18, depois E17, E14, E16.
- Alerta da revisão: `opentelemetry-api` GHSA-ccrj-gw8r-854m, aceito só até a operação real (03/12/2026); a E17 precisa entrar antes ou o usuário renova o aceite.

## Contexto

Fechamento da etapa E20 do M8 do ZenyHotelManager, conforme a regra do projeto de publicar a captura `ZenyHotelManager - atualização <slug> Eyy` no fim de cada etapa que muda o descrito no brain.

## Origem

- Projeto: ZenyHotelManager, repositório `/home/caio/repos/ZenyHotelManager`, branch `roadmap/m8-restaurante-distribuicao`, commits `af43dc8..d9aa78c`.
- Fonte: relato do orquestrador (sessão no repositório). Conferido no código só `EndOfDayRunRepository.limitIdleInTransaction`. Data: 2026-11-28.

## Por que registrar

Os temas endofday, ambiente, segurança, Docker/operação, offline e estado por marco mudam com a E20; o curador consolida quando o usuário processar a Inbox. Sessões seguintes devem ler esta captura antes de mexer no fechamento do dia, no perfil `prod`, nos cabeçalhos do proxy ou na implantação.

## Limitações e incertezas

- Fora `limitIdleInTransaction`, os fatos vêm do relato do orquestrador e não foram relidos no código nem nos documentos (`SecurityConfiguration`, `application.yaml`, Caddyfile, `implantacao.md`, ARCHITECTURE §15).
- Não li o texto atual das notas de Docker, Segurança, Ambiente e Estado por marco; os trechos "complementa" seguem a indicação do orquestrador e o curador confere a redação.
- O SHA do merge na `main` ainda não existe; nenhum push foi feito.

## Possíveis conexões

[[ZenyHotelManager]], [[ZenyHotelManager - Módulo endofday]], [[ZenyHotelManager - Ambiente, banco, chaves e build]], [[ZenyHotelManager - Segurança, autenticação e autorização]], [[ZenyHotelManager - Docker, observabilidade e CI]], [[ZenyHotelManager - Sincronização offline]], [[ZenyHotelManager - Estado por marco]], [[2026-11-28 - ZenyHotelManager - atualização m8-restaurante-distribuicao E11 - b0bc7da6]]
