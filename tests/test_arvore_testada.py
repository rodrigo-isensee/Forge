"""EST-M7 (E3a-1 e SP4 da 0.43.3): a decisão pura de scripts/arvore-testada.py (C-1 e C-3 de docs/security/ameacas/versao-040.md).
Sobre dicionários, sem git nem rede; os números citados são os casos de abuso do modelo de ameaças."""
import copy
import http.server
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
import urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from ambiente_git import sem_manutencao  # noqa: E402

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "arvore-testada.py"
_spec = importlib.util.spec_from_file_location("arvore_testada", SCRIPT)
at = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(at)

REPO, D = "dono/forge", "a" * 40
CI, REL = f"{REPO}/.github/workflows/ci.yml@refs/heads/x", f"{REPO}/.github/workflows/release.yml@refs/heads/main"


def chamar(f, *args):
    try:
        return f(*args)
    except Exception as erro:  # o contrato é não lançar: entrada estranha não prova (C-7)
        return "lançou", type(erro).__name__


def env(evento="pull_request", base="homolog", head="develop", head_repo=REPO, ref="", wf=CI):
    return {"REPO": REPO, "EVENTO": evento, "BASE_REF": base, "HEAD_REF": head, "HEAD_REPO": head_repo, "REF": ref,
            "GITHUB_WORKFLOW_REF": wf}


class EventoElegivel(unittest.TestCase):
    def test_lista_branca_sai_verdadeiro(self):
        for e in (env(), env(base="main", head="homolog"), env("push", ref="refs/heads/homolog"),
                  env("push", ref="refs/heads/main"), env("push", ref="refs/heads/main", wf=REL)):
            with self.subTest(e):
                self.assertEqual(at.evento_elegivel(e)[0], True)
                self.assertTrue(at.evento_elegivel(e)[1].endswith(": elegível"))

    def test_fora_da_lista_sai_falso(self):  # casos 9 e 4 (fork), PR para a develop, push da develop, dispatch, tag
        for e in (env(base="develop", head="homolog"), env(head="melhoria/x"), env(head_repo="fork/forge"),
                  env(base="main", head="develop"), env("push", ref="refs/heads/develop"), env("push", ref="refs/tags/develop"),
                  env("workflow_dispatch", ref="refs/heads/main"), env("push", ref="refs/heads/homolog", wf=REL),
                  env(wf=REL), env(wf="outro/forge/.github/workflows/ci.yml@x"), env(wf=CI.replace("ci.yml", "outro.yml")),
                  {**env(), "REPO": None}, {**env(), "GITHUB_WORKFLOW_REF": 3}, {}, None, {**env(), "EVENTO": None},
                  env(wf=".github/workflows/ci.yml@x"), {**env(head_repo=""), "REPO": "", "GITHUB_WORKFLOW_REF": "/.github/workflows/ci.yml@x"}):
            with self.subTest(e):
                self.assertFalse(chamar(at.evento_elegivel, e)[0])
        self.assertTrue(at.evento_elegivel(env(base="develop"))[1].endswith(": fora da lista"))
        self.assertEqual(at.evento_elegivel({**env(), "EVENTO": None})[1], "(sem evento)  em .github/workflows/ci.yml: fora da lista")

    def test_subclasse_de_str_nao_passa_por_str(self):  # campo exige o tipo exato
        class Texto(str):
            pass
        self.assertFalse(at.evento_elegivel({k: Texto(v) for k, v in env().items()})[0])
        for chave in ("REPO", "EVENTO", "HEAD_REPO"):  # uma só subclasse: o tipo do par também é conferido na tabela PROMOCOES
            with self.subTest(chave=chave):
                self.assertFalse(at.evento_elegivel({**env(), chave: Texto(env()[chave])})[0])


def execucao(**muda):
    e = {"id": 7, "run_attempt": 2, "event": "push", "head_branch": "develop", "head_sha": D, "status": "completed",
         "path": ".github/workflows/ci.yml", "repository": {"full_name": REPO}, "head_repository": {"full_name": REPO}}
    return {**e, **muda}


def job(**muda):
    return {"name": "checagem rápida (push na develop)", "conclusion": "success", "head_sha": D, "run_id": 7,
            "run_attempt": 2, **muda}


class ProvaValida(unittest.TestCase):
    def prova(self, execucoes=None, jobs=None, d=D, python="3.12"):
        return chamar(at.prova_valida, [execucao()] if execucoes is None else execucoes,
                      {7: [job()]} if jobs is None else jobs, d, python, REPO)

    def test_prova_completa_sai_verdadeiro_com_run_e_job(self):
        self.assertEqual(self.prova(), (True, "develop aaaaaaa, run 7, job checagem rápida (push na develop)"))
        nome = "checagem rápida (push na develop, python 3.14)"  # F6: só o 3.12 tem job de prova; o nome do 3.14 não prova nada
        self.assertIsNone(at.JOBS_DE_PROVA.get("3.14"))
        self.assertFalse(self.prova(jobs={7: [job(), job(name=nome)]}, python="3.14")[0])

    def test_execucao_que_nao_prova_sai_falso(self):  # casos 1 a 4 e 6 (status)
        for muda in ({"event": "workflow_dispatch"}, {"event": "pull_request"}, {"path": ".github/workflows/outro.yml"},
                     {"head_repository": {"full_name": "fork/forge"}}, {"repository": {"full_name": "fork/forge"}},
                     {"status": "in_progress"}, {"head_branch": "homolog"}, {"head_sha": "b" * 40}, {"id": "7"},
                     {"id": True}, {"run_attempt": None}, {"repository": None}):
            with self.subTest(muda):
                self.assertFalse(self.prova([execucao(**muda)])[0])

    def test_job_que_nao_prova_sai_falso(self):  # casos 5 e 6
        for jobs in ({7: [job(conclusion="failure")]}, {7: [job(conclusion="cancelled")]}, {7: [job(conclusion="skipped")]},
                     {7: [job(run_attempt=1)]}, {7: [job(run_attempt=1), job(conclusion="failure")]}, {7: [job(), job()]},
                     {7: [job(head_sha="b" * 40)]}, {7: [job(run_id=8)]}, {7: [job(name="bateria")]}, {8: [job()]},
                     {7: [{k: v for k, v in job().items() if k != "conclusion"}]}, {7: None}, {7: [job(run_id=7.0)]}):
            with self.subTest(jobs):
                self.assertFalse(self.prova(jobs=copy.deepcopy(jobs))[0])
        self.assertFalse(self.prova([execucao(run_attempt=1)], {7: [job(run_attempt=True)]})[0])  # True == 1, mas bool não é int

    def test_entrada_fora_do_formato_sai_falso(self):
        for args in ({"python": "3.13"}, {"python": "3.14"}, {"d": "A" * 40}, {"d": D[:7]}, {"d": None},
                     {"execucoes": {}}, {"jobs": []}, {"execucoes": [execucao(head_sha="")], "jobs": {7: [job(head_sha="")]}, "d": ""}):
            with self.subTest(args):
                self.assertFalse(self.prova(**args)[0])
        self.assertFalse(at.prova_valida([execucao()], {7: [job()]}, D, "3.12", "dono/forge x")[0])


ARVORE, OUTRA = "e" * 40, "f" * 40


def ler_falso(execucoes, jobs, chamadas=None):
    """`ler(caminho)` da API sem rede: runs do commit pedido (pelo head_sha da consulta) e jobs por id."""
    def ler(caminho):
        (chamadas if chamadas is not None else []).append(caminho)
        if "/jobs" in caminho:
            return {"jobs": jobs.get(int(caminho.split("/runs/")[1].split("/")[0]), [])}
        sha = caminho.split("head_sha=")[1].split("&")[0]
        return {"workflow_runs": [e for e in execucoes if e.get("head_sha") == sha]}
    return ler


class NomesDaProva(unittest.TestCase):
    def test_jobs_de_prova_sao_os_nomes_das_rapidas_do_ci(self):  # test_suite_partes confere o lado do ci.yml
        self.assertEqual(at.JOBS_DE_PROVA, {"3.12": "checagem rápida (push na develop)"})


class Candidatos(unittest.TestCase):
    def test_so_commits_com_a_mesma_arvore_na_ordem_e_sem_repetir(self):
        log = f"{'1' * 40} {ARVORE}\n{'2' * 40} {OUTRA}\n{D} {ARVORE}\n{D} {ARVORE}\nlixo\n{'3' * 39} {ARVORE}\n"
        self.assertEqual(at.candidatos(ARVORE, log), ["1" * 40, D])

    def test_limite_e_entrada_fora_do_formato(self):
        log = "".join(f"{str(n) * 40} {ARVORE}\n" for n in range(1, 10))
        self.assertEqual(len(at.candidatos(ARVORE, log)), at.LIMITE_DE_CANDIDATOS)
        for arvore, entrada in ((ARVORE[:7], log), (None, log), (ARVORE, None), (ARVORE.upper(), log)):
            self.assertEqual(at.candidatos(arvore, entrada), [])


class Provar(unittest.TestCase):
    """SP4: a prova é da ÁRVORE: commit de mesma tree-sha no HEAD e o job de prova dele verde na develop."""

    def provar(self, log=None, execucoes=None, jobs=None, e=None, python="3.12", chamadas=None):
        return chamar(at.provar, e or env(), python, ARVORE, f"{'9' * 40} {ARVORE}\n{D} {ARVORE}\n" if log is None else log,
                      ler_falso([execucao()] if execucoes is None else execucoes, {7: [job()]} if jobs is None else jobs, chamadas))

    def test_merge_de_promocao_com_a_mesma_arvore_da_develop_prova(self):
        chamadas = []
        ok, motivo = self.provar(chamadas=chamadas)
        self.assertTrue(ok, motivo)
        self.assertEqual(motivo, f"árvore {ARVORE[:7]} igual à de develop aaaaaaa, run 7, job checagem rápida (push na develop)")
        self.assertIn(f"repos/{REPO}/actions/runs?head_sha={D}&event=push&branch=develop&per_page=100", chamadas)
        self.assertIn(f"repos/{REPO}/actions/runs/7/jobs?per_page=100", chamadas)

    def test_arvore_diferente_nao_prova_mesmo_com_o_job_verde(self):  # a prova é da árvore, não do commit
        ok, motivo = self.provar(log=f"{D} {OUTRA}\n")
        self.assertFalse(ok)
        self.assertIn("nenhum commit", motivo)

    def test_job_vermelho_ou_de_outro_python_nao_prova(self):
        self.assertFalse(self.provar(jobs={7: [job(conclusion="failure")]})[0])
        self.assertFalse(self.provar(python="3.14")[0])
        nome = "checagem rápida (push na develop, python 3.14)"  # F6: o job do 3.14 não existe mais; mesmo com o nome, não prova
        self.assertFalse(self.provar(jobs={7: [job(), job(name=nome)]}, python="3.14")[0])
        self.assertTrue(self.provar(jobs={7: [job(), job(name=nome)]})[0])  # o do 3.12 continua provando

    def test_evento_fora_da_lista_nao_le_a_api(self):
        chamadas = []
        ok, motivo = self.provar(e=env(base="develop", head="melhoria/x"), chamadas=chamadas)
        self.assertFalse(ok)
        self.assertTrue(motivo.endswith("fora da lista"))
        self.assertEqual(chamadas, [])

    def test_check_bateria_do_pr_nao_e_prova_e_o_script_nao_le_check_runs(self):
        """Sonda S1 da segurança (c5368db): a API falsa tem o check `bateria` em success no run do PR #77 contra a base
        melhoria/x (base.sha fora do head). `provar` (promoção) segue só com o push na develop (`event=push`); `prova_do_pr` lê o run do PR, nunca o check solto."""
        chamadas = []

        def ler(caminho):
            chamadas.append(caminho)
            if "check-runs" in caminho:
                return {"check_runs": [{"name": "bateria", "conclusion": "success", "app": {"slug": "github-actions"}}]}
            return {"workflow_runs": []}  # nenhum run de push na develop
        for e in (env(base="melhoria/x", head="develop"), env(base="homolog", head="develop")):
            with self.subTest(base=e["BASE_REF"]):
                ok, motivo = chamar(at.provar, e, "3.12", ARVORE, f"{D} {ARVORE}\n", ler)
                self.assertFalse(ok, motivo)
        self.assertFalse([c for c in chamadas if "check-runs" in c or "pull_request" in c])
        self.assertTrue(callable(at.prova_do_pr))  # F6 a trouxe de volta: ela lê o run do PR, nunca o check solto
        chamadas.clear()
        chamar(at.prova_do_pr, {"REPO": REPO, "EVENTO": "push", "REF": "refs/heads/develop", "SHA": D,
                                "GITHUB_WORKFLOW_REF": f"{REPO}/.github/workflows/ci.yml@refs/heads/develop"}, ler)
        self.assertFalse([c for c in chamadas if "check-runs" in c])
        self.assertNotIn("check-runs", SCRIPT.read_text(encoding="utf-8"))

    def test_execucao_de_outro_workflow_nao_tem_jobs_lidos(self):
        chamadas = []
        self.assertFalse(self.provar(execucoes=[execucao(path=".github/workflows/catraca.yml")], chamadas=chamadas)[0])
        self.assertFalse([c for c in chamadas if "/jobs" in c])

    def test_resposta_estranha_da_api_nao_prova(self):
        for resposta in (None, [], {"workflow_runs": None}, {"workflow_runs": [None]}, {"workflow_runs": "x"}):
            with self.subTest(resposta=resposta):
                self.assertFalse(chamar(at.provar, env(), "3.12", ARVORE, f"{D} {ARVORE}\n", lambda c, r=resposta: r)[0])


class ProvaDoPr(unittest.TestCase):
    """F6 (v0481 E32.9): o push na develop reaproveita o PR mesclado quando a árvore do head é a do commit, a develop anterior
    é ancestral do head e o run do ci.yml do PR (pull_request, mesmo head_sha e ramo, base develop) tem o job `bateria` em success na
    tentativa mais recente; qualquer falta da prova roda a suíte inteira (A1 do parecer de segurança do #929)."""

    ARV, ANT, CAB, PR, BASE, RUN = "1" * 40, "2" * 40, "3" * 40, 77, "4" * 40, 555
    RAMO = "melhoria/x"
    WF = f"{REPO}/.github/workflows/ci.yml@refs/heads/develop"

    def ambiente(self, **mudar):
        e = {"REPO": REPO, "EVENTO": "push", "REF": "refs/heads/develop", "SHA": D, "GITHUB_WORKFLOW_REF": self.WF}
        e.update(mudar)
        return e

    def rodada(self, **mudar):
        base = {"id": self.RUN, "run_attempt": 1, "event": "pull_request", "head_sha": self.CAB, "path": ".github/workflows/ci.yml",
                "repository": {"full_name": REPO}, "head_repository": {"full_name": REPO}, "status": "completed",
                "head_branch": self.RAMO, "pull_requests": []}  # a API real esvazia pull_requests depois do merge
        base.update(mudar)
        return base

    def job(self, **mudar):
        base = {"name": "bateria", "conclusion": "success", "head_sha": self.CAB, "run_id": self.RUN, "run_attempt": 1}
        base.update(mudar)
        return base

    def api(self, arvore_do_head=None, status="ahead", status_da_base="ahead", runs=None, jobs=None, base="develop",
            repo_do_head=REPO, merge=None, merged="2026-11-26T10:00:00Z", pr=None, chamadas=None, do_ramo=None):
        pull = pr if pr is not None else {
            "number": self.PR, "head": {"sha": self.CAB, "ref": self.RAMO, "repo": {"full_name": repo_do_head}},
            "base": {"ref": base, "sha": self.BASE},
            "merge_commit_sha": merge or D, "merged_at": merged}
        execucoes = [self.rodada()] if runs is None else runs
        respostas = {
            f"repos/{REPO}/commits/{D}": {"commit": {"tree": {"sha": self.ARV}}, "parents": [{"sha": self.ANT}]},
            f"repos/{REPO}/commits/{D}/pulls?per_page=10": [pull],
            f"repos/{REPO}/git/commits/{self.CAB}": {"tree": {"sha": arvore_do_head or self.ARV}},
            f"repos/{REPO}/compare/{self.ANT}...{self.CAB}": {"status": status},
            f"repos/{REPO}/compare/{self.BASE}...{self.CAB}": {"status": status_da_base},
            f"repos/{REPO}/actions/runs?head_sha={self.CAB}&event=pull_request&per_page=100": {"workflow_runs": execucoes}}
        paginas = [[{"number": self.PR, "base": {"ref": "develop"}}]] if do_ramo is None else do_ramo
        for pagina, conteudo in enumerate(paginas, 1):
            consulta = urllib.parse.urlencode({"head": f"dono:{self.RAMO}", "state": "all", "per_page": 100, "page": pagina})
            respostas[f"repos/{REPO}/pulls?{consulta}"] = conteudo
        for numero in {r.get("id") for r in execucoes} | {self.RUN}:
            lista = jobs.get(numero) if isinstance(jobs, dict) else jobs
            respostas[f"repos/{REPO}/actions/runs/{numero}/jobs?per_page=100"] = {
                "jobs": [self.job(run_id=numero), self.selo(run_id=numero)] if lista is None else lista}

        def ler(caminho):
            if chamadas is not None:
                chamadas.append(caminho)
            return respostas[caminho]
        return ler

    def prova(self, **api):
        return chamar(at.prova_do_pr, self.ambiente(), self.api(**api))

    def test_pr_mesclado_com_a_mesma_arvore_e_o_run_do_pr_verde_prova(self):
        ok, motivo = self.prova()
        self.assertTrue(ok, motivo)
        self.assertIn(f"PR #{self.PR}", motivo)
        self.assertIn(f"run {self.RUN}", motivo)

    def test_casos_de_abuso_do_parecer_de_seguranca_a1(self):
        """1: run com outra base ou base fora do head; 2: check sem run do ci.yml (criado pela API); 3: workflow_dispatch ou outro
        path com o job bateria; 4: tentativa mais recente vermelha com a anterior verde."""
        recente = self.RUN + 1
        casos = {
            "1 run de outro ramo do mesmo head": dict(runs=[self.rodada(head_branch="melhoria/y")]),
            "1 base do PR fora do head": dict(status_da_base="diverged"),
            "2 check de API sem run do ci.yml": dict(runs=[]),
            "3 workflow_dispatch": dict(runs=[self.rodada(event="workflow_dispatch")]),
            "3 push": dict(runs=[self.rodada(event="push")]),
            "3 outro path": dict(runs=[self.rodada(path=".github/workflows/outro.yml")]),
            "3 run de fork": dict(runs=[self.rodada(head_repository={"full_name": "fork/forge"})]),
            "3 run de outro repositório": dict(runs=[self.rodada(repository={"full_name": "fork/forge"})]),
            "3 run em andamento": dict(runs=[self.rodada(status="in_progress")]),
            "3 run de outro head": dict(runs=[self.rodada(head_sha="8" * 40)]),
            "4 tentativa mais recente vermelha": dict(jobs=[self.job(conclusion="failure"), self.selo()]),
            "4 job de tentativa anterior": dict(runs=[self.rodada(run_attempt=2)], jobs=[self.job(run_attempt=1), self.selo(run_attempt=1)]),
            "4 run mais recente vermelho, o anterior verde": dict(
                runs=[self.rodada(), self.rodada(id=recente)],
                jobs={self.RUN: [self.job(), self.selo()], recente: [self.job(run_id=recente, conclusion="failure"), self.selo(run_id=recente)]})}
        for nome, mudanca in casos.items():
            with self.subTest(nome):
                self.assertFalse(self.prova(**mudanca)[0], nome)

    def test_run_de_outro_pr_do_mesmo_ramo_e_head_nao_liga_ao_pr_da_develop(self):
        """S3 do review e S1 da segurança (volta 1 do #932): run mais recente de outro PR aberto (outra base) não prova nem reprova."""
        mais_novo = self.RUN + 1
        outro = {"number": 999, "base": {"ref": "melhoria/y"}}
        proprio = {"number": self.PR, "base": {"ref": "develop"}}
        for nome, ligados in {"outra base": [outro], "outra base, mesmo número": [{"number": self.PR, "base": {"ref": "homolog"}}],
                              "o próprio e outro": [proprio, outro], "lista de tipo errado": "x"}.items():
            with self.subTest(nome):
                ok, motivo = self.prova(runs=[self.rodada(), self.rodada(id=mais_novo, pull_requests=ligados)],
                                        jobs={self.RUN: [self.job(conclusion="failure")], mais_novo: [self.job(run_id=mais_novo)]})
                self.assertFalse(ok, motivo)
        ok, motivo = self.prova(runs=[self.rodada(pull_requests=[proprio])])
        self.assertTrue(ok, motivo)

    def test_pr_empilhado_do_mesmo_ramo_ja_mesclado_ou_fechado_nao_prova(self):
        """S2 da segurança (volta 2 do #932): a API esvazia o pull_requests do run do PR empilhado depois do merge ou do fechamento;
        a lista de PRs do ramo (state=all, todas as páginas) com base fora da develop, falha ou formato errado não prova."""
        mais_novo = self.RUN + 1
        proprio = {"number": self.PR, "base": {"ref": "develop"}}
        empilhado = {"number": 999, "base": {"ref": "melhoria/y"}}
        cheia = [{"number": n, "base": {"ref": "develop"}} for n in range(1000, 1100)]
        runs = [self.rodada(), self.rodada(id=mais_novo, pull_requests=[])]
        jobs = {self.RUN: [self.job(conclusion="failure")], mais_novo: [self.job(run_id=mais_novo)]}
        casos = {"empilhado na primeira página": [[proprio, empilhado]], "empilhado na segunda página": [cheia, [empilhado]],
                 "lista de tipo errado": ["x"], "item fora do formato": [[proprio, "x"]], "item sem base": [[proprio, {"number": 5}]],
                 "passou do limite de páginas": [cheia] * at.LIMITE_DE_PAGINAS}
        for nome, paginas in casos.items():
            with self.subTest(nome):
                ok, motivo = self.prova(runs=runs, jobs=jobs, do_ramo=paginas)
                self.assertFalse(ok, motivo)
        ok, motivo = self.prova(do_ramo=[cheia, [proprio]])  # todas as páginas contra a develop: o merge real segue provando
        self.assertTrue(ok, motivo)
        lida = self.api()

        def falha(caminho):
            if "/pulls?head=" in caminho:
                raise OSError("rede")
            return lida(caminho)
        with self.assertRaises(OSError):  # a listagem que falha não prova: main trata como falta de prova (rc 1)
            at.prova_do_pr(self.ambiente(), falha)

    def test_o_run_mais_recente_verde_prova_apesar_de_um_anterior_vermelho(self):
        velho = self.RUN - 1
        ok, motivo = self.prova(runs=[self.rodada(id=velho), self.rodada()],
                                jobs={velho: [self.job(run_id=velho, conclusion="failure")], self.RUN: [self.job(), self.selo()]})
        self.assertTrue(ok, motivo)

    def selo(self, arvore=None, nome="árvore já provada na develop", passos=None, **mudar):
        """O selo é o passo `árvore testada <árvore>` do job `árvore já provada na develop` do run do PR."""
        passos = ([{"name": "Checkout", "conclusion": "success"}, {"name": f"{at.NOME_DO_SELO}{arvore or self.ARV}", "conclusion": "success"}]
                  if passos is None else passos)
        return self.job(**{"name": nome, "steps": passos, **mudar})

    def test_e14_839_head_de_arvore_diferente_prova_pelo_selo_do_merge_de_teste(self):
        """E14.839: a develop andou depois do último envio do PR (árvore do head difere da do merge, base fora do head), mas o run do
        PR testou o merge de teste e o job `árvore testada <árvore>` do mesmo run diz que foi a árvore do commit: reaproveita."""
        ok, motivo = self.prova(arvore_do_head="9" * 40, status="diverged", status_da_base="diverged",
                                jobs=[self.job(), self.selo()])
        self.assertTrue(ok, motivo)
        self.assertIn("suíte inteira selada", motivo)

    def test_e14_839_sem_selo_ou_selo_que_nao_vale_roda_a_suite_inteira(self):
        """Árvore diferente roda tudo: sem selo, selo de outra árvore, vermelho, duplicado, de outro run ou com bateria vermelha."""
        outro = self.RUN + 1
        casos = {"sem selo": [self.job()],
                 "selo de outra árvore": [self.job(), self.selo("8" * 40)],
                 "selo vermelho": [self.job(), self.selo(conclusion="failure")],
                 "passo do selo vermelho": [self.job(), self.selo(passos=[{"name": f"{at.NOME_DO_SELO}{self.ARV}", "conclusion": "failure"}])],
                 "passo do selo pulado": [self.job(), self.selo(passos=[{"name": f"{at.NOME_DO_SELO}{self.ARV}", "conclusion": "skipped"}])],
                 "job sem passos": [self.job(), self.selo(passos=[])],
                 "job com steps nulo": [self.job(), self.selo(steps=None)],
                 "dois passos de selo": [self.job(), self.selo(passos=[{"name": f"{at.NOME_DO_SELO}{self.ARV}", "conclusion": "success"},
                                                                         {"name": f"{at.NOME_DO_SELO}{'8' * 40}", "conclusion": "success"}])],
                 "dois jobs do selo": [self.job(), self.selo(), self.selo()],
                 "job de outro nome com o passo": [self.job(), self.selo(nome="outro job")],
                 "selo de outro run": [self.job(), self.selo(run_id=outro)],
                 "selo de outro head": [self.job(), self.selo(head_sha="8" * 40)],
                 "selo de tentativa anterior": [self.job(), self.selo(run_attempt=2)],
                 "bateria vermelha com selo": [self.job(conclusion="failure"), self.selo()],
                 "selo sem bateria": [self.selo()]}
        for nome, jobs in casos.items():
            for do_head in ("9" * 40, None):  # C1.4: as mesmas conferências valem com a árvore do head igual à do commit
                with self.subTest(nome, arvore_do_head=do_head):
                    self.assertFalse(self.prova(arvore_do_head=do_head, jobs=jobs)[0], nome)

    def test_e14_839_o_selo_nao_afrouxa_o_caminho_da_arvore_igual(self):
        """S1-a e C1.5: sem o selo `suíte inteira` a bateria sozinha não prova, nem com a árvore igual; com o selo e a base ou a develop
        anterior fora do head, ainda reprova."""
        self.assertFalse(self.prova(jobs=[self.job()])[0])
        self.assertTrue(self.prova(jobs=[self.job(), self.selo()])[0])
        self.assertFalse(self.prova(status_da_base="diverged", jobs=[self.job(), self.selo()])[0])
        self.assertFalse(self.prova(status="diverged", jobs=[self.job(), self.selo()])[0])

    def test_c1_4_selo_sem_arvore_no_formato_nao_prova(self):
        """C1.4 (a guarda `if selo:` saiu): o selo é exigido sempre; sem árvore, ou fora do formato, nada prova, nem o passo de nome
        só com o prefixo (selo vazio) nem a árvore sem tipo, que sem a guarda lançaria em vez de reprovar."""
        for selo, passo, motivo in ((None, at.NOME_DO_SELO, "selo sem árvore"), ("", at.NOME_DO_SELO, "árvore do selo fora do formato"),
                                    ("1" * 39, at.NOME_DO_SELO + "1" * 39, "árvore do selo fora do formato")):
            with self.subTest(selo=selo):
                ler = self.api(jobs=[self.job(), self.selo(passos=[{"name": passo, "conclusion": "success"}])])
                self.assertEqual(chamar(at.bateria_do_run_do_pr, REPO, self.CAB, self.RAMO, self.BASE, self.PR, ler, selo),
                                 (False, motivo))
        ler = self.api(jobs=[self.job(), self.selo()])  # o controle: a árvore no formato, com o passo dela, prova
        self.assertTrue(at.bateria_do_run_do_pr(REPO, self.CAB, self.RAMO, self.BASE, self.PR, ler, self.ARV)[0])

    def test_c1_6_o_nome_do_passo_do_selo_no_ci_yml_e_o_da_constante_byte_a_byte(self):
        """C1.6: o `suíte` e o `í` do ci.yml (NFC) e a vírgula e os espaços são os da constante; sem cópia do nome (AR-14)."""
        ci = (Path(at.__file__).resolve().parent.parent / ".github/workflows/ci.yml").read_text(encoding="utf-8")
        esperado = at.NOME_DO_SELO + "${{ steps.testada.outputs.testada }}"
        self.assertEqual(re.findall(r"(?m)^      - name: (.*árvore testada.*)$", ci), [esperado])
        self.assertIn(f"      - name: {esperado}\n".encode("utf-8"), ci.encode("utf-8"))

    def test_c1_3_nome_antigo_do_selo_nao_prova(self):
        """C1.3: sem transição, só `suíte inteira, árvore testada <árvore>` por igualdade exata; o nome antigo ou de outra grafia não vale."""
        self.assertEqual(at.NOME_DO_SELO, "suíte inteira, árvore testada ")
        for nome in (f"árvore testada {self.ARV}", f"suíte inteira, árvore testada  {self.ARV}", f"Suíte inteira, árvore testada {self.ARV}",
                     f"suite inteira, árvore testada {self.ARV}", f"suíte inteira, árvore testada {self.ARV} ",
                     f"suíte inteira, árvore testada {self.ARV}".replace("í", "i\u0301")):
            for do_head in ("9" * 40, None):
                with self.subTest(nome, arvore_do_head=do_head):
                    passos = [{"name": nome, "conclusion": "success"}]
                    self.assertFalse(self.prova(arvore_do_head=do_head, jobs=[self.job(), self.selo(passos=passos)])[0])

    def test_qualquer_falta_da_prova_roda_a_suite_inteira(self):
        casos = {"árvore do head diferente sem selo": dict(arvore_do_head="9" * 40, jobs=[self.job()]),
                 "develop anterior fora do head": dict(status="diverged"),
                 "develop anterior atrás do head": dict(status="behind"),
                 "sem o job bateria": dict(jobs=[self.job(name="bateria (pareceres)")]),
                 "dois jobs bateria": dict(jobs=[self.job(), self.job()]),
                 "job de outro sha": dict(jobs=[self.job(head_sha="8" * 40)]),
                 "job de outro run": dict(jobs=[self.job(run_id=1)]),
                 "job sem conclusão": dict(jobs=[{k: v for k, v in self.job().items() if k != "conclusion"}]),
                 "job pulado": dict(jobs=[self.job(conclusion="skipped")]),
                 "PR para outra base": dict(base="homolog"),
                 "head de fork": dict(repo_do_head="fork/forge"),
                 "PR mesclado em outro commit": dict(merge="7" * 40),
                 "PR não mesclado": dict(merged=None),
                 "PR sem número": dict(pr={"head": {"sha": "3" * 40, "ref": "melhoria/x", "repo": {"full_name": REPO}},
                                           "base": {"ref": "develop", "sha": "4" * 40}, "merge_commit_sha": D, "merged_at": "x"}),
                 "base do PR sem sha": dict(pr={"number": 7, "head": {"sha": "3" * 40, "ref": "melhoria/x", "repo": {"full_name": REPO}},
                                                "base": {"ref": "develop"}, "merge_commit_sha": D, "merged_at": "x"}),
                 "base do PR fora do formato de sha": dict(pr={"number": 7, "head": {"sha": "3" * 40, "ref": "melhoria/x", "repo": {"full_name": REPO}},
                                                              "base": {"ref": "develop", "sha": "nao-e-sha"}, "merge_commit_sha": D, "merged_at": "x"}),
                 "head do PR sem ramo": dict(pr={"number": 7, "head": {"sha": "3" * 40, "repo": {"full_name": REPO}},
                                                  "base": {"ref": "develop", "sha": "4" * 40}, "merge_commit_sha": D, "merged_at": "x"}),
                 "sem PR": dict(pr={})}
        for nome, mudanca in casos.items():
            with self.subTest(nome):
                self.assertFalse(self.prova(**mudanca)[0], nome)

    def test_commit_sem_pai_ou_com_pai_fora_do_formato_nao_prova(self):
        for nome, pais in {"sem pai": [], "sem lista de pais": None, "pai fora do formato": [{"sha": "nao-e-sha"}]}.items():
            with self.subTest(nome):
                lida = self.api()
                commit = {"commit": {"tree": {"sha": self.ARV}}}
                if pais is not None:
                    commit["parents"] = pais

                def ler(caminho, lida=lida, commit=commit):
                    return commit if caminho == f"repos/{REPO}/commits/{D}" else lida(caminho)
                ok, motivo = chamar(at.prova_do_pr, self.ambiente(), ler)
                self.assertIs(ok, False, motivo)
                self.assertEqual(motivo, "commit sem árvore ou sem pai no formato")

    def test_ambiente_sem_campo_ou_com_tipo_errado_nao_prova_e_nao_lanca(self):  # o contrato é não lançar (C-7)
        for k in ("REPO", "EVENTO", "REF", "SHA", "GITHUB_WORKFLOW_REF"):
            for valor in (None, 3):
                with self.subTest(k=k, valor=valor):
                    chamadas = []
                    ok, motivo = chamar(at.prova_do_pr, self.ambiente(**{k: valor}), self.api(chamadas=chamadas))
                    self.assertIs(ok, False, motivo)
                    self.assertEqual(motivo, "só o push na develop do ci.yml do próprio repositório")
                    self.assertEqual(chamadas, [])
        self.assertEqual(chamar(at.prova_do_pr, {}, self.api()), (False, "só o push na develop do ci.yml do próprio repositório"))

    def test_fora_do_push_na_develop_do_proprio_ci_nao_le_a_api(self):
        for mudanca in (dict(EVENTO="pull_request"), dict(REF="refs/heads/homolog"), dict(SHA="xyz"), dict(REPO="sem-barra"),
                        dict(GITHUB_WORKFLOW_REF=f"{REPO}/.github/workflows/outro.yml@refs/heads/develop")):
            with self.subTest(mudanca):
                chamadas = []
                self.assertFalse(chamar(at.prova_do_pr, self.ambiente(**mudanca), self.api(chamadas=chamadas))[0])
                self.assertEqual(chamadas, [])

    def test_erro_da_api_sai_1_sem_detalhe(self):
        ambiente = {"PATH": os.environ["PATH"], **self.ambiente(GITHUB_API_URL="http://127.0.0.1:9", GH_TOKEN="segredo")}
        saida = subprocess.run([sys.executable, "-I", str(SCRIPT), "--do-pr"], env=ambiente, capture_output=True, text=True, check=False)
        self.assertEqual(saida.returncode, 1)
        self.assertNotIn("segredo", saida.stdout + saida.stderr)
        self.assertIn("a suíte do push roda inteira", saida.stdout)


class ServidorFalso(http.server.BaseHTTPRequestHandler):
    """A API do GitHub para a linha de comando: runs e jobs fixos; `status` != 200 responde erro; guarda o cabeçalho."""
    execucoes, jobs, status, vistos = [], {}, 200, []

    def do_GET(self):  # noqa: N802 (nome do http.server)
        type(self).vistos.append((self.path, self.headers.get("Authorization")))
        corpo = json.dumps(ler_falso(self.execucoes, self.jobs)(self.path.lstrip("/"))).encode()
        self.send_response(self.status)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(corpo)

    def log_message(self, *args):
        pass


class LinhaDeComando(unittest.TestCase):
    """O script de verdade (git e HTTP), num repositório temporário e com a API num servidor local."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="arvore-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.env = sem_manutencao({"PATH": os.environ["PATH"], "HOME": str(self.tmp), "GIT_CONFIG_GLOBAL": "/dev/null",
                                   "GIT_CONFIG_SYSTEM": "/dev/null", "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t",
                                   "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"})
        self.git("init", "-q", "-b", "develop")
        (self.tmp / "a.txt").write_text("a\n")
        self.git("add", "a.txt")
        self.git("commit", "-qm", "a")
        self.d = self.git("rev-parse", "HEAD")
        self.git("checkout", "-qb", "homolog")
        self.git("commit", "-q", "--allow-empty", "-m", "merge da develop na homolog (mesma árvore)")
        ServidorFalso.execucoes = [execucao(head_sha=self.d)]
        ServidorFalso.jobs = {7: [job(head_sha=self.d)]}
        ServidorFalso.status, ServidorFalso.vistos = 200, []
        self.servidor = http.server.ThreadingHTTPServer(("127.0.0.1", 0), ServidorFalso)
        threading.Thread(target=self.servidor.serve_forever, daemon=True).start()
        self.addCleanup(self.servidor.server_close)
        self.addCleanup(self.servidor.shutdown)

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.tmp, env=self.env, capture_output=True, text=True, check=True).stdout.strip()

    def roda(self, *args, **muda):
        e = {**self.env, **env("push", ref="refs/heads/homolog"), "GH_TOKEN": "segredo-do-teste",
             "GITHUB_API_URL": f"http://127.0.0.1:{self.servidor.server_port}", **muda}
        return subprocess.run([sys.executable, "-I", str(SCRIPT), *args], cwd=self.tmp, env=e, capture_output=True, text=True)

    def test_prova_completa_sai_0_e_usa_o_token(self):
        r = self.roda("--python", "3.12")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("arvore-testada: provada: árvore", r.stdout)
        self.assertNotIn("segredo-do-teste", r.stdout + r.stderr)
        self.assertTrue(ServidorFalso.vistos)
        self.assertTrue(all(h == "Bearer segredo-do-teste" for _, h in ServidorFalso.vistos), ServidorFalso.vistos)

    def test_sem_prova_sai_1_e_a_suite_roda(self):
        ServidorFalso.jobs = {7: [job(head_sha=self.d, conclusion="failure")]}
        r = self.roda("--python", "3.12")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("a suíte roda inteira", r.stdout)

    def test_erro_da_api_sai_1_sem_detalhe(self):
        ServidorFalso.status = 500
        r = self.roda("--python", "3.12")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("erro ao ler a prova (HTTPError)", r.stdout)
        self.assertNotIn("segredo-do-teste", r.stdout + r.stderr)

    def test_arvore_mudada_sai_1(self):
        (self.tmp / "a.txt").write_text("b\n")
        self.git("commit", "-qam", "muda")
        self.assertEqual(self.roda("--python", "3.12").returncode, 1)

    def test_evento_fora_da_lista_e_python_fora_do_formato_saem_1(self):
        self.assertEqual(self.roda("--python", "3.12", EVENTO="workflow_dispatch").returncode, 1)
        self.assertEqual(self.roda("--python", "3.12; x").returncode, 1)
        self.assertEqual(ServidorFalso.vistos, [])

    def test_fora_de_um_repositorio_git_sai_1(self):
        r = subprocess.run([sys.executable, "-I", str(SCRIPT)], cwd="/", capture_output=True, text=True,
                           env={"PATH": "/usr/bin:/bin", **env("push", ref="refs/heads/main")})
        self.assertEqual(r.returncode, 1)
        self.assertIn("a suíte roda inteira", r.stdout)


if __name__ == "__main__":
    unittest.main()
