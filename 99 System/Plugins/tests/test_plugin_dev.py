"""Regras do plugin dev: sem menção ao brain (seguro no BoletimDiario), tamanhos e forma da skill etapa e do revisor."""
import re
import unittest
from pathlib import Path

DEV = Path(__file__).resolve().parent.parent / "dev"
ETAPA = DEV / "skills" / "etapa" / "SKILL.md"
REVISOR = DEV / "agents" / "revisor.md"
PROIBIDAS = re.compile(r"\bbrain\b|second brain|\bvault\b|\binbox\b|00 inbox", re.IGNORECASE)


def frontmatter(arq):
    m = re.match(r"---\n(.*?)\n---\n", arq.read_text(encoding="utf-8"), re.S)
    assert m, f"{arq} sem frontmatter"
    return m.group(1)


class PluginDevTest(unittest.TestCase):
    def test_plugin_dev_nao_menciona_o_brain(self):
        achados = []
        for arq in DEV.rglob("*"):
            if arq.is_file() and "__pycache__" not in arq.parts:
                for n, linha in enumerate(arq.read_text(encoding="utf-8").splitlines(), 1):
                    if PROIBIDAS.search(linha):
                        achados.append(f"{arq.relative_to(DEV)}:{n}: {linha.strip()[:80]}")
        self.assertEqual(achados, [])

    def test_tamanhos(self):
        self.assertLessEqual(len(ETAPA.read_text(encoding="utf-8").splitlines()), 150)
        self.assertLessEqual(len(REVISOR.read_text(encoding="utf-8").splitlines()), 60)

    def test_revisor_so_le(self):
        fm = frontmatter(REVISOR)
        self.assertIn("name: revisor", fm)
        self.assertIn("tools: Read, Grep, Glob", fm)
        self.assertIn("model: opus", fm)
        self.assertIn("effort: medium", fm)

    def test_etapa_exige_linha_lote_e_le_so_o_trecho(self):
        corpo = ETAPA.read_text(encoding="utf-8")
        self.assertIn("name: etapa", frontmatter(ETAPA))
        self.assertIn("LOTE:", corpo)
        self.assertIn("trecho_roadmap.py", corpo)
        self.assertIn("checa_testes.py", corpo)
        self.assertIn("revisor", corpo)


if __name__ == "__main__":
    unittest.main()
