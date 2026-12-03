---
type: capture
status: archived
created: 2026-11-23
capture_id: 5faedae8-7577-4038-aa3e-52d010c71a2c
---

# BoletimDiario - fechamento da etapa E09 da frente Base

Complemento da captura [[2026-11-20 - BoletimDiario - fechamento do lote E05 a E08 da frente Base - 45d78cbc]] (capture_id 45d78cbc-fbef-40a1-b5ec-ebcc8a22a918). Aquela captura deixou duas decisões de segurança pendentes (leitura por id dando 404 sem evento; Administrador movendo recurso entre ramos); a E09 as implementa.

## Conteúdo capturado

Resumo do agente (a partir da seção E09 do roadmap `ramos-1-base` e do plano da etapa, ambos lidos): em 2026-11-23 a etapa E09, "Decisões da revisão humana da frente Base", foi concluída e integrada na main local. Ela implementa D1 a D4, decididas pelo usuário ao revisar a frente em 2026-11-20.

### O que mudou (D1 a D4)

- **D1 (isolamento por 403 auditado):** operador de contratada que lê ou grava por id recurso de outra contratada (membro, veículo, equipe, programação, execução), ou usa `?contratadaId=` fora do escopo, recebe 403 genérico com evento `ViolacaoIsolamento`, um por tentativa. Id inexistente continua 404 sem esse evento. A gravação negada não gera também `FalhaOperacao`. Na exclusão de execução mantém-se a ordem escopo, versão, janela, com 403 no lugar de 404. Validação de entrada (400) vem antes do 403, pois não abre oráculo.
- **D2 (ramo fixo):** o Administrador não move membro ou veículo para contratada de outro ramo (400 no campo `contratadaId`); troca dentro do mesmo ramo continua aceita. A contratada da equipe é fixa desde a criação. O OperadorInterno não tem a policy `GestaoRecursosOperacionais` e já recebia 403 sem gravar; a policy não foi mudada para não dar acesso novo a um papel.
- **D3 (filtro):** `?contratadaId=` fora do escopo de Manutenção do operador dá 403 com evento em programação, boletim, detalhes e exportações XLSX e PDF. Rotas de opções não recebem `contratadaId` e não mudaram.
- **D4:** seed local de identidade (`eng/sql/seed-local-identity.sql`) corrigido para gravar a atribuição por ramo, com teste que o roda duas vezes num banco migrado; rótulo "alimentadores" trocado por "centros de trabalho" no `displayName` do parâmetro `seedSlpa` do pipeline.
- A documentação vigente (CA-04, §4.2, RF-REC-006, RF-EQP-009, RF-AUD-006, RF-SEX-012, `identidade-autorizacao.md`) passou a descrever o comportamento implementado, sem declarar o oráculo fechado.

### Decisão de desenho: sondagem por módulo

Decisão: para separar "inexistente" de "de outra contratada" sem vazar dado, os serviços mantêm a consulta escopada e, só quando ela não acha nada e o papel é `OperadorContratada`, fazem uma sondagem sem escopo que devolve apenas a contratada dona do id. Cada módulo expõe a sondagem na sua própria porta de persistência; um auxiliar puro da Application (`NegacaoIsolamento`) decide entre 403 (dono fora do escopo) e 404 (sem dono, ou dono no escopo e consulta nula por outro motivo). A sondagem ignora o estado do recurso (inativo, execução excluída), para que o 403 não revele estado. Administrador e OperadorInterno não sondam.

Alternativas descartadas: (a) porta única com enum de recursos, que acoplaria Identidade a todos os módulos e cresceria a cada recurso novo; (b) carregar o agregado sem escopo e conferir depois, que traria dado alheio para a memória.

Interpretação do agente: padrão reutilizável, "distinguir inexistente de alheio sem carregar dado alheio", aplicável a futuros recursos (frente Obras).

### Aprendizado de segurança (decisão pendente do usuário)

Fato (registrado no roadmap): 403 para id alheio versus 404 para id inexistente ainda revela a existência do id em outra contratada (oráculo residual). O roadmap e D1 prometiam "fim do oráculo 404×403", mas o critério de aceite manda 404 para inexistente. O que a etapa fechou foi a inconsistência entre leitura e gravação; toda tentativa agora é auditada. Opções do roadmap: aceitar o oráculo auditado e reescrever D1 e o Escopo (recomendada), ou abrir etapa de resposta uniforme (403 também para inexistente). Aguarda o usuário.

### Aprendizado de operação

Sob a carga da suíte inteira, o provisionamento concorrente (código da E04) respondeu 500 intermitente (3 falhas em `ProvisionamentoPorRamoApiTests`; a classe isolada passa). Causa achada pelo testador: `SqlException` 258, tempo esgotado ao abrir a conexão; não é deadlock. O `EnableRetryOnFailure` não repete esse erro, e com Azure SQL Serverless (pausa e retomada) pode virar 500 em produção. Recomendação do roadmap: etapa futura para incluir o 258 no retry e aumentar o `Connect Timeout` da fixture de testes. Até lá o gate pode ter falhas intermitentes nessa classe.

### Processo e gate

- Revisão de arquitetura do plano: bloqueou na rodada 0 (4 achados Importantes: porta única sem alternativas, oráculo não declarado, critério de documentação contra a decisão do OperadorInterno, critérios sem comando) e aprovou com notas na rodada 1 (modelo opus).
- Execução em 3 fatias, cada uma com revisão limpa: Task 1 (`0746071`, leitura de membro, veículo e equipe), Task 2 (`fe22054`, programação, execução e filtro), Task 3 (`28de133` a `b056b8e`, ramo fixo, seed, pipeline, documentação). O testador acrescentou 15 casos de integração (`260a821`) sem achar defeito. Fechamento em `f4351d6`.
- Gate em `260a821` (container Linux): 1508 testes verdes (Domain 200, Application 486, Architecture 24, Integration 744, E2E 54); `dotnet format` limpo; cobertura de linhas global 88,89%, Domain 95,84%, Application 92,87%; `osv-scanner` sem achados. Nenhum teste de isolamento foi afrouxado; os que fixavam 404 mudaram por desenho para 403 exato.
- O lote está integrado na main local; o push fica com o usuário (relato do orquestrador, não consta no roadmap).

### Notas para a próxima etapa (do roadmap)

- Eventos de `equipes-disponiveis` e de `POST servicos-executados` gravam `recursoId` nulo (o middleware só lê `id`, `poloId`, `contratadaId` da rota).
- O seed local falha com erro de FK pouco claro se o banco já tiver a contratada 101 de ramo Obra; vale um `THROW` explícito.
- Dívida de teste: fake que ignora o id na sondagem, andaime de SQL Server copiado, quatro helpers quase iguais.
- A Web passa a receber 403 em vez de 404 nas leituras alheias; tratamento visual fica com a frente UI.

### Próximo passo

Revisão humana da frente Base (a etapa a fecha de novo), depois a frente UI (`docs/roadmap-ramos-2-ui.md`).

## Contexto

Fechamento da etapa E09 do roadmap `ramos-1-base` no repositório corporativo BoletimDiario. Lembrete: nada no repositório pode citar o brain; esta captura existe só no vault.

## Origem

Projeto BoletimDiario, worktree `C:\Users\Caio\Desktop\repos\BoletimDiario\.worktrees\ramos-1-base`, branch `roadmap/ramos-1-base`, commit `f4351d6`, data 2026-11-23. Fontes lidas: `docs/roadmap-ramos-1-base.md` (seção E09, até "Histórico de revisões") e `docs/superpowers/plans/2026-11-23-ramos-1-base-e09.md` (cabeçalho e "Revisão de arquitetura"). Pedido e relato do orquestrador da sessão.

## Por que registrar

Preservar o desenho de isolamento (403 auditado, sondagem por módulo), o oráculo residual ainda pendente de decisão e o risco operacional do timeout 258 para as frentes UI e Obras.

## Limitações e incertezas

- Não reverifiquei código, testes nem números no repositório; vêm do roadmap e do plano.
- Documentos citados (DEC-FUN-011, RF-AUD-006, design §5.1, CA-04 etc.) não foram consultados por mim.
- Referências a commits e caminhos dependem do repositório local; o status do push vem do relato do orquestrador.
- As decisões (a) e (b) são recomendações do roadmap, não decisões do usuário.

## Possíveis conexões

Captura anterior do lote: [[2026-11-20 - BoletimDiario - fechamento do lote E05 a E08 da frente Base - 45d78cbc]]. Outras capturas pendentes do projeto: panorama do repositório (743c0ef7), decisão de arquitetura dos ramos Manutenção e Obras (637644d8), registro no brain - índice e decisões (83135f4d). Sem nota de projeto em `10 Projects/` ainda. Temas sem nota: isolamento por contratada, oráculo de existência 403×404, Azure SQL Serverless e retry de conexão.
