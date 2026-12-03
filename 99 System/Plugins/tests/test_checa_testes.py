"""Testa checa_testes.py num repositório git temporário."""
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "dev" / "scripts" / "checa_testes.py"
ENV = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")

TESTE = """import pytest


def test_a():
    assert soma(1, 1) == 2


def test_b():
    assert soma(2, 2) == 4
"""


@unittest.skipUnless(shutil.which("git"), "precisa de git")
class ChecaTestesTest(unittest.TestCase):
    def setUp(self):
        self.repo = Path(tempfile.mkdtemp())
        self.git("init", "-q", "-b", "main")
        self.escrever("tests/test_a.py", TESTE)
        self.escrever("src/soma.py", "def soma(a, b):\n    return a + b\n")
        self.base = self.commit()

    def tearDown(self):
        shutil.rmtree(self.repo, ignore_errors=True)

    def git(self, *args):
        return subprocess.run(["git", "-C", str(self.repo), *args], capture_output=True, text=True,
                              env=ENV, check=True).stdout

    def escrever(self, caminho, texto):
        arq = self.repo / caminho
        arq.parent.mkdir(parents=True, exist_ok=True)
        arq.write_text(texto, encoding="utf-8")

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "c")
        return self.git("rev-parse", "HEAD").strip()

    def checar(self, base=None):
        r = subprocess.run(["python3", "-I", str(SCRIPT), "--base", base or self.base, "--repo", str(self.repo)],
                           capture_output=True, text=True, encoding="utf-8")
        return r.returncode, r.stdout + r.stderr

    def test_remover_funcao_de_teste_aponta(self):
        self.escrever("tests/test_a.py", TESTE.split("\n\ndef test_b")[0] + "\n")
        self.commit()
        rc, saida = self.checar()
        self.assertEqual(rc, 1)
        self.assertIn("TESTE_REMOVIDO tests/test_a.py", saida)

    def test_remover_assert_aponta(self):
        self.escrever("tests/test_a.py", TESTE.replace("    assert soma(2, 2) == 4\n", "    pass\n"))
        self.commit()
        rc, saida = self.checar()
        self.assertEqual(rc, 1)
        self.assertIn("ASSERCAO_REMOVIDA tests/test_a.py", saida)

    def test_adicionar_skip_aponta(self):
        self.escrever("tests/test_a.py", TESTE.replace("def test_b", "@pytest.mark.skip\ndef test_b"))
        self.commit()
        rc, saida = self.checar()
        self.assertEqual(rc, 1)
        self.assertIn("SKIP_ADICIONADO tests/test_a.py", saida)

    def test_mudanca_so_em_producao_e_limpa(self):
        self.escrever("src/soma.py", "def soma(a, b):\n    return b + a\n")
        self.commit()
        self.assertEqual(self.checar(), (0, "checa_testes: limpo\n"))

    def test_renomear_teste_mantendo_contagem_e_limpo(self):
        self.escrever("tests/test_a.py", TESTE.replace("def test_b", "def test_soma_de_dois"))
        self.commit()
        rc, saida = self.checar()
        self.assertEqual(rc, 0, saida)

    def test_rev_invalida_sai_2(self):
        rc, _ = self.checar(base="nao-existe")
        self.assertEqual(rc, 2)


if __name__ == "__main__":
    unittest.main()
