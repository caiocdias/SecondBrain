---
type: knowledge
status: processed
created: 2026-11-27
projects:
  - "[[BoletimDiario]]"
sources:
  - "[[2026-11-19 - BoletimDiario - decisão de arquitetura ramos Manutenção e Obras - 637644d8]]"
---
# BoletimDiario - Ramos Manutenção e Obras

Design "Ramos Manutenção e Obras, saldo, centro de trabalho e nova UI", aprovado pelo usuário em 19/11/2026. Leia antes de mexer em contratada, perfil, programação, execução, boletim, centro de trabalho ou na carteira de Obras, e antes de planejar etapa das frentes Base, UI, Manutenção ou Obras.

Documentos no repositório: `docs/superpowers/specs/2026-11-19-ramos-manutencao-obras-design.md` e `docs/registro-decisoes.md`, §2.5 "Ramos Manutenção e Obras — confirmadas em 19/11/2026" (v1.9). As decisões são DEC-FUN-051 a 067, DEC-SEG-010 e DEC-TEC-008/009. O registro tem uma coluna "Origem da escolha", que separa o que o usuário decidiu do que o arquiteto decidiu dentro do design; o design §11.1 lista à parte as decisões do arquiteto para o usuário conferir.

Nota do curador (conferido por `git`, só leitura, em 2026-11-27): a captura leu os dois documentos na working tree, antes do commit. Eles entraram em `5e1dcc9` (2026-11-19 15:57, "desenhar ramos Manutenção e Obras e roadmaps das quatro frentes"); o design na `main` diz "Aprovado pelo usuário em 19/11/2026" e não mudou depois. O registro ganhou depois a DEC-TEC-010 (Fluent UI Blazor 5.1.0 e fronteira Fluent × nativo, decisão do usuário de 27/11/2026; ver [[BoletimDiario - Web Blazor e Fluent UI]]). A propagação à especificação e à arquitetura foi a E01 da frente Base, `#concluida`.

## Decisões (resumo do agente a partir dos dois documentos)

- **Intenção.** O fluxo atual (programação → execução → boletim diário) passa a se chamar **Manutenção**. Entra um segundo ramo, **Obras**. Nele a CEMIG cadastra notas de obra com volume em US, divide cada nota em Ordens de Serviço (OS) com prazo de cerca de um mês e entrega cada OS a uma contratada de Obra. A contratada programa a OS no dia e registra a execução como já faz na Manutenção. Vocabulário: **BMO** (Boletim Mensal de Obras) é a carteira de notas e OS de obra; **BDOM** é o boletim diário de obra.
- **Ramo na contratada (DEC-FUN-051, usuário).** `Contratada.Ramo` ∈ {Manutenção, Obra}, obrigatório e imutável. O contrato passa a ser único por `(Contrato, Ramo)`, inclusive entre inativas: a mesma empresa com o mesmo contrato tem dois cadastros independentes. Membros, veículos e equipes pertencem à contratada e, portanto, ao ramo, sem compartilhamento. As contratadas existentes recebem Manutenção por backfill.
- **Um login nos dois ramos (DEC-SEG-010, usuário; mecanismo do arquiteto).** O perfil passa de uma `ContratadaId` para atribuições `PerfilUsuarioContratada(PerfilId, ContratadaId, Ramo)`, no máximo uma por ramo. O ramo de cada requisição vem do recurso acessado (origem da programação, OS, nota ou parâmetro `origem`), e a contratada da atribuição desse ramo, lida do SQL sem cache, define o escopo. Não existe ramo "ativo" em sessão, claim, header ou cookie, porque isso daria ao cliente a escolha do escopo. O seletor de ramo na Web só muda a navegação e o `origem` enviado. Acesso a um ramo sem atribuição: 403 e evento de segurança.
- **BMO (DEC-FUN-053 a 059, usuário).** Fluxo: carteira de notas → OS → programação diária que consome o saldo da OS.
  - Nota de obra: número de 8 ou 10 dígitos, único entre notas de obra (inclusive canceladas); cliente, cidade, fase, US total e US pendente inicial. US pendente e % executado são calculados a partir das execuções. A soma das US efetivas das OS não passa da US pendente inicial. Cadastro e alteração só por Administrador e OperadorInterno.
  - OS: número gerado `{NumeroNota}-{NN}`, sequencial por nota a partir de `01`, com pelo menos dois dígitos, **sem limite de OS por nota** e sem reutilizar número de OS cancelada. Tem tipo, US > 0, contratada de Obra, responsável CEMIG (catálogo global), vencimento e prioridade com motivo. OS vencida com saldo ganha o indicador Vencida e continua programável.
  - Saldo da OS, calculado e nunca gravado: `SaldoLivre = Us − Executado − Reservado`, em que Reservado soma as programações abertas sem execução. A programação de obra é em P = D e a reserva concorrente é serializada pela rowversion da OS (409 em conflito).
- **Abordagem híbrida C (DEC-TEC-008, usuário).** Das três abordagens consideradas, ficou a C. A carteira (nota, OS, responsável) é um módulo novo; programação e execução diárias reaproveitam `ServicoProgramado`/`ServicoExecutado` com uma `Origem` explícita (Manutenção ou OS de Obra). O boletim de Manutenção e o BDOM são duas projeções do mesmo read model, e a carteira BMO é uma consulta nova. Descartadas: A, módulo Obras separado (duplicaria execução, status D12/D13 e export); B, programação única com ramo e campos condicionais (misturaria carteira com execução e arriscaria regressão na Manutenção).
- **Reprogramação de saldo na Manutenção (DEC-FUN-061, 062, 067).** Uma programação com execução parcial ou zero pode ter o saldo (`programada − executada`) reprogramado; uma `NaoExecutada` reprograma a US inteira e mantém a justificativa obrigatória. A nova programação aponta para a origem (`ReprogramacaoDeId`), e há uma só reprogramação ativa por origem, com cadeia permitida. Enquanto a reprogramação existir, a execução da origem não pode ser excluída. Por decisão do usuário (DEC-FUN-067), nem o Administrador registra execução numa `NaoExecutada` que já tenha reprogramação ativa. Obras não precisa dessa ação, porque o saldo volta à OS sozinho.
- **Cancelamento de programação (DEC-FUN-065, usuário; janela do arquiteto).** Cancelamento lógico de programação sem execução ativa, com motivo obrigatório, auditoria e rowversion, sem edição no lugar. Operadores cancelam com P ≥ D−1; o Administrador cancela qualquer P. A cancelada sai dos totais e da fila de justificativa e, na Obra, devolve a reserva à OS. Supersede em parte DEC-FUN-010. Outras correções que vieram da varredura de incoerências: DEC-FUN-063 (operador só exclui execução com P em [D−1, D]) e DEC-FUN-064 (nova programação e nova OS exigem US > 0).
- **Alimentador → centro de trabalho (DEC-FUN-052, usuário).** Renomeação completa: classe, tabela, colunas, FKs e índices via rename sem perda de dados; rota `api/v1/alimentadores` → `api/v1/centros-trabalho`, sem alias; DTOs, telas, exportações, seed e testes. Os eventos de auditoria antigos com `Alimentador` não são reescritos (auditoria imutável) e passam a ser lidos como sinônimo histórico.
- **Fluent UI Blazor (DEC-TEC-009, usuário).** A reforma da UI usa Microsoft Fluent UI Blazor, com páginas decompostas em componentes, shell com navegação lateral por papel e ramo, tema claro e escuro, WCAG 2.2 AA preservado e Playwright com Axe. Descartados: MudBlazor e design system próprio. A versão do pacote é escolhida na etapa e passa por SCA/Trivy.
- **Ordem das frentes (DEC-FUN-066, usuário).** Base → UI → Manutenção → Obras, **um roadmap por frente**. A Base inclui o ramo, as atribuições por ramo, o rename para centro de trabalho, DEC-FUN-063/064, o restante da varredura e a propagação documental.
- **Pendência PEN-FUN-022.** Faltam as listas oficiais de `FaseExecucaoObra` e `TipoOrdemServico`. O desenvolvimento usa listas provisórias de 20 valores ("1 - Fase 1" … "20 - Fase 20" e "1 - Tipo 1" … "20 - Tipo 20"). A troca será uma etapa própria, com migration de mapeamento, e só bloqueia a promoção de Obras para produção.

Nota do curador: a troca das listas é a E09 de `docs/roadmap-ramos-4-obras.md`, `#bloqueada` por PEN-FUN-022 na `main` em 2026-11-27.

## Decisão do usuário divergente da recomendação

As decisões vieram de uma entrevista em que cada pergunta tinha uma opção recomendada (AskUserQuestion), e o usuário escolheu a recomendada em quase tudo. A exceção relevante foi a pergunta "um login pode operar os dois ramos?": a recomendação era não, e o usuário escolheu **sim**. Disso saiu a DEC-SEG-010 (atribuição de contratada por ramo no perfil, com o escopo derivado do recurso), que levou a mudança de identidade para dentro da frente Base.

Opinião explícita do usuário (segundo quem chamou o agente da captura, sem citação literal): ele pediu que a entrevista fosse dinâmica, "como orientada pelo brain". O método está em [[Decidir pendências do usuário por entrevista com opção recomendada]].

## Aprendizado de processo (interpretação do agente da captura)

- O builder check (soul `revisor-arquitetura`) achou seis lacunas reais no design antes da aprovação. Duas delas: saldo negativo ao excluir uma execução de obra, e dupla contagem de US ao executar a origem de uma reprogramação. O design responde a elas com decisões do arquiteto marcadas "responde ao builder check" (exclusão de execução de obra condicionada ao saldo, com 409; negação por ramo e regras de `origem`; cidade inativa aceita na programação de obra) e com a DEC-FUN-067 e a proteção da origem.
- Interpretação: a revisão independente compensou sobretudo nas invariantes de saldo e de contagem, que só aparecem ao cruzar operações (excluir, reprogramar, executar fora da janela). Ela não substitui a entrevista; pega o que a entrevista não perguntou.
- Interpretação: registrar a origem de cada decisão (usuário, arquiteto, varredura) e listar à parte as decisões do arquiteto para o usuário conferir (design §11.1) deixa auditável o que o usuário de fato escolheu.

Limites: o agente não viu a lista completa das seis lacunas, só as duas citadas por quem chamou; a associação das demais às decisões marcadas "responde ao builder check" é inferência. O que é dito sobre a entrevista e o builder check veio do relato da sessão, não dos documentos. A versão do Fluent UI Blazor não estava decidida no design.

## Relações

- [[BoletimDiario - Identidade, autorização e isolamento]]: implementação de DEC-SEG-010 e do isolamento na frente Base.
- [[BoletimDiario - Estado por frente]]: andamento dos quatro roadmaps.
- [[Souls - alma personalizada para cada agente de desenvolvimento]]: o builder check foi feito pela soul `revisor-arquitetura`.

## Proveniência

- 2026-11-27 — [[2026-11-19 - BoletimDiario - decisão de arquitetura ramos Manutenção e Obras - 637644d8]] (capture_id: 637644d8-0a93-46f2-bde3-31beec51a4a2): decisões do design dos ramos (resumo do agente), decisão divergente do usuário, aprendizado de processo; conferência por `git` do curador.
