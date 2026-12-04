---
type: capture
status: inbox
created: 2026-12-04
capture_id: 80011733-606d-485e-8818-76e72945497e
---

# BoletimDiario - fechamento da etapa E03 da frente Obras

## Conteúdo

**Fatos (sessão `/dev:etapa` não interativa, aberta por `rodar_lotes.sh`, 04/12/2026):**

- E03 (Ordem de serviço e saldo) de `docs/roadmap-ramos-4-obras.md` ficou `#concluida` e foi integrada na `main` (merge local `b9b7f09`; commits `42d6095` plano, `9600023` domínio/Application, `24af084` persistência/migration/API, `79c53d1` Web/ADR/docs, `cc9efb1` correção da revisão, `4ccd906` roadmap). Push fica com o usuário. A etapa tem **Revisão humana: sim** (fixa as invariantes de saldo e alocação), então o lote parou para revisão.
- Entregas: `OrdemServico`, `TipoOrdemServico` (+ rótulos), `SaldoOrdemServico` (fórmula única de saldo, status, Vencida, US efetiva), `UltimoSequencialOs` na nota, `obras.OrdensServico`, rotas `api/v1/obras/notas/{id}/ordens-servico` e `api/v1/obras/ordens-servico` (+ `tipos`, `cancelamento`), tela `/obras/notas/{id}/ordens-servico` aberta pela lista de notas, ADR 0005.
- Gate verde duas vezes (`79c53d1` e `cc9efb1`): Domain 332, Application 602, Arquitetura 24, Integração 1721, E2E 186; cobertura global 93,88%. Um `SqlServerMigrationUpgradeTests` falhou uma vez fora do gate por timeout de rede SQL e passou repetido (ambiente).
- Revisão `dev:revisor`: aprovada com notas. Importante corrigido (opções de contratada/responsável limitadas a 100 itens, agora todas as páginas). Menor, dívida no ADR 0005: após 409 da criação a Web renova a versão da nota e um terceiro "Salvar" pode duplicar a OS.

**Decisões do agente (handoff, para o usuário conferir):** criação de OS leva `versaoNota` em vez de `Idempotency-Key` (desvio do design §8, ADR 0005); número da OS não gravado; mudar US da OS troca a rowversion da nota (UPDATE guardado, padrão ADR 0003); OS só para Administrador/OperadorInterno nesta etapa; OS cancelada com saldo livre 0; vencimento igual a D não é Vencida; tela de OS fora do menu.

**Para a E04:** implementar o comprometimento real atrás de `IComprometimentoOrdensServico` (hoje "nada comprometido"), tocar a rowversion da OS e travar a cidade da nota com programação.

**Aprendizado de ambiente:** `dotnet ef migrations add` roda no container do SDK com `dotnet tool install --tool-path`, connection string fictícia e `AzureAd__TenantId/ClientId/Audience` (Audience igual ao ClientId) por variável de ambiente.
