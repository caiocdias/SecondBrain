"""Testa os hooks verifica.py (Stop) e filtra_saida.py (PreToolUse) num repositório temporário."""
import json
import os
import shutil
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "dev" / "scripts"
ENV = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")
CEM_LINHAS = 'python3 -c "import sys; [print(i) for i in range(100)]; sys.exit(1)"'
BASH = os.environ.get("SHELL") if os.environ.get("SHELL", "").endswith(("bash", "bash.exe")) else shutil.which("bash")


class RepoTemporario(unittest.TestCase):
    def setUp(self):
        self.repo = Path(tempfile.mkdtemp())
        subprocess.run(["git", "-C", str(self.repo), "init", "-q", "-b", "main"], check=True)
        (self.repo / ".gitignore").write_text("conta.txt\n", encoding="utf-8")
        (self.repo / "app.py").write_text("x = 1\n", encoding="utf-8")
        (self.repo / "README.md").write_text("# app\n", encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "init")

    def tearDown(self):
        shutil.rmtree(self.repo, ignore_errors=True)

    def git(self, *args):
        subprocess.run(["git", "-C", str(self.repo), *args], check=True, env=ENV, capture_output=True)

    def configurar(self, **cfg):
        (self.repo / ".claude").mkdir(exist_ok=True)
        (self.repo / ".claude" / "verificacao.json").write_text(json.dumps(cfg), encoding="utf-8")

    def hook(self, script, entrada, *args):
        r = subprocess.run(["python3", "-I", str(SCRIPTS / script), *args], input=json.dumps(entrada),
                           capture_output=True, text=True, encoding="utf-8", timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout


@unittest.skipUnless(shutil.which("git"), "precisa de git")
class VerificaTest(RepoTemporario):
    def stop(self, ativo=False, editou=True):
        if editou:
            self.hook("verifica.py", {"cwd": str(self.repo), "hook_event_name": "PostToolUse", "tool_name": "Edit"},
                      "marca")
        return self.hook("verifica.py", {"cwd": str(self.repo), "stop_hook_active": ativo, "hook_event_name": "Stop"})

    def contagem(self):
        arq = self.repo / "conta.txt"
        return len(arq.read_text(encoding="utf-8").splitlines()) if arq.exists() else 0

    def test_sem_edicao_no_turno_nao_roda(self):
        self.configurar(rapida="echo x >> conta.txt", gate="true")
        self.assertEqual(self.stop(editou=False), "")
        self.assertEqual(self.contagem(), 0)

    def test_estado_corrompido_nao_desliga_o_hook(self):
        self.configurar(rapida=CEM_LINHAS, gate="true")
        git_dir = self.repo / ".git"
        (git_dir / "dev-verificacao.json").write_text("{corrompido", encoding="utf-8")
        self.assertIn("block", self.stop())

    def test_sem_config_nao_faz_nada(self):
        self.assertEqual(self.stop(), "")

    def test_rapida_passa_grava_verde_e_nao_roda_de_novo(self):
        self.configurar(rapida="echo x >> conta.txt", gate="true")
        self.assertEqual(self.stop(), "")
        self.assertEqual(self.stop(), "")
        self.assertEqual(self.contagem(), 1)

    def test_arquivo_novo_nao_rastreado_faz_rodar_de_novo(self):
        self.configurar(rapida="echo x >> conta.txt", gate="true")
        self.stop()
        (self.repo / "novo.py").write_text("y = 2\n", encoding="utf-8")
        self.stop()
        self.assertEqual(self.contagem(), 2)

    def test_rapida_falha_bloqueia_com_cauda(self):
        self.configurar(rapida=CEM_LINHAS, gate="true")
        saida = json.loads(self.stop())
        self.assertEqual(saida["decision"], "block")
        self.assertIn("99", saida["reason"])
        self.assertNotIn("\n0\n", saida["reason"])

    def test_falha_repetida_para_de_bloquear_apos_2(self):
        self.configurar(rapida=CEM_LINHAS, gate="true")
        self.assertIn("block", self.stop())
        self.assertIn("block", self.stop(ativo=True))
        self.assertEqual(self.stop(ativo=True), "")

    def test_timeout_bloqueia_com_tempo_esgotado(self):
        self.configurar(rapida='python3 -c "import time; time.sleep(5)"', gate="true", timeout_s=1)
        inicio = time.monotonic()
        saida = json.loads(self.stop())
        self.assertLess(time.monotonic() - inicio, 4)
        self.assertIn("tempo esgotado", saida["reason"])

    def test_so_markdown_mudou_nao_roda(self):
        self.configurar(rapida="echo x >> conta.txt", gate="true")
        self.stop()
        (self.repo / "README.md").write_text("# app\n\nmais texto\n", encoding="utf-8")
        self.assertEqual(self.stop(), "")
        self.assertEqual(self.contagem(), 1)


@unittest.skipUnless(shutil.which("git") and BASH, "precisa de git e bash")
class FiltraSaidaTest(RepoTemporario):
    def pre(self, comando):
        return self.hook("filtra_saida.py", {"cwd": str(self.repo), "hook_event_name": "PreToolUse",
                                             "tool_name": "Bash", "tool_input": {"command": comando}})

    def test_comando_declarado_e_reescrito(self):
        self.configurar(rapida="./gradlew test", gate="./gradlew build")
        novo = json.loads(self.pre("  ./gradlew build --info"))["hookSpecificOutput"]["updatedInput"]["command"]
        self.assertIn("./gradlew build --info", novo)
        self.assertIn("tail -n 60", novo)

    def test_reescrita_preserva_os_outros_campos(self):
        self.configurar(rapida="./gradlew test", gate="./gradlew build")
        entrada = {"cwd": str(self.repo), "hook_event_name": "PreToolUse", "tool_name": "Bash",
                   "tool_input": {"command": "./gradlew build", "timeout": 600000, "description": "gate"}}
        novo = json.loads(self.hook("filtra_saida.py", entrada))["hookSpecificOutput"]["updatedInput"]
        self.assertEqual(novo["timeout"], 600000)
        self.assertEqual(novo["description"], "gate")

    def test_outro_comando_passa_intacto(self):
        self.configurar(rapida="./gradlew test", gate="./gradlew build")
        self.assertEqual(self.pre("git status"), "")

    def test_reescrito_preserva_codigo_de_saida(self):
        cmd = 'python3 -c "import sys; [print(i) for i in range(100)]; sys.exit(3)"'
        self.configurar(rapida=cmd, gate="true")
        novo = json.loads(self.pre(cmd))["hookSpecificOutput"]["updatedInput"]["command"]
        r = subprocess.run([BASH, "-c", novo], capture_output=True, text=True, cwd=self.repo)
        self.assertEqual(r.returncode, 3)
        self.assertLessEqual(len(r.stdout.splitlines()), 61)
        self.assertIn("99", r.stdout)


if __name__ == "__main__":
    unittest.main()
