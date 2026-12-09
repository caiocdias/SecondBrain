---
name: processar-inbox
description: Integra capturas pendentes da Inbox do Second Brain mediante pedido de curadoria em um chat aberto no vault.
---

# Processar a Inbox

Vault deste ambiente: `@VAULT@`. Confirme que o diretório principal do chat fica dentro do vault. Se o chat começou em outro projeto, encaminhe o pedido para um chat aberto no vault.

Leia o `AGENTS.md` do vault e os protocolos `99 System/AI/schemas.md`, `ingestion.md`, `processing.md` e `mutation-policy.md`. `processing.md` define seleção, log, integração, arquivamento e retomada.

- Comece pelo lote interrompido, se houver, e confira o que já foi integrado por `capture_id`. Preserve o escopo de capturas escolhido pelo usuário.
- Processe uma captura por vez, buscando equivalentes antes de escrever. Preserve proveniência, anexos, links e a distinção entre evidência e interpretação. Mantenha pendente o que exige decisão externa.
- Conclua o log do lote com evidências, confira o estado do Git e informe as integrações e pendências.
