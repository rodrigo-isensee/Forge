#!/usr/bin/env python3
"""Forge: placar de mutação da release (M-5). Medida, não portão. Só biblioteca padrão.

Uso: scripts/placar-mutacao.py --desde TAG [--versao VERSÃO]
  Amostra: a spec fixa `tests/mutantes/placar.json` mais as specs adicionadas em `tests/mutantes/` desde TAG
  (`--diff-filter=A`: a spec só editada não entra), até 8, em ordem de nome; as demais saem `fora da amostra: <spec>`.
  Nome fora de `tests/mutantes/<nome>.json` (sem `-` no início) ou link simbólico sai `recusada: <spec>`.
  Roda `bin/forge-mutante -- <spec>` uma vez por spec (ele recusa specs de pedidos diferentes juntas) e conta as linhas
  de veredito por padrão fechado, sem ecoar a saída dele. Imprime uma linha por spec e o total:
  `placar: <versão> mortos=<n> sobreviveu=<n> equivalente=<n> invalido=<n> sem-veredito=<n> sem-veredito-pulado=<n>
  specs=<n>`; spec com rc diferente de zero acrescenta ` falhas=<n> (<spec>, ...)` (a contagem dela não é confiável).
  Spec recusada sem rodar (rc 2 com `Nada foi executado` no stderr: folga, vez ou log de prova) sai
  `spec: <spec> rc=2 recusa=<causa>` (a linha do stderr, sem controle, até 200 caracteres), fica fora de `falhas=` e das
  colunas e acrescenta ` recusadas=<n> (<spec>, ...)` (PLACAR-RECUSA-SILENCIOSA, v049 E1.848).
  `sem-veredito-pulado` é o sem veredito por teste declarado pulado, fora de `sem-veredito`: o sobrevivente com teste
  pulado deixou de contar em `sobreviveu` (v0478), e a queda dessa coluna pode vir daí, não de teste mais forte.
  `aviso: ...` quando --desde não é tag neste clone ou não é a tag da release imediatamente anterior à --versao. A marca
  anterior na develop (o último commit do HEAD que mudou a versão do `.claude-plugin/plugin.json`) vale como a tag, sem
  aviso: a tag fica no merge da main, fora do histórico da develop (PLACAR-DESDE-MARCA, v0478 E138.3).
  A duração de cada rodada (`time.monotonic()`, em segundos inteiros arredondados para cima) vai ao stderr, sem mudar
  o stdout: `duracao: <spec> <n> s` por spec (` recusada` na recusada sem rodar) e `duracao: total <n> s specs=<n>`.
Saída: 0 sempre que mediu (sobrevivente e spec envelhecida são dado do placar); 2 se TAG não é commit.
Roda dentro da trava da suíte (`R-TETO`, pesado): cada spec é uma rodada do `forge-mutante`.
"""
import argparse
import math
import os
import re
import subprocess
import sys
import time
from pathlib import Path

AMOSTRA = "tests/mutantes/placar.json"
TETO_DE_SPECS = 8
# R-4: `<id> · <classe> · ...` ou `equivalente: <id> · ...`; o resto da saída do forge-mutante não conta.
LINHA = re.compile(r"^\S+ · (morreu|sobreviveu|equivalente|inválido|sem veredito|controle vermelho) · "
                   r"|^(equivalente): \S+ · ", re.MULTILINE)
CLASSES = {"morreu": "mortos", "sobreviveu": "sobreviveu", "equivalente": "equivalente", "inválido": "invalido",
           "sem veredito": "sem-veredito", "controle vermelho": "sem-veredito"}
PULADO = re.compile(r"^\S+ · sem veredito · \S+ · teste declarado pulado: ", re.MULTILINE)
COLUNAS = (*dict.fromkeys(CLASSES.values()), "sem-veredito-pulado")
RECUSA = "Nada foi executado"  # bin/forge-mutante: a recusa antes de rodar (folga, vez, log de prova), sempre com rc 2
PREFIXO = "forge-mutante: "  # a recusa é linha do próprio forge-mutante; as `  - <problema>` da spec não começam assim
TETO_DA_CAUSA = 200


def git(raiz, *args):
    return subprocess.run(["git", *args], cwd=raiz, capture_output=True, text=True)


def specs_novas(raiz, base):
    """Specs adicionadas desde `base`, sem a amostra fixa (R-2), em ordem de nome: (aceitas, recusadas)."""
    saida = git(raiz, "diff", "--name-only", "-z", "--no-renames", "--diff-filter=A", f"{base}..HEAD", "--",
                "tests/mutantes/", f":!{AMOSTRA}").stdout
    aceitas, recusadas = [], []
    for nome in sorted(saida.split("\0")[:-1]):
        (aceitas if re.fullmatch(r"tests/mutantes/[A-Za-z0-9][A-Za-z0-9._-]*\.json", nome)
         and not os.path.islink(raiz / nome) else recusadas).append(nome)
    return aceitas, recusadas


def marca_anterior(raiz):
    """Último commit do HEAD que mudou a versão do manifesto: a marca da release anterior na develop ("" se não há)."""
    return git(raiz, "log", "-1", "--format=%H", "-G", '"version"', "HEAD", "--", ".claude-plugin/plugin.json").stdout.strip()


def aviso_do_desde(raiz, desde, versao, commit):
    """Aviso (ou None) se `desde` não é tag no clone ou não é a release imediatamente anterior à `versao`; o `commit`
    de `desde` igual à marca anterior na develop não avisa."""
    if commit == marca_anterior(raiz):
        return None
    if git(raiz, "rev-parse", "--verify", "--quiet", "--end-of-options", f"refs/tags/{desde}").returncode:
        return f"aviso: --desde {desde} não é tag neste clone (confira o fetch das tags)"
    alvo = re.fullmatch(r"v?(\d+)\.(\d+)\.(\d+)", versao)
    versoes = {}
    for tag in git(raiz, "tag", "--list", "v[0-9]*").stdout.split():
        achou = re.fullmatch(r"v(\d+)\.(\d+)\.(\d+)", tag)
        if achou and (not alvo or tuple(map(int, achou.groups())) < tuple(map(int, alvo.groups()))):
            versoes[tuple(map(int, achou.groups()))] = tag
    anterior = versoes[max(versoes)] if versoes else None
    if anterior and anterior != desde:
        return f"aviso: --desde {desde} não é a tag da release anterior ({anterior})"
    return None


def contar(saida):
    conta = dict.fromkeys(COLUNAS, 0)
    for achado in LINHA.findall(saida):
        conta[CLASSES["".join(achado)]] += 1
    conta["sem-veredito-pulado"] = len(PULADO.findall(saida))  # conta própria, sem misturar com o outro sem veredito
    conta["sem-veredito"] -= conta["sem-veredito-pulado"]
    return conta


def linha_de_recusa(linha):
    """Só a linha que o forge-mutante escreve ao recusar antes de rodar; a frase ecoada de um valor da spec (executor em
    repr, numa linha `  - <problema>`) não vale (sonda S1, v049 E1.848)."""
    return linha.startswith(PREFIXO) and (linha.endswith(f"{RECUSA}.") or f"{RECUSA}; tente de novo" in linha)


def causa_da_recusa(feito):
    """A causa (1 linha, sem controle, até 200 caracteres) se o forge-mutante recusou sem rodar; None se rodou."""
    linha = next((x for x in feito.stderr.splitlines() if linha_de_recusa(x)), None)
    if feito.returncode != 2 or linha is None:
        return None
    limpa = " ".join("".join(c if c.isprintable() else " " for c in linha).split())
    return limpa.removeprefix(PREFIXO)[:TETO_DA_CAUSA]


def segundos(gasto):
    """Segundos inteiros arredondados para cima (o `gasto` já vem sem negativo)."""
    return math.ceil(gasto)


def main(argv=None):
    p = argparse.ArgumentParser(prog="placar-mutacao.py", description="Placar de mutação da release (não é portão).")
    p.add_argument("--desde", required=True, help="tag ou marca (commit na develop) da release anterior")
    p.add_argument("--versao", default="próxima", help="versão que o placar mede")
    a = p.parse_args(argv)
    raiz = Path(git(Path.cwd(), "rev-parse", "--show-toplevel").stdout.strip())
    base = git(raiz, "rev-parse", "--verify", "--end-of-options", f"{a.desde}^{{commit}}")
    if a.desde.startswith("-") or base.returncode:  # R-3
        p.error(f"--desde não é commit: {a.desde!r}")
    if aviso := aviso_do_desde(raiz, a.desde, a.versao, base.stdout.strip()):
        print(aviso)
    novas, recusadas = specs_novas(raiz, base.stdout.strip())
    for linha in [f"recusada: {n!r}" for n in recusadas] + [f"fora da amostra: {n}" for n in novas[TETO_DE_SPECS:]]:
        print(linha)
    amostra = [AMOSTRA, *novas[:TETO_DE_SPECS]]
    total = dict.fromkeys(COLUNAS, 0)
    falhas, recusas = [], []  # recusas: o forge-mutante não rodou (as `recusada:` de nome ficam acima)
    gasto_total = 0.0
    for spec in amostra:  # uma rodada por spec, R-1: `--` antes do caminho
        inicio = time.monotonic()
        feito = subprocess.run([sys.executable, str(raiz / "bin" / "forge-mutante"), "--", spec], cwd=raiz,
                               capture_output=True, text=True)
        gasto = max(0.0, time.monotonic() - inicio)  # o relógio que anda para trás dá 0, nunca negativo
        gasto_total += gasto
        causa = causa_da_recusa(feito)
        print(f"duracao: {spec} {segundos(gasto)} s" + (" recusada" if causa is not None else ""), file=sys.stderr)
        if causa is not None:
            recusas.append(spec)
            print(f"spec: {spec} rc=2 recusa={causa}")
            continue
        conta = contar(feito.stdout)
        total = {k: total[k] + conta[k] for k in total}
        if feito.returncode:
            falhas.append(spec)
        print(f"spec: {spec} rc={feito.returncode} " + " ".join(f"{k}={v}" for k, v in conta.items()))
    print(f"placar: {a.versao} " + " ".join(f"{k}={v}" for k, v in total.items()) + f" specs={len(amostra)}"
          + (f" falhas={len(falhas)} ({', '.join(falhas)})" if falhas else "")
          + (f" recusadas={len(recusas)} ({', '.join(recusas)})" if recusas else ""))
    print(f"duracao: total {segundos(gasto_total)} s specs={len(amostra)}", file=sys.stderr)
    return 0  # placar, não portão


if __name__ == "__main__":
    sys.exit(main())
