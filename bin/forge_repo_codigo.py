"""Forge: qual é o repositório de código de um pedido (E1.1727, v049, SUG-REPO-NO-PARECER-DELTA, F-2 parte 1).

Decisão do dono de 13/12 (F-2, opção 1): quando o código não está no repositório do Forge, o pedido declara numa linha
própria `Repositório de código: <caminho>` (caminho absoluto ou com `~`; a linha pode ser item de lista). O `--repo` vence a
linha. A linha dentro de bloco de código (cercado por ``` ou ~~~, também aberto num item de lista, ou com 4 espaços de
recuo) é exemplo, não declaração (E1.1869). Sem `--repo` e sem linha, `não medido`: nunca o repositório do Forge nem o
diretório atual por suposição.
Recusa (`RecusaRepo`, com `rc`): 3 se o caminho não é repositório git (inexistente, pasta comum, bare); 2 se o pedido não
se lê, a linha traz caminho relativo ou duas linhas divergem. Devolve a raiz do repositório (`git rev-parse
--show-toplevel`), sem as `GIT_*` herdadas (um hook exporta `GIT_DIR`, que venceria o `-C`). Só biblioteca padrão.
A ligação ao `forge-check parecer delta`, `entrega` e `proximo` é a parte 2.

Uso: forge_repo_codigo.py <pedido.md> [--repo <caminho>] · imprime a raiz ou `não medido`; rc 0, 2 ou 3 (stderr).
"""
import argparse
import os
import re
import subprocess
import sys

NAO_MEDIDO = "não medido"
LINHA = re.compile(r"^ {0,3}(?:[-*]\s+)?Repositório de código:\s*(.*?)\s*$")
CERCA = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
ABRE = re.compile(r"^ {0,3}(?:(?:[-*+]|\d{1,9}[.)])\s+)?(`{3,}|~{3,})(.*)$")  # também em item de lista


class RecusaRepo(Exception):
    def __init__(self, mensagem, rc):
        super().__init__(mensagem)
        self.rc = rc


def fora_de_cerca(texto):
    """As linhas fora de bloco de código cercado; a cerca abre no começo da linha ou depois de marcador de item de lista
    (`-`, `*`, `+`, `1.`, `1)`) e fecha com o mesmo sinal, tamanho igual ou maior e nada depois;
    cerca sem fechamento vai até o fim do texto."""
    cerca = None
    for linha in texto.splitlines():
        marca = CERCA.match(linha)
        if cerca is None:
            abre = ABRE.match(linha)
            if abre:
                cerca = abre.group(1)
            else:
                yield linha
        elif marca and marca.group(1).startswith(cerca) and not marca.group(2).strip():
            cerca = None


def declarados(pedido):
    """Os caminhos das linhas `Repositório de código:` do pedido, normalizados, na ordem; recusa (rc 2) se não se lê."""
    try:
        with open(pedido, encoding="utf-8") as arquivo:
            texto = arquivo.read()
    except (OSError, UnicodeDecodeError) as erro:
        raise RecusaRepo(f"pedido ilegível: {pedido} ({erro.__class__.__name__})", 2) from erro
    caminhos = []
    for linha in fora_de_cerca(texto):
        achado = LINHA.match(linha)
        if not achado:
            continue
        bruto = achado.group(1)
        caminho = os.path.expanduser(bruto)
        if not os.path.isabs(caminho):
            raise RecusaRepo(f"pedido {pedido}: 'Repositório de código: {bruto}' sem caminho absoluto nem ~", 2)
        caminhos.append(os.path.normpath(caminho))
    return caminhos


def raiz_git(caminho):
    """A raiz do repositório git com o trabalho em `caminho`; recusa (rc 3) se não é repositório git."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    try:
        feito = subprocess.run(["git", "-C", caminho, "rev-parse", "--show-toplevel"], env=env, capture_output=True,
                               text=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired) as erro:
        raise RecusaRepo(f"{caminho} não é repositório git (git não respondeu: {erro.__class__.__name__})", 3) from erro
    if feito.returncode != 0:
        motivo = "; ".join(feito.stderr.strip().splitlines()[-1:])
        raise RecusaRepo(f"{caminho} não é repositório git (git rc {feito.returncode}: {motivo})", 3)
    return feito.stdout.strip()


def resolver_repo(pedido, repo=None):
    """A raiz do repositório de código: `repo` se dado, senão a linha do pedido; `NAO_MEDIDO` sem nenhum dos dois."""
    if repo:
        return raiz_git(os.path.abspath(os.path.expanduser(repo)))
    caminhos = declarados(pedido) if pedido else []
    if len(set(caminhos)) > 1:
        raise RecusaRepo(f"pedido {pedido}: linhas 'Repositório de código:' divergentes: {', '.join(caminhos)}", 2)
    return raiz_git(caminhos[0]) if caminhos else NAO_MEDIDO


def main(argv=None):
    partes = argparse.ArgumentParser(description="Diz qual é o repositório de código de um pedido.")
    partes.add_argument("pedido")
    partes.add_argument("--repo")
    args = partes.parse_args(argv)
    try:
        print(resolver_repo(args.pedido, repo=args.repo))
    except RecusaRepo as erro:
        print(f"forge_repo_codigo: {erro}", file=sys.stderr)
        return erro.rc
    return 0


if __name__ == "__main__":
    sys.exit(main())
