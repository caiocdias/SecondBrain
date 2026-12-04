---
type: capture
status: inbox
created: 2026-12-03
capture_id: 7c2e91a4-3b6d-4f0e-9a51-2d8e6c4b1f07
---
# BoletimDiario - fechamento da etapa E01 da frente Obras

## Conteúdo capturado

Fatos da sessão (2026-12-03), aberta por `rodar_lotes.sh` com `claude -p` e executada pela skill `dev:etapa`, sem usuário presente.

**Estado**
- E01 da frente Obras (Responsável CEMIG, DEC-FUN-056, RF-OBR-007) `#concluida` em `docs/roadmap-ramos-4-obras.md`; merge local na `main` em `233abfc` (push fica com o usuário). Commits `db1637f` (plano), `d0c2f24`, `8ed2ca2`, `978f0e5`, `6907c35`, `edbcc09`, fechamento `ee0e8f0`. Primeira etapa da frente Obras; próxima elegível: E02 (nota de obra).

**Entrega**
- Catálogo global `cadastros.ResponsaveisCemig`, API `api/v1/responsaveis-cemig` (policy `GestaoEstruturaOperacional`), tela "Responsáveis CEMIG" no grupo Cadastros (Administrador e OperadorInterno).
- Matrícula: espaços das pontas removidos, 1 a 20, sem controle, sem conversão; unicidade sem caixa por coluna `MatriculaNormalizada` (maiúsculas invariantes, BIN2). O 409 não ecoa a matrícula. Nome e matrícula fora da allowlist de auditoria (só "alterado").
- Migration `20261203230000_AddResponsaveisCemigObrasE01` escrita à mão (Designer = cópia do snapshot), `Down` recusado com dados, na allowlist do reset DEV.

**Gate**: o 1º ficou vermelho em 4 E2E fora do diff; o 2º, verde em `edbcc09` (Domain 250, Application 549, Arquitetura 24, Integração 1634, E2E 181; cobertura global 93,59%). Revisão `dev:revisor`: aprovado com notas, só um Menor (o CHECK do banco não amarra a normalizada à matrícula nem recusa `NCHAR(0)`), registrado como dívida.

**Aprendizado de teste (vale para as próximas etapas de Obras)**
- Com o item novo, o menu lateral do Administrador passou de 900 px e o documento passou a rolar 6 px. O Axe, medido logo depois de um toast, pegava o toast anterior no meio da animação de saída, que ocorre no shadow DOM do `fluent-toast-b` e não aparece em `document.getAnimations()`. Semitransparente, ele reprovava em `color-contrast`. Na branch, a falha se repetiu em 5 de 7 rodadas; na `main`, nenhuma em 8. Sem o item no menu, também nenhuma.
- Correção: esperar também as animações dos shadow roots dos toasts (`FrenteBasePlaywrightTests.EsperarAnimacoesComToasts`), sem mudar asserção; armadilha registrada em `docs/modules/testes.md`. Cada item de Obras no menu vai alongar o shell de novo.
- O gate (cerca de 40 min) de novo não coube no limite de 10 min por comando da `dev:etapa` e rodou em segundo plano com notificação.

## Origem

Repositório `C:\Users\Caio\Desktop\repos\BoletimDiario`, branch `roadmap/ramos-4-obras`, handoff da E01 em `docs/roadmap-ramos-4-obras.md`.

## Por que registrar

Atualizar o Estado por frente (Obras iniciada, E01 concluída), as notas de testes (Axe depois de toast no shadow DOM) e a Web (menu mais alto que o viewport).

## Limitações

Resumo do agente a partir da própria sessão. O usuário ainda não revisou as decisões (a) a (f) do handoff.
