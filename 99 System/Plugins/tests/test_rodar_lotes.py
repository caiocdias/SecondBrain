"""Testa rodar_lotes.sh com um `claude` falso: prompt /dev:etapa, modelo pelo risco, regras de parada, limite de uso e linha de corte."""
import os
import shutil
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "dev" / "scripts" / "rodar_lotes.sh"

ROADMAP = """# Roadmap — teste

## Prompt de execução

```text
Execute o roadmap docs/r.md deste repositório.
```

## Índice de etapas

| ID | Etapa | Estado | Dependências |
|---|---|---|---|
| E01 | Primeira | #pendente | — |

## E01 — Primeira — #pendente

**Objetivo:** fazer a primeira coisa.

**Revisão humana:** não
"""

# Cada chamada consome a primeira linha de `respostas`: concluida faz um commit na main.
CLAUDE_FALSO = """#!/usr/bin/env bash
dir="$(dirname "$0")"
{ printf '%s\\n' "$*"; cat; printf '\\n=====\\n'; } >> "$dir/prompts"
r="$(head -1 "$dir/respostas")"; sed -i 1d "$dir/respostas"
case "$r" in
  concluida) git commit -q --allow-empty -m etapa; echo "feito"; echo "LOTE: concluida E01" ;;
  parar) git commit -q --allow-empty -m etapa; bash "$SCRIPT_LOTES" --logs "$LOGS_LOTES" --parar >/dev/null; echo "LOTE: concluida E01" ;;
  limite) echo "Claude usage limit reached"; exit 1 ;;
  mudo) echo "sem linha" ;;
  dorme) sleep 30; git commit -q --allow-empty -m etapa; echo "LOTE: concluida E01" ;;
  *) echo "LOTE: $r -" ;;
esac
"""


# No Windows, o bash do PATH do Git Bash; "bash" puro pode cair no bash.exe do WSL, em System32.
BASH = shutil.which("bash")


@unittest.skipUnless(BASH and shutil.which("git"), "precisa de bash e git (Linux ou Git Bash)")
class RodarLotesTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.repo = self.tmp / "repo"
        (self.repo / "docs").mkdir(parents=True)
        for nome in ("r.md", "s.md"):
            (self.repo / "docs" / nome).write_text(ROADMAP.replace("r.md", nome), encoding="utf-8")
        g = ["git", "-C", str(self.repo)]
        subprocess.run(g + ["init", "-q", "-b", "main"], check=True)
        subprocess.run(g + ["-c", "user.name=t", "-c", "user.email=t@t", "add", "."], check=True)
        subprocess.run(g + ["-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "init"], check=True)
        self.bin = self.tmp / "bin"
        self.bin.mkdir()
        falso = self.bin / "claude"
        falso.write_text(CLAUDE_FALSO, encoding="utf-8")
        falso.chmod(0o755)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def rodar(self, respostas, *args, **extra_env):
        (self.bin / "respostas").write_text("\n".join(respostas) + "\n", encoding="utf-8")
        env = dict(os.environ, **extra_env, CLAUDE_BIN=str(self.bin / "claude"), LOTES_PAUSA_S="0",
                   SCRIPT_LOTES=str(SCRIPT), LOGS_LOTES=str(self.tmp / "logs"),
                   GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")
        cmd = [BASH, str(SCRIPT), "--logs", str(self.tmp / "logs"), *args]
        return subprocess.run(cmd, env=env, capture_output=True, text=True)

    def chamadas(self):
        p = self.bin / "prompts"
        return p.read_text(encoding="utf-8").count("=====") if p.exists() else 0

    def risco_critico(self, nome="r.md"):
        g = ["git", "-C", str(self.repo), "-c", "user.name=t", "-c", "user.email=t@t"]
        arq = self.repo / "docs" / nome
        arq.write_text(arq.read_text(encoding="utf-8").replace("**Revisão humana:** não",
                       "**Revisão humana:** não\n\n**Risco crítico:** sim"), encoding="utf-8")
        subprocess.run(g + ["commit", "-q", "-am", "risco"], check=True)

    def test_prompt_e_a_skill_etapa_com_a_nota(self):
        r = self.rodar(["concluida"], str(self.repo), "docs/r.md")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        prompt = (self.bin / "prompts").read_text(encoding="utf-8")
        self.assertIn("/dev:etapa docs/r.md", prompt)
        self.assertIn("Modo não interativo", prompt)
        self.assertIn("Não use AskUserQuestion", prompt)
        self.assertIn("--permission-mode auto", prompt)
        self.assertNotIn("--agent", prompt)
        # O prompt vai pela entrada padrão, não como argumento (no Git Bash, argumento pode virar caminho).
        self.assertNotIn("/dev:etapa", prompt.splitlines()[0])

    def test_etapa_comum_usa_sonnet_medium(self):
        self.rodar(["concluida"], str(self.repo), "docs/r.md")
        args = (self.bin / "prompts").read_text(encoding="utf-8").splitlines()[0]
        self.assertIn("--model sonnet --effort medium", args)

    def test_etapa_com_risco_critico_usa_opus_high(self):
        self.risco_critico()
        self.rodar(["concluida"], str(self.repo), "docs/r.md")
        args = (self.bin / "prompts").read_text(encoding="utf-8").splitlines()[0]
        self.assertIn("--model opus --effort high", args)

    def test_modelo_explicito_prevalece(self):
        self.risco_critico()
        self.rodar(["concluida"], "--modelo", "haiku", str(self.repo), "docs/r.md")
        args = (self.bin / "prompts").read_text(encoding="utf-8").splitlines()[0]
        self.assertIn("--model haiku --effort medium", args)

    def test_roadmap_antigo_com_prompt_de_execucao_funciona(self):
        r = self.rodar(["concluida"], str(self.repo), "docs/r.md")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        prompt = (self.bin / "prompts").read_text(encoding="utf-8")
        self.assertNotIn("Execute o roadmap", prompt)

    def test_concluida_repete_ate_n(self):
        r = self.rodar(["concluida", "concluida", "concluida"], str(self.repo), "docs/r.md:2")
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertEqual(self.chamadas(), 2)

    def test_sem_etapa_passa_ao_proximo_roadmap(self):
        r = self.rodar(["sem-etapa", "concluida"], str(self.repo), "docs/r.md:3", "docs/s.md:1")
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("/dev:etapa docs/s.md", (self.bin / "prompts").read_text(encoding="utf-8"))

    def test_bloqueada_encerra(self):
        r = self.rodar(["bloqueada", "concluida"], str(self.repo), "docs/r.md:3", "docs/s.md:1")
        self.assertEqual(r.returncode, 6)
        self.assertEqual(self.chamadas(), 1)

    def test_revisao_humana_encerra(self):
        r = self.rodar(["revisao", "concluida"], str(self.repo), "docs/r.md:3")
        self.assertEqual(r.returncode, 7)
        self.assertEqual(self.chamadas(), 1)

    def test_revisao_nao_para_anota_e_segue(self):
        r = self.rodar(["revisao", "concluida"], "--revisao-nao-para", str(self.repo), "docs/r.md:2")
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertEqual(self.chamadas(), 2)
        pendentes = (self.tmp / "logs" / "REVISOES-PENDENTES.md").read_text(encoding="utf-8")
        self.assertIn("docs/r.md", pendentes)

    def test_limite_de_uso_espera_e_repete_sem_contar(self):
        r = self.rodar(["limite", "concluida"], str(self.repo), "docs/r.md:1")
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertEqual(self.chamadas(), 2)
        self.assertIn("limite de uso", r.stdout)

    def test_sem_linha_lote_e_sem_merge_encerra(self):
        r = self.rodar(["mudo", "concluida"], str(self.repo), "docs/r.md:3")
        self.assertEqual(r.returncode, 6)
        self.assertEqual(self.chamadas(), 1)

    def test_branch_do_roadmap_nao_integrada_vale(self):
        g = ["git", "-C", str(self.repo), "-c", "user.name=t", "-c", "user.email=t@t"]
        subprocess.run(g + ["checkout", "-q", "-b", "roadmap/r"], check=True)
        self.risco_critico()
        subprocess.run(g + ["checkout", "-q", "main"], check=True)
        r = self.rodar(["concluida"], str(self.repo), "docs/r.md")
        self.assertEqual(r.returncode, 0, r.stdout)
        prompt = (self.bin / "prompts").read_text(encoding="utf-8")
        self.assertIn("--model opus --effort high", prompt.splitlines()[0])
        self.assertIn("o estado do roadmap que vale é o dela", prompt)

    def test_roadmap_inexistente_e_pulado(self):
        r = self.rodar(["concluida"], str(self.repo), "docs/nao-existe.md:2", "docs/r.md:1")
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertEqual(self.chamadas(), 1)
        self.assertIn("roadmap ainda não existe", r.stdout)

    def test_arquiteto_roda_o_prompt_do_arquivo_e_segue(self):
        g = ["git", "-C", str(self.repo), "-c", "user.name=t", "-c", "user.email=t@t"]
        (self.repo / "docs" / "rodada.md").write_text("Faça a análise da rodada.\n", encoding="utf-8")
        subprocess.run(g + ["add", "."], check=True)
        subprocess.run(g + ["commit", "-q", "-m", "prompt"], check=True)
        r = self.rodar(["concluida", "concluida"], str(self.repo), "arquiteto:docs/rodada.md", "docs/r.md:1")
        self.assertEqual(r.returncode, 0, r.stdout)
        partes = (self.bin / "prompts").read_text(encoding="utf-8").split("=====")
        self.assertIn("Faça a análise da rodada.", partes[0])
        self.assertNotIn("--agent", partes[0])
        self.assertIn("--model opus --effort high", partes[0])
        self.assertIn("commite na branch atual", partes[0])
        self.assertIn("/dev:etapa docs/r.md", partes[1])

    def test_arquiteto_sem_commit_encerra(self):
        g = ["git", "-C", str(self.repo), "-c", "user.name=t", "-c", "user.email=t@t"]
        (self.repo / "docs" / "rodada.md").write_text("Análise.\n", encoding="utf-8")
        subprocess.run(g + ["add", "."], check=True)
        subprocess.run(g + ["commit", "-q", "-m", "prompt"], check=True)
        (self.repo / "docs" / "r.md").write_text("alterado sem commit\n", encoding="utf-8")
        r = self.rodar(["sem-etapa", "concluida"], str(self.repo), "arquiteto:docs/rodada.md", "docs/s.md:1")
        self.assertEqual(r.returncode, 6, r.stdout)
        self.assertEqual(self.chamadas(), 1)

    def test_parar_encerra_depois_da_sessao_atual(self):
        r = self.rodar(["parar", "concluida"], str(self.repo), "docs/r.md:3", "docs/s.md:1")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.chamadas(), 1)
        self.assertIn("parada pedida", r.stdout)

    def test_parar_de_outro_repositorio_nao_encerra(self):
        outro = self.tmp / "outro"
        outro.mkdir()
        (self.bin / "respostas").write_text("", encoding="utf-8")
        subprocess.run([BASH, str(SCRIPT), "--logs", str(self.tmp / "logs"), "--parar", str(outro)], check=True)
        r = self.rodar(["concluida", "concluida"], str(self.repo), "docs/r.md:2")
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertEqual(self.chamadas(), 2)

    def test_parar_antigo_nao_vale_para_laco_novo(self):
        logs = self.tmp / "logs"
        logs.mkdir()
        (logs / "PARAR").touch()
        os.utime(logs / "PARAR", (1, 1))
        r = self.rodar(["concluida"], str(self.repo), "docs/r.md:1")
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertEqual(self.chamadas(), 1)

    def test_instrucoes_vao_ao_prompt_de_cada_sessao(self):
        arq = self.tmp / "instrucoes.md"
        arq.write_text("Autorizo X nesta cadeia.\n", encoding="utf-8")
        r = self.rodar(["concluida", "concluida"], "--instrucoes", str(arq), str(self.repo), "docs/r.md:2")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        partes = (self.bin / "prompts").read_text(encoding="utf-8").split("=====")
        self.assertIn("Autorizo X nesta cadeia.", partes[0])
        self.assertIn("Autorizo X nesta cadeia.", partes[1])

    def test_trava_de_pasta_recusa_laco_vivo_e_assume_laco_morto(self):
        trava = self.tmp / "logs" / ".repo.lockdir"
        trava.mkdir(parents=True)
        vivo = subprocess.Popen([BASH, "-c", "echo $$; exec sleep 30"], stdout=subprocess.PIPE, text=True)
        try:
            (trava / "pid").write_text(vivo.stdout.readline().strip(), encoding="utf-8")
            r = self.rodar(["concluida"], str(self.repo), "docs/r.md:1", LOTES_SEM_FLOCK="1")
            self.assertEqual(r.returncode, 3, r.stdout + r.stderr)
            self.assertEqual(self.chamadas(), 0)
        finally:
            vivo.kill()
            vivo.wait()
            vivo.stdout.close()
        (trava / "pid").write_text("999999", encoding="utf-8")
        r = self.rodar(["concluida"], str(self.repo), "docs/r.md:1", LOTES_SEM_FLOCK="1")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.chamadas(), 1)
        self.assertFalse(trava.exists())

    def test_linha_de_corte_no_passado_nao_abre_sessao(self):
        r = self.rodar(["concluida"], "--ate", "2000-01-01 00:00", str(self.repo), "docs/r.md")
        self.assertEqual(r.returncode, 0)
        self.assertEqual(self.chamadas(), 0)
        self.assertIn("linha de corte", r.stdout)

    def test_limite_interrompe_a_sessao_sem_mexer_na_principal(self):
        antes = subprocess.run(["git", "-C", str(self.repo), "rev-parse", "main"], capture_output=True, text=True).stdout
        inicio = time.monotonic()
        r = self.rodar(["dorme", "concluida"], "--limite", f"@{int(time.time()) + 3}", str(self.repo), "docs/r.md:2")
        self.assertLess(time.monotonic() - inicio, 25)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.chamadas(), 1)
        self.assertIn("limite", r.stdout)
        depois = subprocess.run(["git", "-C", str(self.repo), "rev-parse", "main"], capture_output=True, text=True).stdout
        self.assertEqual(antes, depois)

    def test_limite_no_passado_nao_abre_sessao(self):
        r = self.rodar(["concluida"], "--limite", "2000-01-01 00:00", str(self.repo), "docs/r.md")
        self.assertEqual(r.returncode, 0)
        self.assertEqual(self.chamadas(), 0)


if __name__ == "__main__":
    unittest.main()
