---
type: capture
status: archived
created: 2026-11-20
capture_id: 45d78cbc-fbef-40a1-b5ec-ebcc8a22a918
---

# BoletimDiario - fechamento do lote E05 a E08 da frente Base

## Conteúdo capturado

Resumo do agente (a partir do relato de quem me acionou): em 2026-11-20 foram concluídas e integradas na main local as etapas E05 a E08 do roadmap `ramos-1-base` (frente Base), merge 65759f8, sem push.

### Etapas

- **E05** (escopo e negação por ramo nas rotas existentes): retomada de uma sessão interrompida. O testador de etapa completou os testes; a revisão final ficou limpa depois de ajustes de documentação.
- **E06** (alimentador para centro de trabalho): executada em dois planos. Parte 1: banco, entidade e catálogo. Parte 2: programação, execução, boletim, exportações, seed e auditoria. Motivo da divisão: cerca de 35 arquivos de produção acoplados pela compilação, contra o teto de 3 fatias de 12 arquivos por plano.
  - A migration de rename usa `sp_rename` para PK, FK e CHECK.
  - O sinônimo histórico de auditoria fica na Application (comparação sem diferenciar caixa; defeito achado pelo testador e corrigido).
  - A rota fica sem alias.
- **E07**: exclusão de execução só na janela [D-1, D] para operadores, com `podeExcluir` aditivo no DTO calculado no servidor; a Web falha fechada. US programada > 0 na criação; linhas legadas com 0 continuam legíveis.
- **E08** (gate integrado): teste de upgrade desde o schema anterior à frente com dados representativos; cenários E2E da frente; reconciliação documental. O testador achou um defeito anterior à frente (o `FalhaOperacao` gravava 500 quando a resposta era 404), corrigido.

### Gate final

1428 testes verdes (Domain 200, Application 449, Architecture 24, Integration 701, E2E 54). Cobertura: 88,86% global, 95,84% Domain, 92,85% Application. osv-scanner sem achados.

### Decisões que esperam o usuário (arquitetura/segurança)

1. A leitura por id de recurso de outra contratada dá 404 sem evento, o que diverge de DEC-FUN-011/RF-AUD-006. Recomendação do agente: alinhar o código (403 com evento).
2. O Administrador pode mover recurso entre contratadas de ramos diferentes, contra o design §5.1. Recomendação do agente: recusar.

### Lições de processo

- Subagentes rodam testes só em container Linux (o Smart App Control bloqueia DLLs no Windows).
- E2E com timeout de 5 s ficam sensíveis à carga da máquina.
- O hook de confidencialidade bloqueia comandos que gravam no repositório quando o comando cita o caminho das ferramentas do vault. Solução: imprimir no stdout e gravar o arquivo à parte.

### Próximo passo

Revisão humana da frente Base, depois a frente UI (`docs/roadmap-ramos-2-ui.md`).

## Contexto

Fechamento de lote de etapas do roadmap `ramos-1-base` no repositório corporativo BoletimDiario. Lembrete: nada no repositório pode citar o brain; esta captura existe só no vault.

## Origem

Projeto BoletimDiario, repositório `C:\Users\Caio\Desktop\repos\BoletimDiario`, branch main, merge 65759f8 (sem push), data 2026-11-20. Relato do orquestrador da sessão.

## Por que registrar

Preservar o estado da frente Base, as duas decisões de segurança pendentes e as lições de processo para as próximas frentes.

## Limitações e incertezas

- Números e decisões vêm do relato do orquestrador; não reverifiquei no repositório.
- Os documentos citados (DEC-FUN-011, RF-AUD-006, design §5.1) não foram consultados por mim.

## Possíveis conexões

Capturas anteriores do projeto na Inbox: panorama do repositório (743c0ef7), decisão de arquitetura dos ramos Manutenção e Obras (637644d8), registro no brain - índice e decisões (83135f4d). Sem nota de projeto em `10 Projects/` ainda.
