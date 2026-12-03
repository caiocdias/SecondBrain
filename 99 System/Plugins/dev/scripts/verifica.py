#!/usr/bin/env python3
"""Hook Stop do plugin dev: roda a verificação rápida do repositório quando o código mudou.

Lê o JSON do hook na entrada padrão. Sem repositório git ou sem .claude/verificacao.json, não faz nada.
Pula quando a árvore de trabalho (rastreados e não rastreados, respeitando o .gitignore) é a mesma da
última passagem verde, quando só arquivos .md mudaram desde ela ou depois de 2 falhas na mesma árvore.
Em falha ou tempo esgotado, bloqueia o fim do turno com as últimas 60 linhas da saída.
Estado em <git-dir>/dev-verificacao.json. Sai sempre com 0.
"""
import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import bash, git, ler_config  # noqa: E402

LINHAS = 60
TENTATIVAS = 2


def arvore_atual(topo: Path) -> str:
    """Tree do working tree inteiro, montado num índice temporário para não tocar no índice real."""
    git_dir = Path(git(topo, "rev-parse", "--absolute-git-dir").stdout.strip())
    with tempfile.TemporaryDirectory() as d:
        indice = Path(d) / "index"
        if (git_dir / "index").exists():
            shutil.copyfile(git_dir / "index", indice)
        env = dict(os.environ, GIT_INDEX_FILE=str(indice))
        git(topo, "add", "-A", env=env)
        return git(topo, "write-tree", env=env).stdout.strip()


def so_markdown(topo: Path, de: str, para: str) -> bool:
    r = git(topo, "diff", "--name-only", de, para)
    nomes = [n for n in r.stdout.splitlines() if n.strip()]
    return r.returncode == 0 and bool(nomes) and all(n.endswith(".md") for n in nomes)


def rodar(cmd: str, topo: Path, timeout_s: int) -> tuple[bool, str]:
    """(passou, saída). Saída em arquivo, não em pipe, para o timeout não esperar processos-filho."""
    sh = bash()
    argv = [sh, "-c", cmd] if sh else cmd
    with tempfile.TemporaryFile() as saida:
        posix = os.name == "posix"
        p = subprocess.Popen(argv, shell=sh is None, cwd=topo, stdout=saida, stderr=subprocess.STDOUT,
                             stdin=subprocess.DEVNULL, start_new_session=posix)
        try:
            rc = p.wait(timeout=timeout_s)
            esgotado = False
        except subprocess.TimeoutExpired:
            if posix:
                os.killpg(p.pid, signal.SIGKILL)
            else:
                subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)
            p.wait()
            rc, esgotado = -1, True
        saida.seek(0)
        texto = saida.read().decode("utf-8", errors="replace")
    cauda = "\n".join(texto.splitlines()[-LINHAS:])
    if esgotado:
        return False, f"tempo esgotado após {timeout_s}s\n{cauda}"
    return rc == 0, cauda


def main(entrada: str) -> tuple[int, str]:
    try:
        dados = json.loads(entrada or "{}")
        achado = ler_config(dados.get("cwd") or os.getcwd())
        if achado is None or not achado[1].get("rapida"):
            return 0, ""
        topo, cfg = achado
        git_dir = Path(git(topo, "rev-parse", "--absolute-git-dir").stdout.strip())
        arq_estado = git_dir / "dev-verificacao.json"
        estado = json.loads(arq_estado.read_text(encoding="utf-8")) if arq_estado.exists() else {}
        tentativas = estado.setdefault("tentativas", {})
        arvore = arvore_atual(topo)
        verde = estado.get("verde")
        if arvore == verde or tentativas.get(arvore, 0) >= TENTATIVAS:
            return 0, ""
        if verde and so_markdown(topo, verde, arvore):
            estado["verde"] = arvore
            arq_estado.write_text(json.dumps(estado), encoding="utf-8")
            return 0, ""
        passou, texto = rodar(cfg["rapida"], topo, int(cfg.get("timeout_s", 600)))
        if passou:
            estado["verde"], estado["tentativas"] = arvore, {}
            arq_estado.write_text(json.dumps(estado), encoding="utf-8")
            return 0, ""
        tentativas[arvore] = tentativas.get(arvore, 0) + 1
        arq_estado.write_text(json.dumps(estado), encoding="utf-8")
        motivo = f"verificação rápida falhou ({cfg['rapida']}):\n{texto}"
        return 0, json.dumps({"decision": "block", "reason": motivo}, ensure_ascii=False)
    except Exception:  # noqa: BLE001 - hook nunca derruba a sessão
        return 0, ""


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    codigo, texto = main(sys.stdin.read())
    if texto:
        print(texto)
    sys.exit(codigo)
