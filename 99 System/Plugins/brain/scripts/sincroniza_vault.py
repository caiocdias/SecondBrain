#!/usr/bin/env python3
"""Hook do plugin brain que mantém o vault igual nos computadores do usuário.

Uso (hooks.json do plugin):

    sincroniza_vault.py inicio [--vault DIR]   # SessionStart: git pull
    sincroniza_vault.py fim [--vault DIR]      # SessionEnd: commit de tudo, pull --rebase e push

O vault padrão é o primeiro ancestral deste script com AGENTS.md e 99 System/.
Nunca falha a sessão: sai sempre com 0. Um problema no fim (conflito, push recusado) fica
num arquivo dentro do .git e é mostrado no início da sessão seguinte, junto com os do início.
"""

import datetime
import json
import os
import socket
import subprocess
import sys
from pathlib import Path

TIMEOUT_S = 8
AVISO = "sincroniza-vault-aviso"


def achar_vault() -> Path | None:
    for pai in Path(__file__).resolve().parents:
        if (pai / "AGENTS.md").is_file() and (pai / "99 System").is_dir():
            return pai
    return None


def git(vault: Path, *args: str) -> subprocess.CompletedProcess:
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    return subprocess.run(["git", "-C", str(vault), *args], capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=TIMEOUT_S, env=env)


def git_dir(vault: Path) -> Path:
    return Path(git(vault, "rev-parse", "--absolute-git-dir").stdout.strip())


def primeira_linha(r: subprocess.CompletedProcess) -> str:
    texto = (r.stderr or r.stdout).strip()
    return texto.splitlines()[0] if texto else f"código {r.returncode}"


def inicio(vault: Path) -> str | None:
    avisos = []
    arquivo = git_dir(vault) / AVISO
    if arquivo.exists():
        avisos.append(arquivo.read_text(encoding="utf-8").strip())
        arquivo.unlink()
    if git(vault, "status", "--porcelain").stdout.strip():
        avisos.append("vault com mudanças locais não sincronizadas; o pull não foi feito")
    else:
        try:
            r = git(vault, "pull", "--ff-only", "-q")
            if r.returncode != 0:
                avisos.append(f"o pull do vault falhou: {primeira_linha(r)}")
        except subprocess.TimeoutExpired:
            avisos.append("o pull do vault estourou o tempo")
    return "; ".join(a for a in avisos if a) or None


def fim(vault: Path) -> None:
    gd = git_dir(vault)
    if (gd / "index.lock").exists():
        return
    git(vault, "add", "-A")
    if git(vault, "diff", "--cached", "--quiet").returncode == 0:
        return
    quando = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    git(vault, "commit", "-q", "-m", f"Sincronização automática {socket.gethostname()} {quando}")
    try:
        r = git(vault, "pull", "--rebase", "-q")
        if r.returncode != 0:
            git(vault, "rebase", "--abort")
            gravar_aviso(gd, f"o commit automático não foi publicado (conflito no pull): {primeira_linha(r)}")
            return
        r = git(vault, "push", "-q")
        if r.returncode != 0:
            gravar_aviso(gd, f"o push automático do vault falhou: {primeira_linha(r)}")
    except subprocess.TimeoutExpired:
        gravar_aviso(gd, "a sincronização do fim da sessão estourou o tempo")


def gravar_aviso(gd: Path, texto: str) -> None:
    (gd / AVISO).write_text(texto + "\n", encoding="utf-8")


def main(argv: list[str]) -> int:
    try:
        modo = argv[0] if argv else ""
        vault = Path(argv[argv.index("--vault") + 1]) if "--vault" in argv else achar_vault()
        if vault is None or modo not in ("inicio", "fim"):
            return 0
        if modo == "inicio":
            sys.stdout.reconfigure(encoding="utf-8")
            aviso = inicio(vault)
            if aviso:
                print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart",
                                                         "additionalContext": f"VAULT: {aviso}"}},
                                 ensure_ascii=False))
        else:
            fim(vault)
    except Exception:  # noqa: BLE001 - hook nunca derruba a sessão
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
