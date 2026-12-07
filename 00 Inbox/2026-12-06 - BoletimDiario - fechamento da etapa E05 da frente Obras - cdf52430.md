---
type: capture
status: inbox
created: 2026-12-06
capture_id: cdf52430-8af3-4a3e-8c73-075e1ebfdb1b
---

# BoletimDiario - fechamento da etapa E05 da frente Obras

## Conteúdo

**Fatos (sessão `/dev:etapa` não interativa, aberta por `rodar_lotes.sh`, 06/12/2026):**

- A E05 (Execução de obra) de `docs/roadmap-ramos-4-obras.md` ficou `#concluida` e foi integrada na `main` (merge local `55e0f82`; commits `9671268` plano, `ca6d252` núcleo, `028ea19`/`0f69903` pendente da nota e integração, `66b722d` tela/ADR 0007/docs, `b239ead` correções do gate, `ac6687b` correções da revisão, `c6ea98b` roadmap). Revisão humana: não. O push fica com o usuário.
- Entregas: as regras de saldo da execução de obra ficam no domínio (`SaldoOrdemServico.ExigirSaldoParaExecucao`/`ExigirSaldoParaExclusao` e a regra única `Comprometimento`). São conferidas na Application e de novo dentro da transação, depois do `UPDATE` na OS (ADR 0007). A execução, as elegíveis e as pendentes têm escopo pela atribuição do ramo da origem, e a sondagem 403×404 passou a usar também a origem. A `usPendente` e o % da nota descontam o executado. A tela "Execução de obra" (`/obras/executados`) entrou no grupo Obras.
- Gate: o 1º reprovou 2 E2E da etapa (com a navegação mobile aberta, o item novo empurrou o título para fora da tela; corrigido fechando a nav ao navegar). O 2º passou em `ac6687b` (Domain 356, Application 631, Integração 1753, E2E 188; cobertura global 93,98%).
- `dev:revisor`: aprovado com notas, sem Crítico. Importante corrigido: a reconferência na transação ganhou prova determinística. Dívidas: status `Concluida` derivado da nota (passa para a E06); data de negócio da regra × da transação na virada do dia; a página de obra duplica a lógica da de Manutenção.

**Aprendizados:** nesta sessão `claude -p`, o processo de `run_in_background` morre ao fim do turno, mas o container do gate continua. O gate foi acompanhado em primeiro plano com `timeout 585 docker logs -f <id>` em blocos. O `FocusOnNavigate` foca o h1 sem rolar a página. Para não estourar o limite de 2 gates, a revisão foi feita entre o 1º gate vermelho e o 2º.

**Decisões do agente (handoff):** as listagens de execução, elegíveis e pendentes sem `origem` continuam só de Manutenção; a sondagem passou a considerar a origem; o registro de qualquer execução de obra troca a versão da OS; a nav mobile fecha ao navegar; entrou o item de menu "Execução de obra".
