#!/usr/bin/env python3
"""Forge: refaz `tests/pesos-d4.json` com os tempos por unidade que as pernas do CI gravaram em anotação de check run
(CI-RAPIDO, v047). Só biblioteca padrão; lê só a API do GitHub; NUNCA escreve no repositório sozinho (R-MAIN, R-VERIFY):
o arquivo novo sai em --saida (ou no stdout) para o dev da stack conferir e commitar.

Uso: python3 -I scripts/pesos-do-ci.py [--repo DONO/REPO] [--execucoes N] [--saida ARQUIVO]
  Lê GH_TOKEN (opcional em repositório público) e GITHUB_API_URL (padrão https://api.github.com); nunca imprime o token.

O que entra (A2 do parecer de segurança, o mesmo filtro de `scripts/arvore-testada.py`):
  - execução `push` na `develop` do `.github/workflows/ci.yml`, `repository` e `head_repository` iguais ao `--repo`,
    concluída, `conclusion == success`;
  - job de perna da develop (`suíte (push na develop, python X.Y, parte K/N)`) em `success`, do mesmo run;
  - anotação `forge-tempos` com JSON `{"v": 1, "parte": "K/N", "python": "X.Y", "bloco": [i, m], "t": {unidade: s}}` cuja
    parte e Python batem com os do nome do job;
  - unidade que existe no plano da árvore atual, no alfabeto `[A-Za-z0-9_.]`, com segundos finitos em [0, TETO_S]; o módulo
    de pacote (`evals.test_x`) vale também pelo último nome (`test_x`), que é como o filho do suite-partes o anota.
  Anotação fora do formato é descartada inteira. Anotação de PR (ou de fork) nunca entra: o filtro é da execução.
  - Depois do F6 o push na `develop` costuma pular a suíte (o PR mesclado já provou a árvore) e quase não grava tempo; por isso
    entra também a execução `pull_request` do ci.yml do PR **mesclado** na `develop`, no último sha dele (`pulls/N` com
    `merged_at`, base `develop`, `head.sha` igual ao da execução, `head.repo` igual ao `--repo`; fork nunca), com as pernas
    `suíte (python X.Y, parte K/N)`. Mesmos filtros de anotação e de unidade.
  - `--conferir`: não gera nada; sai 1 se o arquivo atual tem chave que não é unidade do plano ou mais de 25% das unidades do
    plano sem peso (pesos velhos), ou se o peso de uma unidade medida no CI difere do tempo medido por mais de
    FATOR_TOLERADO vezes e PISO_S segundos (uma linha por unidade); sem amostra, avisa e confere só as chaves. É o passo
    final da marca de versão (dono: o tech-lead, `ritmo-e-corte.md`).
Cada unidade vale a média, entre os Pythons, da média das amostras de cada um; a unidade sem amostra mantém o peso do
arquivo atual (e o script avisa em stderr quais).
"""
import argparse
import json
import math
import os
import re
import statistics
import sys
import urllib.parse
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
WORKFLOW = ".github/workflows/ci.yml"
PESOS = RAIZ / "tests" / "pesos-d4.json"
REPOSITORIO = re.compile(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+")
PERNA = re.compile(r"suíte \((push na develop, )?python (3\.[0-9]{1,2}), parte ([1-9][0-9]?)/([1-9][0-9]?)\)")
SHA = re.compile(r"[0-9a-f]{40}")
UNIDADE = re.compile(r"[A-Za-z0-9_.]{1,200}")
TETO_S = 900.0  # o `timeout-minutes` de 15 da perna: unidade acima disto é adulterada ou defeito
LIMITE_DE_EXECUCOES = 10
LIMITE_SEM_PESO = 0.25  # fração das unidades do plano sem peso a partir da qual os pesos estão velhos
PRAZO_DA_API_S = 20
FATOR_TOLERADO = 2.0  # --conferir: peso fora de [medido / 2, medido * 2] está errado
PISO_S = 2.0  # --conferir: diferença abaixo disto é ruído da máquina, não peso errado


def campo(obj, caminho, tipo):
    """O valor em `caminho` (chaves separadas por ponto) se for exatamente do `tipo`; senão None (bool não é int)."""
    for chave in caminho.split("."):
        obj = obj.get(chave) if isinstance(obj, dict) else None
    return obj if type(obj) is tipo else None


def execucao_valida(execucao, repo):
    """True só para a execução `push` da develop do ci.yml do próprio repositório, concluída com sucesso."""
    da_execucao = {"event": "push", "head_branch": "develop", "path": WORKFLOW, "repository.full_name": repo,
                   "head_repository.full_name": repo, "status": "completed", "conclusion": "success"}
    return (campo(execucao, "id", int) is not None
            and all(campo(execucao, k, str) == v for k, v in da_execucao.items()))


def execucao_de_pr_valida(execucao, repo, pr):
    """True só para a execução `pull_request` do ci.yml do próprio repositório, concluída com sucesso, cujo PR (objeto de `pulls`)
    foi mesclado na develop, é do próprio repositório (não fork) e tinha como head o sha da execução."""
    da_execucao = {"event": "pull_request", "path": WORKFLOW, "repository.full_name": repo,
                   "head_repository.full_name": repo, "status": "completed", "conclusion": "success"}
    return (campo(execucao, "id", int) is not None and all(campo(execucao, k, str) == v for k, v in da_execucao.items())
            and campo(pr, "merged_at", str) is not None and campo(pr, "base.ref", str) == "develop"
            and campo(pr, "head.repo.full_name", str) == repo and campo(pr, "head.sha", str)
            and campo(pr, "head.sha", str) == campo(execucao, "head_sha", str))


def pr_unico_valido(execucao, repo, ler):
    """True se exatamente um PR do commit `head_sha` da execução (`commits/<sha>/pulls`; o `pull_requests` da execução vem
    vazio na API) cumpre todas as guardas de `execucao_de_pr_valida`; nenhum ou mais de um descarta a execução."""
    sha = campo(execucao, "head_sha", str)
    if not (sha and SHA.fullmatch(sha)):
        return False
    prs = ler(f"repos/{repo}/commits/{sha}/pulls?per_page=100")
    return sum(1 for pr in (prs if isinstance(prs, list) else []) if execucao_de_pr_valida(execucao, repo, pr)) == 1


def pesos_velhos(atuais, conhecidas, limite=LIMITE_SEM_PESO):
    """[motivo]: vazio se os pesos servem; chave que não é unidade do plano, ou unidades sem peso acima do `limite`."""
    motivos = []
    if fantasmas := sorted(set(atuais) - set(conhecidas)):
        motivos.append(f"{len(fantasmas)} chave(s) que não é(são) unidade do plano: {', '.join(fantasmas[:5])}")
    sem_peso = sorted(set(conhecidas) - set(atuais))
    if conhecidas and len(sem_peso) > limite * len(conhecidas):
        motivos.append(f"{len(sem_peso)} de {len(conhecidas)} unidades sem peso: {', '.join(sem_peso[:5])}")
    return motivos


def pesos_fora_do_medido(atuais, medidos, fator=FATOR_TOLERADO, piso=PISO_S):
    """[linha]: uma por unidade medida cujo peso atual difere do tempo medido por mais de `fator` vezes e de `piso` segundos;
    a unidade sem peso numérico fica com `pesos_velhos`."""
    fora = []
    for unidade, medido in sorted(medidos.items()):
        peso = atuais.get(unidade)
        if type(peso) not in (int, float) or abs(peso - medido) < piso:
            continue
        if max(peso, medido) > fator * min(peso, medido):
            fora.append(f"{unidade}: peso {peso} s, medido {medido} s")
    return fora


def perna_valida(job, de_pr=False):
    """(python, K, N) do job de perna em `success` (a do push na develop, ou a do PR com `de_pr`); None para qualquer outro."""
    achado = PERNA.fullmatch(campo(job, "name", str) or "")
    if not achado or bool(achado.group(1)) == de_pr or campo(job, "conclusion", str) != "success" or campo(job, "id", int) is None:
        return None
    k, n = int(achado.group(3)), int(achado.group(4))
    return (achado.group(2), k, n) if k <= n else None


def nome_no_plano(nome, conhecidas):
    """O nome de `nome` no plano: ele mesmo, ou o módulo de pacote (`evals.test_x`) que o filho do suite-partes anota pelo
    último nome (`test_x`, `para_o_filho`); só se esse módulo for o único com esse último nome. None se não há dono."""
    if nome in conhecidas:
        return nome
    donos = [c for c in conhecidas
             if c.rsplit(".", 1)[-1] == nome and not any(x.startswith("test") for x in c.split(".")[:-1])]
    return donos[0] if len(donos) == 1 else None


def ler_anotacao(anotacao, perna, conhecidas):
    """{unidade: segundos} de uma anotação `forge-tempos` da `perna` (python, K, N), ou None se qualquer coisa estiver fora
    do formato: JSON ilegível, versão, parte ou Python diferentes do job, unidade fora do alfabeto ou do plano, segundos
    não finitos, negativos ou acima do teto (a anotação inteira é descartada)."""
    titulo, mensagem = campo(anotacao, "title", str), campo(anotacao, "message", str)
    if not (titulo and titulo.startswith("forge-tempos ") and mensagem):
        return None
    try:
        dado = json.loads(mensagem)
    except ValueError:
        return None
    python, k, n = perna
    tempos = campo(dado, "t", dict)
    if not (isinstance(dado, dict) and dado.get("v") == 1 and tempos and campo(dado, "parte", str) == f"{k}/{n}"
            and campo(dado, "python", str) == python):
        return None
    saida = {}
    for nome, seg in tempos.items():
        unidade = nome_no_plano(nome, conhecidas) if UNIDADE.fullmatch(nome) else None  # chave de JSON é sempre texto
        if not (unidade and type(seg) in (int, float) and math.isfinite(seg) and 0 <= seg <= TETO_S):
            return None
        saida[unidade] = float(seg)
    return saida


def juntar(amostras):
    """{unidade: peso}: a média entre os Pythons da média das amostras de cada um. `amostras` é {(python, unidade): [s]}."""
    por_unidade = {}
    for (python, unidade), valores in amostras.items():
        por_unidade.setdefault(unidade, []).append(statistics.fmean(valores))
    return {u: round(statistics.fmean(v), 1) for u, v in sorted(por_unidade.items())}


def gerar(atuais, medidos, conhecidas):
    """(pesos novos, unidades sem medida): o medido vale; a unidade conhecida sem amostra mantém o peso atual (se tinha);
    chave que não é mais unidade do plano sai."""
    novos, sem_medida = {}, []
    for unidade in sorted(conhecidas):
        if unidade in medidos:
            novos[unidade] = medidos[unidade]
        elif unidade in atuais:
            novos[unidade] = atuais[unidade]
            sem_medida.append(unidade)
    return novos, sem_medida


def coletar(repo, ler, conhecidas, limite=LIMITE_DE_EXECUCOES):
    """({(python, unidade): [segundos]}, resumo): lê as execuções válidas da develop, os jobs de perna e as anotações.
    `ler(caminho)` devolve o JSON da API. Cada perna só conta uma vez por execução e a perna fora do conjunto 1..N
    completo da execução é descartada (amostra de execução parcial não entra)."""
    consulta = urllib.parse.urlencode({"event": "push", "branch": "develop", "status": "success", "per_page": 100})
    execucoes = [e for e in campo(ler(f"repos/{repo}/actions/workflows/ci.yml/runs?{consulta}"), "workflow_runs", list)
                 or [] if execucao_valida(e, repo)][:limite]
    consulta = urllib.parse.urlencode({"event": "pull_request", "status": "success", "per_page": 100})
    for execucao in campo(ler(f"repos/{repo}/actions/workflows/ci.yml/runs?{consulta}"), "workflow_runs", list) or []:
        if len(execucoes) >= 2 * limite:
            break
        if pr_unico_valido(execucao, repo, ler):
            execucoes.append(execucao)
    amostras, usadas = {}, 0
    for execucao in execucoes:
        de_pr = campo(execucao, "event", str) == "pull_request"
        run_id = campo(execucao, "id", int)
        jobs = campo(ler(f"repos/{repo}/actions/runs/{run_id}/jobs?per_page=100"), "jobs", list) or []
        do_run = {}
        for job in jobs:
            perna = perna_valida(job, de_pr)
            if perna is None or campo(job, "run_id", int) != run_id:
                continue
            lista = ler(f"repos/{repo}/check-runs/{campo(job, 'id', int)}/annotations?per_page=100")
            tempos = {}
            for anotacao in lista if isinstance(lista, list) else []:
                lido = ler_anotacao(anotacao, perna, conhecidas)
                if lido is not None:
                    tempos.update(lido)
            if tempos:
                do_run.setdefault(perna[0], {})[perna[1]] = (perna[2], tempos)
        for python, partes in do_run.items():
            quantas = {n for n, _ in partes.values()}
            if len(quantas) == 1 and set(partes) == set(range(1, next(iter(quantas)) + 1)):
                usadas += 1
                for _, tempos in partes.values():
                    for unidade, seg in tempos.items():
                        amostras.setdefault((python, unidade), []).append(seg)
    return amostras, f"{len(execucoes)} execução(ões) válida(s) da develop, {usadas} conjunto(s) completo(s) de pernas"


def leitor_da_api(env):
    """`ler(caminho)`: GET na API do GitHub (GITHUB_API_URL, padrão https://api.github.com), JSON, com prazo."""
    base = (env.get("GITHUB_API_URL") or "https://api.github.com").rstrip("/")
    cabecalhos = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"}
    if env.get("GH_TOKEN"):
        cabecalhos["Authorization"] = f"Bearer {env['GH_TOKEN']}"

    def ler(caminho):
        pedido = urllib.request.Request(f"{base}/{caminho}", headers=cabecalhos)
        with urllib.request.urlopen(pedido, timeout=PRAZO_DA_API_S) as r:
            return json.loads(r.read().decode("utf-8"))
    return ler


def unidades_do_plano():
    """As unidades do plano da árvore atual (as de `suite-partes.py` com os pesos de hoje)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("suite_partes", RAIZ / "scripts" / "suite-partes.py")
    partes = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(partes)
    sp = partes.carregar_paralela()
    os.chdir(sp.RAIZ)
    sys.path.insert(0, str(sp.RAIZ / sp.TESTES))
    return set(partes.dividir_por_unidade(sp, partes.todos_os_modulos(sp), 1)[1])


def acusar(motivos):
    """Uma linha no stderr por motivo de pesos velhos."""
    for m in motivos:
        print(f"pesos-do-ci: pesos velhos: {m}; regere com --saida tests/pesos-d4.json", file=sys.stderr)


def main(argv=None, env=None, ler=None, conhecidas=None):
    env = dict(os.environ if env is None else env)
    p = argparse.ArgumentParser(prog="pesos-do-ci", description="refaz tests/pesos-d4.json com os tempos do CI")
    p.add_argument("--repo", default=env.get("GITHUB_REPOSITORY", ""), help="DONO/REPO (padrão: GITHUB_REPOSITORY)")
    p.add_argument("--execucoes", type=int, default=LIMITE_DE_EXECUCOES)
    p.add_argument("--conferir", action="store_true", help="só confere os pesos contra o plano e o tempo do CI (rc 1)")
    p.add_argument("--saida", help="arquivo de saída (padrão: stdout); nunca o próprio tests/pesos-d4.json sem querer")
    a = p.parse_args(argv)
    if not REPOSITORIO.fullmatch(a.repo) or not 1 <= a.execucoes <= 30:
        print("pesos-do-ci: --repo fora do formato DONO/REPO ou --execucoes fora de 1 a 30", file=sys.stderr)
        return 2
    try:
        conhecidas = unidades_do_plano() if conhecidas is None else conhecidas
        ler = ler or leitor_da_api(env)
        if a.conferir:
            atuais = json.loads(PESOS.read_text(encoding="utf-8"))
            motivos = pesos_velhos(atuais, conhecidas) if isinstance(atuais, dict) else ["arquivo não é um objeto"]
            acusar(motivos)  # antes da API: se ela cair, os motivos de chave já saíram
            if isinstance(atuais, dict):
                amostras, resumo = coletar(a.repo, ler, conhecidas, a.execucoes)
                if not (medidos := juntar(amostras)):
                    print(f"pesos-do-ci: sem amostra para conferir o tempo ({resumo}); só as chaves", file=sys.stderr)
                fora = [f"peso fora do tempo medido: {m}" for m in pesos_fora_do_medido(atuais, medidos)]
                acusar(fora)
                motivos += fora
            return 1 if motivos else 0
        amostras, resumo = coletar(a.repo, ler, conhecidas, a.execucoes)
    except Exception as erro:  # rede, HTTP, JSON, plano: sem detalhe que possa trazer o token
        print(f"pesos-do-ci: erro ao ler a API ({type(erro).__name__})", file=sys.stderr)
        return 1
    if not amostras:
        print(f"pesos-do-ci: nenhuma amostra válida ({resumo}); os pesos não mudam", file=sys.stderr)
        return 1
    try:
        atuais = json.loads(PESOS.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        atuais = {}
    novos, sem_medida = gerar(atuais if isinstance(atuais, dict) else {}, juntar(amostras), conhecidas)
    if sem_medida:
        print(f"pesos-do-ci: {len(sem_medida)} unidade(s) sem medida mantêm o peso atual: "
              f"{', '.join(sem_medida[:10])}{' ...' if len(sem_medida) > 10 else ''}", file=sys.stderr)
    texto = json.dumps(novos, indent=2, ensure_ascii=False) + "\n"
    if a.saida:
        Path(a.saida).write_text(texto, encoding="utf-8")
    else:
        sys.stdout.write(texto)
    print(f"pesos-do-ci: {len(novos)} unidades; {resumo}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
