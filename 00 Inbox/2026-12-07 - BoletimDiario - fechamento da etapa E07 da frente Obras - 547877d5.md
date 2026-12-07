---
type: capture
status: inbox
created: 2026-12-07
capture_id: 547877d5-382b-400e-aebd-ebaa6d4bf12b
---

# BoletimDiario - fechamento da etapa E07 da frente Obras

## Conteúdo

**Fatos (sessão `/dev:etapa` não interativa, aberta por `rodar_lotes.sh`, 07/12/2026):**

- A E07 (BDOM) de `docs/roadmap-ramos-4-obras.md` está `#concluida` e foi integrada na `main` por merge local (`65a87b1`). Commits: `7861858` (plano), `f0a4bf4` (BDOM), `e284b5f` (correção de E2E intermitente) e `d8fc937` (roadmap). Revisão humana: não. O push fica com o usuário.
- Entregas:
  - As cinco rotas de `api/v1/boletim` recebem `origem` (`Manutencao` ou `OrdemServicoObra`). Sem ela: 400 para Administrador, OperadorInterno e operador com os dois ramos; o operador com um ramo só usa esse ramo (RF-BOL-014). Ramo sem atribuição → 403 com evento antes da validação.
  - `EfConsultaBoletim` filtra o read model pela origem, com LEFT JOIN à OS, à nota de obra e ao responsável. Vencida pela regra do domínio, comprometimento em lote.
  - Contrato aditivo do detalhe: na obra, `numeroNota` = nota de obra, `numeroOrdem` = OS, `codigoCentroTrabalho` nulo e `obra` (tipo, cliente, responsável, vencimento, vencida).
  - XLSX e PDF do BDOM com as colunas da tela, título "BDOM" e arquivo `bdom-…`.
  - Tela "BDOM" (`/obras/bdom`) no grupo Obras, com o componente `OrigemBdom`; a tela de Manutenção envia `origem=Manutencao`.
  - Desenho no ADR 0009.
- Gates: o 1º reprovou só um E2E da frente Manutenção (Axe `color-contrast` no toast), reproduzido também na `main`. Causa: o `AxeAsync` desse teste esperava só as animações do documento, não as do shadow DOM do toast; passou a usar `EsperarAnimacoesComToasts`. O 2º teve um timeout de conexão SQL fora do diff. O 3º passou em `e284b5f` (Domain 363, Application 656, Integração 1790, E2E 190; cobertura global 94,08%). `checa_testes` limpo.
- `dev:revisor` aprovou com notas, só Menores (regressão de detalhes de Manutenção filtra uma data sem obra; teste do `OrigemBdom` decodifica HTML; opções de equipe da Manutenção mudaram sem teste próprio). Viraram dívida.

**Aprendizados:**
- A D12 exige data de execução igual à programada: não dá para montar via API um cenário com execução em data diferente da programada.
- `HtmlRenderer` emite `<br>` e não `<br />`; o helper `RenderizarAsync` dos testes aplica `HtmlDecode`.
- Tornar a origem obrigatória exigiu ajustar muitos testes de URL exata (API, Web, E2E) e os do operador só de Obra, que agora recebe o BDOM sem origem.
- O gate em `run_in_background` com notificação funcionou de novo.

**Decisões do agente (handoff, para o usuário confirmar):** contrato aditivo do detalhe; `opcoes` também exige origem; operador só de Obra sem origem recebe o BDOM; nomes de arquivo `bdom-…`/`bdom.{formato}`; item de menu "BDOM".

## Contexto e origem

Repositório `C:\Users\Caio\Desktop\repos\BoletimDiario`, branch `roadmap/ramos-4-obras`. Handoff completo na seção E07 do roadmap; ADR `docs/adr/0009-boletim-por-origem-e-bdom.md`.

## Por que registrar

Fechamento de etapa, para o curador atualizar o Estado da frente Obras e as notas de tema (Testes, Web, Identidade). Próxima etapa elegível: E08 (gate integrado dos dois ramos).

## Limitações

XLSX e PDF foram conferidos pelo conteúdo extraído nos testes, não abertos à mão. As decisões acima não foram confirmadas pelo usuário.
