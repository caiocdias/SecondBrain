---
type: knowledge
status: processed
created: 2026-11-27
projects:
  - "[[JarvisCAD]]"
sources:
  - "[[2026-11-15 - JarvisCAD - decisões de arquitetura da sessão de desenho (spec, ADRs 0001-0006 e roadmap Fase 1) - 60119076]]"
---
# JarvisCAD - Arquitetura e decisões

Decisões de arquitetura da sessão de desenho de 2026-11-15 (`claude --agent arquiteto`), com alternativas descartadas e quem decidiu. A fonte da verdade é o repositório: spec `docs/superpowers/specs/2026-11-15-jarvis-cad-design.md` (aprovada pelo usuário em 2026-11-15, após builder check) e `docs/adr/0001` a `0006`. Esta nota é o mapa delas no brain; leia-a antes de planejar etapa que toque uma dessas decisões, e a spec ou o ADR antes de mudar código.

## O que é o projeto (resumo do agente, a partir da spec §1-§3)

JarvisCAD (nos documentos, "Jarvis CAD") é uma bancada de CAD "holográfica" em realidade mista no Meta Quest 3, com o PC como cérebro. O usuário cria peças e montagens próprias, vê-as sobre a mesa real em passthrough, manipula com as mãos e edita por gesto + voz, com um agente de IA que só chama operações validadas do kernel.

Fatos declarados na spec:

- Projeto pessoal do Caio, sem prazo e sem meta comercial, "mas com padrão de robustez de produto". A veia de pesquisa (hipótese "voz + apontar" supera "só voz") é secundária.
- Hardware: PC com i7-12700KF, AMD RX 9070 XT (sem CUDA), 64 GB DDR4; Meta Quest 3 (sem rastreio ocular). Rede Wi-Fi local.
- O código será escrito pelo Claude Code a partir de roadmaps; o Caio sabe bastante Python, C# mediano, nada de Unity, AutoCAD acadêmico e profissional.

## Decisões do usuário na sessão

Rotuladas como "decisão do usuário" na spec e nos ADRs.

- **Decisão:** modelos nativos, criados dentro do Jarvis; sem importar STEP/SolidWorks para edição no v1 (não-meta; visualização futura; "edição paramétrica de modelo alheio nunca").
- **Decisão:** exportar STEP, STL (impressão 3D) e DXF 2D. Segundo o orquestrador que chamou o `brain-escriba`, DWG foi descartado em favor de DXF; a spec só registra DXF como formato escolhido (DXF v1 = projeção/seção de perfis).
- **Decisão:** um único vocabulário de operações exposto por WebSocket (headset) e MCP (agentes); o usuário não desenvolve IA, só integra componentes de prateleira (não-meta: "Desenvolver modelos de IA, STT ou TTS").
- **Decisão:** cliente no Quest em **Unity 6 + Meta XR SDK** (opção A). A recomendação inicial do arquiteto era Godot 4 + OpenXR Vendors (opção B); o usuário escolheu A depois que o arquiteto verificou o ferramental de agente de 2026: Unity CLI + pacote Pipeline, plugin oficial Unity para Claude Code, Meta VR CLI (`metavr`), Meta XR Operator e Unity MCP Extensions da Meta. WebXR (opção C) fica como contingência.
- **Decisão:** montagens com posições livres + restrições opcionais declaradas e resolvidas por `cq.Assembly.solve()` do CadQuery (SolveSpace descartado por GPL e representação a sincronizar).
- **Decisão:** voz no v1 = **push-to-talk por gesto + `whisper.cpp` local no PC** (backend Vulkan, porque a GPU é AMD). Sem wake word nem microfone contínuo no v1 (wake word fica como plugin futuro). Fallback: plugin de nuvem se o spike S4 reprovar a latência local, com a UI avisando que o áudio sai da LAN. Ditado no headset (Meta Voice SDK) descartado por depender da nuvem da Meta e dar menos controle do vocabulário técnico em pt-BR.
- **Decisão (premissas P1 e P2 confirmadas):** Windows 11 no PC (Linux não suportado no v1); comandos em português do Brasil e unidades em mm, com conversão sob pedido.
- **Decisão (registrada no roadmap, E11):** sugestão do usuário de Sonnet 5.5 como modelo padrão do agente para o dia a dia, mantida em configuração. É sugestão registrada como escolha dele (H4, E11), não decisão fechada.

Nota do curador: conferido em 2026-11-27 (só leitura) que nenhum arquivo de `docs/` menciona DWG; o descarte de DWG continua só no relato do orquestrador.

## Decisões do arquiteto após o builder check (resumo do agente)

A spec §12 registra uma revisão por construtor (soul `revisor-arquitetura`) com seis perguntas; cinco foram decididas pelo arquiteto e uma (STT/stream de áudio) pelo usuário:

1. Fronteira modelo × vista: `ViewState` (colocação, escala, explosão, corte, visibilidade, seleção) é separado do modelo, fora do journal, do undo e do git; mover uma instância dentro de uma montagem vira `set_transform` no kernel ao soltar.
2. Referencial único: tudo que chega ao kernel está no frame do modelo, em mm; o headset converte mundo → modelo.
3. Modelo de dados `Project { parts[], assemblies[], journal[] }`; undo = remover a última entrada do journal e truncar o `ops[]` do alvo, regenerando só esse alvo.
4. "confirmar"/"cancelar" são palavras de sistema do voice bridge e nunca chegam ao agente; com prévia pendente, o bridge chama `apply`/`cancel` direto no kernel. O agente nunca chama `apply`.
5. Uma sessão do Agent SDK por projeto aberto; cada fala é prefixada com a seleção atual e a prévia pendente, consultadas no kernel.

Nota do curador: na spec, essas respostas estão em §5 (`ViewState`), §5.1 princípios 6 e 7, §5.2 (modelo de dados), §5.4, §5.5 (palavras de sistema, turno e sessão do agente) e §5.6; a sexta (push-to-talk + `whisper.cpp` local) em §4.4 e §5.5.

## ADRs

Fato: títulos e decisões, parafraseados de `docs/adr/` pelo agente da captura.

| ADR | Decisão | Alternativas descartadas |
|---|---|---|
| 0001 | PC é o cérebro; Quest 3 é cliente fino (só renderiza glb, capta mãos/cabeça/áudio, mantém UI e poses locais; nunca guarda o modelo) | Tudo no headset; renderização por streaming (Quest Link/Air Link) |
| 0002 | CadQuery como kernel; registro ordenado de operações estruturadas (JSON) como fonte da verdade, reexecutado no CadQuery; script CadQuery é exportação; IDs topológicos semânticos com remapeamento marcado `degraded` | Script CadQuery como fonte; FreeCAD; build123d |
| 0003 | Cliente Unity 6 LTS + OpenXR + Meta XR Core SDK + Interaction SDK + MRUK + Depth API + glTFast, construído por código (cena de bootstrap única, Force Text, pacotes por `manifest.json`, build pelo Unity CLI, `metavr` para o Quest) | Godot 4 + OpenXR Vendors (recomendação inicial do arquiteto); WebXR (contingência) |
| 0004 | Um vocabulário de operações, dois operadores: esquema único gera WebSocket e MCP; kernel não distingue quem chamou; fluxo `preview → apply|cancel` | IA gera código CadQuery livre; dois conjuntos de ferramentas |
| 0005 | STT e TTS plugáveis no voice bridge; padrão v1 push-to-talk + `whisper.cpp` local; Claude Agent SDK como harness padrão, qualquer cliente MCP aceito | Áudio ao agente via MCP; `faster-whisper` (só CUDA); Meta Voice SDK; wake word no v1; loop próprio com a Messages API |
| 0006 | Montagens com posições livres + restrições opcionais (`Plane`, `Point`, `Axis`, `PointInPlane`, `PointOnLine`, `Fixed*`) resolvidas por `cq.Assembly.solve()`; restrições entram no registro de operações | Só posições; SolveSpace; OndselSolver |

Todos datados de 2026-11-15, estado "aceito".

Nota do curador: arquivos `docs/adr/0001-pc-cerebro-quest-cliente-fino.md`, `0002-cadquery-registro-de-operacoes.md`, `0003-unity-meta-xr-cliente-por-codigo.md`, `0004-um-vocabulario-dois-operadores.md`, `0005-stt-tts-plugaveis-agent-sdk.md`, `0006-montagens-restricoes-opcionais-cadquery.md`; conferido em 2026-11-27 que o cabeçalho de cada um diz "Data: 2026-11-15. Estado: aceito." O corpo dos ADRs não foi relido pelo curador.

## Riscos e spikes (fato, spec §8)

S1 solver com dezenas de peças; S2 pacotes Meta XR por `manifest.json`; S3 glb incremental com `face_id` no glTFast; S4 STT local na GPU AMD; S5 Meta XR Operator imaturo; S6 nomeação topológica após fillet/chanfro.

Em aberto. As decisões resultantes dos spikes vão para o repositório como ADR ou emenda à spec; em que etapa cada spike roda está em [[JarvisCAD - Estado por fase]].

## Limites

- Não verificado pelo agente da captura nem pelo curador: nenhuma afirmação técnica sobre ferramentas externas (Unity CLI, `metavr`, Meta XR Operator, `whisper.cpp` Vulkan); a nota reproduz o que os documentos do projeto afirmam. As URLs das evidências do arquiteto estão na spec §9 e não foram consultadas.
- Decisões específicas deste projeto; não foram promovidas a princípio geral.

## Proveniência

- 2026-11-27 — [[2026-11-15 - JarvisCAD - decisões de arquitetura da sessão de desenho (spec, ADRs 0001-0006 e roadmap Fase 1) - 60119076]] (capture_id: 60119076-9972-4f7f-b978-7cbd4e1ed2e2): resumo do projeto, decisões do usuário, decisões do builder check, tabela dos ADRs e riscos S1 a S6 (texto da captura preservado); conferência do curador no `eb150fb` (DWG, cabeçalhos dos ADRs, seções da spec).
