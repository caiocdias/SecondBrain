---
type: capture
status: inbox
created: 2026-12-01
capture_id: 86328a23-4571-4e84-b657-03094da30e80
---
# ZenyHotelManager - atualização m8-restaurante-distribuicao tag de inauguração movida para 2f1b8bf

## Conteúdo capturado

Resumo do agente, a partir do relato do orquestrador do segundo lote sem etapa do M8 do dia. **Complementa** [[ZenyHotelManager - Estado por marco]] (seção do M8, recorte de inauguração). **Atualiza** a captura anterior [[2026-12-01 - ZenyHotelManager - atualização m8-restaurante-distribuicao tag de inauguração movida para db424c5 - 8ba3d8d7]] (`capture_id` 8ba3d8d7-9c5b-4f7e-8325-ebdec42a6035) no ponto da tag: onde ela diz que a tag aponta para `db424c5`, vale `2f1b8bf`.

- **Lote sem etapa (2026-12-01, orquestrador, cadeia automática não interativa):** nenhuma etapa do M8 elegível, porque o recorte de inauguração terminou e as M7 E04 a E08 seguem `#pendente` (pré-requisito do cabeçalho do roadmap do M8).
- **Tag movida:** a tag anotada local `inauguracao-2026-12-03` (móvel até a linha de corte, noite de qua 02/12) saiu de `db424c5` (merge da M7 E19) para `2f1b8bf` (merge da M7 E23).
- **Passaram a entrar na build de inauguração (do M7):**
  - E24: cancelamento e estorno de cartão Smart POS com aprovação (merge `64ed501`).
  - E25: estorno de cartão TEF com aprovação (merge `f63bf43`).
  - E23: pré-autorização no Smart POS (merge `2f1b8bf`).
- **Condições conferidas (segundo o orquestrador):**
  - Gate verde no código do merge (`9e9839e`, idêntico em código): `./gradlew build` BUILD SUCCESSFUL, 6141 testes, 0 falhas.
  - Nenhuma etapa `#bloqueada` com código.
  - Procedimento de implantação da M8 E11 inalterado: 8 migrações novas do `payments`, só aditivas/compatíveis, aplicadas pelo container de migração da M8 E14; única chave nova `smart-pos.pre-authorization-validity` com padrão `P7D`; `docker/` e `docs/operacao/` sem mudança.
  - Pagamentos integrados seguem desligados na VPS (o pré-voo recusa `ZENY_PAYMENTS_*`).
  - Nenhum item novo em "Revisões antes de implantar".
- **Plano B:** a tag `inauguracao-2026-12-03-base` (`1772346`) segue inalterada.
- **Integração e push:** lote integrado na `main` em `0f303ac` (merge local, sem push). `git push origin main` (e o da tag, se o usuário quiser) fica com o usuário.

## Contexto

Execução de roadmap do M8 (restaurante, distribuição e inauguração); o lote terminou sem executar etapa e só reposicionou a tag da build de 03/12/2026, após os merges das M7 E24, E25 e E23.

## Origem

- Projeto ZenyHotelManager, repositório `/home/caio/repos/ZenyHotelManager`, branch `main`; commits citados: `0f303ac`, `2f1b8bf`, `9e9839e`, `64ed501`, `f63bf43`, `db424c5`, `1772346`.
- Informações repassadas pelo orquestrador em 2026-12-01.

## Por que registrar

O curador atualiza o estado da build de inauguração: a tag deixou de apontar para a E19 e agora inclui também E24, E25 e E23 do M7.

## Limitações e incertezas

- Hashes, tag, gate, contagem de testes e condições de implantação vêm do relato do orquestrador; esta captura não os conferiu no repositório.
- Os trechos exatos das notas a ajustar não foram lidos; o curador os localiza.

## Possíveis conexões

[[ZenyHotelManager]], [[ZenyHotelManager - Estado por marco]], [[2026-12-01 - ZenyHotelManager - atualização m8-restaurante-distribuicao tag de inauguração movida para db424c5 - 8ba3d8d7]], [[2026-12-01 - ZenyHotelManager - atualização m7-pagamentos-fiscal E23 - a5238f8a]], [[2026-12-01 - ZenyHotelManager - atualização m7-pagamentos-fiscal E25 - 2208e974]], [[2026-11-30 - ZenyHotelManager - atualização m7-pagamentos-fiscal E24 - 8788d322]].
