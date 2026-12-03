---
type: capture
status: archived
created: 2026-11-15
capture_id: 60119076-9972-4f7f-b978-7cbd4e1ed2e2
---
# JarvisCAD — decisões de arquitetura da sessão de desenho (spec, ADRs 0001-0006 e roadmap Fase 1)

Captura publicada pelo `brain-escriba` a pedido do orquestrador, ao fim da sessão `claude --agent arquiteto` de 2026-11-15 no repositório local do projeto JarvisCAD. Registra as decisões de arquitetura tomadas na sessão e aponta os documentos do repositório que as sustentam. **Não é o registro do projeto no brain** (ver "Limitações e incertezas").

## Conteúdo capturado

### O que é o projeto (resumo do agente, a partir da spec §1-§3)

JarvisCAD (nos documentos, "Jarvis CAD") é uma bancada de CAD "holográfica" em realidade mista no Meta Quest 3, com o PC como cérebro. O usuário cria peças e montagens próprias, vê-as sobre a mesa real em passthrough, manipula com as mãos e edita por gesto + voz, com um agente de IA que só chama operações validadas do kernel.

Fatos declarados na spec:

- Projeto pessoal do Caio, sem prazo e sem meta comercial, "mas com padrão de robustez de produto". A veia de pesquisa (hipótese "voz + apontar" supera "só voz") é secundária.
- Hardware: PC com i7-12700KF, AMD RX 9070 XT (sem CUDA), 64 GB DDR4; Meta Quest 3 (sem rastreio ocular). Rede Wi-Fi local.
- O código será escrito pelo Claude Code a partir de roadmaps; o Caio sabe bastante Python, C# mediano, nada de Unity, AutoCAD acadêmico e profissional.

### Decisões do usuário na sessão (rotuladas como "decisão do usuário" na spec e nos ADRs)

- **Decisão:** modelos nativos, criados dentro do Jarvis; sem importar STEP/SolidWorks para edição no v1 (não-meta; visualização futura; "edição paramétrica de modelo alheio nunca").
- **Decisão:** exportar STEP, STL (impressão 3D) e DXF 2D. Segundo o orquestrador que me chamou, DWG foi descartado em favor de DXF; a spec só registra DXF como formato escolhido (DXF v1 = projeção/seção de perfis).
- **Decisão:** um único vocabulário de operações exposto por WebSocket (headset) e MCP (agentes); o usuário não desenvolve IA, só integra componentes de prateleira (não-meta: "Desenvolver modelos de IA, STT ou TTS").
- **Decisão:** cliente no Quest em **Unity 6 + Meta XR SDK** (opção A). A recomendação inicial do arquiteto era Godot 4 + OpenXR Vendors (opção B); o usuário escolheu A depois que o arquiteto verificou o ferramental de agente de 2026: Unity CLI + pacote Pipeline, plugin oficial Unity para Claude Code, Meta VR CLI (`metavr`), Meta XR Operator e Unity MCP Extensions da Meta. WebXR (opção C) fica como contingência.
- **Decisão:** montagens com posições livres + restrições opcionais declaradas e resolvidas por `cq.Assembly.solve()` do CadQuery (SolveSpace descartado por GPL e representação a sincronizar).
- **Decisão:** voz no v1 = **push-to-talk por gesto + `whisper.cpp` local no PC** (backend Vulkan, porque a GPU é AMD). Sem wake word nem microfone contínuo no v1 (wake word fica como plugin futuro). Fallback: plugin de nuvem se o spike S4 reprovar a latência local, com a UI avisando que o áudio sai da LAN. Ditado no headset (Meta Voice SDK) descartado por depender da nuvem da Meta e dar menos controle do vocabulário técnico em pt-BR.
- **Decisão (premissas P1 e P2 confirmadas):** Windows 11 no PC (Linux não suportado no v1); comandos em português do Brasil e unidades em mm, com conversão sob pedido.
- **Decisão (registrada no roadmap, E11):** sugestão do usuário de Sonnet 5.5 como modelo padrão do agente para o dia a dia, mantida em configuração.

### Decisões do arquiteto registradas na spec após o "builder check" (resumo do agente)

A spec §12 registra uma revisão por construtor (soul `revisor-arquitetura`) com seis perguntas; cinco foram decididas pelo arquiteto e uma (STT/stream de áudio) pelo usuário:

1. Fronteira modelo × vista: `ViewState` (colocação, escala, explosão, corte, visibilidade, seleção) é separado do modelo, fora do journal, do undo e do git; mover uma instância dentro de uma montagem vira `set_transform` no kernel ao soltar.
2. Referencial único: tudo que chega ao kernel está no frame do modelo, em mm; o headset converte mundo → modelo.
3. Modelo de dados `Project { parts[], assemblies[], journal[] }`; undo = remover a última entrada do journal e truncar o `ops[]` do alvo, regenerando só esse alvo.
4. "confirmar"/"cancelar" são palavras de sistema do voice bridge e nunca chegam ao agente; com prévia pendente, o bridge chama `apply`/`cancel` direto no kernel. O agente nunca chama `apply`.
5. Uma sessão do Agent SDK por projeto aberto; cada fala é prefixada com a seleção atual e a prévia pendente, consultadas no kernel.

### ADRs (fato: títulos e decisões, parafraseados de `docs/adr/`)

| ADR | Decisão | Alternativas descartadas |
|---|---|---|
| 0001 | PC é o cérebro; Quest 3 é cliente fino (só renderiza glb, capta mãos/cabeça/áudio, mantém UI e poses locais; nunca guarda o modelo) | Tudo no headset; renderização por streaming (Quest Link/Air Link) |
| 0002 | CadQuery como kernel; registro ordenado de operações estruturadas (JSON) como fonte da verdade, reexecutado no CadQuery; script CadQuery é exportação; IDs topológicos semânticos com remapeamento marcado `degraded` | Script CadQuery como fonte; FreeCAD; build123d |
| 0003 | Cliente Unity 6 LTS + OpenXR + Meta XR Core SDK + Interaction SDK + MRUK + Depth API + glTFast, construído por código (cena de bootstrap única, Force Text, pacotes por `manifest.json`, build pelo Unity CLI, `metavr` para o Quest) | Godot 4 + OpenXR Vendors (recomendação inicial do arquiteto); WebXR (contingência) |
| 0004 | Um vocabulário de operações, dois operadores: esquema único gera WebSocket e MCP; kernel não distingue quem chamou; fluxo `preview → apply|cancel` | IA gera código CadQuery livre; dois conjuntos de ferramentas |
| 0005 | STT e TTS plugáveis no voice bridge; padrão v1 push-to-talk + `whisper.cpp` local; Claude Agent SDK como harness padrão, qualquer cliente MCP aceito | Áudio ao agente via MCP; `faster-whisper` (só CUDA); Meta Voice SDK; wake word no v1; loop próprio com a Messages API |
| 0006 | Montagens com posições livres + restrições opcionais (`Plane`, `Point`, `Axis`, `PointInPlane`, `PointOnLine`, `Fixed*`) resolvidas por `cq.Assembly.solve()`; restrições entram no registro de operações | Só posições; SolveSpace; OndselSolver |

Todos datados de 2026-11-15, estado "aceito".

### Roadmap da Fase 1 (fato, resumo do agente)

`docs/roadmaps/roadmap-fase-1-fundacao.md`, "fundação vertical (um furo de ponta a ponta)", 12 etapas, todas `#pendente`, branch de execução `roadmap/fase-1-fundacao`, executado com `claude --agent orquestrador` e o plugin superpowers, em lotes de até 3 etapas.

- Bloco A, servidor Python: E01 esqueleto e comandos oficiais; E02 kernel v0 (caixa, cilindro, furo por referência a arestas, quadro egocêntrico, prévia/undo, `project.json` + git, log JSONL); E03 spike nomeação topológica (S6) e solver (S1); E04 tesselação glb com mapa de faces + STEP/STL; E05 gateway WebSocket, `ViewState` e pareamento por token; E06 servidor MCP equivalente com teste de contrato WS ≡ MCP.
- Bloco B, cliente Unity 6 / Quest 3: E07 esqueleto por texto e build via CLI (spike S2); E08 cena holográfica (glb, manipulação de vista, seleção; spike S3).
- Bloco C, voz e agente: E09 voice bridge (spike S4); E10 push-to-talk, áudio e painel; E11 agent runner com Agent SDK.
- Bloco D: E12 cenário ponta a ponta no Quest 3 (caixa por voz → face pelo toque → furo por voz → prévia → confirmar → desfazer → STL).
- Fora da Fase 1: montagens (Fase 2), demais operações de geometria (Fase 3), inspeção e UI (Fase 4), DXF e script CadQuery, wake word, importação de STEP.
- Hipóteses H1-H6 (Python 3.12 + `uv` + `pytest` + `ruff`; pacotes Meta por `manifest.json`; `whisper.cpp` Vulkan na RX 9070 XT; Agent SDK Python com MCP stdio; glTFast com atributos customizados; convergência do solver com ~30 peças).

### Riscos e spikes (fato, spec §8)

S1 solver com dezenas de peças; S2 pacotes Meta XR por `manifest.json`; S3 glb incremental com `face_id` no glTFast; S4 STT local na GPU AMD; S5 Meta XR Operator imaturo; S6 nomeação topológica após fillet/chanfro.

### Relação com o TCC (cruzamento com o brain)

- **Fato do brain:** a nota de projeto `TCC` registra, como relato da sessão de 2026-11-04, que o Caio "quer evitar a área de IA, que considera saturada" (seção "Preferências de pesquisa do Caio").
- **Esclarecimento do usuário nesta sessão (relatado pelo orquestrador que me chamou):** JarvisCAD é projeto pessoal, não compete com o TCC, e ele não desenvolve IA, só integra. Isso é coerente com a não-meta da spec ("Desenvolver modelos de IA, STT ou TTS: só integrar componentes de prateleira").
- **Interpretação do agente:** não há contradição com a nota do TCC; a preferência registrada ali é sobre área de pesquisa acadêmica, e o JarvisCAD usa IA como componente integrado. Cabe ao curador decidir se vale anotar essa distinção na nota de projeto do Caio.

## Contexto

Sessão de brainstorming e desenho de 2026-11-15 com o Caio, rodada como `claude --agent arquiteto` na raiz do repositório. A spec passou por um "builder check" (soul `revisor-arquitetura`) antes da aprovação; o usuário aprovou a spec em 2026-11-15. Na mesma sessão foram escritos os ADRs 0001-0006 e o roadmap da Fase 1. O repositório estava sem commits no momento; o usuário fará o commit.

## Origem

- Projeto: JarvisCAD. Repositório local `C:\Users\Caio\Desktop\repos\JarvisCAD`, branch `main`, sem commits na data da sessão (apenas `docs/` não rastreado, segundo o `git status` do início da sessão que me chamou).
- Spec aprovada: `docs/superpowers/specs/2026-11-15-jarvis-cad-design.md` (lida integralmente em 2026-11-15).
- ADRs: `docs/adr/0001-pc-cerebro-quest-cliente-fino.md`, `0002-cadquery-registro-de-operacoes.md`, `0003-unity-meta-xr-cliente-por-codigo.md`, `0004-um-vocabulario-dois-operadores.md`, `0005-stt-tts-plugaveis-agent-sdk.md`, `0006-montagens-restricoes-opcionais-cadquery.md` (lidos integralmente).
- Roadmap: `docs/roadmaps/roadmap-fase-1-fundacao.md` (lido integralmente).
- Decisões do usuário e esclarecimento sobre o TCC: relatados pelo orquestrador que despachou esta captura; os que constam na spec/ADRs foram conferidos lá (todos, exceto o descarte explícito de DWG, que não aparece nos documentos).
- As URLs das evidências consultadas pelo arquiteto estão na spec §9; não foram consultadas por mim e não são reproduzidas aqui.

## Por que registrar

Preservar, fora do repositório, o conjunto de decisões de arquitetura e seus motivos (inclusive alternativas descartadas e a mudança de Godot para Unity após verificação do ferramental), para que a futura nota de projeto `JarvisCAD` e as capturas de atualização de cada etapa do roadmap (`JarvisCAD - atualização fase-1-fundacao Eyy`) tenham uma base rastreável. Também registra o cruzamento com a nota `TCC`.

## Limitações e incertezas

- O projeto **ainda não está registrado no brain**: não existe nota de projeto, hub nem hook. O registro será feito pelo usuário numa sessão comum com `/development-roadmap`. Esta captura não substitui esse registro.
- Dependência de caminhos locais: os documentos citados existem só no repositório `C:\Users\Caio\Desktop\repos\JarvisCAD` e não foram copiados como anexos (são longos e permanecerão versionados no projeto). Sem commit na data, não há hash para citar.
- "DWG descartado em favor de DXF" vem apenas do relato do orquestrador; a spec e os ADRs não mencionam DWG.
- A identificação do modelo "Sonnet 5.5" é uma sugestão do usuário registrada no roadmap (H4, E11), não uma decisão fechada.
- As hipóteses H1-H6 e os spikes S1-S6 estão em aberto; as decisões resultantes serão registradas no repositório como ADR ou emenda à spec, não nesta captura.
- Não verifiquei nenhuma afirmação técnica sobre ferramentas externas (Unity CLI, `metavr`, Meta XR Operator, `whisper.cpp` Vulkan); reproduzo o que os documentos do projeto afirmam.

## Possíveis conexões

- [[TCC]] — nota de projeto existente com a preferência do Caio por evitar IA como área de pesquisa; ver o cruzamento acima.
- Destino sugerido ao curador: nota de projeto `JarvisCAD` em `10 Projects/` (ainda não existe), com esta captura como proveniência das decisões de arquitetura.
- Temas sem nota no vault (texto simples): CAD paramétrico e nomeação topológica; CadQuery/OpenCASCADE; realidade mista no Meta Quest 3; desenvolvimento Unity dirigido por código e por agente; MCP como porta única de operações para agentes; STT local com whisper.cpp em GPU AMD; fluxo de roadmap com souls do Second Brain.
