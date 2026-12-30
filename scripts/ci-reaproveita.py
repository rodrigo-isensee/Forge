#!/usr/bin/env python3
"""CI-SEM-REPETIR (v048 E14.373): filtros da resposta da API do GitHub que o passo `arvore` do ci.yml usa para decidir se a suíte
do envio anterior vale. Lê o JSON no stdin e imprime uma linha; qualquer dúvida imprime vazio (falha fechada, quem chama exige o formato).
  run <repo>          id do último run do ci.yml, do mesmo repositório, ainda aberto ou não (vazio se nenhum); quem prova é o `verdes`
  base <base-sha>     `1` se o run tem o artefato `base-<base-sha>-<tentativa>` não expirado (a base que ele mesmo gravou; a API dá a base
                      atual do PR, não a do run); vazio se não
  verdes              quantos dos 11 jobs da suíte (10 partes e teto de pulados) terminaram em success
  runs <repo>         ids de todos os runs do ci.yml, do mesmo repositório, ou `nenhum`; vazio se a resposta é de erro ou veio cortada
  reprovados          quantos dos 11 jobs da suíte terminaram sem success (falha, prazo, cancelamento); pulado e sem fim não contam;
                      vazio se a resposta é de erro ou veio cortada"""
import json
import re
import sys

JOBS = re.compile(r"^suíte \(python 3\.12, parte ([1-9]|10)/10\)$|^teto de pulados \(python 3\.12\)$")


def ids_do_ci(dados, repo):
    ids = [r["id"] for r in dados.get("workflow_runs", []) if r.get("path") == ".github/workflows/ci.yml"
           and (r.get("head_repository") or {}).get("full_name") == repo]
    return ids


def run_anterior(dados, repo):
    ids = ids_do_ci(dados, repo)
    return max(ids, default="")


def inteira(dados, chave):
    """A resposta, se traz a lista `chave` completa; a de erro e a cortada pela paginação levantam (aqui, faltar um item afrouxa)."""
    if dados.get("total_count", 0) > len(dados[chave]):
        raise ValueError("resposta cortada")
    return dados


def runs(dados, repo):
    return " ".join(map(str, ids_do_ci(inteira(dados, "workflow_runs"), repo))) or "nenhum"


def reprovados(dados):
    return sum(1 for j in inteira(dados, "jobs")["jobs"] if JOBS.match(j.get("name", "")) and j.get("conclusion") not in (None, "success", "skipped"))


def base_gravada(dados, base):
    return 1 if any(a.get("name", "").startswith(f"base-{base}-") and a.get("expired") is False for a in dados.get("artifacts", [])) else ""


def verdes(dados):
    return len({j["name"] for j in dados.get("jobs", []) if j.get("conclusion") == "success" and JOBS.match(j.get("name", ""))})


def main(argv):
    try:
        dados = json.load(sys.stdin)
        print({"run": lambda: run_anterior(dados, argv[1]), "base": lambda: base_gravada(dados, argv[1]), "verdes": lambda: verdes(dados),
               "runs": lambda: runs(dados, argv[1]), "reprovados": lambda: reprovados(dados)}[argv[0]]())
    except Exception:  # noqa: BLE001 - falha fechada: vazio reprova o reaproveitamento
        print("")
    return 0


sys.exit(main(sys.argv[1:]))
