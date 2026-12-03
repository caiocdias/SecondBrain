---
type: capture
status: archived
created: 2026-11-18
capture_id: af1936ea-7281-4cf4-b844-bc40f92f06dd
---
# ZenyHotelManager - atualização m6-operacao-fechamento fim do lote E18-E03

## Conteúdo capturado

Complemento das capturas irmãs pendentes do lote (E18 e E01 refeitas, E02 e E03): traz só o que o fechamento do lote acrescenta. Texto novo ou alterado por nota de tema afetada abaixo.

### Para a nota "ZenyHotelManager - Estado por marco" (subseção nova "M6 fim do lote E18–E03")

- **Merge:** o lote foi integrado na `main` local pelo merge `46dabea` ("merge: E18, E01, E02 e E03 (M6)"), seguido do commit `f992696` (decisões H19) por fast-forward.
- **Push:** a `main` está 69 commits à frente do `origin/main`. O push fica com o usuário.
- **Gate de fechamento** em `65cc1ca`: BUILD SUCCESSFUL, 4309 testes, 0 falhas.
- **Estado do M6:** E01, E02, E03, E10, E11 e E14 a E18 `#concluida`; E04 a E09, E12 e E13 `#pendente`.
- **E04 voltou a `#pendente` (H18).** O plano `docs/superpowers/plans/2026-11-18-m6-operacao-fechamento-e04.md` foi bloqueado na revisão de arquitetura (rodada 0, 1 Crítico e 8 Importantes) e não foi executado. A E04 não cabe no formato de até 3 fatias de cerca de 60 min. O `arquiteto` precisa dividi-la antes do próximo lote; sugestão: E04a (máquina de estados, ações online e conclusão) e E04b (comandos offline, conflito RN-22 e feed). A divisão muda o índice e as dependências do M6 (E05 e E06 dependem da E04).
- **Decisões do usuário (entrevista do fim do lote, opções recomendadas):**
  - H18 (conflito RN-22 e demais pontos da E04), detalhada na seção do Módulo housekeeping abaixo.
  - H19: confirma (a) a transição `ASSIGNED → PENDING` da E03 (D7, recolher tarefa sem passá-la a outra camareira); (b) a D6 da E02 (a governança não escuta os eventos de reserva: o plano do dia sai do avanço da data e a E03 recalcula a chegada); (c) a exceção à H16 na E03 (D11: colaborador inexistente dá `422 ASSIGNMENT_EMPLOYEE_NOT_SCHEDULED`, validação pela escala); (d) o early check-in (H17) fica com o `arquiteto`.
- **H17** (decisão do orquestrador sob autorização noturna do usuário, 2026-11-18, confirmada na H19): a prioridade de early check-in da RF-GOV-03 está adiada, porque o `reservations` não guarda pedido de early nem hora prevista de chegada. A E03 cumpre "chegadas e early vêm primeiro" só para as chegadas.
- **Pauta do `arquiteto`:**
  - dividir a E04;
  - registrar `ASSIGNED → PENDING` na SPEC §8.4;
  - alinhar a SPEC §8.3 e a ARCHITECTURE §6.1 à D6 da E02;
  - registrar a exceção D11 à H16;
  - definir a etapa do early check-in no `reservations` (H17);
  - as pendências transversais da E01 e da E18 já listadas nas capturas irmãs.
- **Ambiente da máquina:**
  - o `systemd-timesyncd` precisa ficar desligado no WSL;
  - houve uma queda de energia no meio da E03, e a parte em andamento foi refeita sem perda do que estava commitado.

### Para o hub "ZenyHotelManager" (Estado, Próximos passos e Perguntas abertas)

- **Estado:** substituir o trecho "M6 (18 etapas): E01, E10, E11 e E14 a E18 `#concluida`, demais `#pendente`; E18 e E01 só na branch do M6, sem merge na `main`" por: M6 (18 etapas): E01, E02, E03, E10, E11 e E14 a E18 `#concluida`; E04 a E09, E12 e E13 `#pendente`; o lote E18–E03 está na `main` local (merge `46dabea`, `main` 69 commits à frente do `origin/main`, push do usuário).
- **Próximos passos:** o `arquiteto` divide a E04 (E04a e E04b) e cumpre a pauta listada acima; depois, o `orquestrador` segue com a E04a e as demais. O push da `main` fica com o usuário.
- **Perguntas abertas:** acrescentar as decisões H17 a H19 à lista "sem confirmação do usuário": H17 está confirmada pela H19(d) quanto a ficar com o `arquiteto`; H15 e H16 foram decididas pelo usuário em 2026-11-17 (entrevista de abertura do lote). A etapa do early check-in no `reservations` segue em aberto.

### Para a nota "ZenyHotelManager - Módulo housekeeping" (decisões da H18 para a futura E04)

Decisão do usuário em 2026-11-18, pelas opções recomendadas. Valem para a E04 (a ser dividida) e para quem a planejar:

- **Conflito RN-22:** o comando offline de quem foi dona da tarefa e a perdeu (reatribuída, desatribuída ou cancelada) só é **registrado e sinalizado** (o que a camareira fez, inclusive as respostas do checklist), sem mudar a tarefa nem a UH; a governanta resolve. Um **histórico de posse** distingue esse caso do de quem nunca foi dona, que é recusado (`403` online, `REJECTED` no comando offline).
- **`notes` da tarefa avulsa:** fica **fora do feed** offline (RN-13, regra "nada de texto livre no feed").
- **UH já Limpa ou Inspecionada:** concluir a tarefa **não mexe na UH** (só tarefa e checklist).
- **Achados do plano tentado e bloqueado** (ponto de partida para o desenho da divisão; as decisões D1–D11 daquele plano não são decisões tomadas):
  - o conflito RN-22 contradiz o escopo `OWN` sem histórico de posse;
  - `markClean` só vale para UH Suja (a pré-chegada nunca conclui; tarefa de área não tem status de UH);
  - a recusa por DND numa UH vaga dá `422 ROOM_NOT_OCCUPIED`;
  - `OWN` em `housekeeping.tasks.read` vazaria a lista do dia, o plano e o tópico (exige `scopeFilter` e `owners`);
  - a `ChecklistsApi` não dá a versão publicada de um modelo, o checklist offline precisa do `versionId` do aparelho (precedente `checklists.start-execution`) e a execução pode ser concluída por fora;
  - acima da tolerância do relógio o comando é aplicado com `CLOCK_SKEW_EXCEEDED` (não rejeitado) e os instantes precisam de ordem (`max(at, última transição)`);
  - falta estratégia de trava (tarefa, execução, UH) com teste determinístico;
  - o nome da fonte offline deve ser `housekeeping-tasks` e os comandos `housekeeping.<verbo>-task`;
  - transição inválida é `409`, no padrão do projeto;
  - o aviso de conflito pede um tipo novo no `notifications`.
- **Da E03, para a E04 (já nas capturas irmãs):** a E04 reaproveita o tópico `housekeeping`; a transição `ASSIGNED → PENDING` e a exceção D11 estão confirmadas (H19).

## Contexto

Fim do lote E18, E01, E02 e E03 da execução do roadmap M6 (`orquestrador`), na branch `roadmap/m6-operacao-fechamento`, com a entrevista final do lote em 2026-11-18. Esta captura **complementa** as capturas irmãs pendentes e não repete o que elas já dizem:

- [[2026-11-17 - ZenyHotelManager - atualização m6-operacao-fechamento E18 (refação) - 6f1c16c9]] (`capture_id` 6f1c16c9-e829-439f-8fdd-15aec4417f56)
- [[2026-11-18 - ZenyHotelManager - atualização m6-operacao-fechamento E01 (refação) - 3bd9134b]] (`capture_id` 3bd9134b-ce47-42ae-b409-5e8e182f322b)
- [[2026-11-18 - ZenyHotelManager - atualização m6-operacao-fechamento E02 - f7e6203c]] (`capture_id` f7e6203c-7ba7-4e92-be3d-8a8344202972)
- [[2026-11-18 - ZenyHotelManager - atualização m6-operacao-fechamento E03 - 493d72a8]] (`capture_id` 493d72a8-ca6c-4287-87d7-34dd52154c9f)

Onde esta captura e as irmãs divergirem sobre o estado do M6 ou sobre E18 e E01 estarem só na branch, esta vale: o lote já está na `main` local.

## Origem

- Projeto ZenyHotelManager, `/home/caio/repos/ZenyHotelManager`, branch `roadmap/m6-operacao-fechamento`.
- Roadmap: `docs/roadmaps/roadmap-m6-operacao-fechamento.md` (hipóteses H15 a H19, seção "E04" com o parágrafo "Plano tentado em 2026-11-18", "Histórico de revisões").
- Commits: merge `46dabea`, `f992696` (H19), `65cc1ca` (fechamento do lote e H18).
- Plano tentado e bloqueado: `docs/superpowers/plans/2026-11-18-m6-operacao-fechamento-e04.md`.
- Fatos de fechamento (merge, push, gate, ambiente da máquina) vieram do pedido do orquestrador que despachou esta captura.

## Por que registrar

Para o curador integrar o estado real do M6 (E04 de volta a `#pendente`, lote já na `main`), as decisões do usuário (H18 e H19) e a pauta do `arquiteto`, e para a próxima sessão que planejar a E04 não repetir o plano bloqueado.

## Limitações e incertezas

- O texto das decisões vem do roadmap e do relato do orquestrador; não reexecutei o gate nem conferi o repositório além da leitura do roadmap.
- O número de commits à frente do `origin/main` (69) é o informado no pedido e muda com novos commits.
- O plano `2026-11-18-m6-operacao-fechamento-e04.md` não foi copiado para o vault: existe só no caminho acima do projeto.
- Os textos propostos para o hub são descrições de mudança; o curador decide a redação final.

## Possíveis conexões

- [[ZenyHotelManager]]
- [[ZenyHotelManager - Estado por marco]]
- [[ZenyHotelManager - Módulo housekeeping]]
- [[ZenyHotelManager - Sincronização offline]]
- [[Decidir pendências do usuário por entrevista com opção recomendada]]
