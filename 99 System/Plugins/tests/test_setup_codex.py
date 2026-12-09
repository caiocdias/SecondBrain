"""Testa o instalador do Codex com um perfil de usuário isolado."""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SOURCE = Path(__file__).resolve().parents[1] / "codex"


class SetupCodexTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="setup-codex-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.home = self.root / "usuario"
        self.codex = self.root / "preferencias do codex"
        self.skills = self.codex / "skills"
        self.codex.mkdir()
        self.env = dict(os.environ, HOME=str(self.home), USERPROFILE=str(self.home), CODEX_HOME=str(self.codex))

    def run_setup(self, *args, source=SOURCE, expected=0):
        result = subprocess.run(
            [sys.executable, "-X", "utf8", "-I", str(source / "setup.py"), *args],
            cwd=self.root,
            env=self.env,
            capture_output=True,
            encoding="utf-8",
            timeout=20,
        )
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        return result.stdout + result.stderr

    def test_check_install_idempotence_and_existing_preferences(self):
        agents = self.codex / "AGENTS.md"
        original = "\ufeff# Preferências\r\n\r\nRegra já existente.\r\n".encode("utf-8")
        agents.write_bytes(original)
        config = self.codex / "config.toml"
        config.write_bytes(b'model_reasoning_effort = "xhigh"\n')
        self.run_setup("--check", expected=1)
        self.assertEqual(agents.read_bytes(), original)
        self.assertFalse(self.skills.exists())

        self.run_setup()
        installed = agents.read_bytes()
        self.assertTrue(installed.startswith(original))
        self.assertEqual(config.read_bytes(), b'model_reasoning_effort = "xhigh"\n')
        self.assertEqual(
            {skill.parent.name for skill in self.skills.glob("*/SKILL.md")},
            {skill.parent.name for skill in (SOURCE / "skills").glob("*/SKILL.md")},
        )
        self.run_setup("--check")
        self.run_setup()
        self.assertEqual(agents.read_bytes(), installed)

    def test_move_updates_paths_and_skill_edits(self):
        vault = self.root / "novo vault"
        source = vault / "99 System" / "Plugins" / "codex"
        shutil.copytree(SOURCE, source)
        skill = source / "skills" / "etapa" / "SKILL.md"
        self.run_setup()
        with skill.open("a", encoding="utf-8") as handle:
            handle.write("\nRegra nova do repositório.\n")

        self.run_setup("--check", source=source, expected=1)
        self.run_setup(source=source)
        installed = (self.skills / "etapa" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn(vault.as_posix(), installed)
        self.assertIn("Regra nova do repositório.", installed)
        self.run_setup("--check", source=source)

    def test_collision_preserves_existing_skill_and_aborts_before_writing(self):
        foreign = self.skills / "roadmap" / "SKILL.md"
        foreign.parent.mkdir(parents=True)
        foreign.write_text("Minha skill independente.\n", encoding="utf-8")
        self.run_setup(expected=2)
        self.assertEqual(foreign.read_text(encoding="utf-8"), "Minha skill independente.\n")
        self.assertEqual(list(self.skills.glob("*/SKILL.md")), [foreign])
        self.assertFalse((self.codex / "AGENTS.md").exists())

    def test_incomplete_markers_leave_installation_unmodified(self):
        agents = self.codex / "AGENTS.md"
        original = "<!-- second-brain-codex:begin -->\nInstruções existentes.\n"
        agents.write_text(original, encoding="utf-8")
        self.run_setup(expected=2)
        self.assertEqual(agents.read_text(encoding="utf-8"), original)
        self.assertFalse(self.skills.exists())
