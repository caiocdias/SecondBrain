---
type: project
created: 2026-11-27
aliases:
  - "Jarvis CAD"
sources:
  - "[[2026-11-15 - JarvisCAD - decisões de arquitetura da sessão de desenho (spec, ADRs 0001-0006 e roadmap Fase 1) - 60119076]]"
---
# JarvisCAD

## Objetivo

Bancada de CAD "holográfica" em realidade mista no Meta Quest 3, com o PC como cérebro: o usuário cria peças e montagens próprias, vê-as sobre a mesa real em passthrough, manipula com as mãos e edita por gesto + voz, com um agente de IA que só chama operações validadas do kernel. Projeto pessoal do Caio, sem prazo e sem meta comercial, "mas com padrão de robustez de produto". Servidor em Python com CadQuery; cliente em Unity 6 + Meta XR SDK; Windows 11, pt-BR e mm.

Repositório local: `C:\Users\Caio\Desktop\repos\JarvisCAD` (branch `main`). Docs: `docs/superpowers/specs/2026-11-15-jarvis-cad-design.md` (spec aprovada), `docs/adr/0001` a `0006` e `docs/roadmaps/roadmap-fase-1-fundacao.md`. O código é escrito pelo Claude Code a partir dos roadmaps: `arquiteto` desenha, `orquestrador` executa.

## Registro no brain

Hub criado em 2026-11-27 por decisão do usuário no processamento da Inbox, a partir da captura de arquitetura (que dizia não ser o registro do projeto). O nome do hub é o que o roadmap espera do hook: `BRAIN: carregado (JarvisCAD)`.

**Pendente:** o repositório não tem hook nem `CLAUDE.md` (só `docs/`; conferido por leitura em 2026-11-27). Até o registro pela `development-roadmap` numa sessão comum no repositório (hook `load-brain.py JarvisCAD` no `.claude/settings.json` e seção "Conhecimento do projeto no Second Brain" no `CLAUDE.md`), este hub não chega às sessões do repositório e as etapas não publicam captura de atualização.

## Estado

- Desenho concluído em 2026-11-15: spec aprovada pelo usuário após builder check, ADRs 0001 a 0006 aceitos, roadmap da Fase 1 com 12 etapas, todas `#pendente`. Tudo no commit `eb150fb` (único da `main`); sem código. Detalhes em [[JarvisCAD - Estado por fase]].
- Spikes S1 a S6 e hipóteses H1 a H6 em aberto.
- Git: execução na branch `roadmap/fase-1-fundacao` (ainda não criada), lotes de até 3 etapas, merge local na `main` no fim do lote; push é do usuário.

## Notas do projeto

Em `20 Knowledge/`. Leia a nota do tema antes de mexer no código dele.

- [[JarvisCAD - Arquitetura e decisões]]: decisões do usuário e do arquiteto, ADRs com alternativas descartadas, riscos S1 a S6. Antes de planejar etapa ou mudar uma decisão.
- [[JarvisCAD - Estado por fase]]: roadmaps, etapas, dependências, hipóteses e fechamentos. Antes de planejar ou retomar etapa.

## Atualização por capturas

Sessões no repositório são agentes externos e não editam estas notas. No fechamento de cada etapa que muda algo descrito no brain (inclusive o estado), o orquestrador manda o `brain-escriba` publicar em `00 Inbox/` a captura `JarvisCAD - atualização fase-1-fundacao Eyy`, com o texto novo ou alterado e a nota que ele substitui ou complementa (protocolo do roadmap). O curador integra nas notas de tema e neste Estado.

## Próximos passos

- Usuário: registrar o projeto no brain (acima); contas Unity e Meta, Horizon OS atualizado e Developer Mode no Quest antes da E07.
- `orquestrador`: primeiro lote da Fase 1 a partir da E01 (esqueleto do servidor, comandos oficiais, `README.md` e `CLAUDE.md` enxuto).

## Perguntas abertas

- DWG descartado em favor de DXF: só no relato do orquestrador; nenhum documento do repositório cita DWG.
- Sonnet 5.5 como modelo padrão do agente: sugestão do usuário registrada (H4, E11), não decisão fechada.
- Anotar na nota [[TCC]] a distinção abaixo: decisão do usuário.

## Conhecimento relacionado

- [[TCC]]: registra que o Caio "quer evitar a área de IA, que considera saturada". Esclarecimento do usuário (relatado pelo orquestrador da sessão de 2026-11-15): o JarvisCAD é projeto pessoal, não compete com o TCC, e ele não desenvolve IA, só integra; coerente com a não-meta da spec. Interpretação do agente da captura: sem contradição, pois a preferência do TCC é sobre área de pesquisa acadêmica.
- [[Souls - alma personalizada para cada agente de desenvolvimento]]: souls que desenham e executam o projeto (`arquiteto`, `revisor-arquitetura` no builder check, `orquestrador`, `brain-escriba`).

## Proveniência

- 2026-11-27 — [[2026-11-15 - JarvisCAD - decisões de arquitetura da sessão de desenho (spec, ADRs 0001-0006 e roadmap Fase 1) - 60119076]] (capture_id: 60119076-9972-4f7f-b978-7cbd4e1ed2e2): objetivo, repositório, estado inicial, fluxo por capturas, perguntas abertas e relação com o TCC; nota criada a pedido do usuário (decisão do lote de 2026-11-27). Ausência de hook e `CLAUDE.md` e o commit `eb150fb` por conferência do curador.
