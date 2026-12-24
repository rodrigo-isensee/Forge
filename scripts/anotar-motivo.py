#!/usr/bin/env python3
"""Forge: o motivo da falha da mutação ou da catraca em anotação do run, legível sem baixar o registro
(CI-FALHA-SEM-NOME-DO-TESTE).

Uso: python3 -I scripts/anotar-motivo.py mutacao|catraca <registro>... [--spec <spec>] [--resultados <outcome>...]
Passo que reprovou deixa pelo menos um erro por registro: sem linha de motivo, vai o fim dele. Na catraca, `--resultados`
traz o `outcome` do passo de cada registro, na ordem. Só informa: sai 0 também sem registro legível. O texto vem do PR:
sem controle nem segredo, cortado, sem `::` e escapado.
"""
import argparse
import importlib.util
import json
import re
import sys
from pathlib import Path

# O que as ferramentas imprimem em toda rodada e não é motivo (o stdout em buffer pode sair depois do traceback).
RUIDO = re.compile(r"\s*$|forge-mutante: (pedido=|aviso:|.*a rodada segue sem a vez)|base=|apoio de teste no diff:|fora do diff:"
                   r"|testes fora dos módulos|só os ids:|\S+ · (morreu|equivalente)\b|catraca: |pr-texto: |lista da main: ")
ESPERA = re.compile(r"catraca: espera \(.*\); o check exigido fica pendente, sem vermelho")
NAO_ESPERA = re.compile(r"catraca: .*: vermelho, não espera")


def carregar(nome, caminho):
    modulo = importlib.util.spec_from_file_location(nome, caminho)
    carregado = importlib.util.module_from_spec(modulo)
    modulo.loader.exec_module(carregado)
    return carregado


def anotar(tipo, registros, spec, resultados):
    aqui = Path(__file__).resolve().parent
    fr = carregar("falhas", aqui / "falhas-no-resumo.py")
    try:
        guardas = {m["id"]: m["guarda"] for m in json.loads(Path(spec).read_text(encoding="utf-8"))["mutantes"]}
    except (OSError, KeyError, TypeError, ValueError):
        guardas = {}
    protegida = lambda x: None  # sem a catraca ao lado, nenhuma linha vira espera
    try:
        protegida = carregar("catraca", aqui.parent / "tests" / "catraca.py").arquivo_da_violacao
    except Exception:  # qualquer uma: a anotação não pode deixar de sair
        pass
    achados = []  # (nível, título, texto)
    for i, registro in enumerate(registros):
        try:
            linhas = Path(registro).read_text(encoding="utf-8", errors="replace").split("\n")
        except OSError:
            linhas = []
        deste = []
        if tipo == "mutacao":
            reprovou, titulo, prefixo = True, "mutação", f"spec: {spec} · "  # o passo de anotação só roda na falha
            ruins = [re.match(r"(\S+) · (sobreviveu|inválido|sem veredito|controle vermelho) · (.*)", x) for x in linhas]
            deste = [("error", titulo, f"{m[1]} · {m[2]} · guarda: {guardas.get(m[1], '?')} · spec: {spec} · {m[3]}")
                     for m in ruins if m]
        else:
            reprovou, titulo, prefixo = resultados[i:i + 1] == ["failure"], "catraca reprovou", ""
            espera = any(ESPERA.fullmatch(x) for x in linhas)
            for x in dict.fromkeys(linhas):
                if NAO_ESPERA.fullmatch(x):
                    deste.append(("error", titulo, x))
                elif re.match(r"R-[A-Z-]+: ", x):
                    so_rotulo = not x.startswith("R-CONTRIB: lista da main: ") and (espera or protegida(x))
                    deste.append(("warning", "catraca só espera o rótulo", x) if so_rotulo else ("error", titulo, x))
        if reprovou and all(nivel != "error" for nivel, _, _ in deste):  # vermelho nunca sai só como espera
            resto = [x for x in linhas if not RUIDO.match(x)][-8:]
            if not resto:
                resto = ["o passo reprovou sem linha de motivo no registro"]
            deste = [("error", titulo, prefixo + "\n".join(fr.limpar(x, 240) for x in resto))]
        achados += deste
    for nivel in ("error", "warning"):  # o GitHub mostra 10 por nível e por passo: o que passa disso vai junto na décima
        deste = [(t, x) for n, t, x in achados if n == nivel]
        if len(deste) > 10:
            sobra = [fr.limpar(x, 150) for _, x in deste[9:]]  # limpa antes de cortar
            cabem = len(sobra)
            while len("\n".join(sobra[:cabem])) > 1900:
                cabem -= 1
            mais = [f"e mais {len(sobra) - cabem} no registro"] if cabem < len(sobra) else []
            deste[9:] = [(deste[9][0], "\n".join(sobra[:cabem] + mais))]
        for titulo, texto in deste:
            texto = "\n".join(fr.limpar(x, 600) for x in texto.split("\n"))[:2000]
            print(f"::{nivel} title={fr.escapar_propriedade(titulo)}::{fr.escapar_dado(re.sub(':(?=:)', ': ', texto))}")
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(prog="anotar-motivo", description="No CI: anota o motivo da falha.")
    p.add_argument("tipo", choices=("mutacao", "catraca"))
    p.add_argument("registros", nargs="*", metavar="REGISTRO")
    p.add_argument("--spec", default="", help="com mutacao: a spec de onde sai a guarda")
    p.add_argument("--resultados", nargs="*", default=[], help="com catraca: o outcome do passo de cada registro")
    args = p.parse_args(argv)
    return anotar(args.tipo, args.registros, args.spec, args.resultados)


if __name__ == "__main__":
    sys.exit(main())
