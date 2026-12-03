# Template do roadmap

Estrutura de referência. Adapte títulos ao idioma do usuário e omita seções opcionais que não se aplicam, mas mantenha as tags canônicas, o formato do título das etapas, a tabela de índice e o prompt de execução: o verificador `check_roadmap.py` e o `trecho_roadmap.py` do plugin dev dependem deles.

Formatos que o verificador reconhece:

- título de etapa: `## E01 — Nome conciso — #pendente` (separador `—`, `–` ou `-`);
- índice: tabela Markdown cuja primeira coluna contém o ID puro (`E01`, sem link de âncora: a âncora inclui a tag e quebraria a cada mudança de estado), com uma coluna de estado contendo a tag e uma coluna de dependências contendo IDs ou `—`. Não cite IDs de outras etapas nas demais colunas do índice;
- dentro de uma etapa, use `###` ou rótulos em negrito; um `##` encerra a etapa para o verificador;
- em cada etapa, as linhas `**Revisão humana:** sim` ou `não` e `**Risco crítico:** sim` ou `não`;
- texto como `db/migration/<módulo>` é sinalizado como possível placeholder (aviso). Prefira escrever o padrão por extenso.

Para muitas etapas, agrupe o índice em blocos com uma linha de título entre as tabelas, repetindo o cabeçalho da tabela em cada bloco.

---

## Esqueleto

````markdown
# Roadmap — <título específico do projeto ou mudança>

> Arquivo: `<caminho/relativo/roadmap-slug.md>` · branch de execução: `roadmap/<slug>` · criado em AAAA-MM-DD · última revisão AAAA-MM-DD

## Como usar

Numa sessão do Claude Code na raiz do repositório, rode o "Prompt de execução" (`/dev:etapa`). Cada sessão executa 1 etapa inteira na branch `roadmap/<slug>`: plano curto, TDD, verificação, uma revisão independente no fim e merge local na principal. O `git push origin <principal>` fica com você. Para várias etapas sem você presente, use o `rodar_lotes.sh` do plugin dev. Libere antes os comandos de build e teste do projeto nas permissões do Claude Code.

## Objetivo

<Resultado esperado em 2–4 frases, observável.>

## Contexto confirmado

- Stack: <linguagem, framework, versões vistas em manifestos>
- Estrutura relevante: `<caminho>` — <papel>
- Comandos confirmados: `<comando>` (fonte: `<arquivo>`)
- Design e documentos de referência: `<docs/superpowers/specs/AAAA-MM-DD-tema-design.md>`, `<SPEC.md §x>`
- Documentação do projeto usada pelo escopo: `docs/ARCHITECTURE.md`, `docs/modules/<módulo>.md`, `docs/adr/<NNNN-titulo>.md`

## Escopo

**Incluído:** …

**Fora de escopo:** … (inclua aqui fases futuras e roadmaps sugeridos)

## Restrições e invariantes

Regras que toda etapa deve preservar (contratos públicos, convenções de código, segurança, compatibilidade, LGPD etc.). O planejador as copia para as "Global Constraints" de cada plano.

## Hipóteses e decisões em aberto

| # | Hipótese ou decisão | Impacto se errada / sem decisão | Etapa afetada |
|---|---|---|---|
| H1 | … | … | E03 |
| D1 | … (decisão em aberto) | … | E05 (bloqueada até decidir) |

## Definição global de pronto

- [ ] …

## Prompt de execução

```text
/dev:etapa <caminho/relativo/roadmap-slug.md>
```

Lote sem você presente: `rodar_lotes.sh <repo> <caminho/relativo/roadmap-slug.md>:<N>` (plugin dev, pasta `scripts/`).

## Índice de etapas

| ID | Etapa | Estado | Dependências | Entrega principal |
|---|---|---|---|---|
| E01 | … | #pendente | — | … |
| E02 | … | #pendente | E01 | … |
| E03 | … | #pendente | E01 | … |

---

## E01 — <Nome conciso> — #pendente

**Objetivo:** …

**Por que agora:** …

**Dependências:** nenhuma. / E01.

**Escopo:** comportamento e áreas do sistema afetadas; caminhos citados só se confirmados, ou rotulados "(a criar)".

**Fora de escopo:** …

**Critérios de aceite:**

- [ ] …

**Validação obrigatória:**

- `<comando>` → resultado esperado.
- Inspeção manual: …

**Revisão humana:** não

**Risco crítico:** não (sim quando a etapa implementa autenticação, autorização ou cálculo de valor monetário; a sessão roda em Opus high)

**Notas para o plano:** só o que o planejador não descobriria lendo o código (armadilha conhecida, convenção vinda de outra etapa) — ou "nenhuma".

**Bloqueios:** Nenhum bloqueio conhecido.

**Riscos e mitigação:**

- …

**Rollback / migração:** (só para mudanças destrutivas, de dados, de contrato público, infraestrutura ou implantação)

**Evidências e handoff:**

- Plano (até 40 linhas): —
- Commits: —
- Revisão final: —
- Critérios verificados: —
- Decisões para o usuário: —
- Notas para a próxima etapa: —

---

## Histórico de revisões

- AAAA-MM-DD — roadmap criado.
````

(Os `<...>` acima são campos do template; o roadmap entregue não pode conter nenhum.)

---

## Exemplo de bloqueio real

```markdown
**Bloqueios:**

- **Causa:** o contrato com o middleware fiscal ainda não foi assinado; não há credenciais de homologação.
- **Evidência:** SPEC.md §7.2 lista o fornecedor como "a definir"; não há variáveis de ambiente fiscais em `application.yml`.
- **Impacto:** impede testar a emissão de NFS-e ponta a ponta (critérios 3 e 4).
- **Ação de desbloqueio:** usuário escolhe o fornecedor e fornece credenciais de homologação; registrar a decisão em D2 e trocar a tag desta etapa para `#pendente` (índice e título).
```

Contraexemplo: "E04 ainda não foi concluída" **não** é bloqueio de E05 — é dependência, e E05 fica `#pendente`.

---

## Exemplo de etapa

Note que a etapa diz o quê e como saber que terminou; arquivos, assinaturas e passos ficam para o plano.

```markdown
## E03 — Cadastro de unidades habitacionais (UHs) — #pendente

**Objetivo:** CRUD de UHs em `/v1/rooms`, persistido, com a permissão `rooms:manage` exigida para escrita.

**Por que agora:** reservas (E05) e disponibilidade (E07) dependem de UHs cadastradas.

**Dependências:** E01, E02.

**Escopo:** API REST de UHs no módulo de hospedagem, migração do banco e contrato OpenAPI. Regras de status de UH em SPEC.md §5.4.

**Fora de escopo:** tarifas (E05), disponibilidade (E07), alterações no módulo de autenticação.

**Critérios de aceite:**

- [ ] endpoints de `/v1/rooms` no contrato OpenAPI e cobertos por testes de integração;
- [ ] número de UH duplicado → 409 no formato de erro padrão;
- [ ] escrita sem `rooms:manage` → 403.

**Validação obrigatória:**

- build, testes e lint com os comandos registrados no handoff de E01 → todos passam.

**Revisão humana:** não

**Risco crítico:** sim

**Notas para o plano:** o padrão de testes de integração com banco foi definido em E01 (ver handoff).
```
