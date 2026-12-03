---
type: capture
status: inbox
created: 2026-12-03
capture_id: af8f2f3f-b7db-4fbb-ad03-a28718d2192e
---
# BoletimDiario - fechamento da etapa E01 da frente Manutenção

## Conteúdo capturado

Fatos da sessão (2026-12-03), executada pela skill `dev:etapa` numa sessão única, sem souls.

**Estado**
- E01 da frente Manutenção (cancelamento lógico de programação, DEC-FUN-065) `#concluida` na branch `roadmap/ramos-3-manutencao`, merge local na `main` em `2baedfd` (push fica com o usuário). Commits `a91890a` (plano), `7e6692b`, `40d8c84`, `3e3e5e3`, fechamento `df4f97a`.
- Próxima: E02 (reprogramação de saldo com proteções).

**Entrega**
- Status `Cancelada` com precedência; motivo obrigatório (até 500); operadores P >= D-1, Administrador qualquer P; 409 com execução ativa, duplo cancelamento ou versão; execução em cancelada 409 para todos os papéis.
- `POST api/v1/servicos-programados/{id}/cancelamento` ({motivoCancelamento, versao}), DTO aditivo `motivoCancelamento`; migration `20261203120000_AddCancelamentoProgramacaoManutencaoE01` (Down recusado com THROW 51065 se houver cancelada); a cancelada sai de abertas, não executadas, fila, elegíveis, aviso D02 e read model do boletim; auditoria `Cancelamento` com o motivo só como "alterado".
- Web: botão Cancelar (aberta; não executada só para o Administrador), `DialogoCancelamento`, filtro Cancelada.

**Gate verde em `3e3e5e3`**: Domain 215, Application 503, Arquitetura 24, Integração 1573, E2E 173 (E2E ~30 min); cobertura global 93,41% (Domain 95,97%, Application 92,89%). Revisão (dev:revisor): aprovado com notas, 0 Crítico, 0 Importante, 3 Menores em dívida (rota fora das matrizes de escopo/isolamento, caso "alheio cancelado" 403, rowversion da linha reenviada após 409 na Web).

**Decisões para o usuário (no handoff)**: cancelada fora do aviso D02; cancelamento sem Idempotency-Key (como a justificativa); migration na allowlist de `ResetDevDatabase.sql`; teste existente adaptado ("Cancelada" virou "Reaberta" como status inválido).

**Aprendizados de ambiente**
- O gate (30-45 min) não cabe no limite de 10 min por comando da skill `dev:etapa`; rodou em segundo plano com notificação, contrariando a regra da skill. Vale ajustar a skill para o gate deste projeto.
- Não há `dotnet-ef` no manifesto: snapshot e Designer da migration editados à mão (Designer = cópia do snapshot com `[Migration]`), conferidos pelos testes de model pendente.
- Python no Windows grava CRLF em modo texto; o repositório exige LF (`dotnet format` acusa ENDOFLINE). Gravar em modo binário.
- Toda migration nova precisa entrar na allowlist de `src/BoletimDiario.Jobs/ResetDevDatabase.sql` (o teste ResetDev falha sem isso).

## Contexto

Sessão de etapa de roadmap no repositório BoletimDiario, frente Manutenção, E01.

## Origem

- Projeto: BoletimDiario, branch `roadmap/ramos-3-manutencao`, handoff da E01 em `docs/roadmap-ramos-3-manutencao.md`.

## Por que registrar

Atualizar o Estado por frente (Manutenção iniciada, E01 concluída), as notas de testes e gate (allowlist do reset, migration à mão, CRLF) e a pergunta sobre o limite de 10 min da skill para o gate.
