---
name: migrar-projeto
description: Migra conhecimento técnico do Second Brain para docs e instruções do próprio repositório quando o usuário pede essa migração.
---

# Migrar o conhecimento técnico de um projeto

Execute no repositório de destino. O vault deste ambiente é `@VAULT@`. Leia o `AGENTS.md` de ambos, o contrato `99 System/AI/external-agents.md` e a seção de projetos com repositório de `99 System/AI/processing.md`.

1. Localize o hub, as notas técnicas e as capturas pertinentes. Verifique cada afirmação no código, CI, docs e ADRs existentes. Preserve a confidencialidade do projeto em cada arquivo e comunicação.
2. Integre a arquitetura em `docs/ARCHITECTURE.md`, as regras não óbvias nos docs de módulo e as decisões em ADRs, usando as convenções do repositório. Preserve ADRs existentes e registre substituições em novos ADRs. Mantenha o `AGENTS.md` do projeto curto, com comandos confirmados de build, teste e lint, índice dos docs e restrições de trabalho. Use instruções por diretório só para regras locais necessárias.
3. Confira links, diff e gate pertinente. Apresente o estado do trabalho e os comandos executados.
4. Registre uma nova captura de handoff na Inbox somente quando a migração solicitada também abranger o acompanhamento no vault. Liste docs de destino e notas ou capturas substituídas para que o curador possa decidir o arquivamento posteriormente.
