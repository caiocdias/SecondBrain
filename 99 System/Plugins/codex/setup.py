"""Instala ou verifica as skills e preferências pessoais do Codex."""

import argparse
import os
import re
import sys
import tempfile
from pathlib import Path


SOURCE = Path(__file__).resolve().parent
VAULT = SOURCE.parents[2]
PROFILE = "second-brain-economia.config.toml"
BEGIN = "<!-- second-brain-codex:begin -->"
END = "<!-- second-brain-codex:end -->"
SKILL_MARKER = "<!-- second-brain-codex:gerenciado -->"
PROFILE_MARKER = "# second-brain-codex:gerenciado"


def read(path: Path) -> str | None:
    if path.is_symlink():
        raise ValueError(f"{path}: link existente. Preserve-o e resolva a colisão antes de instalar.")
    try:
        return path.read_bytes().decode("utf-8")
    except FileNotFoundError:
        return None


def managed(current: str | None, marker: str, path: Path) -> None:
    if current is not None and marker not in current.splitlines():
        raise ValueError(f"{path}: já existe e pertence a outra instalação.")


def guidance(current: str) -> str:
    block = (SOURCE / "guidance.md").read_text(encoding="utf-8").strip()
    newline = "\r\n" if "\r\n" in current else "\n"
    block = block.replace("\n", newline)
    pattern = re.compile(rf"(?m)^{re.escape(BEGIN)}\r?\n.*?^{re.escape(END)}(?=\r?$)", re.DOTALL)
    if BEGIN in current or END in current:
        if current.count(BEGIN) != 1 or current.count(END) != 1 or not pattern.search(current):
            raise ValueError("AGENTS.md contém marcadores incompletos ou duplicados.")
        return pattern.sub(lambda _: block, current)
    separator = newline * 2 if current and not current.endswith(newline) else newline if current else ""
    return current + separator + block + newline


def desired_files(codex: Path) -> dict[Path, tuple[str | None, str]]:
    files = {}
    skills = codex / "skills"
    sources = sorted((SOURCE / "skills").glob("*/SKILL.md"))
    if not sources:
        raise ValueError("Nenhuma skill encontrada no clone.")
    for source in sources:
        folder = skills / source.parent.name
        if folder.resolve() != skills.resolve() / folder.name:
            raise ValueError(f"{folder}: o diretório da skill aponta para outro local.")
        path = folder / "SKILL.md"
        current = read(path)
        managed(current, SKILL_MARKER, path)
        if current is None and folder.exists() and any(folder.iterdir()):
            raise ValueError(f"{folder}: pasta existente sem uma skill gerenciada.")
        body = source.read_text(encoding="utf-8").replace("@VAULT@", VAULT.as_posix())
        files[path] = (current, body.rstrip() + f"\n\n{SKILL_MARKER}\n")

    path = codex / PROFILE
    current = read(path)
    managed(current, PROFILE_MARKER, path)
    files[path] = (current, (SOURCE / PROFILE).read_text(encoding="utf-8"))

    path = codex / "AGENTS.md"
    current = read(path)
    files[path] = (current, guidance(current or ""))
    return files


def write(path: Path, before: str | None, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, suffix=".tmp", delete=False) as temp:
        temp_path = Path(temp.name)
        try:
            temp.write(content.encode("utf-8"))
            temp.close()
            current = read(path)
            if current == content:
                return
            if current != before:
                raise ValueError(f"{path}: o arquivo mudou durante a instalação. Rode novamente.")
            temp_path.replace(path)
        finally:
            temp.close()
            temp_path.unlink(missing_ok=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Só verifica se a instalação está atual.")
    args = parser.parse_args()
    codex = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex").expanduser().resolve()
    try:
        files = desired_files(codex)
        pending = sum(before != content for before, content in files.values())
        for path, (before, content) in files.items():
            if before != content:
                if not args.check:
                    write(path, before, content)
                print(f"{'Pendente' if args.check else 'Atualizado'} | {path}")
        override = codex / "AGENTS.override.md"
        if override.is_file() and override.read_text(encoding="utf-8-sig").strip():
            print(f"Aviso: {override} tem precedência sobre o AGENTS.md de usuário.")
    except (OSError, ValueError) as error:
        print(f"Configuração do Codex: {error}", file=sys.stderr)
        return 2
    if pending and args.check:
        return 1
    print(f"Configuração atual | {len(files) - 2} skills, instruções e perfil econômico.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
