#!/usr/bin/env python3
"""Auditoria mecânica dos testes no diff de uma etapa.

Uso: checa_testes.py --base <rev> [--head <rev>] [--repo <dir>]

Por arquivo de teste, compara as linhas removidas com as adicionadas em base..head e aponta:
  TESTE_REMOVIDO     mais declarações de teste removidas que adicionadas
  ASSERCAO_REMOVIDA  mais asserções removidas que adicionadas
  SKIP_ADICIONADO    mais marcas de skip adicionadas que removidas
Saída: 0 limpo, 1 com apontamentos, 2 erro de uso ou de git.
"""
import argparse
import fnmatch
import re
import subprocess
import sys
from pathlib import PurePosixPath

DECL = [r"@Test\b", r"^\s*def test_", r"^\s*(async\s+)?(it|test)\s*\(", r"^\s*func Test"]
ASSERT = [r"\bassert", r"\bexpect\s*\(", r"assertThat", r"\bverify\s*\(", r"\.should"]
SKIP = [r"@Disabled", r"@Ignore", r"pytest\.mark\.skip", r"@unittest\.skip",
        r"\b(it|test|describe)\.skip\s*\(", r"\bx(it|describe)\s*\(", r"t\.Skip\("]
TEST_DIRS = {"test", "tests", "__tests__", "spec"}
TEST_FILES = ["test_*", "*_test.*", "*Test.*", "*Tests.*", "*.test.*", "*.spec.*"]


class GitError(Exception):
    pass


def git(repo: str, *args: str) -> str:
    r = subprocess.run(["git", "-C", repo, "-c", "core.quotepath=false", *args],
                       capture_output=True, encoding="utf-8", errors="surrogateescape")
    if r.returncode != 0:
        raise GitError(r.stderr.strip() or f"git {' '.join(args)} falhou")
    return r.stdout


def eh_teste(caminho: str) -> bool:
    p = PurePosixPath(caminho)
    return any(parte in TEST_DIRS for parte in p.parts[:-1]) or any(
        fnmatch.fnmatchcase(p.name, padrao) for padrao in TEST_FILES)


def contar(linhas: list[str], padroes: list[str]) -> int:
    regs = [re.compile(p) for p in padroes]
    return sum(1 for linha in linhas if any(r.search(linha) for r in regs))


def linhas_do_diff(repo: str, base: str, head: str, caminho: str) -> tuple[list[str], list[str]]:
    out = git(repo, "diff", "--no-color", "--no-ext-diff", "--no-textconv", "--text", "--no-renames",
              "-U0", f"{base}..{head}", "--", caminho)
    removidas, adicionadas, no_trecho = [], [], False
    for linha in out.splitlines():
        if linha.startswith("@@"):
            no_trecho = True
        elif no_trecho and linha[:1] == "-":
            removidas.append(linha[1:])
        elif no_trecho and linha[:1] == "+":
            adicionadas.append(linha[1:])
    return removidas, adicionadas


def achados(repo: str, base: str, head: str) -> list[str]:
    nomes = git(repo, "diff", "--no-renames", "--name-only", "-z", f"{base}..{head}")
    result = []
    for caminho in filter(None, nomes.split("\0")):
        if not eh_teste(caminho):
            continue
        rem, adi = linhas_do_diff(repo, base, head, caminho)
        if contar(rem, DECL) > contar(adi, DECL):
            result.append(f"TESTE_REMOVIDO {caminho}: {contar(rem, DECL) - contar(adi, DECL)} declaração(ões) a menos")
        if contar(rem, ASSERT) > contar(adi, ASSERT):
            result.append(f"ASSERCAO_REMOVIDA {caminho}: {contar(rem, ASSERT) - contar(adi, ASSERT)} asserção(ões) a menos")
        if contar(adi, SKIP) > contar(rem, SKIP):
            result.append(f"SKIP_ADICIONADO {caminho}: {contar(adi, SKIP) - contar(rem, SKIP)} skip(s) a mais")
    return result


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description="Auditoria mecânica dos testes no diff de uma etapa.")
    ap.add_argument("--base", required=True)
    ap.add_argument("--head", default="HEAD")
    ap.add_argument("--repo", default=".")
    args = ap.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        for rev in (args.base, args.head):
            git(args.repo, "rev-parse", "--verify", "-q", f"{rev}^{{commit}}")
        lista = achados(args.repo, args.base, args.head)
    except GitError as e:
        print(f"checa_testes: erro: {e}", file=sys.stderr)
        return 2
    print("\n".join(lista) if lista else "checa_testes: limpo")
    return 1 if lista else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
