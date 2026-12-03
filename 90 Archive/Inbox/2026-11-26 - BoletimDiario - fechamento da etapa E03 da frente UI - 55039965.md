---
type: capture
status: archived
created: 2026-11-26
capture_id: 55039965-fab3-44c3-a891-8ce4ae2ea78f
---

# BoletimDiario - fechamento da etapa E03 da frente UI

Sequência da captura [[2026-11-24 - BoletimDiario - fechamento da etapa E02 da frente UI - 86e4bb31]] (capture_id 86e4bb31-eba0-4dcd-981e-86dc1dca05da), que fechou a E02 e listou os itens para a E03 (extrair o tratamento de erro repetido e decidir `RespectNullableAnnotations`). Esta é a terceira etapa da frente UI (`docs/roadmap-ramos-2-ui.md`).

## Conteúdo capturado

Relato do orquestrador da sessão (não reverifiquei no repositório): em 2026-11-26 a etapa E03 da frente UI, migração dos recursos operacionais, foi concluída na branch `roadmap/ramos-2-ui`, commits `0d473a4..ab921a1`. Ainda não está integrada na main; o lote continua.

### O que mudou

- **Base comum:** o auxiliar `ResultadoPagina` reúne o tratamento de erro que as cinco páginas anteriores repetiam. O `ClienteApiBase` agora lê respostas 2xx com `RespectNullableAnnotations` e `RespectRequiredConstructorParameters`: um JSON incompleto vira falha visível, sem exceção.
- **Membros e Veículos** foram migrados e ganharam `MembrosClient`, `VeiculosClient` e `ContratadasClient.ListarOpcoesAtivasAsync`.
- **Equipes** passou de 665 para cerca de 320 linhas, com o componente `FormularioComposicaoEquipe` e a classe `SelecaoComposicaoEquipe`, testada diretamente.

### Aprendizados e decisões

- **`FluentCheckbox` 5.1.0:** falha no Axe com `aria-prohibited-attr`, porque o papel vem por `ElementInternals`. Entrou a exceção `InputCheckbox` nativo. Já são três exceções nativas: `InputText`, `InputSelect` e `InputCheckbox`.
- **Cliente estrito e DTOs:** todo membro que a API pode mandar nulo precisa ser anulável no record da Web, ficar por último e ter `= null`. Um teste de contrato entre os DTOs da Application e os records da Web protege a regra. Na E06, `AcessoExternoDtos.ContratadaNome` é anulável.
- **Rowversion em testes:** o `System.Text.Json` serializa `+` como `+`. Em testes, o corpo deve ser comparado como JSON interpretado, não como texto.
- **Edição com contratada inativa:** a tela oferece as contratadas ativas com um aviso; quem decide o ramo é o backend.
- **Defeito real achado pelo testador de etapa:** "Criar versão" continuava habilitado quando as opções falhavam e criava uma versão imutável com uma composição que a pessoa não via. Foi corrigido.
- **Revisão final:** pediu de volta a cobertura de forced-colors e rolagem do E2E e o risco "dado pessoal" no plano.

### Processo e gate

- A sessão foi interrompida pelo limite semanal da API e retomada dois dias depois, pelo mesmo agente e com o trabalho intacto no worktree.
- Gate verde com 2004 testes e 90,6% de cobertura. Uma execução anterior falhou por SQL sob carga, defeito de ambiente (mesmo risco das capturas da E01 e da E02).

## Contexto

Fechamento da etapa E03 do roadmap `ramos-2-ui` no repositório corporativo BoletimDiario. Lembrete: nada no repositório pode citar o brain; esta captura existe só no vault.

## Origem

Projeto BoletimDiario, worktree `C:\Users\Caio\Desktop\repos\BoletimDiario\.worktrees\ramos-2-ui`, branch `roadmap/ramos-2-ui`, commits `0d473a4..ab921a1` (último: `ab921a1 docs: concluir a E03 da frente UI`), conclusão em 2026-11-26. Roadmap `docs/roadmap-ramos-2-ui.md`. Fonte: pedido e relato do orquestrador da sessão.

## Por que registrar

Preservar a base comum de tratamento de erro e leitura estrita, a terceira exceção nativa de componente, a regra de DTOs anuláveis e o defeito do "Criar versão", como continuação da E02.

## Limitações e incertezas

- Não consultei o repositório, o roadmap, o handoff nem os commits; tudo vem do relato do orquestrador.
- Não integrada na main; hashes dependem do repositório local.
- Os números (665 para cerca de 320 linhas, 2004 testes, 90,6%) são do relato, sem verificação.

## Possíveis conexões

Captura anterior da sequência: [[2026-11-24 - BoletimDiario - fechamento da etapa E02 da frente UI - 86e4bb31]]; antes dela, [[2026-11-23 - BoletimDiario - fechamento da etapa E01 da frente UI - 255dc010]]. Sem nota de projeto em `10 Projects/`. Temas sem nota: Fluent UI Blazor 5.1.0 e acessibilidade (exceções nativas), `System.Text.Json` estrito com nulabilidade, comparação de rowversion em testes.
