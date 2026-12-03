#!/usr/bin/env python3
"""Imprime só o trecho de um roadmap que a sessão da etapa precisa ler.

Uso: trecho_roadmap.py <roadmap.md> [--etapa EXX] [--risco]

Etapa escolhida: a de --etapa; senão a primeira #em-andamento; senão a primeira #pendente com todas as
dependências #concluida.
Sem --risco: o cabeçalho (sem as seções "Protocolo de execução" e "Prompt de execução" do formato antigo),
o índice, a seção da etapa e o bloco "Evidências e handoff" de cada dependência.
Com --risco: "sim" ou "não". Vale o campo **Risco crítico:** da etapa; sem ele, palavras-chave de
autenticação, autorização ou valor monetário na seção da etapa.
Saída: 0; 3 com SEM-ETAPA quando nenhuma etapa é elegível; 2 em erro de uso.
"""
import argparse
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_roadmap import CANONICAL_TAGS, Report, heading_tags, parse_index, parse_stages, section_text  # noqa: E402

CABECALHO_ANTIGO = re.compile(r"^##\s+(protocolo de execu|prompt de execu|execution protocol|execution prompt)", re.I)
RISCO_CAMPO = re.compile(r"^\s*\*\*risco cr[íi]tico:?\*\*:?\s*(sim|n[ãa]o)", re.I)
# Só os gatilhos do critério de risco crítico; vocabulário do domínio (tarifa, cobrança) não conta.
RISCO_PALAVRAS = re.compile(r"autentica|autoriza|pagamento|valor monet", re.I)
HANDOFF = ["handoff", "evidências", "evidencias", "evidence"]


def tag_da_etapa(sid, stages, index):
    canon = [t for t in heading_tags(stages[sid]["heading"]) if t in CANONICAL_TAGS]
    if not canon and sid in index:
        canon = [t for t in index[sid][0] if t in CANONICAL_TAGS]
    return canon[0] if canon else None


def escolher(stages, order, index, pedida):
    if pedida:
        return pedida if pedida in stages else None
    tags = {sid: tag_da_etapa(sid, stages, index) for sid in order}
    for sid in order:
        if tags[sid] == "#em-andamento":
            return sid
    for sid in order:
        deps = index.get(sid, ([], [], 0))[1]
        if tags[sid] == "#pendente" and all(tags.get(d) == "#concluida" for d in deps):
            return sid
    return None


def cabecalho(lines, primeira_etapa):
    out, pulando = [], False
    for line in lines[: primeira_etapa - 1]:
        if line.startswith("## "):
            pulando = bool(CABECALHO_ANTIGO.match(line))
        if not pulando:
            out.append(line)
    return out


def risco(stage):
    corpo = [l for _, l, _ in stage["body"]]
    for line in corpo:
        m = RISCO_CAMPO.match(line)
        if m:
            return "sim" if m.group(1).lower() == "sim" else "não"
    texto = "\n".join(corpo)
    handoff = section_text(stage, HANDOFF)  # notas de outras sessões não descrevem o que a etapa implementa
    if handoff:
        texto = texto.replace(handoff, "")
    return "sim" if RISCO_PALAVRAS.search(texto) else "não"


def main(argv):
    ap = argparse.ArgumentParser(description="Trecho de um roadmap para a sessão da etapa.")
    ap.add_argument("roadmap")
    ap.add_argument("--etapa")
    ap.add_argument("--risco", action="store_true")
    args = ap.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        lines = Path(args.roadmap).read_text(encoding="utf-8").splitlines()
    except OSError as e:
        print(f"trecho_roadmap: {e}", file=sys.stderr)
        return 2
    rep = Report()
    index, _ = parse_index(lines, rep)
    stages, order = parse_stages(lines, rep)
    sid = escolher(stages, order, index, args.etapa)
    if sid is None:
        print("SEM-ETAPA")
        return 3
    st = stages[sid]
    if args.risco:
        print(risco(st))
        return 0
    out = cabecalho(lines, stages[order[0]]["line"])
    out.append(f"## {sid} — {st['heading']}")
    out.extend(l for _, l, _ in st["body"])
    for d in index.get(sid, ([], [], 0))[1]:
        if d in stages:
            out += ["", f"### Handoff de {d}", "", section_text(stages[d], HANDOFF)]
    print("\n".join(out).rstrip())
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
