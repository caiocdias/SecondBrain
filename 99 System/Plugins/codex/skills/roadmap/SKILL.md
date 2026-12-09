---
name: roadmap
description: Cria ou atualiza roadmaps de engenharia com etapas verificáveis, dependências e decisões de arquitetura. Use para dividir uma mudança de software em várias sessões ou reconciliar o estado de um roadmap.
---

# Planejar um roadmap

Entregue o roadmap no repositório de software. Preserve os limites do pedido de planejamento. Para uma mudança que cabe num chat, faça um plano curto na conversa. Para trabalho ambíguo ou com fronteiras difíceis, use Plan mode quando disponível e resolva primeiro as decisões que impedem o desenho.

1. Localize roadmaps do mesmo escopo antes de criar um. Consulte o `AGENTS.md` aplicável, o estado do Git, os manifestos, a CI e os trechos de código, specs e ADRs que sustentam o plano. Anote apenas comandos e contratos confirmados.
2. Descreva fronteiras e fluxos afetados, invariantes, alternativas relevantes e suas consequências. Separe fatos, hipóteses verificáveis e decisões pendentes. Use uma etapa de investigação quando uma incerteza técnica realmente impedir o plano. Associe decisões que exigem o usuário à primeira etapa que elas bloqueiam.
3. Divida por entregas integráveis, em ordem de dependência e com um resultado observável por etapa. Inclua critérios de aceite, testes proporcionais ao risco e um gate de integração. Para mudanças em contratos públicos, dados ou infraestrutura, explicite compatibilidade, transição e rollback quando pertinentes. Marque revisão humana nas decisões que se propagam e risco crítico em autenticação, autorização ou cálculo monetário.
4. Use o formato de `@VAULT@/99 System/Plugins/dev/skills/roadmap/references/template.md`. Nos roadmaps novos, adapte o "Como usar" ao projeto e registre o prompt `$etapa caminho/do/roadmap.md`. Em roadmaps existentes, preserve instruções que a equipe usa em outros clientes, evidências, handoffs e IDs. Atualize as tags do índice e dos títulos juntas, com base em evidência. Dependência pendente mantém a etapa pendente.
5. Valide usando `python -X utf8 -I "@VAULT@/99 System/Plugins/dev/scripts/check_roadmap.py" "caminho/do/roadmap.md"`. Se o alias falhar, use `python3`, `py -3` ou o caminho do interpretador. Trate erros e leia os avisos. Confira se cada parte do pedido tem aceite observável ou aparece fora do escopo, e se o gate usa comandos existentes. Resuma o primeiro passo elegível e as decisões pendentes.
