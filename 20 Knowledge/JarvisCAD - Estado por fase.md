---
type: knowledge
status: processed
created: 2026-11-27
projects:
  - "[[JarvisCAD]]"
sources:
  - "[[2026-11-15 - JarvisCAD - decisões de arquitetura da sessão de desenho (spec, ADRs 0001-0006 e roadmap Fase 1) - 60119076]]"
---
# JarvisCAD - Estado por fase

Roadmaps do JarvisCAD, etapas, hipóteses e fechamentos. As capturas `JarvisCAD - atualização fase-1-fundacao Eyy` entram aqui (uma subseção por etapa fechada) e o resumo vai ao Estado do hub [[JarvisCAD]]. Leia antes de planejar ou retomar etapa.

## Fase 1 — fundação vertical

Fato, resumo do agente da captura: `docs/roadmaps/roadmap-fase-1-fundacao.md`, "fundação vertical (um furo de ponta a ponta)", 12 etapas, todas `#pendente`, branch de execução `roadmap/fase-1-fundacao`, executado com `claude --agent orquestrador` e o plugin superpowers, em lotes de até 3 etapas.

- Bloco A, servidor Python: E01 esqueleto e comandos oficiais; E02 kernel v0 (caixa, cilindro, furo por referência a arestas, quadro egocêntrico, prévia/undo, `project.json` + git, log JSONL); E03 spike nomeação topológica (S6) e solver (S1); E04 tesselação glb com mapa de faces + STEP/STL; E05 gateway WebSocket, `ViewState` e pareamento por token; E06 servidor MCP equivalente com teste de contrato WS ≡ MCP.
- Bloco B, cliente Unity 6 / Quest 3: E07 esqueleto por texto e build via CLI (spike S2); E08 cena holográfica (glb, manipulação de vista, seleção; spike S3).
- Bloco C, voz e agente: E09 voice bridge (spike S4); E10 push-to-talk, áudio e painel; E11 agent runner com Agent SDK.
- Bloco D: E12 cenário ponta a ponta no Quest 3 (caixa por voz → face pelo toque → furo por voz → prévia → confirmar → desfazer → STL).
- Fora da Fase 1: montagens (Fase 2), demais operações de geometria (Fase 3), inspeção e UI (Fase 4), DXF e script CadQuery, wake word, importação de STEP.
- Hipóteses H1-H6 (Python 3.12 + `uv` + `pytest` + `ruff`; pacotes Meta por `manifest.json`; `whisper.cpp` Vulkan na RX 9070 XT; Agent SDK Python com MCP stdio; glTFast com atributos customizados; convergência do solver com ~30 peças). Em aberto.

Nota do curador (conferência por `git` e leitura do roadmap no repositório, só leitura, em 2026-11-27):

- A spec, os seis ADRs e o roadmap entraram no primeiro commit da `main`, `eb150fb` "docs: design aprovado do Jarvis CAD, ADRs 0001-0006 e roadmap da Fase 1" (2026-11-15 22:56), depois da captura (publicada às 22:09, com o repositório ainda sem commits). É o único commit; a branch `roadmap/fase-1-fundacao` ainda não existe e o índice segue com as 12 etapas `#pendente`. Não há código: `server/` e `client/` são a criar.
- Dependências do índice: E02←E01, E03←E02, E04←E02, E05←E04, E06←E05, E07←E01, E08←E05+E07, E09←E06, E10←E08+E09, E11←E09, E12←E10+E11.
- O roadmap põe o Meta XR Operator (S5) como avaliação opcional na E07, sem bloquear.
- Pré-requisitos operacionais do usuário para a E07 (roadmap) e pendências operacionais da spec §13: contas Unity e Meta, Horizon OS atualizado, Developer Mode no Quest, registro do projeto no brain.
- E01 cria `README.md` e um `CLAUDE.md` enxuto com os comandos oficiais; a seção "Conhecimento do projeto no Second Brain" fica para o registro do projeto, fora do roadmap. Sem ela, o bloco "Second Brain" do protocolo não se aplica e as etapas não publicam captura de atualização (ver [[JarvisCAD]], Registro no brain).

## Proveniência

- 2026-11-27 — [[2026-11-15 - JarvisCAD - decisões de arquitetura da sessão de desenho (spec, ADRs 0001-0006 e roadmap Fase 1) - 60119076]] (capture_id: 60119076-9972-4f7f-b978-7cbd4e1ed2e2): roadmap da Fase 1 (blocos, etapas, fora de escopo, hipóteses H1-H6), texto da captura preservado; commit, dependências e pré-requisitos por conferência do curador.
