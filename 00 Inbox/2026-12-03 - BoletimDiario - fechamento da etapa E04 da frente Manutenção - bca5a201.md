---
type: capture
status: inbox
created: 2026-12-03
capture_id: bca5a201-21f5-43c1-9ed4-6b7173a2554a
---
# BoletimDiario - fechamento da etapa E04 da frente Manutenção

## Conteúdo capturado

Fatos da sessão (2026-12-03). A sessão foi aberta por `rodar_lotes.sh` com `claude -p` e executada pela skill `dev:etapa`, sem usuário presente.

**Estado**
- E04 da frente Manutenção (gate integrado da frente) está `#concluida` em `docs/roadmap-ramos-3-manutencao.md`. O merge local na `main` é `3358c69` e o push fica com o usuário. Commits: `cf28f47` (plano), `40edcf5`, `35b4918`, `a62f1de`, `1641fb7`, `01edb69` e `390197a` (fechamento).
- Com isso, a frente Manutenção está toda concluída (E01 a E04). A etapa tem "Revisão humana: sim", então o lote para aqui para o usuário revisar antes da frente Obras.

**Entrega**
- E2E `tests/BoletimDiario.E2ETests/FrenteManutencaoPlaywrightTests.cs`, numa coleção própria. Roda com Administrador, OperadorInterno, OperadorContratada e o operador de duas atribuições, e cobre:
  - cancelamento com motivo;
  - reprogramação parcial e de `NaoExecutada`;
  - proteções da origem na tela e na API da sessão, além dos elegíveis;
  - filtro `Cancelada` no boletim;
  - ligação nos dois sentidos;
  - XLSX lido do zip e PDF;
  - Axe.
- Teste de upgrade de banco a partir da última migration anterior à frente: programações e execuções preservadas campo a campo, sem nenhuma cancelada ou reprogramada.
- O gate achou dois defeitos de interface, corrigidos com teste:
  - a grade de programações oferecia "Cancelar" ao Administrador numa `NaoExecutada` já reprogramada (a API respondia 409);
  - o `podeExcluir` da execução ignorava a reprogramação ativa. Agora ele também a considera, a consulta inclui `Reprogramacoes` e a explicação passou a "Exclusão permitida só para programações de ontem ou hoje, sem reprogramação ativa.".

**Gate verde em `01edb69`**: Domain 228, Application 524, Arquitetura 24, Integração 1602 e E2E 178 (o E2E levou ~24 min). Cobertura global de 93,59% (Domain 96,08%, Application 93,45%). `checa_testes`: limpo.

**Revisão** (`dev:revisor`): aprovado com notas e sem Crítico. Foram corrigidos 1 Importante (especificação RF-SEX-013 e `arquitetura-proposta.md` com texto antigo sobre o `podeExcluir`) e 2 Menores. Fica como dívida: "Reprogramar saldo" ainda aparece na lista de execuções para a origem já reprogramada, e a correção pede um campo aditivo no DTO de execução.

**Aprendizados de ambiente**
- O gate de novo não coube no limite de 10 min por comando da `dev:etapa` e rodou em segundo plano. A primeira execução foi interrompida antes das correções da revisão. Ao parar a tarefa, o container do SDK (`docker run --rm` do `gate-linux.sh`) continuou rodando e precisou de `docker stop` manual.
- O Python no Windows gravou CRLF de novo (`open(...)` em modo texto). Com `newline=''`, o CRLF da cópia de trabalho é preservado e uma busca com `\n` falha. Normalizar com `sed -i 's/\r$//'` antes de editar.
- `CONCAT` de colunas de texto livre com colunas BIN2 no SQL Server dá conflito de collation. Use `COLLATE Latin1_General_100_BIN2` nas colunas `nvarchar` livres.

## Origem

Repositório `C:\Users\Caio\Desktop\repos\BoletimDiario`, branch `roadmap/ramos-3-manutencao`, handoff da E04 em `docs/roadmap-ramos-3-manutencao.md`.

## Por que registrar

Fecha a frente Manutenção e libera a frente Obras depois da revisão humana. Também registra os defeitos de interface achados só pelo E2E integrado e as armadilhas de ambiente.

## Limitações

Resumo do agente a partir da própria sessão. O usuário ainda não revisou a frente nem as decisões (a) a (d) do handoff.
