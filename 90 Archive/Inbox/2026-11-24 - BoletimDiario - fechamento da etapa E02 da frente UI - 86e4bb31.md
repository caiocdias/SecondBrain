---
type: capture
status: archived
created: 2026-11-24
capture_id: 86e4bb31-eba0-4dcd-981e-86dc1dca05da
---

# BoletimDiario - fechamento da etapa E02 da frente UI

Sequência da captura [[2026-11-23 - BoletimDiario - fechamento da etapa E01 da frente UI - 255dc010]] (capture_id 255dc010-b0bb-4451-8c30-0f0944bc5cbf), que fechou a E01 e criou o padrão de UI (Fluent UI Blazor 5.1.0, componentes, cliente tipado). Esta é a segunda etapa da frente UI (`docs/roadmap-ramos-2-ui.md`).

## Conteúdo capturado

Relato do orquestrador da sessão (não reverifiquei no repositório): em 2026-11-24 a etapa E02 da frente UI, migração dos cadastros de estrutura, foi concluída na branch `roadmap/ramos-2-ui`, commits `9526e75..4264404`. Ainda não está integrada na main; o lote continua.

### O que mudou

- Polos, Cidades, Contratadas e Áreas atendidas foram para o padrão da E01, cada uma com um cliente tipado: `PolosClient`, `CidadesClient`, `ContratadasClient`, `AreasAtendidasClient`.
- Não houve mudança de wire.
- Centros de trabalho já havia migrado como piloto na E01.

### Aprendizados e decisões

- **`FluentSelect` 5.1.0:** com erro de validação, também não liga o erro ao campo. Entrou a exceção `InputSelect` nativo, como já ocorria com o `FluentTextInput`.
- **409 sem `errors`:** a página decide pelo status e pela operação, nunca pelo texto. Na criação de contratada, o 409 é de contrato duplicado e vai ao campo Contrato; na edição, é de versão desatualizada.
- **Filtro:** usa os critérios aplicados, não o que está digitado.
- **Áreas atendidas:** descarta respostas atrasadas com um contador de consulta, o que também cobre a sequência A→B→A.
- **Contratadas:** o filtro de ramo passou a se chamar "Ramo da contratada", porque o nome antigo colidia com o seletor de ramo do cabeçalho.
- **Bloco somente leitura:** usa `dl`/`dt`/`dd` com os tokens do Fluent.
- **`Opcional`:** subiu para `ClienteApiBase`.

### Processo e gate

- A revisão de arquitetura foi dispensada; a revisão final conferiu a dispensa.
- A soul do desenvolvedor não altera teste cujo commit é do testador, e cada quebra de seletor nesses testes voltou ao testador.
- Um commit do desenvolvedor saiu com o bloco de trailers colado ao corpo, e o git não o reconheceu. Foi refeito com as mesmas árvores.
- A revisão final pediu duas correções: a classe CSS legada e a palavra "concorrência" no `Riscos:`.
- O testador de etapa acrescentou mais de 40 testes, entre eles o de API que nega a escrita de contratadas a quem não é Administrador, e não achou defeito de produção.
- Gate verde com 1796 testes e 90,12% de cobertura. A primeira execução teve 71 falhas de conexão SQL sob carga, defeito de ambiente (mesmo risco registrado na captura da E01).

### Para a E03

- Extrair o tratamento de erro, repetido 5 vezes nas páginas.
- Decidir `RespectNullableAnnotations`.
- O limite de 100 opções nas listas é anterior à etapa.

## Contexto

Fechamento da etapa E02 do roadmap `ramos-2-ui` no repositório corporativo BoletimDiario. Lembrete: nada no repositório pode citar o brain; esta captura existe só no vault.

## Origem

Projeto BoletimDiario, worktree `C:\Users\Caio\Desktop\repos\BoletimDiario\.worktrees\ramos-2-ui`, branch `roadmap/ramos-2-ui`, commits `9526e75..4264404` (último: `4264404 docs: concluir a E02 da frente UI`), data 2026-11-24. Roadmap `docs/roadmap-ramos-2-ui.md`. Fonte: pedido e relato do orquestrador da sessão.

## Por que registrar

Preservar as decisões e armadilhas da migração dos cadastros (exceção `InputSelect`, tratamento de 409 sem `errors`, descarte de respostas atrasadas) e a lista de itens para a E03.

## Limitações e incertezas

- Não consultei o repositório, o roadmap, o handoff nem os commits; tudo vem do relato do orquestrador.
- Não integrada na main; hashes dependem do repositório local.
- O motivo do contador de consulta e do limite de 100 opções vem só do relato, sem detalhes adicionais.

## Possíveis conexões

Captura anterior da sequência: [[2026-11-23 - BoletimDiario - fechamento da etapa E01 da frente UI - 255dc010]]. Outras capturas pendentes do projeto: fechamento da E09 da frente Base (5faedae8), lote E05 a E08 (45d78cbc), panorama do repositório (743c0ef7), decisão de arquitetura dos ramos Manutenção e Obras (637644d8), registro no brain - índice e decisões (83135f4d). Sem nota de projeto em `10 Projects/`. Temas sem nota: Fluent UI Blazor 5.1.0, acessibilidade WAI-ARIA em Blazor, tratamento de 409 em formulários.
