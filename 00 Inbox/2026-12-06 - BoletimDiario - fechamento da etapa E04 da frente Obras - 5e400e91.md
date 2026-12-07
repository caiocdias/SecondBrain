---
type: capture
status: inbox
created: 2026-12-06
capture_id: 5e400e91-c4dd-4d3a-b0b3-eeca5ab9c2a2
---

# BoletimDiario - fechamento da etapa E04 da frente Obras

## Conteúdo

**Fatos (sessão `/dev:etapa` não interativa, aberta por `rodar_lotes.sh`, 06/12/2026):**

- E04 (Origem na programação e programação de obra) de `docs/roadmap-ramos-4-obras.md` ficou `#concluida` e foi integrada na `main` (merge local `495614c`; commits `6180c0d` plano, `d2a73d3` domínio/Application/migration/API, `3aebea3` tela/ADR 0006/docs, `8ea4769` e `5819a9c` correções, `0317128` roadmap). Push fica com o usuário. **Revisão humana: sim** (contrato compartilhado entre ramos, concorrência de saldo, autorização por origem): o lote parou para revisão.
- Entregas: `Origem` (Manutencao/OrdemServicoObra, default no banco como backfill) e `OrdemServicoId` na programação, nota/ordem/centro anuláveis com CHECK por origem; programação de obra com P = D, saldo da OS calculado (`ComprometimentoOrdensServicoSql`) e serializado por UPDATE guardado na OS (H1 confirmada com teste SQL real, sem lock pessimista); aviso por OS e data; escopo do operador pelos pares (origem, contratada) das atribuições; rota `opcoes/ordens-servico`; tela "Programação de obra" no grupo Obras; cidade da nota fixa com OS programada; ADR 0006.
- Gate: o primeiro reprovou 2 E2E da etapa (shell com ramo Obra; contraste Axe de botão primário Fluent desabilitado); o segundo verde em `5819a9c` (Domain 348, Application 623, Integração 1747, E2E 187; cobertura global 93,91%).
- Revisão `dev:revisor`: aprovada com notas. Importante corrigido (justificativa de obra ficava 403 com evento falso). Dívida: corrida cidade da nota × criação de programação; operador só de Obra ainda não justifica (E05).

**Aprendizados:** testes existentes de escopo fixavam "programação só de Manutenção" e precisaram de `origem=Manutencao`; FluentButton primário desabilitado reprova contraste no Axe (esconder em vez de desabilitar); mensagem de erro do servidor que some no blur desloca o botão e o clique rápido do Playwright se perde; migration gerada no container precisa de connection string e AzureAd fictícios no host da API.

**Decisões do agente (handoff):** wire `origem`; tela de Manutenção sem `origem` mostra linha de obra pela OS; rota nova de OS programáveis; item "Programação de obra" no menu; nulos mantidos no lugar nos records da Web.
