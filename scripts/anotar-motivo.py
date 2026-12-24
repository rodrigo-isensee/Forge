#!/usr/bin/env python3
"""Forge: o motivo da falha da mutação ou da catraca em anotação do run, legível sem baixar o registro
(CI-FALHA-SEM-NOME-DO-TESTE).

Uso: python3 -I scripts/anotar-motivo.py mutacao|catraca <registro>... [--spec <spec>]
Só informa: sai 0 também sem registro legível. O texto vem do PR: sem controle nem segredo, cortado, sem `::` e escapado.
"""
import argparse
import importlib.util
import json
import re
import sys
from pathlib import Path


def anotar(tipo, registros, spec):
    modulo = importlib.util.spec_from_file_location("falhas", Path(__file__).resolve().parent / "falhas-no-resumo.py")
    fr = importlib.util.module_from_spec(modulo)
    modulo.loader.exec_module(fr)
    try:
        guardas = {m["id"]: m["guarda"] for m in json.loads(Path(spec).read_text(encoding="utf-8"))["mutantes"]}
    except (OSError, KeyError, TypeError, ValueError):
        guardas = {}
    achados = []  # (nível, título, texto)
    for registro in registros:
        try:
            linhas = Path(registro).read_text(encoding="utf-8", errors="replace").split("\n")
        except OSError:
            continue
        if tipo == "mutacao":
            ruins = [re.match(r"(\S+) · (sobreviveu|inválido|sem veredito) · (.*)", x) for x in linhas]
            achados += [("error", "mutação", f"{m[1]} · {m[2]} · guarda: {guardas.get(m[1], '?')} · spec: {spec} · {m[3]}")
                        for m in ruins if m]
            recusa = [x.strip() for x in linhas if x.startswith(("forge-mutante:", "  - "))] or [x for x in linhas if x.strip()][-3:]
            if not any(ruins):
                achados.append(("error", "mutação", f"spec: {spec} · " + "\n".join(recusa)))
        else:
            espera = any(x.startswith("catraca: espera (") for x in linhas)
            for x in dict.fromkeys(x for x in linhas if re.match(r"R-[A-Z-]+: ", x)):
                so_rotulo = espera or "só passa com o rótulo" in x
                achados.append(("warning", "catraca só espera o rótulo", x) if so_rotulo else ("error", "catraca reprovou", x))
    for nivel in ("error", "warning"):  # o GitHub mostra 10 por nível e por passo: o que passa disso vai junto na décima
        deste = [(t, x) for n, t, x in achados if n == nivel]
        if len(deste) > 10:
            deste[9:] = [(deste[9][0], "\n".join(x[:150] for _, x in deste[9:]))]
        for titulo, texto in deste:
            texto = "\n".join(fr.limpar(x, 600) for x in texto.split("\n"))[:2000]
            print(f"::{nivel} title={fr.escapar_propriedade(titulo)}::{fr.escapar_dado(re.sub(':(?=:)', ': ', texto))}")
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(prog="anotar-motivo", description="No CI: anota o motivo da falha.")
    p.add_argument("tipo", choices=("mutacao", "catraca"))
    p.add_argument("registros", nargs="*", metavar="REGISTRO")
    p.add_argument("--spec", default="", help="com mutacao: a spec de onde sai a guarda")
    args = p.parse_args(argv)
    return anotar(args.tipo, args.registros, args.spec)


if __name__ == "__main__":
    sys.exit(main())
