"""Modelo de CI (E900.1168): a junção não repete a suíte quando a árvore é a que ela já testou no PR, com a rodada verde.

O passo do modelo roda aqui com um `gh` de mentira (respostas fixas, filtradas pelo `jq`) e um repositório git descartável."""
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "tests"))
from test_modelo_ci import ambiente_limpo, avaliar, git, ler, script  # noqa: E402

GH_DE_MENTIRA = """#!/usr/bin/env python3
import json, os, subprocess, sys
caminho, filtro = sys.argv[2], sys.argv[4]
for trecho, resposta in json.load(open(os.environ["RESPOSTAS"])).items():
    if trecho in caminho:
        if resposta is None:  # a API falhou: o gh sai 1 e escreve o erro na saída
            print('{"message": "Not Found"}')
            sys.exit(1)
        sys.exit(subprocess.run(["jq", "-r", filtro], input=json.dumps(resposta), text=True).returncode)
sys.exit(1)
"""
PASSO = "Junção com árvore já testada no PR"
CABECA, PREFIXO = "c" * 40, "suíte verde na árvore "


def rodada(numero=20, status="completed", conclusion="success", tentativa=1):
    return {"id": numero, "status": status, "conclusion": conclusion, "run_attempt": tentativa}


def pr(sha, **muda):
    base = {"number": 7, "merge_commit_sha": sha, "merged_at": "2026-01-01T00:00:00Z", "base": {"ref": "develop"},
            "head": {"sha": CABECA, "repo": {"full_name": "dono/app"}}}
    return {**base, **muda}


def evento(*nomes):
    return [{"event": n} for n in nomes]


def jobs(arvore, job="success", passo="success", numero=7, base="develop"):
    nome = f"{PREFIXO}{arvore}, PR {numero} para {base}"
    # o nome sem PR e base (o de uma rodada de modelo anterior) vem junto em toda resposta: sozinho, ele não é prova
    return {"jobs": [{"conclusion": job, "steps": [{"name": "Pronto", "conclusion": "success"},
                                                   {"name": PREFIXO + arvore, "conclusion": passo},
                                                   {"name": nome, "conclusion": passo}]}]}


class Juncao(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.dir = Path(pasta.name)
        git(self.dir, "init", "-q", "-b", "develop")
        git(self.dir, "config", "user.email", "t@t")
        git(self.dir, "config", "user.name", "t")
        (self.dir / "a.txt").write_text("a")
        git(self.dir, "add", "a.txt")
        git(self.dir, "commit", "-qm", "junção")
        self.sha = git(self.dir, "rev-parse", "HEAD")
        self.arvore = git(self.dir, "rev-parse", "HEAD^{tree}")
        (self.dir / "bin").mkdir()
        (self.dir / "bin" / "gh").write_text(GH_DE_MENTIRA, encoding="utf-8")
        (self.dir / "bin" / "gh").chmod(0o755)

    def provar(self, prs=..., rodadas=..., passos=..., eventos=..., sha=None, fluxo="ci.yml"):
        respostas = {f"repos/dono/app/commits/{self.sha}/pulls": [pr(self.sha)] if prs is ... else prs,
                     f"repos/dono/app/actions/workflows/{fluxo}/runs?head_sha={CABECA}&event=pull_request&":
                         {"workflow_runs": [rodada()]} if rodadas is ... else rodadas,
                     "repos/dono/app/actions/runs/20/jobs": jobs(self.arvore) if passos is ... else passos,
                     "repos/dono/app/issues/7/events?": evento("merged", "closed") if eventos is ... else eventos}
        (self.dir / "respostas.json").write_text(json.dumps(respostas))
        saida = self.dir / "saida"
        saida.write_text("")
        env = ambiente_limpo(PATH=f"{self.dir / 'bin'}:{os.environ['PATH']}", RESPOSTAS=str(self.dir / "respostas.json"),
                             GITHUB_OUTPUT=str(saida), REPO="dono/app", SHA=sha or self.sha, RAMO="develop",
                             FLUXO=f"dono/app/.github/workflows/{fluxo}@refs/heads/develop")
        # o Actions roda `run:` com `bash -e {0}`; o passo nunca pode reprovar o job
        subprocess.run(["bash", "-e", "-c", script(PASSO)], cwd=self.dir, env=env, check=True, capture_output=True)
        return dict(l.split("=", 1) for l in saida.read_text().splitlines())

    def roda_a_suite(self, **caso):
        self.assertEqual(self.provar(**caso), {"ja_testada": "false", "motivo": ""}, caso)

    def test_mesma_arvore_e_rodada_verde_pula_com_o_motivo(self):
        r = self.provar()
        self.assertEqual(r["ja_testada"], "true")
        for trecho in (self.arvore, "PR #7", "rodada 20"):
            self.assertIn(trecho, r["motivo"])
        self.assertEqual(self.provar(fluxo="testes.yml")["ja_testada"], "true")

    def test_juncao_com_conteudo_novo_roda(self):
        self.roda_a_suite(passos=jobs("0" * 40))

    def test_passo_ou_job_sem_sucesso_roda(self):
        self.roda_a_suite(passos=jobs(self.arvore, passo="skipped"))
        self.roda_a_suite(passos=jobs(self.arvore, job="failure"))
        self.roda_a_suite(passos={"jobs": []})

    def test_rodada_que_nao_ficou_verde_roda(self):
        for status, fim in (("completed", "failure"), ("completed", "cancelled"), ("in_progress", None),
                            ("in_progress", "success"), ("completed", "skipped")):
            self.roda_a_suite(rodadas={"workflow_runs": [rodada(status=status, conclusion=fim)]})

    def test_vermelha_nunca_e_passada_por_cima(self):
        for vermelha in (10, 30):
            self.roda_a_suite(rodadas={"workflow_runs": [rodada(), rodada(vermelha, conclusion="failure")]})

    def test_rodada_reexecutada_ate_ficar_verde_roda(self):
        self.roda_a_suite(rodadas={"workflow_runs": [rodada(tentativa=2)]})
        self.roda_a_suite(rodadas={"workflow_runs": [rodada(), rodada(10, tentativa=2)]})

    def test_rodada_de_outro_pr_ou_de_outra_base_roda(self):
        self.roda_a_suite(passos=jobs(self.arvore, numero=8))
        self.roda_a_suite(passos=jobs(self.arvore, numero=77))
        self.roda_a_suite(passos=jobs(self.arvore, base="main"))  # o PR trocou de base depois da rodada

    def test_sem_rodada_ou_com_mais_de_uma_roda(self):
        self.roda_a_suite(rodadas={"workflow_runs": []})
        for outra in (10, 30):  # as duas verdes, e a que tem o passo é a 20
            self.roda_a_suite(rodadas={"workflow_runs": [rodada(), rodada(outra)]})

    def test_pr_que_trocou_de_base_roda(self):
        for troca in ("base_ref_changed", "automatic_base_change_succeeded"):
            self.roda_a_suite(eventos=evento(troca, "merged", "closed"))

    def test_eventos_vazios_ou_com_pagina_cheia_roda(self):
        self.roda_a_suite(eventos=[])
        self.roda_a_suite(eventos=evento(*["labeled"] * 100))

    def test_base_com_nome_que_comeca_igual_roda(self):
        self.roda_a_suite(passos=jobs(self.arvore, base="develop-2"))
        self.roda_a_suite(prs=[pr(self.sha, base={"ref": "develop-2"})])

    def test_sem_resposta_da_api_roda(self):
        for chamada in ("prs", "rodadas", "passos", "eventos"):
            self.roda_a_suite(**{chamada: None})

    def test_envio_direto_ou_pr_que_nao_serve_roda(self):
        fork = {"sha": CABECA, "repo": {"full_name": "outro/app"}}
        for prs in ([], [pr(self.sha, merged_at=None)], [pr("d" * 40)], [pr(self.sha, base={"ref": "main"})],
                    [pr(self.sha, head=fork)], [pr(self.sha), pr(self.sha, number=8)]):
            self.roda_a_suite(prs=prs)

    def test_commit_que_o_git_nao_le_roda(self):
        self.roda_a_suite(sha="d" * 40)

    def test_o_nome_do_passo_da_suite_e_o_que_o_push_procura(self):
        linha = re.search(r"- name: Árvore testada\n        id: arvore\n        run: (.+)\n", ler()).group(1)
        saida = self.dir / "saida"
        subprocess.run(["bash", "-e", "-c", linha], cwd=self.dir, check=True, env=ambiente_limpo(GITHUB_OUTPUT=str(saida)))
        self.assertEqual(saida.read_text(), f"arvore={self.arvore}\n")
        suite = ler().split("\n  suite:\n", 1)[1].split("\n  ci:\n", 1)[0]
        passo = re.search(r"- name: (%s.+)\n        if: github.event_name == 'pull_request'\n" % PREFIXO, suite)
        nome = passo.group(0)
        self.assertNotIn(" #", passo.group(1))  # em YAML, o resto da linha viraria comentário
        # o nome que o Actions resolve no PR é o que o push da junção do mesmo PR aceita
        resolvido = passo.group(1)
        for expressao, valor in (("steps.arvore.outputs.arvore", self.arvore), ("github.event.pull_request.number", "7"),
                                 ("github.base_ref", "develop")):
            resolvido = resolvido.replace("${{ %s }}" % expressao, valor)
        passos = {"jobs": [{"conclusion": "success", "steps": [{"name": resolvido, "conclusion": "success"}]}]}
        self.assertEqual(self.provar(passos=passos)["ja_testada"], "true")
        # a árvore é lida antes da suíte e o passo da prova vem depois dela (só roda com ela verde)
        self.assertLess(suite.index("- name: Árvore testada"), suite.index("- name: Pronto"))
        self.assertLess(suite.index("- name: Pronto"), suite.index(nome))


class Modelo(unittest.TestCase):
    def test_consulta_so_no_push_e_so_com_leitura(self):
        self.assertFalse(avaliar(condicao_de_prova(), {"github.event_name": "pull_request"}))
        self.assertTrue(avaliar(condicao_de_prova(), {"github.event_name": "push"}))
        mudanca, resto = ler().split("\n  suite:\n", 1)
        for permissao in ("contents: read", "actions: read", "pull-requests: read"):
            self.assertIn("\n      " + permissao, mudanca)
        for permissao in ("actions:", "pull-requests:", "GH_TOKEN"):
            self.assertNotIn(permissao, resto)
        self.assertEqual(ler().count("GH_TOKEN"), 1)
        self.assertNotIn(": write", ler())

    def agregar(self, so_documento, ja_testada, suite, mudanca="success"):
        with tempfile.TemporaryDirectory() as d:
            resumo = Path(d) / "resumo"
            env = ambiente_limpo(MUDANCA=mudanca, SO_DOCUMENTO=so_documento, JA_TESTADA=ja_testada, SUITE=suite,
                                 MOTIVO="a árvore X já passou", GITHUB_STEP_SUMMARY=str(resumo))
            rc = subprocess.run(["bash", "-e", "-c", script("Suíte verde ou pulo provado")], env=env,
                                capture_output=True).returncode
            return rc == 0, resumo.read_text() if resumo.exists() else ""

    def test_check_ci_sai_na_juncao_com_o_motivo(self):
        self.assertEqual(self.agregar("false", "true", "skipped"), (True, "suíte pulada: a árvore X já passou\n"))
        self.assertEqual(self.agregar("true", "false", "skipped"),
                         (True, "suíte pulada: a mudança é só de documento\n"))

    def test_check_ci_nao_aceita_pulo_sem_prova(self):
        for suite in ("success", "failure", "cancelled"):
            self.assertEqual(self.agregar("false", "true", suite), (False, ""), suite)
        for ja_testada in ("false", ""):
            self.assertEqual(self.agregar("false", ja_testada, "skipped"), (False, ""), ja_testada)
        self.assertEqual(self.agregar("false", "true", "skipped", mudanca="failure"), (False, ""))


def condicao_de_prova():
    m = re.search(r"- name: %s\n        id: prova\n        if: (.+)\n" % PASSO, ler())
    assert m, PASSO
    return m.group(1)


if __name__ == "__main__":
    unittest.main()
