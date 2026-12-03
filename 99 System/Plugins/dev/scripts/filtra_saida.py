#!/usr/bin/env python3
"""Hook PreToolUse (Bash) do plugin dev: corta a saída longa de build e teste.

Quando o comando começa pela verificação rápida, pelo gate ou por um prefixo de "filtrar" do
.claude/verificacao.json, reescreve-o para guardar a saída inteira num arquivo temporário e mostrar só
as últimas 60 linhas, preservando o código de saída. Fora disso, não imprime nada. Sai sempre com 0.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _comum import ler_config  # noqa: E402

MOLDE = 'LOG="$(mktemp)"; {{ {cmd} ; }} >"$LOG" 2>&1; rc=$?; tail -n 60 "$LOG"; echo "[saída completa: $LOG]"; exit $rc'


def main(entrada: str) -> tuple[int, str]:
    try:
        dados = json.loads(entrada or "{}")
        cmd = (dados.get("tool_input") or {}).get("command", "")
        achado = ler_config(dados.get("cwd") or os.getcwd())
        if not cmd or achado is None:
            return 0, ""
        cfg = achado[1]
        prefixos = [p for p in [cfg.get("rapida"), cfg.get("gate"), *cfg.get("filtrar", [])] if p]
        if not any(cmd.strip().startswith(p.strip()) for p in prefixos):
            return 0, ""
        novo = MOLDE.format(cmd=cmd.strip())
        return 0, json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse",
                                                     "updatedInput": {"command": novo}}}, ensure_ascii=False)
    except Exception:  # noqa: BLE001 - hook nunca derruba a sessão
        return 0, ""


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    codigo, texto = main(sys.stdin.read())
    if texto:
        print(texto)
    sys.exit(codigo)
