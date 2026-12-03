---
type: knowledge
status: processed
created: 2026-11-27
projects:
  - "[[BoletimDiario]]"
sources:
  - "[[2026-11-23 - BoletimDiario - fechamento da etapa E01 da frente UI - 255dc010]]"
  - "[[2026-11-24 - BoletimDiario - fechamento da etapa E02 da frente UI - 86e4bb31]]"
  - "[[2026-11-26 - BoletimDiario - fechamento da etapa E03 da frente UI - 55039965]]"
  - "[[2026-11-27 - BoletimDiario - fechamento da etapa E04 da frente UI - c8b5e2e8]]"
  - "[[2026-11-27 - BoletimDiario - fechamento do lote da frente UI com E06 concluida - 55aaece9]]"
---
# BoletimDiario - Web Blazor e Fluent UI

Padrão da Web (Blazor WebAssembly) depois da frente UI (`docs/roadmap-ramos-2-ui.md`, DEC-TEC-009): biblioteca, shell, componentes de padrão, cliente HTTP e as armadilhas do Microsoft Fluent UI Blazor 5.1.0. Leia antes de migrar ou criar uma página, um formulário ou um diálogo. Catálogo no repositório: `docs/ui-componentes.md`.

## Fundação (UI E01, 2026-11-23)

Relato do orquestrador da sessão, sem reverificação pelo agente da captura:

- A Web adotou Microsoft Fluent UI Blazor 5.1.0; os pacotes ASP.NET da Web foram para 10.0.15.
- Shell com navegação lateral recolhível por papel e ramo, montada por `MenuNavegacao`: Cadastros e Administração vêm das roles do token; Manutenção depende do perfil de `acesso/me`.
- Seletor de ramo só de navegação, em memória, sem nenhuma requisição à API (DEC-SEG-010).
- Tema claro e escuro: `#006B47` como destaque e fundo interativo; `#009966` só como marca.
- Componentes de padrão: `FiltroRecolhivel`, `GradeDados`, `EstadoConteudo`, `Formatacao` (com `NumberFormatInfo` próprio, sem ICU `pt-BR`), `ConfirmacaoService` e `ResultadoService` (mostra os toasts).
- Cliente HTTP tipado: `ClienteApiBase`, `SubmissaoIdempotente` e `MapeadorProblemDetails`.
- Piloto Centros de trabalho e catálogo `docs/ui-componentes.md`.

Nota do curador (conferido por `git`, só leitura, na `main` em 2026-11-27): `Directory.Packages.props` fixa `Microsoft.FluentUI.AspNetCore.Components` 5.1.0 e `Microsoft.AspNetCore.Components.WebAssembly` 10.0.15.

## Fluent × nativo

- **Decisão (E01):** o Fluent entra como tema, tokens, serviços e controles de formulário. Navegação e contêineres são nativos, nos padrões WAI-ARIA, porque na 5.1.0 o `FluentNav` tira os links do Tab e o `FluentLayoutHamburger` não tem `aria-expanded`.
- Nota do curador (conferido por `git`, só leitura): a fronteira virou a **DEC-TEC-010**, decisão do usuário de 27/11/2026 em `docs/registro-decisoes.md` (commit `124ca74`): Fluent UI Blazor 5.1.0 mantido; o Fluent entra como tema, tokens, serviço de tema, toasts, diálogos e controles de formulário e ação; navegação e contêineres de padrão (`FiltroRecolhivel`, `GradeDados`, `EstadoConteudo`) são nativos, nos padrões WAI-ARIA, com os tokens do Fluent; controles nativos são exceção só onde o Fluent 5.1.0 falha em acessibilidade, com evidência no catálogo e reavaliação a cada versão 5.x. Alternativa descartada citada no registro: Fluent 4.14.5, em fim de vida.

## Armadilhas do Fluent UI Blazor 5.1.0 e da Web

- **`FluentTextInput`:** não liga ajuda e erro ao `input`, porque o shadow DOM barra o `aria-describedby`. A exceção é usar `InputText` nativo. (E01)
- **`fluent-button`:** expõe o papel por `ElementInternals`, que o Axe e o `GetByRole` do Playwright não leem. A prova é feita pela árvore de acessibilidade do Chromium. (E01)
- **Rolagem:** o `default-fuib.css` põe `overflow: hidden` no `body` e impede a rolagem. A correção é uma regra `html body` no `app.css`. (E01)
- **CSP:** o `lib.module.js` carrega `sortablejs` e `imask` do unpkg, e a CSP bloqueia os dois. `FluentSortableList` e máscaras ficam proibidos. (E01)
- **Overlay global do Fluent:** prendia o Tab e foi desligado. (E01)
- **Charset:** `ReadAsStringAsync` lança exceção com `charset` inválido; a leitura passou a ser em bytes e UTF-8. (E01)
- **Falso sucesso:** resposta 2xx que não desserializa vira falha, para que o `index.html` de fallback do SWA não vire sucesso. (E01)
- **`FluentSelect`:** com erro de validação, também não liga o erro ao campo. Entrou a exceção `InputSelect` nativo, como já ocorria com o `FluentTextInput`. (E02)
- **`FluentCheckbox`:** falha no Axe com `aria-prohibited-attr`, porque o papel vem por `ElementInternals`. Entrou a exceção `InputCheckbox` nativo. Já são três exceções nativas: `InputText`, `InputSelect` e `InputCheckbox`. (E03)
- **Título de diálogo:** o `Header.Title` dos diálogos do Fluent 5.1.0 renderiza HTML. O título passou a usar `TitleTemplate` codificado. (E04)
- **Nome do `alertdialog`:** o serviço de diálogo ignora os atributos das opções; o nome é dado por JS, com `setAttribute`. (E04)
- **Data e hora:** `FluentDatePicker` e `FluentTimePicker` não ligam o erro ao campo, e o `TimePicker` falhou no teclado. Datas e horas ficaram com controle nativo. (E04)
- **Axe e botão inativo:** o Axe não lê o `disabled` de `fluent-button` (`ElementInternals`) e acusa contraste no botão inativo. O WCAG isenta componente inativo. (E04)

## Padrões de página e formulário

Da UI E02 (2026-11-24, migração dos cadastros de estrutura), relato do orquestrador:

- Polos, Cidades, Contratadas e Áreas atendidas foram para o padrão da E01, cada uma com um cliente tipado: `PolosClient`, `CidadesClient`, `ContratadasClient`, `AreasAtendidasClient`. Não houve mudança de wire. Centros de trabalho já havia migrado como piloto na E01.
- **409 sem `errors`:** a página decide pelo status e pela operação, nunca pelo texto. Na criação de contratada, o 409 é de contrato duplicado e vai ao campo Contrato; na edição, é de versão desatualizada.
- **Filtro:** usa os critérios aplicados, não o que está digitado.
- **Respostas atrasadas:** Áreas atendidas descarta respostas atrasadas com um contador de consulta, o que também cobre a sequência A→B→A.
- **Nomes:** em Contratadas, o filtro de ramo passou a se chamar "Ramo da contratada", porque o nome antigo colidia com o seletor de ramo do cabeçalho.
- **Bloco somente leitura:** usa `dl`/`dt`/`dd` com os tokens do Fluent.
- **`Opcional`:** subiu para `ClienteApiBase`.
- Limite de 100 opções nas listas: anterior à etapa (motivo não detalhado no relato).

Da UI E03 (2026-11-26, migração dos recursos operacionais), relato do orquestrador:

- **Base comum de erro:** o auxiliar `ResultadoPagina` reúne o tratamento de erro que as cinco páginas anteriores repetiam.
- **Leitura estrita:** o `ClienteApiBase` lê respostas 2xx com `RespectNullableAnnotations` e `RespectRequiredConstructorParameters`: um JSON incompleto vira falha visível, sem exceção.
- **Cliente estrito e DTOs:** todo membro que a API pode mandar nulo precisa ser anulável no record da Web, ficar por último e ter `= null`. Um teste de contrato entre os DTOs da Application e os records da Web protege a regra. Na E06, `AcessoExternoDtos.ContratadaNome` é anulável.
- Membros e Veículos ganharam `MembrosClient`, `VeiculosClient` e `ContratadasClient.ListarOpcoesAtivasAsync`.
- Equipes passou de 665 para cerca de 320 linhas, com o componente `FormularioComposicaoEquipe` e a classe `SelecaoComposicaoEquipe`, testada diretamente.
- **Edição com contratada inativa:** a tela oferece as contratadas ativas com um aviso; quem decide o ramo é o backend.
- **Ação dependente de opções:** defeito real achado pelo testador de etapa: "Criar versão" continuava habilitado quando as opções falhavam e criava uma versão imutável com uma composição que a pessoa não via. Corrigido.

Da UI E04 (2026-11-27, migração de Serviços programados), relato do orquestrador:

- A página passou de 1.206 para cerca de 200 linhas. O `ServicosProgramadosClient` concentra todas as rotas. O inventário numerado de comportamento foi transformado em testes.
- Filtros e lista viraram componentes próprios; `FormularioProgramacao` e `ManobrasProgramadas` também, com classes de estado.
- **Idempotência:** a `Idempotency-Key` continua a mesma entre falha de rede, retentativa e reenvio confirmado.
- **Diálogos:** os dois diálogos passaram de `<dialog>` nativo para o serviço de diálogo do Fluent, com conteúdo próprio: o aviso de duplicidade D02 e a justificativa de não execução. A revisão final pediu a prova dos diálogos sob a CSP de produção, feita.
- **Corrida do Escape:** fechar o diálogo durante o envio, ou logo depois da resposta, perdia o resultado. A página passou a seguir o resultado do envio. O testador de etapa reproduziu o caso tardio de forma determinística.
- **Severidade `Info`:** criada para desfechos que não são sucesso nem erro.
- O catálogo prometia reaproveitamento por Obras além do que o código permite; a revisão final pediu a correção, feita.

Da UI E06 (2026-11-27, Boletim, Início e Acessos externos), relato do orquestrador:

- Acessos externos caiu de 1.057 para 175 linhas.
- **Carga atrasada:** defeito real achado pelo testador da etapa: uma carga atrasada sobrescrevia a mais nova. Corrigido (mesma família das respostas atrasadas de Áreas atendidas na E02).
- **Padrão da revisão de acesso:** o padrão hoje+30/+25 era sempre recusado pela API, que aceita no máximo 30 dias. O padrão passou a hoje+29/+24.

## Proveniência

- 2026-11-27 — [[2026-11-23 - BoletimDiario - fechamento da etapa E01 da frente UI - 255dc010]] (capture_id: 255dc010-b0bb-4451-8c30-0f0944bc5cbf): fundação da UI, decisão Fluent × nativo e armadilhas do Fluent 5.1.0; conferência por `git` do curador (versões e DEC-TEC-010).
- 2026-11-27 — [[2026-11-24 - BoletimDiario - fechamento da etapa E02 da frente UI - 86e4bb31]] (capture_id: 86e4bb31-eba0-4dcd-981e-86dc1dca05da): exceção `InputSelect`, clientes tipados dos cadastros e padrões de página e formulário.
- 2026-11-27 — [[2026-11-26 - BoletimDiario - fechamento da etapa E03 da frente UI - 55039965]] (capture_id: 55039965-fab3-44c3-a891-8ce4ae2ea78f): exceção `InputCheckbox`, `ResultadoPagina`, leitura estrita e regra de DTOs anuláveis, Equipes e o defeito do "Criar versão".
- 2026-11-27 — [[2026-11-27 - BoletimDiario - fechamento da etapa E04 da frente UI - c8b5e2e8]] (capture_id: c8b5e2e8-8a4d-4b00-a492-49786ed4d530): diálogos, pickers e Axe no Fluent 5.1.0, decomposição de Serviços programados, idempotência, corrida do Escape, severidade `Info`.
- 2026-11-27 — [[2026-11-27 - BoletimDiario - fechamento do lote da frente UI com E06 concluida - 55aaece9]] (capture_id: 55aaece9-1878-4796-b523-01c4ca5a0dcf): Acessos externos, carga atrasada e padrão da revisão de acesso (E06).
