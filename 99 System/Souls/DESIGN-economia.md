# Souls — ciclo econômico (menos tokens por etapa)

Status: pedido pelo usuário em 2026-11-27 ("preciso de uma otimização no uso de tokens pois o limite de consumo tá subindo muito rápido. Aceito perder um pouco de qualidade [...] algumas etapas podem ser cortadas"). A forma abaixo foi escolhida pelo agente e pode ser revista pelo usuário. Ela altera o ciclo de [`DESIGN-enxuto.md`](DESIGN-enxuto.md) nos pontos da §3; o contrato em fatias, as travas, a verificação mecânica, o gate e a espera com prazo continuam valendo. A fonte da verdade são as souls em `agents/`.

## 1. O que a Medição 2 mostrou

Os dados estão em [`MEDICOES-desempenho.md`](MEDICOES-desempenho.md), Medição 2: 25 sessões do orquestrador entre 17 e 27/11, 62 etapas e 6,95 bilhões de tokens.

- **O ciclo enxuto não acelerou a etapa.** O relógio ficou em 3h02 por etapa, contra 3h10 antes e a meta de 2h35. Os gates caíram de 4,5 para 3,1 por etapa. As esperas longas subiram de 1 para 6. A saída por etapa caiu 42%.
- **O custo é contexto relido.** Leitura de cache responde por 97% dos tokens. Quem mais consome é o desenvolvedor (41,5%), seguido de perto pela sessão principal do orquestrador (40,7%). Essa sessão cresce sem compactar até 966 mil tokens e relê, em média, 430 mil por chamada.
- **Desperdício medido:**
  - 728 milhões de tokens (10,5%) em checagem repetida da saída de comandos, como `date; tail lint.out` a cada 2 s, chegando a 917 chamadas num só desenvolvedor;
  - revisão de plano com 2,44 rodadas em média, e 51 de 52 planos bloqueados ao menos uma vez;
  - revisão por fatia (178 milhões) que repete o que a revisão final vê.
- **Modelo:** 73% das chamadas foram em Opus. O `model: inherit` deixava a escolha ao orquestrador, despacho a despacho.

## 2. Objetivo

Cortar cerca de 40% dos tokens por etapa e uma parte do relógio (projeção, não medida), aceitando perder alguma qualidade. Continuam valendo:

- código revisado por agente independente antes da principal (uma vez, no fim);
- gate verde no HEAD que entra;
- integridade mecânica dos testes;
- nenhum Crítico aberto na principal.

## 3. Mudanças

| Mudança | Economia estimada | O que se perde |
|---|---|---|
| Uma etapa por sessão (limite 1 no prompt; trava de ~400 mil tokens se o prompt der mais) | ~1,6 bilhão em 6,95 (23%), pela simulação da Medição 2 | Reabrir sessão a cada etapa |
| Comandos em primeiro plano com `timeout` 600000 na ferramenta, sem `run_in_background` nem checagem da saída no meio | até 728 milhões (10%) | Nada |
| Sem revisão de fatia; só a revisão final | ~178 milhões e as rodadas de correção por fatia | Defeito pego mais tarde. Nas 24 tarefas medidas sem revisão por tarefa, a revisão do fim achou 0 Críticos |
| Revisão de plano numa rodada; só Crítico bloqueia, e o orquestrador corrige sem re-revisão. A revisão passa a ser exigida só quando a etapa cria ou contraria ADR, quebra contrato publicado, faz migração destrutiva, muda fronteira de módulo ou traz peça nova de runtime (acréscimo de API ou de tabela não exige mais) | boa parte dos 291 milhões e ~20 min por etapa | Plano com defeito de forma passa adiante |
| Testador de etapa só com `Riscos:` e teto de 20 min | parte dos 361 milhões | Menos ataque em etapa sem risco declarado |
| Uma rodada de correção no fim; re-revisão só depois de Crítico; Importante que sobra vira "Dívida" no handoff e não bloqueia | rodadas e re-revisões | Importante pode chegar à principal, registrado |
| Gate no máximo 2 vezes por etapa | 10 a 30 min por gate evitado | Nada |
| Modelos por papel: desenvolvedor e testador em sonnet, revisores em opus, brain-escriba em sonnet; opus no desenvolvedor só no redespacho de fatia que falhou | menos peso no limite semanal (Sonnet custa menos por token) | Fatia difícil pode precisar de um redespacho |
| Subagentes recebem `etapa.md` (só a seção da etapa), não o roadmap de 1.000 a 2.800 linhas; relatório final de até 15 linhas; leitura por trecho | parte dos 22,6% de `cat`/`sed` e dos 6,7% de relatórios no contexto do orquestrador | Nada |

## 4. Fica para depois

- Corrigir no `medir_sessao.py` três defeitos que a Medição 2 achou:
  - quebra com linha JSON inválida;
  - o padrão do gate não casa com `LOCALDOMAIN=" " ./gradlew build`;
  - não lê as pastas de sessão dos worktrees.
- Investigar as 6 esperas longas da Medição 2: duas de 2h38 e 2h39 em sessões principais rodando em Fable.
- Orquestrador em sonnet, se a Medição 3 mostrar que a sessão principal continua sendo o maior custo.

## 5. Critérios da Medição 3

| Critério | Medição 2 | Alvo |
|---|---|---|
| Tokens por etapa | 113 milhões (mediana 110) | ~65 milhões |
| Relógio por etapa | 3h02 | ~2h15 |
| Pico de contexto da sessão principal | 966 mil | abaixo de 450 mil |
| Tokens em checagem repetida | 10,5% | abaixo de 1% |
| Críticos na revisão final por etapa | não conferido | registrar; se a soma de Críticos pegos depois da principal passar de 1 em 10 etapas, volta a revisão por fatia nas etapas com `Riscos:` |

Reverter é um `git revert` do commit deste ciclo.

## 6. Mudança de 2026-11-28

**[usuário]** No mesmo dia, depois de testar Opus medium em todos os papéis, o usuário pediu Sonnet onde o Opus gasta mais sem ganho de qualidade. Ficou assim:

- desenvolvedor, testador e brain-escriba em Sonnet com effort `medium`, pelo frontmatter;
- desenvolvedor e testador em Opus com effort `high` nas etapas cujo `Riscos:` traz autenticação ou autorização, valor monetário, migração destrutiva ou concorrência, e no redespacho de fatia que falhou;
- revisores em Opus com o effort padrão (`high` nos settings).

## 7. Medição e ajuste da tarde de 2026-11-28

**[medido]** Custo por etapa, em unidades relativas de preço (tokens de cada sessão e subagente, com peso pelo preço de tabela de cada modelo):

| Etapa | Desenvolvedor | Custo |
|---|---|---|
| 8 etapas da noite (front e servidor) | Sonnet medium | 14 a 36, média 27 |
| servidor E18 (comum) | Sonnet medium | 34 |
| servidor E20 (migração, concorrência) | Opus high | 31 |
| front E18 (autenticação) | Opus high | 48 |
| front E17 (escrita de dados) | Opus high | 69 |

- Por fatia, o desenvolvedor custou de 13 a 16 em Opus high e de 2 a 7 em Sonnet medium.
- O critério da seção 6 mandou 3 das 4 etapas da tarde para o Opus.
- O orquestrador gastou de 80 a 130 rodadas por etapa (8 a 15 unidades). Dezenas delas foram só "Aguardo", acordadas por temporizadores de 20 min que continuavam armados depois da entrega ou que disparavam com o desenvolvedor ainda trabalhando: uma fatia leva de 20 a 40 min.

**[usuário]** Ajuste aprovado:

- Opus high só na fatia com `Fatia crítica: sim`, a que implementa regra de autenticação ou autorização ou cálculo de valor monetário. O testador de etapa vai em Opus high só quando o `Riscos:` traz um desses dois itens.
- Migração, escrita destrutiva de dados e concorrência ficam em Sonnet, cobertos pela revisão final em Opus.
- Espera: no máximo um temporizador armado, de 45 min para desenvolvedor e de 25 min para testador e revisora. O orquestrador para o temporizador com TaskStop quando a entrega chega. Notificação de temporizador já tratado não gera resposta com texto.

**[a medir]** Custo médio por etapa de volta para perto de 30, e menos de 60 rodadas do orquestrador por etapa.
