---
type: capture
status: inbox
created: 2026-12-07
capture_id: 6e2cf9c0-fe43-4521-9933-9c07dd299ee1
---

# BoletimDiario - fechamento da etapa E06 da frente Obras

## Conteúdo

**Fatos (sessão `/dev:etapa` não interativa, aberta por `rodar_lotes.sh`, 06–07/12/2026):**

- A E06 (Carteira BMO) de `docs/roadmap-ramos-4-obras.md` está `#concluida` e foi integrada na `main` por merge local (`9c70fd0`). Commits: `d280d23` (plano), `6d34765` (domínio, Application, Infra e API), `4d90480` (tela, ADR 0008 e docs), `2b0b091` (testes da revisão e correção do 1º gate) e `dc3eb48` (roadmap). Revisão humana: não. O push fica com o usuário.
- Entregas:
  - `GET api/v1/obras/carteira` pagina notas, cada uma com as suas OS que passaram nos filtros, e tem também `/opcoes` e `/exportacoes/xlsx`, com os mesmos filtros e a mesma ordenação.
  - Os filtros de nota (número/cliente, cidade, fase, status) e de OS (contratada, responsável, tipo, Vencida, Prioritária) são traduzidos em SQL.
  - O saldo das OS sai do domínio numa chamada por página.
  - O status `Concluida` da nota vem da regra de domínio `StatusNotaObraRegra`.
  - A escrita XLSX foi extraída para `PlanilhaXlsx`, comum ao boletim.
  - A tela "Carteira BMO" (`/obras/carteira`) entrou no grupo Obras.
  - O desenho está no ADR 0008.
- Isolamento: policy `ConsultaCarteiraObras` para todos os papéis, com a regra no serviço.
  - O operador fica preso à contratada da sua atribuição Obra. Para ele, os totais e o status da nota vêm nulos e a aba "Notas" do XLSX não tem essas colunas.
  - `contratadaId` de outra contratada → 403 com evento. Sem atribuição Obra → 403 com evento. Filtro `status` → 400.
- Gates:
  - O 1º, em `4d90480`, reprovou só o teste novo de filtros, que dependia da ordem dos números de nota sorteados.
  - O 2º passou em `2b0b091` (Domain 363, Application 642, Integração 1776, E2E 189; cobertura global 94,04%).
  - `checa_testes` saiu limpo.
- `dev:revisor` aprovou com notas, sem Crítico.
  - Importante corrigido: os testes passaram a cobrir OS cancelada, NaoExecutada, execução excluída, nota só com OS canceladas e `status=canceladas`.
  - Menor, que virou dívida: as leituras da listagem não usam snapshot e a data de negócio é lida duas vezes.

**Aprendizados:**
- Concatenar colunas de texto de tabelas diferentes no SELECT do EF falhou no SQL Server com conflito de colação (`SQL_Latin1_General_CP1_CI_AS` × `Latin1_General_100_CI_AS`): o texto passou a ser montado em memória.
- Somar a subconsulta do executado dentro de outro agregado também não é aceito pelo SQL Server: a soma ficou direta sobre as execuções.
- O 500 da API não aparecia na saída do teste. Um teste temporário chamando a consulta direto revelou a exceção.
- Nesta sessão, o gate rodou com `run_in_background` e a notificação chegou normalmente.

**Decisões do agente (handoff, para o usuário confirmar):**
- O contrato pagina por nota.
- A nota só com OS canceladas fica `Aberta`.
- O status `Concluida` existe só na carteira; "Notas de obra" continua `Aberta`/`Cancelada`.
- O operador recebe 400 no filtro `status`.
- Policy nova para todos os papéis.
- `PlanilhaXlsx` é comum ao boletim e à carteira.
- Item de menu "Carteira BMO".

## Contexto e origem

Repositório `C:\Users\Caio\Desktop\repos\BoletimDiario`, branch `roadmap/ramos-4-obras`. Handoff completo na seção E06 do roadmap.

## Por que registrar

É o fechamento de etapa, para o curador atualizar o Estado da frente Obras e as notas de tema (Testes e Identidade). Próxima etapa elegível: E07 (BDOM).

## Limitações

O XLSX foi conferido célula a célula pelos testes, mas não foi aberto à mão no Excel. As decisões acima não foram confirmadas pelo usuário.
