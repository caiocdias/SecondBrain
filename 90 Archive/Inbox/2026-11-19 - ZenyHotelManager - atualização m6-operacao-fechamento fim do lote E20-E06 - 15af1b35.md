---
type: capture
status: archived
created: 2026-11-19
capture_id: 15af1b35-b0ff-42ad-afc6-fd2f5deb26ba
---
# ZenyHotelManager - atualização m6-operacao-fechamento fim do lote E20-E06

## Conteúdo capturado

Complemento das capturas por etapa já publicadas do lote (E20, E21, E04, E19, E05 e E06, todas de 2026-11-19): traz só o que o fechamento do lote acrescenta. **Substitui o estado do M6** na nota "ZenyHotelManager - Estado por marco" e no Estado e nos Próximos passos do hub "ZenyHotelManager". Texto novo ou alterado por nota afetada abaixo.

### Para a nota "ZenyHotelManager - Estado por marco" (subseção nova "M6 fim do lote E20–E06"; substitui o estado do M6)

- **Lote:** 2026-11-19, branch `roadmap/m6-operacao-fechamento`, integrado na `main` por merge local `9dd7012` ("merge: E20, E21, E04, E19, E05 e E06 (M6)").
- **Push:** pendente, fica com o usuário (`git push origin main`).
- **Gate final** `./gradlew build` em `604579a`: 4598 testes, 0 falhas; `osv-scanner` com 0 Critical e 0 High.
- **Etapas concluídas no lote:** E20 (entrada estrita), E21 (409 `CONCURRENT_UPDATE` e logs), E04 (execução online da tarefa), E19 (offline, posse e conflito RN-22), E05 (inspeção e liberação da UH), E06 (achados e perdidos e danos).
- **Estado do M6 depois do lote:** 16 de 22 etapas `#concluida`. `#pendente`: E22 (hora prevista e early; elegível), E07 (OS corretivas; elegível), E08 (depende da E07), E09 (depende da E05 e da E08), E13 (depende da E09 e da E11) e E12 (gate do marco).
- **Decisões de arquitetura confirmadas pelo usuário** na entrevista do fim do lote (H22 do roadmap), todas pela opção recomendada:
  - (a) a chave de idempotência é liberada no `409 CONCURRENT_UPDATE` (ARCHITECTURE §7);
  - (b) o aviso de UH liberada vai a quem tem `housekeeping.tasks.read`, sem aresta `housekeeping → frontdesk`;
  - (c) `housekeeping.task_conflict` leva só resumo sem texto livre e fotos sem vínculo;
  - (d) `housekeeping.task_assignment` leva só as atribuições.
- **Demais "Decisões para o usuário"** do lote (nos handoffs de cada etapa, no roadmap): seguem tomadas pela opção recomendada e revisáveis.
- **Avisos ao front desktop acumulados no lote:**
  - E20: códigos de erro para `""` ou branco em UUID, inteiro e booleano; primitivo ausente dá `REQUIRED`.
  - E06: custo offline como texto decimal; enviar o `reservationId` atual na revisão do dano; aviso de texto livre nas telas de descarte, doação e dispensa; aviso ao conceder `damages.manage`.

### Para o hub "ZenyHotelManager" (Estado e Próximos passos; substitui o estado do M6)

- **Estado:** substituir o trecho sobre o M6 (inclusive o da captura de fim do lote E18–E03) por: M6 (22 etapas): 16 `#concluida` (E01 a E06, E10, E11 e E14 a E21); `#pendente`: E22, E07, E08, E09, E13 e E12; o lote E20–E06 está na `main` local (merge `9dd7012`, push do usuário).
- **Próximos passos:** novo lote do M6 com `claude --agent orquestrador`, começando por E22 ou E07 (as duas elegíveis); o push da `main` fica com o usuário; avisos ao front desktop listados acima.
- **Perguntas abertas:** as decisões H22 (a a d) estão confirmadas pelo usuário; as demais decisões do lote seguem na lista "sem confirmação do usuário".

## Contexto

Fim do lote E20, E21, E04, E19, E05 e E06 da execução do roadmap M6 (`orquestrador`), com a entrevista final do lote em 2026-11-19. Esta captura complementa as capturas por etapa, que já estão em `00 Inbox/` e não são repetidas aqui:

- [[2026-11-19 - ZenyHotelManager - atualização m6-operacao-fechamento E20 - 27e226dd]]
- [[2026-11-19 - ZenyHotelManager - atualização m6-operacao-fechamento E21 - 52521260]]
- [[2026-11-19 - ZenyHotelManager - atualização m6-operacao-fechamento E04 - 44c67e4e]]
- [[2026-11-19 - ZenyHotelManager - atualização m6-operacao-fechamento E19 - a4e860e6]]
- [[2026-11-19 - ZenyHotelManager - atualização m6-operacao-fechamento E05 - 43fe5d8e]]
- [[2026-11-19 - ZenyHotelManager - atualização m6-operacao-fechamento E06 - 877344cc]]

Também complementa [[2026-11-18 - ZenyHotelManager - atualização m6-operacao-fechamento fim do lote E18-E03 - af1936ea]]. Onde divergirem sobre o estado do M6, esta captura vale.

## Origem

- Projeto ZenyHotelManager, `/home/caio/repos/ZenyHotelManager`, branch `roadmap/m6-operacao-fechamento`.
- Roadmap: `docs/roadmaps/roadmap-m6-operacao-fechamento.md` (H22 e handoffs das etapas).
- Commits: merge `9dd7012` na `main`; gate em `604579a`.
- Os fatos de fechamento (merge, push, gate, osv-scanner, decisões da entrevista, avisos ao front) vieram do pedido do orquestrador que despachou esta captura.

## Por que registrar

Para o curador integrar o estado real do M6 depois do lote (16 de 22 etapas concluídas, lote na `main` local), as decisões de arquitetura confirmadas pelo usuário e os avisos ao front desktop, e para a próxima sessão saber que E22 e E07 são as elegíveis.

## Limitações e incertezas

- Os dados vêm do relato do orquestrador; não reexecutei o gate nem conferi o repositório ou o roadmap.
- A lista exata das 16 etapas concluídas (E01 a E06, E10, E11, E14 a E21) é dedução do estado anterior mais as etapas do lote; o curador deve conferir no roadmap.
- O texto proposto para o hub descreve a mudança; o curador decide a redação final.

## Possíveis conexões

- [[ZenyHotelManager]]
- [[ZenyHotelManager - Estado por marco]]
- [[ZenyHotelManager - Módulo housekeeping]]
- [[ZenyHotelManager - Convenções de API]]
- [[Decidir pendências do usuário por entrevista com opção recomendada]]
