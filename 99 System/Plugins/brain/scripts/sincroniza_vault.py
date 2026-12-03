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
import time
from pathlib import Path

TIMEOUT_S = 8
AVISO = "sincroniza-vault-aviso"
TRAVA = "sincroniza-vault.lock"
TRAVA_VELHA_S = 300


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
    """Commit de tudo, pull --rebase e push, com uma trava própria para o fim inteiro: o index.lock do git
    só vale durante cada comando, e duas sessões terminando juntas se atropelariam entre eles."""
    gd = git_dir(vault)
    trava = gd / TRAVA
    if trava.exists() and time.time() - trava.stat().st_mtime > TRAVA_VELHA_S:
        trava.unlink(missing_ok=True)  # sobra de uma sincronização que morreu no meio
    try:
        fd = os.open(trava, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        return
    os.write(fd, str(os.getpid()).encode())
    os.close(fd)
    try:
        sincronizar(vault, gd)
    except subprocess.TimeoutExpired:
        gravar_aviso(gd, "a sincronização do fim da sessão estourou o tempo")
    finally:
        trava.unlink(missing_ok=True)


def sincronizar(vault: Path, gd: Path) -> None:
    if (gd / "index.lock").exists() or (gd / "rebase-merge").exists() or (gd / "rebase-apply").exists():
        return
    git(vault, "add", "-A")
    if git(vault, "diff", "--cached", "--quiet").returncode != 0:
        quando = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
        r = git(vault, "commit", "-q", "-m", f"Sincronização automática {socket.gethostname()} {quando}")
        if r.returncode != 0:
            gravar_aviso(gd, f"o commit automático do vault falhou: {primeira_linha(r)}")
            return
    # Também publica commits de sessões anteriores cujo push falhou (sem rede, por exemplo).
    r = git(vault, "pull", "--rebase", "-q")
    if r.returncode != 0:
        if (gd / "rebase-merge").exists() or (gd / "rebase-apply").exists():
            git(vault, "rebase", "--abort")  # o rebase é deste processo: não havia nenhum no começo
        gravar_aviso(gd, f"o commit automático não foi publicado (pull falhou): {primeira_linha(r)}")
        return
    if not git(vault, "rev-list", "@{u}..HEAD").stdout.strip():
        return
    r = git(vault, "push", "-q")
    if r.returncode != 0:
        gravar_aviso(gd, f"o push automático do vault falhou: {primeira_linha(r)}")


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
