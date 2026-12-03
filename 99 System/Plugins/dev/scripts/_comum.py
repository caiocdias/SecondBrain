"""Partes comuns dos hooks do plugin dev: raiz do repositório e .claude/verificacao.json."""
import json
import os
import shutil
import subprocess
from pathlib import Path

CONFIG = Path(".claude") / "verificacao.json"


def git(repo: Path, *args: str, env: dict | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True,
                          encoding="utf-8", errors="replace", env=env)


def raiz(cwd: str) -> Path | None:
    r = git(Path(cwd), "rev-parse", "--show-toplevel")
    return Path(r.stdout.strip()) if r.returncode == 0 and r.stdout.strip() else None


def ler_config(cwd: str) -> tuple[Path, dict] | None:
    """(raiz, configuração) do repositório de `cwd`, ou None sem repositório ou sem verificacao.json."""
    topo = raiz(cwd)
    if topo is None or not (topo / CONFIG).is_file():
        return None
    cfg = json.loads((topo / CONFIG).read_text(encoding="utf-8"))
    return (topo, cfg) if isinstance(cfg, dict) else None


def bash() -> str | None:
    """O bash que roda os comandos do projeto: o do hook (Git Bash no Windows) ou o do PATH."""
    shell = os.environ.get("SHELL", "")
    if shell.endswith(("bash", "bash.exe")) and Path(shell).exists():
        return shell
    return shutil.which("bash")
