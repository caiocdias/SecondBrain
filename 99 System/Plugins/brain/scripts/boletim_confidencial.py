#!/usr/bin/env python3
"""Hooks de usuário que mantêm o Second Brain fora do repositório BoletimDiario.

Uso (em ~/.claude/settings.json, nunca no repositório):

    boletim_confidencial.py context   # SessionStart e SubagentStart
    boletim_confidencial.py guard     # PreToolUse em Write|Edit|MultiEdit|NotebookEdit|Bash|PowerShell

O repositório é reconhecido por um diretório ancestral que contenha BoletimDiario.sln,
o que cobre clones e worktrees em qualquer caminho.

- context: fora do repositório não faz nada. Dentro dele, injeta a regra de
  confidencialidade e o conhecimento do projeto guardado no brain (load-brain.py da
  skill development-roadmap).
- guard: nega escrita em arquivo do repositório cujo conteúdo cite o brain, comandos de
  shell no repositório que gravem texto citando o brain, e git commit/push cujo diff ou
  mensagem cite o brain.
"""

import json
import os
import re
import subprocess
import sys
from pathlib import Path

MARKER = "BoletimDiario.sln"
PROJECT = "BoletimDiario"

LEAK = re.compile(
    r"second[\s_-]?brain|segundo\s+c[eé]rebro|obsidian|00 inbox|brain-escriba|brain-curador"
    r"|load-brain|capture_id|processar-inbox|\bbrain\b",
    re.IGNORECASE,
)
SHELL_WRITE = re.compile(
    r"git\s+(commit|tag|notes|push)|(?<![<\d&])>|\btee\b|set-content|add-content|out-file|new-item"
    r"|sed\s+-i|\baz\s+(repos|boards|devops)|\bgh\s+(pr|issue)|\b(cp|mv)\b|copy-item|move-item"
    r"|writealltext|writealllines",
    re.IGNORECASE,
)
SHELL_NOISE = re.compile(r"\d?>\s*(/dev/null|\$null|nul)\b|\d>&\d|2>\$null", re.IGNORECASE)

RULE = """REGRA DE CONFIDENCIALIDADE (BoletimDiario, decisão do usuário em 2026-11-19, vale para esta sessão e todo subagente):
- Nada no repositório BoletimDiario pode citar, mencionar ou insinuar o Second Brain do usuário: nem o nome, nem o vault, a Inbox, capturas, souls brain-*, load-brain ou caminhos do vault. Vale para código, docs, roadmaps, handoffs, AGENTS.md/CLAUDE.md, .claude/, scripts, comentários, commits, branches, PRs e work items. A própria regra também não pode ser escrita no repositório.
- Ler o vault e criar capturas novas sobre o projeto em 00 Inbox/ do vault (modo agente externo) é permitido e desejado: o que você aprender sobre o projeto pode ir para o brain.
- Por isso, neste repositório NÃO se aplicam os itens de registro no brain da skill development-roadmap (hook load-brain no .claude/settings.json do repo, CLAUDE.md enxuto, seção "Second Brain" no protocolo do roadmap, etapas "publique a captura..."). O contexto do brain chega por hook de usuário (~/.claude/settings.json). Nunca proponha nem faça esse registro no repositório; roadmaps e handoffs do repo ficam autocontidos e o fechamento de etapa vai ao brain só pelo vault.
- Um hook de usuário bloqueia escrita no repositório que cite o brain. Se ele bloquear, reescreva sem a menção; não tente contorná-lo."""


def project_root(start: str | None) -> Path | None:
    if not start:
        return None
    try:
        path = Path(start).resolve()
    except OSError:
        return None
    for candidate in (path, *path.parents):
        if (candidate / MARKER).is_file():
            return candidate
    return None


def emit(payload: dict) -> None:
    sys.stdout.write(json.dumps(payload, ensure_ascii=False))


def context(event: str, data: dict) -> None:
    if not project_root(data.get("cwd") or os.getcwd()):
        return
    brain = ""
    loader = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude") / (
        "skills/development-roadmap/scripts/load-brain.py"
    )
    try:
        result = subprocess.run(
            [sys.executable, "-I", str(loader), PROJECT, event],
            capture_output=True, text=True, encoding="utf-8", timeout=10,
        )
        brain = json.loads(result.stdout)["hookSpecificOutput"]["additionalContext"]
    except Exception:
        brain = f"BRAIN: indisponível ({PROJECT}): falha ao executar {loader}"
    text = (RULE + "\n\n" + brain)[:9800]
    emit({"hookSpecificOutput": {"hookEventName": event, "additionalContext": text}})


def deny(reason: str) -> None:
    emit({
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": (
                f"Bloqueado pela regra de confidencialidade do {PROJECT}: {reason} "
                "Reescreva sem mencionar o Second Brain (nem esta regra) e tente de novo."
            ),
        }
    })


def written_text(tool: str, ti: dict) -> str:
    parts = [ti.get("content"), ti.get("new_string"), ti.get("new_source")]
    for edit in ti.get("edits") or []:
        if isinstance(edit, dict):
            parts.append(edit.get("new_string"))
    return "\n".join(p for p in parts if isinstance(p, str))


def git(root: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(root), *args],
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=20,
    )
    return result.stdout if result.returncode == 0 else ""


def added_lines(diff: str) -> str:
    return "\n".join(
        line for line in diff.splitlines() if line.startswith("+") and not line.startswith("+++")
    )


def guard(data: dict) -> None:
    tool = data.get("tool_name", "")
    ti = data.get("tool_input") or {}
    cwd = data.get("cwd") or os.getcwd()

    if tool in ("Write", "Edit", "MultiEdit", "NotebookEdit"):
        target = ti.get("file_path") or ti.get("notebook_path")
        if not target:
            return
        if not os.path.isabs(target):
            target = os.path.join(cwd, target)
        if not project_root(os.path.dirname(target)):
            return
        if LEAK.search(target) or LEAK.search(written_text(tool, ti)):
            deny(f"o conteúdo gravado em {target} cita o Second Brain.")
        return

    if tool not in ("Bash", "PowerShell"):
        return
    command = ti.get("command") or ""
    root = project_root(cwd)
    if not root:
        for match in re.finditer(r"[A-Za-z]:[\\/][^\s\"']*BoletimDiario[^\s\"']*|/c/[^\s\"']*BoletimDiario[^\s\"']*", command):
            raw = match.group(0)
            if raw.startswith("/c/"):
                raw = "C:/" + raw[3:]
            root = project_root(raw)
            if root:
                break
    if not root:
        return

    # captura no vault feita por shell a partir de uma sessão do repo
    vault_only = re.search(r"SecondBrain", command, re.IGNORECASE) and not re.search(
        r"[\\/]" + PROJECT + r"([\\/\"'\s]|$)", command, re.IGNORECASE
    )
    cleaned = SHELL_NOISE.sub(" ", command)
    if not vault_only and LEAK.search(command) and SHELL_WRITE.search(cleaned):
        deny("o comando grava ou publica texto que cita o Second Brain.")
        return

    if re.search(r"\bgit\b[^|;&]*\bcommit\b", command):
        if LEAK.search(added_lines(git(root, "diff", "--cached"))):
            deny("o diff em stage adiciona linhas que citam o Second Brain.")
            return
    if re.search(r"\bgit\b[^|;&]*\bpush\b", command):
        upstream = git(root, "rev-parse", "--abbrev-ref", "@{u}").strip()
        span = f"{upstream}..HEAD" if upstream else "HEAD"
        limit = [] if upstream else ["-n", "50"]
        messages = git(root, "log", *limit, "--format=%B", span)
        diff = git(root, "log", *limit, "-p", "--format=", span)
        branch = git(root, "rev-parse", "--abbrev-ref", "HEAD")
        if LEAK.search(messages) or LEAK.search(added_lines(diff)) or LEAK.search(branch):
            deny("commits a publicar (mensagem, branch ou diff) citam o Second Brain.")


def main() -> None:
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    try:
        data = json.loads(sys.stdin.read() or "{}")
    except json.JSONDecodeError:
        data = {}
    try:
        if mode == "context":
            context(data.get("hook_event_name") or "SessionStart", data)
        elif mode == "guard":
            guard(data)
    except Exception as exc:
        # falha fechada só dentro do repositório; fora dele, não atrapalha outras sessões
        if mode == "guard" and project_root(data.get("cwd") or os.getcwd()):
            deny(f"o verificador falhou ({exc}).")
            return
        sys.stderr.write(f"boletim_confidencial: {exc}\n")


if __name__ == "__main__":
    main()
