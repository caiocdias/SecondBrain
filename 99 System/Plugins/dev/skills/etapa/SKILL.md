---
name: etapa
description: Executa a próxima etapa elegível de um roadmap de ponta a ponta nesta sessão — plano curto, TDD, verificação, uma revisão independente no fim e merge local na branch principal. Use quando o usuário pedir para executar, continuar ou retomar uma etapa de roadmap, ou quando o prompt for /dev:etapa <roadmap.md>.
argument-hint: <caminho/do/roadmap.md>
---

# Etapa de roadmap numa sessão

Roadmap: `$ARGUMENTS`. Você é a única sessão que escreve código nesta etapa: planeja, implementa, verifica e integra. Subagente só para a revisão do fim (passo 7) ou quando uma skill do próprio repositório exigir um agente de projeto.

Estas regras valem sobre qualquer protocolo antigo escrito no roadmap ou no `CLAUDE.md` (papéis, souls, orquestrador, `subagent-driven-development`, captura ou publicação de atualizações fora do repositório): ignore-os. Do roadmap valem o cabeçalho, o índice, as etapas e os handoffs.

## 1. Ler só o necessário

- `CLAUDE.md` do repositório (e `AGENTS.md`, se existir).
- O trecho do roadmap, nunca o arquivo inteiro:

  ```bash
  python3 -I "${CLAUDE_PLUGIN_ROOT}/scripts/trecho_roadmap.py" "<roadmap>"
  ```

  Ele traz o cabeçalho, o índice, a seção da etapa escolhida (a `#em-andamento`, ou a primeira `#pendente` com dependências concluídas) e os handoffs das dependências. Saída `SEM-ETAPA`: não há o que fazer; responda isso e termine com `LOTE: sem-etapa -`.
- Os docs que o índice do `CLAUDE.md` aponta para as áreas que a etapa toca (`docs/modules/…`, `docs/adr/…`), e o código dessas áreas. Leia por trecho (Read com offset, Grep); nada de `cat` de arquivo grande.
- `git status` e `git branch -a`. Se o código divergiu do que a etapa supõe de um jeito que muda o escopo, marque a etapa `#bloqueada` (passo 9).

## 2. Branch

- Trabalhe na branch `roadmap/<slug>` (slug = nome do arquivo sem `roadmap-` e sem `.md`), no checkout atual. Se ela existe com trabalho ainda não integrado na principal, continue nela; senão, crie-a a partir da principal atualizada. Nunca faça commit na principal, exceto o merge do passo 9.
- Troque a tag da etapa para `#em-andamento` no índice e no título.

## 3. Plano curto

Antes de codar, escreva no handoff da etapa ("Evidências e handoff", campo `Plano`) um plano de até 40 linhas: áreas e arquivos que vai tocar, a ordem, os testes que provam cada critério de aceite e os riscos. Commit (`roadmap: plano da EXX`). Se a sessão cair, a próxima retoma por ele e pelo `git log` da branch, sem refazer o que já foi commitado.

## 4. Implementar com TDD

- Siga `superpowers:test-driven-development`: teste que falha, ver falhar, código mínimo, ver passar.
- Commits pequenos, cada um com a verificação rápida verde.
- Não despache subagente para escrever código ou teste.

## 5. Comandos

- Sempre em primeiro plano, com `timeout` de até 600000 na ferramenta. Comando que não termina nesse tempo é um problema a investigar, não algo a esperar.
- Proibido: `run_in_background` para esperar resultado, laço que confere a saída de um comando, `sleep`, `pgrep`, `tail -f`.
- Saída longa de build e teste: os comandos declarados em `.claude/verificacao.json` já são cortados nas últimas 60 linhas por hook. Para outros comandos longos, redirecione para um arquivo e leia o fim (`tail -n 60`).

## 6. Verificação

- **Verificação rápida** antes de cada commit: o comando `rapida` de `.claude/verificacao.json` ou, sem esse arquivo, a linha "verificação rápida" do `CLAUDE.md`. Um hook também a roda quando você encerra um turno com código mudado e devolve a falha.
- **Gate do projeto** (`gate` do mesmo arquivo, ou a linha "gate do projeto" do `CLAUDE.md`) uma vez, quando a etapa estiver pronta; no máximo 2 vezes por etapa por falha do código. Gate que passa de 10 min é a exceção ao passo 5: rode-o com `run_in_background` e espere a notificação, sem conferir a saída no meio.
- **Falha de ambiente não bloqueia etapa pronta.** É a falha em teste que a etapa não tocou, por timeout de conexão, container, porta ou recurso, e que passa quando rodado isolado. Essa rodada não conta no limite: registre-a no handoff e rode o gate de novo (até 3 rodadas extras). Se a mesma falha voltar, corrija a causa no repositório antes da rodada seguinte (timeout, retry ou isolamento da fixture), com teste e em commit próprio. Só marque `#bloqueada` por ambiente depois disso, com a correção tentada no handoff.
- **Integridade dos testes** depois do gate verde:

  ```bash
  python3 -I "${CLAUDE_PLUGIN_ROOT}/scripts/checa_testes.py" --base "$(git merge-base <principal> HEAD)"
  ```

  Cada apontamento (teste removido, asserção removida, skip adicionado) precisa de justificativa no handoff ou de correção.

## 7. Revisão independente (uma vez)

1. Monte o pacote num arquivo temporário (fora do repositório): o diff `git diff <merge-base>..HEAD`, a seção da etapa (spec), a lista de `docs/adr/` e a saída do `checa_testes.py`.
2. Despache o agente `revisor` deste plugin (`dev:revisor`) com o caminho do pacote. Não repasse sua opinião sobre o código.
3. Corrija numa rodada só, com teste, o que for **Crítico** ou **Importante** e proceder. Achado que não procede: registre o porquê no handoff.
4. Re-despache o revisor só se havia Crítico, escopado às correções. Importante que sobrar vira `Dívida:` no handoff. Menor só é registrado.
5. Se as correções mudaram código, rode o gate de novo (o segundo e último por falha do código).

## 8. Documentação no mesmo commit

- Mudou comportamento descrito em `docs/modules/<módulo>.md` ou `docs/ARCHITECTURE.md`: atualize o doc no mesmo commit do código. O doc diz o que o código não diz (regras, porquês, armadilhas) e aponta `arquivo:linha`.
- Tomou uma decisão de arquitetura (fronteira, contrato, banco, dependência nova, padrão que outras etapas vão seguir): ADR novo em `docs/adr/NNNN-<titulo>.md`; ADR antigo é substituído, nunca reescrito.
- Nada de arquitetura no `CLAUDE.md`; lá só entra uma linha nova no índice de documentos, se surgir doc novo.

## 9. Fechamento

- `#concluida` (índice e título) só com: gate verde no HEAD, revisão sem Crítico aberto e cada critério de aceite verificado com evidência.
- Impedimento real: `#bloqueada`, com causa, evidência, impacto e ação de desbloqueio na seção "Bloqueios".
- Handoff de até 10 linhas: commits, resultado da revisão, critérios verificados, `Dívida:`, decisões para o usuário e notas para a próxima etapa.
- Integração (só se `#concluida`): commit do roadmap na branch; `git checkout <principal>`; se a principal andou desde a criação da branch, traga-a para a branch antes e rode o gate de novo; `git merge --no-ff roadmap/<slug>`. Nunca faça push nem deploy: o usuário faz `git push origin <principal>`.
- Etapa `#bloqueada` com código na branch não é integrada.

## 10. Decisões

- Qualquer intervenção que caberia ao usuário: escolha a opção recomendada depois de pesar prós e contras, siga, e registre em "Decisões para o usuário" do handoff.
- Decisão de arquitetura ou system design espera o usuário: com usuário presente, entrevista com `AskUserQuestion`, a opção recomendada em primeiro lugar com o rótulo "(Recomendado)"; sem usuário (sessão aberta por `rodar_lotes.sh` com `claude -p`), não pergunte: marque a etapa `#bloqueada`, escreva a pergunta no handoff já com a opção recomendada e termine.
- Pare e pergunte (ou bloqueie, sem usuário) antes de: operação destrutiva fora da etapa, segredo exposto, instalação na máquina, push, deploy.

## 11. Resposta final

Resuma em poucas linhas: etapa e estado, resultado da revisão, commits, dívidas, decisões para o usuário e o próximo passo. A última linha é exatamente:

`LOTE: <estado> <etapa>`

com estado `concluida` (fechou e integrou), `revisao` (fechou e integrou uma etapa com "Revisão humana: sim"), `sem-etapa` (nada elegível), `bloqueada` (a etapa ficou `#bloqueada`) ou `parado` (parou por outro motivo); etapa é o ID ou `-`.
