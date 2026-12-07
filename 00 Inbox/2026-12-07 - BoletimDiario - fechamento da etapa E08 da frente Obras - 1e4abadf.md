---
type: capture
status: inbox
created: 2026-12-07
capture_id: 1e4abadf-2120-4504-ad90-358a64d462ea
---

# BoletimDiario - fechamento da etapa E08 da frente Obras

## Conteúdo

**Fatos (sessão `/dev:etapa` não interativa, aberta por `rodar_lotes.sh`, 07/12/2026):**

- A E08 (gate integrado de Obras e dos dois ramos) de `docs/roadmap-ramos-4-obras.md` está `#concluida` e foi integrada na `main` por merge local (`e60b864`). Commits: `8e89662` (plano), `e1993da` (upgrade), `1471e51` (E2E da frente), `270af55` (docs), `d7e5ca3` (correções da revisão), `fad8848` (roadmap). **Revisão humana: sim** — a etapa fecha as quatro frentes e pede ao usuário a decisão de ida a DEV. O push fica com o usuário.
- Entregas (só testes e docs, sem código de produção):
  - `SqlServerMigrationUpgradeTests.FrenteObras.cs`: da `20261203190957_…E02` até a atual, instantâneo genérico de todas as tabelas e colunas anteriores (rowversion incluída) igual depois; toda programação vira `Manutencao` sem OS. Precisou de `COLLATE Latin1_General_100_BIN2` no CONCAT (colações diferentes entre colunas).
  - `FrenteObrasPlaywrightTests.cs` (coleção própria): Administrador, OperadorInterno, operador só de Obra e operador de dois ramos no ciclo nota → OS → programação 10 → execução parcial 3 → carteira (saldo livre 7, `EmExecucao`) → BDOM (XLSX e PDF), com Axe; negação cruzada por menu, URL e API.
  - Especificação: §5.12 e RF-OBR-010 com "Estado atual"; diagrama da OS alinhado; `docs/modules/testes.md` com as armadilhas do instantâneo e dos E2E de frente.
- Gate verde duas vezes (`270af55` e `d7e5ca3`): Domain 363, Application 656, Integração 1791, E2E 196; cobertura global 94,06%. `checa_testes` limpo. Nenhuma falha de ambiente.
- `dev:revisor`: aprovado com notas; dois Importantes corrigidos (Definição global marcada no fechamento; páginas de Obras abertas pela URL pelo operador só de Manutenção mostram "Acesso negado.").

**Aprendizados:**
- A execução parcial na Web exige observação.
- O operador de dois ramos precisa escolher "Obra" no `select#seletor-ramo` para ver o grupo Obras; o "Boletim" de Manutenção some nesse ramo.
- As páginas `/obras/carteira` e `/obras/bdom` não bloqueiam pela rota (todas as roles); sem atribuição Obra, a API dá 403 e a tela mostra "Acesso negado." mais a falha das opções de filtro.
- A carteira mostra o nome cru do enum do status da OS ("EmExecucao").

**Dívida:** instantâneo do upgrade sem linhas em `ManobrasProgramadas`, `ManobrasExecutadas` e `AcessosNegados`; rótulo cru do status na carteira (E06), agora fixado pelo E2E.

## Contexto e origem

Repositório `C:\Users\Caio\Desktop\repos\BoletimDiario`, branch `roadmap/ramos-4-obras`. Handoff completo na seção E08 do roadmap.

## Por que registrar

Fechamento de etapa e do programa das quatro frentes (resta só a E09, bloqueada por PEN-FUN-022). O curador deve atualizar o Estado da frente Obras e a nota de Testes.

## Limitações

Os arquivos XLSX e PDF do BDOM foram conferidos só pelo nome e tamanho no E2E. As decisões do handoff ainda não foram confirmadas pelo usuário.
