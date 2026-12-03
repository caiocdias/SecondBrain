---
type: knowledge
status: processed
created: 2026-11-27
projects:
  - "[[BoletimDiario]]"
sources:
  - "[[2026-11-20 - BoletimDiario - fechamento do lote E05 a E08 da frente Base - 45d78cbc]]"
  - "[[2026-11-23 - BoletimDiario - fechamento da etapa E09 da frente Base - 5faedae8]]"
---
# BoletimDiario - Identidade, autorização e isolamento

Perfis, escopo por contratada e ramo, negação e eventos de segurança. Leia antes de mexer em autorização, em leitura ou gravação por id de recurso, em filtros `?contratadaId=` ou ao criar recurso novo escopado (por exemplo, na frente Obras). Documento do repositório: `docs/identidade-autorizacao.md`.

Base (retrato de 2026-11-19): perfis `Administrador`, `OperadorInterno` e `OperadorContratada`, B2B corporativo, autorização por `tid`, `oid`, role, perfil ativo lido do SQL sem cache e contratada; ver [[BoletimDiario - Panorama do produto, domínio e stack]]. Atribuições por ramo (DEC-SEG-010) e escopo derivado do recurso: ver [[BoletimDiario - Ramos Manutenção e Obras]].

## Frente Base E05 e E07 (2026-11-20)

Relato do orquestrador, sem reverificação pelo agente da captura:

- **E05**: escopo e negação por ramo nas rotas existentes de Manutenção e nos recursos escopados por ramo.
- **E07**: exclusão de execução só na janela [D-1, D] para operadores, com `podeExcluir` aditivo no DTO calculado no servidor; a Web falha fechada. US programada > 0 na criação; linhas legadas com 0 continuam legíveis.

Decisões que ficaram para o usuário no fim do lote, com a recomendação do agente:

1. A leitura por id de recurso de outra contratada dá 404 sem evento, o que diverge de DEC-FUN-011/RF-AUD-006. Recomendação: alinhar o código (403 com evento).
2. O Administrador pode mover recurso entre contratadas de ramos diferentes, contra o design §5.1. Recomendação: recusar.

Decididas pelo usuário ao revisar a frente em 2026-11-20 (D1 a D4) e implementadas na E09, abaixo.

## Frente Base E09: isolamento por 403 auditado e ramo fixo (2026-11-23)

Resumo do agente da captura, a partir da seção E09 de `docs/roadmap-ramos-1-base.md` e do plano `docs/superpowers/plans/2026-11-23-ramos-1-base-e09.md`.

- **D1 (isolamento por 403 auditado):** operador de contratada que lê ou grava por id recurso de outra contratada (membro, veículo, equipe, programação, execução), ou usa `?contratadaId=` fora do escopo, recebe 403 genérico com evento `ViolacaoIsolamento`, um por tentativa. Id inexistente continua 404 sem esse evento. A gravação negada não gera também `FalhaOperacao`. Na exclusão de execução mantém-se a ordem escopo, versão, janela, com 403 no lugar de 404. Validação de entrada (400) vem antes do 403, pois não abre oráculo.
- **D2 (ramo fixo):** o Administrador não move membro ou veículo para contratada de outro ramo (400 no campo `contratadaId`); troca dentro do mesmo ramo continua aceita. A contratada da equipe é fixa desde a criação. O OperadorInterno não tem a policy `GestaoRecursosOperacionais` e já recebia 403 sem gravar; a policy não foi mudada para não dar acesso novo a um papel.
- **D3 (filtro):** `?contratadaId=` fora do escopo de Manutenção do operador dá 403 com evento em programação, boletim, detalhes e exportações XLSX e PDF. Rotas de opções não recebem `contratadaId` e não mudaram.
- **D4:** seed local de identidade (`eng/sql/seed-local-identity.sql`) corrigido para gravar a atribuição por ramo, com teste que o roda duas vezes num banco migrado; rótulo "alimentadores" trocado por "centros de trabalho" no `displayName` do parâmetro `seedSlpa` do pipeline.
- A documentação vigente (CA-04, §4.2, RF-REC-006, RF-EQP-009, RF-AUD-006, RF-SEX-012, `identidade-autorizacao.md`) passou a descrever o comportamento implementado, sem declarar o oráculo fechado.

### Decisão de desenho: sondagem por módulo

Decisão: para separar "inexistente" de "de outra contratada" sem vazar dado, os serviços mantêm a consulta escopada e, só quando ela não acha nada e o papel é `OperadorContratada`, fazem uma sondagem sem escopo que devolve apenas a contratada dona do id. Cada módulo expõe a sondagem na sua própria porta de persistência; um auxiliar puro da Application (`NegacaoIsolamento`) decide entre 403 (dono fora do escopo) e 404 (sem dono, ou dono no escopo e consulta nula por outro motivo). A sondagem ignora o estado do recurso (inativo, execução excluída), para que o 403 não revele estado. Administrador e OperadorInterno não sondam.

Alternativas descartadas: (a) porta única com enum de recursos, que acoplaria Identidade a todos os módulos e cresceria a cada recurso novo; (b) carregar o agregado sem escopo e conferir depois, que traria dado alheio para a memória.

Interpretação do agente: padrão reutilizável, "distinguir inexistente de alheio sem carregar dado alheio", aplicável a futuros recursos (frente Obras).

Nota do curador (conferido por `git`, só leitura, na `main` em 2026-11-27): `src/BoletimDiario.Application/Identidade/NegacaoIsolamento.cs` existe; `ViolacaoIsolamento` aparece em `src/BoletimDiario.Api/Auditing/AccessDeniedAuditMiddleware.cs`; `eng/sql/seed-local-identity.sql` existe. O corpo das classes não foi lido.

### Oráculo residual 403×404

Fato (registrado no roadmap): 403 para id alheio versus 404 para id inexistente ainda revela a existência do id em outra contratada (oráculo residual). O roadmap e D1 prometiam "fim do oráculo 404×403", mas o critério de aceite manda 404 para inexistente. O que a etapa fechou foi a inconsistência entre leitura e gravação; toda tentativa agora é auditada. Opções do roadmap: aceitar o oráculo auditado e reescrever D1 e o Escopo (recomendada), ou abrir etapa de resposta uniforme (403 também para inexistente).

Nota do curador (conferido por `git`, só leitura): o commit `7e7ac1d` (2026-11-23 13:41, "registrar as respostas do usuário sobre o oráculo e o OperadorInterno"), já na `main`, registra no roadmap que em 23/11/2026 o usuário, por entrevista, **aceitou o oráculo auditado** (D1 e o Escopo reescritos) e decidiu **manter o 403 da policy** para o OperadorInterno na troca de ramo (decisão (c) da E09). Não há captura dessas respostas.

### Notas para a próxima etapa (do roadmap)

- Eventos de `equipes-disponiveis` e de `POST servicos-executados` gravam `recursoId` nulo (o middleware só lê `id`, `poloId`, `contratadaId` da rota).
- O seed local falha com erro de FK pouco claro se o banco já tiver a contratada 101 de ramo Obra; vale um `THROW` explícito.
- A Web passa a receber 403 em vez de 404 nas leituras alheias; tratamento visual fica com a frente UI.

Limites: o agente da captura não reverificou código, testes nem números; os documentos citados (DEC-FUN-011, RF-AUD-006, design §5.1, CA-04 etc.) não foram consultados.

## Proveniência

- 2026-11-27 — [[2026-11-20 - BoletimDiario - fechamento do lote E05 a E08 da frente Base - 45d78cbc]] (capture_id: 45d78cbc-fbef-40a1-b5ec-ebcc8a22a918): E05, E07 e as duas decisões de segurança pendentes.
- 2026-11-27 — [[2026-11-23 - BoletimDiario - fechamento da etapa E09 da frente Base - 5faedae8]] (capture_id: 5faedae8-7577-4038-aa3e-52d010c71a2c): D1 a D4, sondagem por módulo, oráculo residual, notas para a próxima etapa; conferência por `git` do curador (respostas do usuário de 23/11).
