---
type: capture
status: archived
created: 2026-11-19
capture_id: 637644d8-0a93-46f2-bde3-31beec51a4a2
---

# BoletimDiario - decisão de arquitetura ramos Manutenção e Obras

## Conteúdo capturado

### Decisão: o que foi aprovado (19/11/2026)

O usuário aprovou em 19/11/2026 o design "Ramos Manutenção e Obras, saldo, centro de trabalho e nova UI". As decisões ficaram registradas como DEC-FUN-051 a 067, DEC-SEG-010 e DEC-TEC-008/009 no registro de decisões do projeto (v1.9, §2.5). O registro tem uma coluna "Origem da escolha", que separa o que o usuário decidiu do que o arquiteto decidiu dentro do design.

Resumo do agente a partir dos dois documentos:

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

### Decisão do usuário divergente da recomendação

As decisões vieram de uma entrevista em que cada pergunta tinha uma opção recomendada (AskUserQuestion), e o usuário escolheu a recomendada em quase tudo. A exceção relevante foi a pergunta "um login pode operar os dois ramos?": a recomendação era não, e o usuário escolheu **sim**. Disso saiu a DEC-SEG-010 (atribuição de contratada por ramo no perfil, com o escopo derivado do recurso), que levou a mudança de identidade para dentro da frente Base.

Opinião explícita do usuário (segundo quem me chamou, sem citação literal): ele pediu que a entrevista fosse dinâmica, "como orientada pelo brain".

### Interpretação do agente: aprendizado de processo

- O builder check (soul `revisor-arquitetura`) achou seis lacunas reais no design antes da aprovação. Duas delas: saldo negativo ao excluir uma execução de obra, e dupla contagem de US ao executar a origem de uma reprogramação. O design responde a elas com decisões do arquiteto marcadas "responde ao builder check" (exclusão de execução de obra condicionada ao saldo, com 409; negação por ramo e regras de `origem`; cidade inativa aceita na programação de obra) e com a DEC-FUN-067 e a proteção da origem.
- Interpretação: a revisão independente compensou sobretudo nas invariantes de saldo e de contagem, que só aparecem ao cruzar operações (excluir, reprogramar, executar fora da janela). Ela não substitui a entrevista; pega o que a entrevista não perguntou.
- Interpretação: registrar a origem de cada decisão (usuário, arquiteto, varredura) e listar à parte as decisões do arquiteto para o usuário conferir (design §11.1) deixa auditável o que o usuário de fato escolheu.

## Contexto

Sessão de arquitetura no projeto BoletimDiario em 19/11/2026: entrevista de decisões com o usuário, design escrito pelo arquiteto, builder check e aprovação. O projeto está descrito em [[2026-11-19 - BoletimDiario - panorama do repositório e regra de não citar o brain - 743c0ef7]], que ainda usa "alimentador", o termo anterior a DEC-FUN-052.

## Origem

- Projeto BoletimDiario, `C:\Users\Caio\Desktop\repos\BoletimDiario`, branch `main`, HEAD `cf653a15cc62b2ce9dd0b55a23412c71d6374dde`.
- `docs/superpowers/specs/2026-11-19-ramos-manutencao-obras-design.md` (estado "Aprovado pelo usuário em 19/11/2026").
- `docs/registro-decisoes.md`, versão 1.9 de 19/11/2026, §2.5 "Ramos Manutenção e Obras — confirmadas em 19/11/2026".
- Os dois documentos foram lidos na working tree, antes de qualquer commit: o design está em pasta não rastreada e o registro está modificado sem commit.
- O que é dito aqui sobre a entrevista (AskUserQuestion, escolha divergente, pedido de entrevista dinâmica) e sobre o builder check (seis lacunas) veio do relato da sessão que me chamou, não dos documentos.

## Por que registrar

- Guarda as decisões de arquitetura do segundo ramo, com o que foi descartado, para as sessões que vão executar os quatro roadmaps.
- Guarda um caso real de decisão do usuário que divergiu da recomendação e do efeito dela no escopo.
- Guarda um aprendizado de processo sobre revisão independente de design.

## Limitações e incertezas

- Os documentos ainda não têm commit. Se mudarem antes do commit, esta captura pode ficar desatualizada; nenhum arquivo foi copiado para o vault.
- O agente não viu a lista completa das seis lacunas do builder check, só as duas citadas por quem chamou. A associação das demais às decisões marcadas "responde ao builder check" no design é inferência.
- A frase "como orientada pelo brain" chegou como relato de quem chamou, não como citação literal verificada.
- A versão do Fluent UI Blazor não foi verificada (o próprio design diz isso).
- A propagação para a especificação funcional e a arquitetura do projeto ainda não foi feita. Até lá, o registro diz que prevalecem as decisões do §2.5.

## Possíveis conexões

- [[2026-11-19 - BoletimDiario - panorama do repositório e regra de não citar o brain - 743c0ef7]]
- [[2026-11-19 - BoletimDiario - registro no brain - índice e decisões - 83135f4d]]
- [[Souls - alma personalizada para cada agente de desenvolvimento]] (o builder check foi feito pela soul `revisor-arquitetura`)
- Temas sem nota: entrevista de decisões com opção recomendada; revisão independente de design; carteira com saldo calculado.
