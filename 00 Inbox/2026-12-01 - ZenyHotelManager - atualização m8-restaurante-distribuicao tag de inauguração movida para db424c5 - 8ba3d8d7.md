---
type: capture
status: inbox
created: 2026-12-01
capture_id: 8ba3d8d7-9c5b-4f7e-8325-ebdec42a6035
---
# ZenyHotelManager - atualização m8-restaurante-distribuicao tag de inauguração movida para db424c5

## Conteúdo capturado

Resumo do agente, a partir do relato do orquestrador do lote do M8 sem etapa. **Complementa** [[ZenyHotelManager - Estado por marco]] e o "Estado" do hub [[ZenyHotelManager]], na parte da build de inauguração; onde a tag `inauguracao-2026-12-03` for descrita como apontando para o merge da M8 E16 (`1772346`), **substitui** esse ponto.

- **Lote sem etapa (2026-12-01, cadeia automática, orquestrador):** o recorte de inauguração está concluído e o M7 tem E04 a E08 pendentes. Nenhuma etapa do M8 é elegível pelo pré-requisito do cabeçalho do roadmap.
- **Tag movida:** a tag anotada local `inauguracao-2026-12-03` (móvel até a linha de corte, noite de qua 02/12; decisão do usuário de 2026-11-30) saiu de `1772346` (merge da M8 E16) para `db424c5` (merge da M7 E19 na `main`).
- **Passaram a entrar na build (do M7):** E20 (token de cartão para garantia) e E19 (pré-autorização e captura de cartão no TEF).
- **Gate:** verde no código desse merge, idêntico ao `5d4e407`: `./gradlew build`, 5924 testes, 0 falhas.
- **Implantação:** pagamentos integrados seguem desligados na VPS (`zeny.payments.tef.enabled: false`, sem provedor; o pré-voo recusa `ZENY_PAYMENTS_*`). As 4 migrações novas do `payments` (`V2026_11_29_1000` a `_1300`) são aditivas e não exigem passo novo de implantação.
- **Plano B:** a tag `inauguracao-2026-12-03-base` continua em `1772346`.
- **Push:** nenhum; fica com o usuário.

## Contexto

Execução de roadmap do M8 (restaurante, distribuição e inauguração) na branch `roadmap/m8-restaurante-distribuicao`; o lote terminou sem executar etapa e só reposicionou a tag da build de 03/12/2026.

## Origem

- Projeto ZenyHotelManager, worktree `/home/caio/repos/ZenyHotelManager/.worktrees/m8-restaurante-distribuicao`, branch `roadmap/m8-restaurante-distribuicao`; commits recentes citados: `a049ced`, `4204e5a`, `0da6c62`, `db424c5`.
- Informações repassadas pelo orquestrador em 2026-12-01; decisão do usuário de 2026-11-30 sobre a tag móvel.

## Por que registrar

O curador atualiza o estado da build de inauguração: a tag deixou de apontar para a E16 e agora inclui E19 e E20 do M7.

## Limitações e incertezas

- Hashes, tag, gate e contagem de testes vêm do relato do orquestrador; esta captura não os conferiu no repositório.
- Os trechos exatos das notas a ajustar não foram lidos; o curador os localiza.

## Possíveis conexões

[[ZenyHotelManager]], [[ZenyHotelManager - Estado por marco]], [[2026-11-29 - ZenyHotelManager - atualização m8-restaurante-distribuicao E16 - bce09567]], [[2026-11-29 - ZenyHotelManager - atualização m7-pagamentos-fiscal E19 - 4b4db7e8]], [[2026-11-29 - ZenyHotelManager - atualização m7-pagamentos-fiscal E20 concluída - 43ca3a02]].
