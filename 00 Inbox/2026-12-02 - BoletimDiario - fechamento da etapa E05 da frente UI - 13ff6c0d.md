---
type: capture
status: inbox
created: 2026-12-02
capture_id: 13ff6c0d-e0e6-409f-a7f4-3dd7937d1ab3
projects:
  - "[[BoletimDiario]]"
---
# BoletimDiario - fechamento da etapa E05 da frente UI

## Conteúdo capturado

Fatos de 2026-12-02, 7ª execução da E05, sessão não interativa.

### Resultado (fato)

- E05 da frente UI (Migrar Serviços executados) `#concluida` na trilha `roadmap/ramos-2-ui`; commits `cd63338..5d5ef1e` mais `690472d` (roadmap).
- A página caiu de 1.135 para 246 linhas. Componentes criados: `ProgramacoesElegiveis`, `RegistroExecucao`/`ExecucaoFormulario`, `FormularioExecucao`, `DadosProgramacaoExecucao`, `ExclusaoExecucao` (com `ConfirmacaoService`) e extensões de `EdicaoManobras`/`ManobrasProgramadas`, registrados em `docs/ui-componentes.md`.

### Revisão final (opus)

- Veredito inicial: With fixes. C1: catálogo sem os componentes. I1: janela do papel sem o dia D. I2: Axe com formulário só no tema claro. I3: foco caía no body após a carga das equipes, corrigido na produção devolvendo o foco ao select.
- Correção `256ba01`/`5d5ef1e`; re-revisão escopada: Approved, 0 Crítico/Importante, 8 Menores levados à Dívida.

### Gate

- Em `5d5ef1e`: VERDE (Integração 1545, E2E 164, cobertura global 93,27%).
- A 1ª rodada do gate caiu por SQL inacessível (202 `SqlException` em testes de API fora do diff); rodar de novo uma vez resolveu.

### Decisões tomadas (revisáveis)

- Decisão: `Idempotency-Key` reiniciada quando a programação escolhida muda em relação à última tentativa enviada (antes não mudava).
- Decisão: 201 sem corpo = sucesso, pela regra do `ClienteApiBase`.
- Decisão: commit `wip:` mantido, sem reescrever histórico.

### Dívida registrada

- Typeahead do select de programação inutilizado (a trava `disabled` durante a carga das equipes engole as teclas).
- Foco devolvido ao select pode roubar foco de quem deu Tab.
- E2E "Escape depois da resposta" faltando.
- Limpeza em `try/finally` no teste da janela do papel.
- Teto de 15 Tabs em `TabAteAsync`.
- `FiltrosWebPlaywrightTests.E07_…` vazio (para a E07).

### Ambiente

- A 4ª e 5ª execuções pararam porque o hook `soul_guard.py` falhava (`python3` alias WindowsApps sem conversão de caminho MSYS); na 6ª voltou a funcionar sem mudança registrada.

### Divisão de papéis que funcionou

- Desenvolvedor escreve código e testes novos; testador adapta testes existentes; autorização do usuário no prompt da execução evita a negação do classificador.

### Próximo

- E07 (remover legado visual e fechar o gate da UI; Revisão humana: sim).
- Integração na `main` por merge local no fim desta sessão; o resultado do merge não está nesta captura.

## Contexto

Fechamento da E05 após execuções anteriores bloqueadas (ver [[2026-11-27 - BoletimDiario - bloqueio da etapa E05 da frente UI - 941e8de7]]). Esta captura vale sobre o "Estado" do hub, que ainda descreve a E05 como bloqueada/em andamento.

## Origem

Projeto BoletimDiario, trilha `roadmap/ramos-2-ui`, commits `cd63338..5d5ef1e` e `690472d`; relato do orquestrador da etapa em 2026-12-02. Detalhes técnicos em `docs/ui-componentes.md` do repositório.

## Por que registrar

Atualizar o Estado por frente, o padrão da Web e o histórico de gate e ambiente antes da E07.

## Limitações e incertezas

- Contagens e resultados do gate vêm do relato da sessão; não foram reverificados na captura.
- Resultado do merge local na `main` ausente.
- Causa do retorno do `soul_guard.py` na 6ª execução desconhecida.

## Possíveis conexões

- [[BoletimDiario]]
- [[BoletimDiario - Estado por frente]]
- [[BoletimDiario - Web Blazor e Fluent UI]]
- [[BoletimDiario - Testes, gate e ambiente]]
