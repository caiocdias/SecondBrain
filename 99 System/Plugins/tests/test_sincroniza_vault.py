"""Testa sincroniza_vault.py com um remoto bare e dois clones do vault."""
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "brain" / "scripts" / "sincroniza_vault.py"
ENV = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")


def git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, env=ENV, check=True).stdout


@unittest.skipUnless(shutil.which("git"), "precisa de git")
class SincronizaVaultTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.remoto = self.tmp / "remoto.git"
        subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(self.remoto)], check=True)
        semente = self.tmp / "semente"
        subprocess.run(["git", "init", "-q", "-b", "main", str(semente)], check=True)
        (semente / "nota.md").write_text("linha original\n", encoding="utf-8")
        git(semente, "add", ".")
        git(semente, "commit", "-q", "-m", "init")
        git(semente, "push", "-q", str(self.remoto), "main")
        self.a = self.clonar("a")
        self.b = self.clonar("b")

    def clonar(self, nome):
        destino = self.tmp / nome
        subprocess.run(["git", "clone", "-q", str(self.remoto), str(destino)], check=True, env=ENV)
        git(destino, "config", "user.name", "t")
        git(destino, "config", "user.email", "t@t")
        return destino

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def rodar(self, modo, vault):
        r = subprocess.run(["python3", "-I", str(SCRIPT), modo, "--vault", str(vault)],
                           capture_output=True, text=True, env=ENV, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    def publicar(self, repo, nome, texto):
        (repo / nome).write_text(texto, encoding="utf-8")
        git(repo, "add", ".")
        git(repo, "commit", "-q", "-m", f"muda {nome}")
        git(repo, "push", "-q")

    def test_inicio_traz_commit_novo(self):
        self.publicar(self.a, "nova.md", "x\n")
        saida = self.rodar("inicio", self.b)
        self.assertTrue((self.b / "nova.md").exists())
        self.assertEqual(saida.strip(), "")

    def test_fim_commita_e_publica_tudo(self):
        (self.b / "outra.md").write_text("y\n", encoding="utf-8")
        (self.b / "nota.md").write_text("linha alterada\n", encoding="utf-8")
        self.rodar("fim", self.b)
        assunto = git(self.b, "log", "origin/main", "-1", "--format=%s")
        self.assertTrue(assunto.startswith("Sincronização automática"), assunto)
        self.assertEqual(git(self.b, "status", "--porcelain").strip(), "")

    def test_fim_sem_mudanca_nao_commita(self):
        antes = git(self.b, "rev-list", "--count", "HEAD")
        self.rodar("fim", self.b)
        self.assertEqual(git(self.b, "rev-list", "--count", "HEAD"), antes)

    def test_inicio_com_mudanca_local_nao_puxa_e_avisa(self):
        self.publicar(self.a, "nova.md", "x\n")
        (self.b / "nota.md").write_text("sujo\n", encoding="utf-8")
        head = git(self.b, "rev-parse", "HEAD")
        saida = self.rodar("inicio", self.b)
        self.assertIn("VAULT:", saida)
        self.assertIn("mudanças locais", saida)
        self.assertEqual(git(self.b, "rev-parse", "HEAD"), head)

    def test_conflito_no_fim_aborta_rebase_e_avisa_no_inicio_seguinte(self):
        self.publicar(self.a, "nota.md", "versão de a\n")
        (self.b / "nota.md").write_text("versão de b\n", encoding="utf-8")
        self.rodar("fim", self.b)
        git_dir = Path(git(self.b, "rev-parse", "--absolute-git-dir").strip())
        self.assertFalse((git_dir / "rebase-merge").exists())
        self.assertFalse((git_dir / "rebase-apply").exists())
        self.assertEqual((self.b / "nota.md").read_text(encoding="utf-8"), "versão de b\n")
        self.assertIn("Sincronização automática", git(self.b, "log", "-1", "--format=%s"))
        self.assertIn("VAULT:", self.rodar("inicio", self.b))

    def test_fim_com_index_lock_nao_faz_nada(self):
        (self.b / "outra.md").write_text("y\n", encoding="utf-8")
        git_dir = Path(git(self.b, "rev-parse", "--absolute-git-dir").strip())
        (git_dir / "index.lock").write_text("", encoding="utf-8")
        head = git(self.b, "rev-parse", "HEAD")
        status = git(self.b, "status", "--porcelain")
        self.rodar("fim", self.b)
        self.assertEqual(git(self.b, "rev-parse", "HEAD"), head)
        (git_dir / "index.lock").unlink()
        self.assertEqual(git(self.b, "status", "--porcelain"), status)

    def test_sem_remoto_sai_em_silencio(self):
        git(self.b, "remote", "set-url", "origin", str(self.tmp / "nao-existe.git"))
        saida = self.rodar("inicio", self.b)
        self.assertIn("VAULT:", saida)
        self.assertIn("pull", saida)

    def git_dir(self, repo):
        return Path(git(repo, "rev-parse", "--absolute-git-dir").strip())

    def test_fim_com_outra_sincronizacao_em_andamento_nao_faz_nada(self):
        (self.b / "outra.md").write_text("y\n", encoding="utf-8")
        (self.git_dir(self.b) / "sincroniza-vault.lock").write_text("123", encoding="utf-8")
        head = git(self.b, "rev-parse", "HEAD")
        self.rodar("fim", self.b)
        self.assertEqual(git(self.b, "rev-parse", "HEAD"), head)

    def test_lock_de_sincronizacao_abandonado_e_ignorado(self):
        (self.b / "outra.md").write_text("y\n", encoding="utf-8")
        trava = self.git_dir(self.b) / "sincroniza-vault.lock"
        trava.write_text("123", encoding="utf-8")
        os.utime(trava, (1, 1))
        self.rodar("fim", self.b)
        self.assertIn("Sincronização automática", git(self.b, "log", "origin/main", "-1", "--format=%s"))
        self.assertFalse(trava.exists())

    def test_fim_com_rebase_alheio_em_andamento_nao_mexe(self):
        (self.b / "outra.md").write_text("y\n", encoding="utf-8")
        rebase = self.git_dir(self.b) / "rebase-merge"
        rebase.mkdir()
        head = git(self.b, "rev-parse", "HEAD")
        self.rodar("fim", self.b)
        self.assertTrue(rebase.exists())
        self.assertEqual(git(self.b, "rev-parse", "HEAD"), head)

    def test_commit_que_nao_foi_publicado_e_reenviado_no_fim_seguinte(self):
        git(self.b, "remote", "set-url", "origin", str(self.tmp / "nao-existe.git"))
        (self.b / "outra.md").write_text("y\n", encoding="utf-8")
        self.rodar("fim", self.b)
        git(self.b, "remote", "set-url", "origin", str(self.remoto))
        self.rodar("fim", self.b)
        remoto = git(self.remoto, "log", "main", "-1", "--format=%s")
        self.assertIn("Sincronização automática", remoto)


if __name__ == "__main__":
    unittest.main()
