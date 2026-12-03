"""Testa check_roadmap.py (template novo e roadmap antigo) e trecho_roadmap.py (escolha da etapa e risco)."""
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

DEV = Path(__file__).resolve().parent.parent / "dev"
TEMPLATE = DEV / "skills" / "roadmap" / "references" / "template.md"
CHECKER = DEV / "scripts" / "check_roadmap.py"
TRECHO = DEV / "scripts" / "trecho_roadmap.py"

PROTOCOLO_ANTIGO = """## Protocolo de execução

Papéis: orquestrador, desenvolvedor, testador, revisor-seguranca, revisor-arquitetura.

## Prompt de execução

```text
Execute o roadmap docs/r.md com o orquestrador.
```

"""


def esqueleto():
    m = re.search(r"^````markdown\n(.*?)^````$", TEMPLATE.read_text(encoding="utf-8"), re.S | re.M)
    assert m, "bloco ````markdown não encontrado no template"
    return m.group(1)


def etapa(sid, tag, deps, extra="", handoff="—"):
    return f"""## {sid} — Etapa {sid} — {tag}

**Objetivo:** fazer {sid}.{extra}

**Dependências:** {deps or "nenhuma"}.

**Critérios de aceite:**

- [ ] {sid} feito.

**Validação obrigatória:**

- `make test` → verde.

**Revisão humana:** não

**Bloqueios:** Nenhum bloqueio conhecido.

**Evidências e handoff:**

- Notas para a próxima etapa: {handoff}

"""


def roadmap(etapas, protocolo=""):
    linhas = ["| ID | Etapa | Estado | Dependências |", "|---|---|---|---|"]
    for sid, tag, deps, *_ in etapas:
        linhas.append(f"| {sid} | Etapa {sid} | {tag} | {deps or '—'} |")
    corpo = "".join(etapa(*e) for e in etapas)
    return f"# Roadmap — teste\n\n## Objetivo\n\nTestar.\n\n{protocolo}## Índice de etapas\n\n" + \
        "\n".join(linhas) + "\n\n" + corpo


def rodar(script, conteudo, *args):
    with tempfile.TemporaryDirectory() as d:
        arq = Path(d) / "roadmap-teste.md"
        arq.write_text(conteudo, encoding="utf-8")
        r = subprocess.run(["python3", "-I", str(script), str(arq), *args],
                           capture_output=True, text=True, encoding="utf-8")
        return r.returncode, r.stdout + r.stderr


TRES = [("E01", "#concluida", "", "", "HANDOFF-E01"), ("E02", "#pendente", "E01"), ("E03", "#pendente", "E02")]


class CheckRoadmapTest(unittest.TestCase):
    def test_template_novo_passa_sem_erros(self):
        texto = esqueleto()
        self.assertIn("**Risco crítico:**", texto)
        self.assertNotIn("orquestrador", texto)
        rc, saida = rodar(CHECKER, texto)
        # O esqueleto tem E02 e E03 só no índice (erro esperado); nada pode reclamar de protocolo nem de risco.
        erros = [l for l in saida.splitlines() if l.startswith("ERRO")]
        self.assertFalse([l for l in erros if re.search(r"protocolo|prompt|risco", l, re.I)], saida)

    def test_roadmap_antigo_com_protocolo_de_souls_passa_sem_erros(self):
        rc, saida = rodar(CHECKER, roadmap(TRES, PROTOCOLO_ANTIGO))
        self.assertEqual(rc, 0, saida)

    def test_roadmap_sem_protocolo_passa_sem_erros(self):
        rc, saida = rodar(CHECKER, roadmap(TRES))
        self.assertEqual(rc, 0, saida)

    def test_risco_critico_invalido_e_erro(self):
        texto = roadmap(TRES).replace("**Revisão humana:** não", "**Revisão humana:** não\n\n**Risco crítico:** talvez", 1)
        rc, saida = rodar(CHECKER, texto)
        self.assertEqual(rc, 1)
        self.assertIn("Risco crítico", saida)


class TrechoRoadmapTest(unittest.TestCase):
    def test_escolhe_primeira_elegivel_e_inclui_handoff_da_dependencia(self):
        rc, saida = rodar(TRECHO, roadmap(TRES))
        self.assertEqual(rc, 0, saida)
        self.assertIn("## E02", saida)
        self.assertIn("HANDOFF-E01", saida)
        self.assertNotIn("## E03", saida)

    def test_em_andamento_tem_prioridade(self):
        etapas = [("E01", "#concluida", ""), ("E02", "#pendente", "E01"), ("E03", "#em-andamento", "E01")]
        rc, saida = rodar(TRECHO, roadmap(etapas))
        self.assertIn("## E03", saida)
        self.assertNotIn("## E02", saida)

    def test_etapa_explicita(self):
        rc, saida = rodar(TRECHO, roadmap(TRES), "--etapa", "E03")
        self.assertIn("## E03", saida)

    def test_nao_devolve_protocolo_antigo(self):
        rc, saida = rodar(TRECHO, roadmap(TRES, PROTOCOLO_ANTIGO))
        self.assertEqual(rc, 0, saida)
        self.assertNotIn("orquestrador", saida)
        self.assertIn("## Objetivo", saida)

    def test_risco_pelo_campo(self):
        texto = roadmap(TRES).replace("fazer E02.", "fazer E02.\n\n**Risco crítico:** sim")
        self.assertEqual(rodar(TRECHO, texto, "--risco"), (0, "sim\n"))

    def test_campo_prevalece_sobre_palavra_chave(self):
        texto = roadmap(TRES).replace("fazer E02.", "fazer E02 com autorização.\n\n**Risco crítico:** não")
        self.assertEqual(rodar(TRECHO, texto, "--risco"), (0, "não\n"))

    def test_risco_por_palavra_chave_sem_campo(self):
        texto = roadmap(TRES).replace("fazer E02.", "fazer E02 com regra de autorização.")
        self.assertEqual(rodar(TRECHO, texto, "--risco"), (0, "sim\n"))

    def test_sem_risco(self):
        self.assertEqual(rodar(TRECHO, roadmap(TRES), "--risco"), (0, "não\n"))

    def test_vocabulario_do_dominio_nao_e_risco(self):
        texto = roadmap(TRES).replace("fazer E02.", "fazer E02: cadastro de tarifas e cobrança de diárias.")
        self.assertEqual(rodar(TRECHO, texto, "--risco"), (0, "não\n"))

    def test_palavra_chave_no_handoff_nao_conta(self):
        etapas = [("E01", "#concluida", ""), ("E02", "#pendente", "E01", "", "revisar a autorização depois")]
        self.assertEqual(rodar(TRECHO, roadmap(etapas), "--risco"), (0, "não\n"))

    def test_sem_etapa_sai_3(self):
        etapas = [("E01", "#concluida", ""), ("E02", "#bloqueada", "E01")]
        rc, saida = rodar(TRECHO, roadmap(etapas))
        self.assertEqual(rc, 3)
        self.assertIn("SEM-ETAPA", saida)


if __name__ == "__main__":
    unittest.main()
