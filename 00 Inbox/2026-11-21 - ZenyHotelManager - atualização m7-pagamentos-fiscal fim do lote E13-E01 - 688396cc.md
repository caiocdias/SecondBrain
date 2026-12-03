---
type: capture
status: inbox
created: 2026-11-21
capture_id: 688396cc-7b59-4fca-a833-52c6dbabb7a3
---
# ZenyHotelManager - atualização m7-pagamentos-fiscal fim do lote E13-E01

## Contexto

Resumo do agente: fechamento do primeiro lote do M7 (Pagamentos integrados e fiscal), interrompido a pedido do usuário em 2026-11-21. Complementa a captura `2026-11-21 - ZenyHotelManager - atualização m7-pagamentos-fiscal E13 - 6fe593bc` (`capture_id` `6fe593bc-7b48-4c29-935b-5f3a6acd8a39`), que traz o conteúdo da E13 e as decisões H2, H3, H4 e H8; esse conteúdo não se repete aqui. Também complementa a captura `... sincronização com o M6 - 99b9e258`. Todos os blocos abaixo são do tipo "complementa".

## Conteúdo capturado

### 1. `ZenyHotelManager - Estado por marco` e hub `ZenyHotelManager` (seção Estado): complementa

- Fato: o primeiro lote do M7 foi encerrado em 2026-11-21, interrompido a pedido do usuário.
- Fato: a E13 está `#concluida` e integrada na `main` pelo merge local `2e610c7`, que leva até o `7239d21`: a E13 e os documentos da E01 (plano e roadmap). Substitui a frase da captura anterior "sem merge na `main` até o fim do lote" para a E13. O push da `main` fica com o usuário: `git push origin main`.
- Fato: a E01 está `#em-andamento` na branch `roadmap/m7-pagamentos-fiscal`. O plano foi aprovado com notas pela revisão de arquitetura na rodada 2. A Task 1 está num commit WIP (`1601746`), sem verificação e sem revisão. O handoff da E01 está no commit `6a8c5bc`, também só na branch (não está na `main`).
- Fato: o M7 passa a ter 14 etapas (E01 a E14); as demais seguem `#pendente`.
- Próximo passo: um novo `claude --agent orquestrador` retoma a E01 na branch (ledger em `.superpowers/sdd/2026-11-21-m7-pagamentos-fiscal-e01/` do worktree `.worktrees/m7-pagamentos-fiscal`) e segue para a E14 e a E02.

### 2. Decisões do usuário de 2026-11-21 (entrevista do orquestrador), para o `Estado por marco`: complementa

- Decisão **H9:** a E01 foi dividida. O envio de pedidos ao provedor (pedido idempotente, job com ShedLock, retry com backoff, resultado incerto com conciliação pela consulta, `retry`/`dismiss` de domínio e alerta por `notifications`) virou a etapa nova **E14**, entre a E01 e a E02. A E02 e a E03 passam a depender dela, e a E02 ganhou os endpoints de `retry`/`dismiss`. Motivo registrado no roadmap: os critérios da E01 não cabiam em 3 fatias de até ~60 min e 12 arquivos (revisão de arquitetura do plano). Alternativa descartada: uma exceção de 4 fatias na E01, com uma única revisão final sobre um diff bem maior.
- Decisão, provedor falso de pagamentos `FAKE_PSP`: fica na imagem de produção, só com `zeny.payments.allow-fake-provider=true`, e recusa o ambiente `PRODUCTION`. Alternativa descartada: só em `src/test` (obrigaria a E12, o gate, a simular o PSP de outro jeito).
- Preferência do usuário para lotes sem ele presente (instrução durante o lote): substituir a revisão humana pela opção recomendada, depois de pesar as opções, para avançar o marco. Valeu para este lote; o escriba registra como preferência declarada para lotes sem o usuário, não como regra permanente.

### 3. Prévia do módulo `payments` no M7, para a futura nota de tema: plano, não entrega

Fonte: `docs/superpowers/plans/2026-11-21-m7-pagamentos-fiscal-e01.md`, seção "Decisões do plano" (plano aprovado com notas pela revisão de arquitetura; o código não foi revisado).

- **Estados (D1):** `PENDING`, `SUCCEEDED`, `FAILED`, `EXPIRED`; transições só a partir de `PENDING`. A devolução é derivada de linhas `payments.refund` (soma das `SUCCEEDED`), sem estados `PARTIALLY_REFUNDED`/`REFUNDED` na intenção. `failure_reason` passa a guardar só código estável.
- **Confirmação idempotente (D2):** pelo `endToEndId`, em coluna própria com `CHECK` estrito; índice único parcial em `provider_reference` que exclui o `MANUAL` (o `MANUAL` repete referência por desenho). Um só `PaymentSucceeded` por intenção, inclusive com webhook e polling simultâneos.
- **Divergências (D2):** tabela `payments.confirmation_discrepancy`, *append-only* e sem texto livre (valor diferente, pago após expirar ou falhar, `endToEndId` diferente).
- **Identificadores:** gerados pelo servidor em `[a-z]{32}` (cabem na regra do M3 e no padrão do `txid` do BCB); o `endToEndId` fica em coluna própria, sem afrouxar a regra de 12 dígitos do M3.
- **Configuração e credencial por provedor (D6, D7):** cifradas, em `/api/v1/payment-providers/{code}/settings`, `.../settings/clear-credentials` e `.../status`; permissões `payments.settings.manage` (não sensível) e `payments.integration.manage`. A credencial nunca volta na resposta (só `secretSet`).
- **Porta por capacidades (D8):** `PixChargeProvider`, `RefundProvider`, `TerminalProvider` e `TransactionSource`, além do `start` do `MANUAL`. A seleção por propriedade (`zeny.payments.pix-provider`, `zeny.payments.card-provider`) vale só para operações novas; consulta, devolução e conciliação de intenção existente vão pelo `intent.provider`.
- **Provedor falso (D9) e registro de integração (D10):** `FAKE_PSP` com `RestClient` real e protocolo inspirado na API Pix do BCB, com a trava descrita no bloco 2; `payments.integration_call` *append-only* sem texto livre.
- **Fatiamento (H9):** o pedido ao provedor (tabela `payments.provider_request`, job, retry, conciliação, alerta, aresta `payments -> notifications`) é da E14, não da E01.

## Origem

- Repositório: ZenyHotelManager (`/home/caio/repos/ZenyHotelManager`, worktree `.worktrees/m7-pagamentos-fiscal`).
- Branch: `roadmap/m7-pagamentos-fiscal`; merge na `main`: `2e610c7` (leva até `7239d21`).
- Commits só na branch: Task 1 da E01 em WIP `1601746`; handoff da E01 `6a8c5bc`.
- Arquivos lidos pelo escriba: `docs/roadmaps/roadmap-m7-pagamentos-fiscal.md` (cabeçalho, contexto, hipóteses H1 a H9) e `docs/superpowers/plans/2026-11-21-m7-pagamentos-fiscal-e01.md` (início até a D10). Data: 2026-11-21.

## Por que registrar

Quem retomar o M7 (orquestrador, curador) precisa do estado exato da E01, da divisão H9 e das preferências do usuário, e a futura nota do módulo `payments` parte destas decisões.

## Limitações e incertezas

- Os blocos 1 e 2 seguem o pedido do orquestrador; o escriba não leu a seção "E14", o handoff da E01 nem o "Histórico de revisões" do roadmap (nem o `git log`); o texto da H9 foi lido na tabela de hipóteses.
- O bloco 3 é o **plano** aprovado, não código entregue nem revisado; a Task 1 está em WIP sem verificação. Os nomes e decisões podem mudar na retomada.
- O plano foi lido até a D10; decisões posteriores (D11 em diante, se houver) não estão aqui.
- O commit `6a8c5bc` e a E01 existem só na branch até o próximo merge.

## Possíveis conexões

[[ZenyHotelManager - Estado por marco]], [[ZenyHotelManager]], [[ZenyHotelManager - Módulo billing (caixa, pagamentos, caução e encerramento)]], [[ZenyHotelManager - Módulo fnrh]], [[ZenyHotelManager - Eventos e jobs]], [[ZenyHotelManager - Segurança, autenticação e autorização]].
