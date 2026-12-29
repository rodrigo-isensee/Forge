"""FECHAR-CHECKS-ANTES-DO-MERGE (v0478): antes do merge, o `bin/forge-fechar` lê os check-runs do head conferido e, por nome de `bateria`,
`bateria (python 3.14)` e `catraca`, julga só a execução mais recente (id maior; E75.6). No merge direto, recusa se ela falta ou não está em
completed/success (a conta do dono passaria pelo bypass do ruleset): terminada fora de success para; rodando ou ausente espera até
--espera e relê (FECHAR-SEM-AUTO-MERGE; aqui com --espera 0, sem espera). O --armar recusa (test_fechar_sem_auto_merge).

Reaproveita o ambiente de `test_fechar.Fechar` (repositório temporário, `gh` e `forge-check` falsos) sem herdar os testes dele.
"""
import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_fechar as base  # noqa: E402  (o módulo, não a classe: a classe seria coletada de novo aqui)
import test_fechar_espera_catraca as seq  # noqa: E402
import test_fechar_lote as lote  # noqa: E402

# a saída do --jq do script: nome, id, status, conclusão
VERDES = ["bateria\t11\tcompleted\tsuccess", "bateria (python 3.14)\t12\tcompleted\tsuccess", "catraca\t13\tcompleted\tsuccess"]
VERDES_77 = ["bateria\t11\tcompleted\tsuccess\t77", "bateria (python 3.14)\t12\tcompleted\tsuccess\t77", "catraca\t13\tcompleted\tsuccess\t77"]
JQ = '--jq .check_runs[] | [.name, .id, .status, (.conclusion // "-"), (.check_suite.id // "-")] | @tsv'


class FecharChecksDoHead(unittest.TestCase):
    setUp, tearDown, git, fechar = base.Fechar.setUp, base.Fechar.tearDown, base.Fechar.git, base.Fechar.fechar
    chamadas, merges = base.Fechar.chamadas, base.Fechar.merges

    def runs(self, linhas):
        (self.estado / "check_runs").write_text("".join(f"{l}\n" for l in linhas))

    def leituras(self):
        return [c for c in self.chamadas() if c.startswith("gh api repos/{owner}/{repo}/commits/") and "/check-runs?" in c]

    def assert_recusou(self, r, texto):
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn(texto, r.stderr)
        self.assertEqual(self.merges(), [])
        self.assertFalse([c for c in self.chamadas() if c.startswith("gh pr ready")])

    def test_check_runs_verdes_leem_o_head_conferido_e_mesclam(self):
        sha = self.git("rev-parse", "melhoria/x")
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(self.leituras(), [f"gh api repos/{{owner}}/{{repo}}/commits/{sha}/check-runs?filter=latest&per_page=100 {JQ}"])
        self.assertIn(f"check-runs obrigatórios do head {sha[:12]} verdes", r.stdout)
        self.assertEqual(len(self.merges()), 1)

    def test_exigido_vermelho_rodando_ou_ausente_recusa_o_merge(self):
        casos = {
            "catraca": ([*VERDES[:2], "catraca\t13\tcompleted\tfailure"], "terminou em failure na execução mais recente"),
            "bateria": (["bateria\t11\tin_progress\t-", *VERDES[1:]], "não está verde (completed/success)"),
            "bateria (python 3.14)": ([VERDES[0], VERDES[2]], "não está verde (completed/success)"),
        }
        for nome, (linhas, texto) in casos.items():
            with self.subTest(nome=nome):
                self.setUp()
                self.runs(linhas)
                r = self.fechar("p1", "--ref", "melhoria/x", "--espera", "0")
                self.assert_recusou(r, f"o check obrigatório {nome} do head")
                self.assertIn(texto, r.stderr)

    def test_nome_mais_longo_verde_nao_vale_pelo_exigido(self):
        self.runs(VERDES[1:])  # só `bateria (python 3.14)`: a `bateria` não está entre os check-runs
        self.assert_recusou(self.fechar("p1", "--ref", "melhoria/x", "--espera", "0"), "o check obrigatório bateria do head")

    def test_rotulo_aplicado_catraca_velha_cancelled_e_nova_verde_mescla(self):
        # E75.6 (A2 do review): a forma real do PR 745; o filter=latest devolve as duas suítes da catraca, em qualquer ordem
        velha = "catraca\t7\tcompleted\tcancelled"
        for ordem in ([velha, *VERDES], [*VERDES, velha]):
            with self.subTest(velha_primeiro=ordem[0] == velha):
                self.setUp()
                self.runs(ordem)
                r = self.fechar("p1", "--ref", "melhoria/x")
                self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
                self.assertIn("check-runs obrigatórios do head", r.stdout)
                self.assertEqual(len(self.merges()), 1)

    def test_execucao_mais_nova_com_falha_recusa_mesmo_com_a_velha_verde(self):
        for ordem in ([*VERDES, "catraca\t20\tcompleted\tfailure"], ["catraca\t20\tcompleted\tfailure", *VERDES]):
            with self.subTest(nova_primeiro=ordem[0].endswith("failure")):
                self.setUp()
                self.runs(ordem)
                self.assert_recusou(self.fechar("p1", "--ref", "melhoria/x"), "o check obrigatório catraca do head")

    def test_rodando_ou_ausente_espera_e_para_no_prazo_sem_merge(self):
        # FECHAR-SEM-AUTO-MERGE: o pendente não arma nada; espera até --espera (aqui 0) e para, sem merge
        for nome, linhas in {"rodando": [*VERDES[:2], "catraca\t13\tqueued\t-"], "ausente": VERDES[:2]}.items():
            with self.subTest(caso=nome):
                self.setUp()
                self.runs(linhas)
                r = self.fechar("p1", "--ref", "melhoria/x", "--espera", "0")
                self.assert_recusou(r, "o check obrigatório catraca do head")
                self.assertIn(f"(lida: {'queued/-' if nome == 'rodando' else 'ausente'}) após 0s; nada foi mesclado", r.stderr)
                self.assertEqual(len(self.leituras()), 1)

    def test_terminado_com_falha_recusa_sem_esperar(self):
        # E75.6 (A1 da segurança): a execução mais recente terminada fora de success para na hora, mesmo com prazo
        for conclusao in ("failure", "cancelled", "timed_out"):
            with self.subTest(conclusao=conclusao):
                self.setUp()
                self.runs(["catraca\t5\tcompleted\tsuccess", *VERDES[:2], f"catraca\t13\tcompleted\t{conclusao}"])
                r = self.fechar("p1", "--ref", "melhoria/x")
                self.assert_recusou(r, "o check obrigatório catraca do head")
                self.assertIn(f"terminou em {conclusao} na execução mais recente; nada foi mesclado", r.stderr)
                self.assertEqual(len(self.leituras()), 1)

    def test_skipped_nao_conta_nem_com_id_maior(self):
        # E114.5 (A1 da segurança): a execução em skipped (a do push na develop) não é verde nem falha; o exigido só em skipped fica ausente
        self.runs([*VERDES, "bateria\t40\tcompleted\tskipped"])
        r = self.fechar("p1", "--ref", "melhoria/x", "--espera", "0")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(len(self.merges()), 1)
        self.setUp()
        self.runs(["bateria\t40\tcompleted\tskipped", *VERDES[1:]])
        r = self.fechar("p1", "--ref", "melhoria/x", "--espera", "0")
        self.assert_recusou(r, "o check obrigatório bateria do head")
        self.assertIn("(lida: ausente) após 0s; nada foi mesclado", r.stderr)

    def test_exigido_a_mais_no_ruleset_do_destino_e_conferido(self):
        # E114.5 (A3 da segurança): os obrigatórios a mais do ruleset da base entram na conferência do passo 6
        (self.estado / "exigidos_develop").write_text("lint\n")
        with (self.estado / "checks").open("a") as f:
            f.write("lint\tpass\t1s\turl\n")  # o passo 4 o vê em pass (gh pr checks); o check-run dele não existe no head
        self.assert_recusou(self.fechar("p1", "--ref", "melhoria/x", "--espera", "0"), "o check obrigatório lint do head")

    def test_pr_que_muda_de_base_na_espera_dos_checks_nao_mescla(self):
        # E114.5 (A2 da segurança): o PR e a base são relidos depois da espera dos checks, logo antes do merge
        (self.estado / "pre_apos_checks").write_text("homolog false\n")
        self.assert_recusou(self.fechar("p1", "--ref", "melhoria/x"), "parou no passo 6: o PR tem base homolog, não develop")

    def test_leitura_dos_check_runs_que_falha_para(self):
        (self.estado / "falha_check_runs").write_text("3")
        self.assert_recusou(self.fechar("p1", "--ref", "melhoria/x"), "não consegui ler os check-runs do head")


class FecharCheckDeOutraRodada(unittest.TestCase):
    """AT2-CATRACA-OUTRA-BASE (v049 E1.2615, RB2 do documento de ataques da mescla automática): cada exigido só conta se o check-run é de
    uma suíte de rodada pull_request deste PR com a base develop (a suíte 77 do falso); a mesma conta no mesmo sha, de outra suíte, não prova nada."""
    setUp, tearDown, git, fechar = base.Fechar.setUp, base.Fechar.tearDown, base.Fechar.git, base.Fechar.fechar
    chamadas, merges = base.Fechar.chamadas, base.Fechar.merges
    runs, assert_recusou = FecharChecksDoHead.runs, FecharChecksDoHead.assert_recusou

    def recusa(self, linhas, texto, suites=None):
        self.runs(linhas)
        if suites is not None:
            (self.estado / "suites").write_text(suites)
        r = self.fechar("p1", "--ref", "melhoria/x", "--espera", "0")
        self.assert_recusou(r, "o check obrigatório")
        self.assertIn(texto, r.stderr)

    def test_catraca_verde_de_outro_pr_ou_base_no_mesmo_sha_nao_vale(self):
        # CA2 e o 2º PR fechado: a catraca verde (id maior) é da suíte 88, que não é rodada de PR deste PR com base develop
        self.recusa([*VERDES[:2], "catraca\t30\tcompleted\tsuccess\t88"], "check sem rodada de PR (#7, base develop)", "77\n")
        self.setUp()
        self.recusa(["bateria\t11\tcompleted\tsuccess\t88", VERDES[1], "catraca\t13\tcompleted\tsuccess\t88"], "check sem rodada de PR", "77\n")

    def test_bateria_de_dispatch_verde_nao_cobre_a_do_pr_pendente(self):
        # CA1: o dispatch dá `bateria` success (suíte 88, id maior); a do PR (suíte 77) segue rodando e é a que vale
        self.recusa(["bateria\t11\tin_progress\t-\t77", "bateria\t50\tcompleted\tsuccess\t88", *VERDES[1:]], "(lida: in_progress/-)")

    def test_vermelho_da_rodada_do_pr_para_mesmo_com_verde_de_outra_suite_mais_novo(self):
        self.recusa([*VERDES[:2], "catraca\t13\tcompleted\tfailure\t77", "catraca\t30\tcompleted\tsuccess\t88"], "terminou em failure")

    def test_verde_de_fora_nao_tira_da_conta_o_cancelado_do_pr(self):
        # E1.4221 (A1 da segurança do PR 1889, S2): a prova vem antes do descarte da superada; o verde alheio (id 30) não esconde o cancelled do PR (id 20)
        self.recusa([*VERDES, "bateria\t20\tcompleted\tcancelled\t77", "bateria\t30\tcompleted\tsuccess\t88"], "terminou em cancelled na execução mais recente")

    def test_cancelado_superado_pelo_verde_ou_pulado_do_proprio_pr_mescla(self):
        # os casos legítimos do passo 6: a execução superada por outra mais nova do próprio PR sai da conta; o cancelado e o pulado de fora não atrapalham
        casos = {"verde": ["catraca\t7\tcompleted\tcancelled\t77"],
                 "pulado": ["catraca\t20\tcompleted\tcancelled\t77", "catraca\t30\tcompleted\tskipped\t77"],
                 "de fora": ["bateria\t1\tcompleted\tcancelled\t88", "bateria\t40\tcompleted\tskipped\t88"]}
        for nome, linhas in casos.items():
            with self.subTest(caso=nome):
                self.setUp()
                self.runs([*linhas, *VERDES_77])
                r = self.fechar("p1", "--ref", "melhoria/x", "--espera", "0")
                self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
                self.assertEqual(len(self.merges()), 1)

    def test_sem_nenhuma_rodada_de_pr_provada_recusa_os_tres(self):
        for suites in ("", "88\n"):
            with self.subTest(suites=suites):
                self.setUp()
                self.recusa(VERDES, "check sem rodada de PR (#7, base develop)", suites)

    def rodada(self, suite, prs, evento="pull_request", path=".github/workflows/ci.yml", branch="melhoria/x"):
        """Uma rodada como o actions/runs a devolve: pull_requests[] traz os PRs ABERTOS do head na hora da leitura, não só o que a disparou."""
        sha = self.git("rev-parse", "melhoria/x")
        return {"event": evento, "head_sha": sha, "head_branch": branch, "path": path, "head_repository": {"id": 1}, "repository": {"id": 1}, "check_suite_id": suite,
                "pull_requests": [{"number": n, "base": {"ref": b}} for n, b in prs]}

    def cenario(self, rodadas, pulls):
        (self.estado / "rodadas.json").write_text(json.dumps({"workflow_runs": rodadas}))
        (self.estado / "pulls.json").write_text(json.dumps(pulls))

    def pr(self, n, base, estado, sha=None, mesclado=False):
        """Um PR como pulls?head=<dono>:<ref>&state=all o devolve (volta 2): com head.sha e, se mesclado, merged_at; o fechado sem merge entra."""
        return {"number": n, "state": estado, "base": {"ref": base}, "head": {"sha": sha or self.git("rev-parse", "melhoria/x")},
                "merged_at": "2026-12-01T00:00:00Z" if mesclado else None}

    def gh_falso(self, caminho, filtro):
        """O `gh api <caminho> --jq <filtro>` do falso, chamado direto; a forma que ele não aceita (saída 64) derruba o teste."""
        env = {**os.environ, "ESTADO": str(self.estado), "REGISTRO": str(self.estado / "reg")}
        return subprocess.run([str(self.tmp / "gh"), "api", caminho, "--jq", filtro], env=env, capture_output=True, text=True, check=True).stdout.strip()

    def test_a_rodada_de_outra_base_que_lista_o_pr_a_nao_prova_o_cartao_ca2(self):
        # A1 da volta 1: a rodada do 2º PR (#9, base z, já fechado; suíte 88) lista também o PR A (#7, base develop) e passaria no any(...);
        # commits/<sha>/pulls mostra o #9 no mesmo sha, e o fechamento do #7 recusa
        self.runs(["bateria\t11\tcompleted\tsuccess\t88", "bateria (python 3.14)\t12\tcompleted\tsuccess\t88", "catraca\t13\tcompleted\tsuccess\t88"])
        self.cenario([self.rodada(88, [(7, "develop"), (9, "z")])], [self.pr(7, "develop", "open"), self.pr(9, "z", "closed")])
        r = self.fechar("p1", "--ref", "melhoria/x", "--espera", "0")
        self.assert_recusou(r, "é também de outro PR (#9 (z, closed))")

    def test_outro_pr_mesclado_no_mesmo_sha_tambem_recusa(self):
        self.runs(VERDES_77)
        self.cenario([self.rodada(77, [(7, "develop")])], [self.pr(7, "develop", "open"), self.pr(12, "homolog", "closed", mesclado=True)])
        self.assert_recusou(self.fechar("p1", "--ref", "melhoria/x", "--espera", "0"), "#12 (homolog, closed)")

    def test_outro_pr_de_numero_menor_tambem_recusa(self):
        self.runs(VERDES_77)
        self.cenario([self.rodada(77, [(7, "develop")])], [self.pr(5, "z", "closed"), self.pr(7, "develop", "open")])
        self.assert_recusou(self.fechar("p1", "--ref", "melhoria/x", "--espera", "0"), "#5 (z, closed)")

    def test_so_o_proprio_pr_no_sha_e_a_rodada_dele_mescla(self):
        # o filtro roda de verdade sobre a rodada fictícia: a do #7 (suíte 77) conta; a de outra base (suíte 88, lista só #9) não entra
        self.runs(VERDES_77)
        self.cenario([self.rodada(77, [(7, "develop")]), self.rodada(88, [(9, "z")])], [self.pr(7, "develop", "open")])
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)

    def test_rodada_de_outra_base_que_lista_so_ela_nao_cobre_os_exigidos(self):
        # o efeito do --jq, não a forma da chamada: os check-runs são da suíte 88, cuja rodada é do #9 (base z); sem rodada do #7, recusa
        self.runs(["bateria\t11\tcompleted\tsuccess\t88", "bateria (python 3.14)\t12\tcompleted\tsuccess\t88", "catraca\t13\tcompleted\tsuccess\t88"])
        self.cenario([self.rodada(88, [(9, "z")])], [self.pr(7, "develop", "open")])
        self.assert_recusou(self.fechar("p1", "--ref", "melhoria/x", "--espera", "0"), "check sem rodada de PR (#7, base develop)")

    def test_rodada_de_dispatch_ou_de_workflow_alheio_nao_conta_no_filtro_real(self):
        self.runs(VERDES_77)
        self.cenario([self.rodada(77, [(7, "develop")], evento="workflow_dispatch"), self.rodada(77, [(7, "develop")], path=".github/workflows/outro.yml")],
                     [self.pr(7, "develop", "open")])
        self.assert_recusou(self.fechar("p1", "--ref", "melhoria/x", "--espera", "0"), "check sem rodada de PR (#7, base develop)")

    def test_pr_fechado_sem_merge_da_mesma_branch_e_sha_recusa_ca2(self):
        # volta 2 (A1 do QA e da segurança de c8f9e0d): o 2º PR do CA2 está fechado sem merge; commits/<sha>/pulls não o devolve (sonda: PR 1546,
        # fechado, head 7771d4e6, devolve 0) e só a lista por branch o traz; a rodada dele (suíte 88) lista também o #7
        self.runs(["bateria\t11\tcompleted\tsuccess\t88", "bateria (python 3.14)\t12\tcompleted\tsuccess\t88", "catraca\t13\tcompleted\tsuccess\t88"])
        self.cenario([self.rodada(88, [(7, "develop"), (9, "z")])], [self.pr(7, "develop", "open"), self.pr(9, "z", "closed")])
        self.assert_recusou(self.fechar("p1", "--ref", "melhoria/x", "--espera", "0"), "é também de outro PR (#9 (z, closed))")

    def test_falso_de_commits_pulls_nao_devolve_o_fechado_sem_merge(self):
        # A2: o modelo do endpoint antigo é o da plataforma (sem o fechado sem merge, com o mesclado); a lista por branch traz os três
        self.cenario([], [self.pr(7, "develop", "open"), self.pr(9, "z", "closed"), self.pr(12, "homolog", "closed", mesclado=True)])
        sha = self.git("rev-parse", "melhoria/x")
        numeros = '[.[].number] | join(",")'
        self.assertEqual(self.gh_falso(f"repos/{{owner}}/{{repo}}/commits/{sha}/pulls?per_page=100", numeros), "7,12")
        self.assertEqual(self.gh_falso("repos/{owner}/{repo}/pulls?head={owner}:melhoria/x&state=all&per_page=100", numeros), "7,9,12")

    def test_rodada_de_pr_aberto_de_outra_branch_com_o_mesmo_sha_nao_conta(self):
        # volta 2 (segurança de c8f9e0d, correção 1): a rodada é de outra branch (head_branch), com o sha copiado; sem rodada da branch, recusa
        self.runs(VERDES_77)
        self.cenario([self.rodada(77, [(7, "develop")], branch="melhoria/outra")], [self.pr(7, "develop", "open")])
        self.assert_recusou(self.fechar("p1", "--ref", "melhoria/x", "--espera", "0"), "check sem rodada de PR (#7, base develop)")

    def test_corpus_da_plataforma_o_fechado_sem_merge_so_vem_pela_lista_da_branch(self):
        # sondas S1 a S3 gravadas da API real (gh api, só leitura) em 17/12/2026, reduzidas a número, estado, base, merged_at e head.sha: o `gh`
        # falso, alimentado com os PRs gravados, responde como a plataforma respondeu, e o script roda sobre eles
        fechado = {"number": 1546, "state": "closed", "base": {"ref": "develop"}, "merged_at": None, "head": {"sha": "7771d4e6af096e7d9fc029d523e8eddd9c71c3e5"}}
        aberto = {"number": 1573, "state": "open", "base": {"ref": "develop"}, "merged_at": None, "head": {"sha": "c8f9e0d7395086e80b6e60091e3e9a9b688e2c86"}}
        do_commit = "repos/{owner}/{repo}/commits/%s/pulls?per_page=100"
        self.cenario([], [fechado])
        self.assertEqual(json.loads(self.gh_falso(do_commit % "7771d4e6af096e7d9fc029d523e8eddd9c71c3e5", ".")), [])  # S1
        da_branch = "repos/{owner}/{repo}/pulls?head={owner}:melhoria/v049-repo-codigo-brief&state=all&per_page=100"
        self.assertEqual(json.loads(self.gh_falso(da_branch, ".")), [fechado])  # S3
        self.cenario([], [aberto])
        self.assertEqual(json.loads(self.gh_falso(do_commit % "5999cc34c37afffc6d6d9c03ed882e4aaab037ed", ".")), [aberto])  # S2
        # o script: o fechado com o sha da branch (o da sonda não existe no repositório do teste) recusa; com os sha gravados, nenhum dos dois conta
        self.runs(VERDES_77)
        rodada, deste = self.rodada(77, [(7, "develop")]), self.pr(7, "develop", "open")
        self.cenario([rodada], [deste, {**fechado, "head": deste["head"]}])
        self.assert_recusou(self.fechar("p1", "--ref", "melhoria/x", "--espera", "0"), "é também de outro PR (#1546 (develop, closed))")
        self.cenario([rodada], [deste, fechado, aberto])
        r = self.fechar("p1", "--ref", "melhoria/x", "--espera", "0")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(len(self.merges()), 1)

    def test_pr_de_outro_sha_da_mesma_branch_nao_conta(self):
        # a lista por branch traz PRs velhos da branch (outro head.sha): só o do mesmo sha recusa
        self.runs(VERDES_77)
        self.cenario([self.rodada(77, [(7, "develop")])], [self.pr(7, "develop", "open"), self.pr(5, "develop", "closed", sha="0" * 40)])
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)

    def test_leitura_dos_prs_do_sha_que_falha_para(self):
        (self.estado / "falha_pulls").write_text("3")
        self.assert_recusou(self.fechar("p1", "--ref", "melhoria/x"), "não consegui ler os PRs do head")

    def test_leitura_dos_prs_do_sha_pede_a_lista_por_branch_e_so_leitura(self):
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertTrue([c for c in self.chamadas() if c.startswith("gh api repos/{owner}/{repo}/pulls?head={owner}:melhoria/x&state=all&per_page=100 --jq ")])
        self.assertFalse([c for c in self.chamadas() if "/commits/" in c and "/pulls?" in c])

    def test_leitura_das_rodadas_que_falha_para(self):
        (self.estado / "falha_rodadas").write_text("3")
        self.assert_recusou(self.fechar("p1", "--ref", "melhoria/x"), "não consegui ler as rodadas do head")

    def test_a_leitura_das_rodadas_pede_o_pr_a_base_e_o_evento(self):
        r = self.fechar("p1", "--ref", "melhoria/x")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        [rodadas] = [c for c in self.chamadas() if "/actions/runs?" in c]
        for trecho in ('.event == "pull_request"', '.number == 7 and .base.ref == "develop"', ".head_repository.id == .repository.id", "(ci|catraca)"):
            self.assertIn(trecho, rodadas)


class PromocaoCheckDeOutraRodada(lote.Ambiente):
    """FECHAR-P6-SEM-PROVA (v049 E1.4176): no P6 cada exigido só conta se é de rodada pull_request do PR de promoção (#7, base homolog, ramo
    promocao/0.9.0). Ataques, escritos antes do código: (1) os três verdes de suíte sem rodada do PR; (2) o verde de push ou de dispatch no
    mesmo sha com o do PR ainda rodando; (3) a rodada do mesmo ramo, mas de outra base ou de outro PR; (4) a rodada de outro ramo no mesmo sha;
    (5) um 2º PR do ramo com o mesmo sha, já fechado, cuja rodada lista também o #7; (6) a leitura das rodadas ou dos PRs que falha; (7) o PR
    que muda de base ou de head durante a espera, ou que não se deixa ler; (8) o push cancelado (p3_cancelado) com verde de fora do PR."""
    promover = lote.Promover.promover
    PR7 = (7, "homolog")

    def setUp(self):
        super().setUp()
        (self.proj / ".claude-plugin" / "plugin.json").write_text('{\n  "name": "forge",\n  "version": "0.9.0"\n}\n')
        self.git("commit", "-q", "-am", "chore(release): 0.9.0")
        self.marca = self.git("rev-parse", "HEAD")
        self.git("push", "-q", "origin", "develop")
        (self.estado / "base_final").write_text("homolog")

    def estado_json(self, nome, valor):
        (self.estado / nome).write_text(json.dumps(valor))

    def rodada(self, suite, *prs, evento="pull_request", ramo="promocao/0.9.0"):
        return {"event": evento, "head_sha": self.marca, "head_branch": ramo, "path": ".github/workflows/ci.yml", "head_repository": {"id": 1},
                "repository": {"id": 1}, "check_suite_id": suite, "pull_requests": [{"number": n, "base": {"ref": b}} for n, b in prs]}

    def cenario(self, *rodadas, runs=VERDES_77):
        (self.estado / "check_runs").write_text("".join(f"{l}\n" for l in runs))
        self.estado_json("rodadas.json", {"workflow_runs": list(rodadas)})

    def assert_parou(self, texto):
        r = self.promover("--espera", "0")
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("parou no passo P6: ", r.stderr)
        self.assertIn(texto, r.stderr)
        self.assertEqual(self.merges(), [])

    def test_rodada_do_pr_de_promocao_mescla(self):
        self.cenario(self.rodada(77, self.PR7))
        r = self.promover("--espera", "0")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(len(self.merges()), 1)

    def test_verde_sem_rodada_do_pr_de_promocao_para(self):
        # ataques 1 a 4: o check-run é verde no sha da marca, mas a suíte dele não é de rodada do PR de promoção
        casos = {"sem rodada": [], "outra suíte": [self.rodada(88, self.PR7)], "push": [self.rodada(77, self.PR7, evento="push")],
                 "dispatch": [self.rodada(77, self.PR7, evento="workflow_dispatch")], "base develop": [self.rodada(77, (7, "develop"))],
                 "outro PR": [self.rodada(77, (9, "homolog"))], "outro ramo": [self.rodada(77, self.PR7, ramo="melhoria/x")]}
        for nome, rodadas in casos.items():
            with self.subTest(caso=nome):
                self.setUp()
                for rodada in rodadas:
                    rodada["head_sha"] = self.marca  # o setUp cria outra marca
                self.cenario(*rodadas)
                self.assert_parou("(lida: check sem rodada de PR (#7, base homolog))")

    def test_verde_de_fora_nao_cobre_o_do_pr_rodando(self):
        self.cenario(self.rodada(77, self.PR7), runs=["bateria\t11\tin_progress\t-\t77", "bateria\t50\tcompleted\tsuccess\t88", *VERDES_77[1:]])
        self.assert_parou("o check obrigatório bateria do head")

    def test_verde_de_fora_nao_esconde_o_vermelho_do_pr(self):
        # E1.4221 (A1 da segurança): S1, failure do PR com o push da marca cancelado; S2, cancelled do PR com o push verde. Nos dois há um verde
        # velho do PR (id 11) e um verde alheio mais novo (id 30, suíte 88): vale o vermelho do PR (id 20, outra rodada dele)
        for conclusao, push in (("failure", "cancelled"), ("cancelled", "success")):
            with self.subTest(conclusao=conclusao):
                self.setUp()
                (self.estado / f"runs_{self.marca}").write_text(f"95\tcompleted\t{push}\n")
                self.cenario(self.rodada(77, self.PR7), self.rodada(78, self.PR7),
                             runs=[*VERDES_77, f"bateria\t20\tcompleted\t{conclusao}\t78", "bateria\t30\tcompleted\tsuccess\t88"])
                self.assert_parou(f"o check obrigatório bateria do head {self.marca[:12]} terminou em {conclusao} na execução mais recente")

    def test_cada_parada_sobre_a_rodada_diz_o_proximo_passo(self):
        # E1.4221 (A1 do QA): a causa e o que fazer; com o PR fechado, reabri-lo, e não repetir o comando (que abriria outro PR no mesmo commit)
        rodando = ["bateria\t11\tin_progress\t-\t77", *VERDES_77[1:]]
        vermelha = ["bateria\t11\tcompleted\tfailure\t77", *VERDES_77[1:]]
        alheia = [*VERDES_77, "lint\t40\tcompleted\tfailure\t88"]
        leitura = "confira a rede e a credencial do gh (gh auth status) e repita o comando"
        reabrir = "o PR #7 está fechado: reabra-o (gh pr reopen 7) e só depois repita o comando"
        fechado = {"estado": "CLOSED"}
        casos = {
            "check-runs ilegíveis": ({"falha_check_runs": "3"}, VERDES_77, leitura),
            "rodadas ilegíveis": ({"falha_rodadas": "3"}, VERDES_77, leitura),
            "PRs ilegíveis": ({"falha_pulls": "3"}, VERDES_77, leitura),
            "PR ilegível": ({"falha_estado": "3"}, VERDES_77, leitura),
            "outro PR": ({"outro_pr": "5"}, VERDES_77, "repetir o comando, fechar ou reabrir PR não resolve"),
            "rodando": ({}, rodando, "acompanhe o PR #7 (gh pr checks 7)"),
            "vermelha": ({}, vermelha, "leia o log do check"),
            "vermelha de fora": ({}, alheia, "leia o log do check"),
            "PR fechado na espera": ({**fechado, "rodadas.json": '{"workflow_runs": []}'}, VERDES_77, reabrir),
            "PR fechado no merge": ({**fechado, "merge_502": ""}, VERDES_77, reabrir),
            "base trocada": ({"base_final": "develop"}, VERDES_77, "gh pr edit 7 --base homolog"),
        }
        for nome, (arquivos, runs, proximo) in casos.items():
            with self.subTest(caso=nome):
                self.setUp()
                self.cenario(self.rodada(77, self.PR7), runs=runs)
                for arquivo, valor in arquivos.items():
                    (self.estado / arquivo).write_text(valor)
                if "outro_pr" in arquivos:  # o PR de promoção fechado antes, no mesmo commit
                    self.estado_json("pulls.json", [{"number": n, "state": e, "base": {"ref": "homolog"}, "head": {"sha": self.marca}, "merged_at": None}
                                                    for n, e in ((5, "closed"), (7, "open"))])
                r = self.promover("--espera", "0")
                self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
                self.assertRegex(r.stderr, r"parou no passo P6: .*próximo passo: ")
                self.assertIn(proximo, r.stderr.split("próximo passo: ", 1)[1])

    def test_segundo_pr_do_ramo_no_mesmo_sha_para(self):
        self.cenario(self.rodada(77, self.PR7, (9, "develop")))
        self.estado_json("pulls.json", [{"number": n, "state": e, "base": {"ref": b}, "head": {"sha": self.marca}, "merged_at": None}
                                        for n, e, b in ((7, "open", "homolog"), (9, "closed", "develop"))])
        self.assert_parou("é também de outro PR (#9 (develop, closed))")

    def test_leitura_da_prova_que_falha_para(self):
        for arquivo, texto in {"falha_rodadas": "não consegui ler as rodadas do head", "falha_pulls": "não consegui ler os PRs do head"}.items():
            with self.subTest(arquivo=arquivo):
                self.setUp()
                (self.estado / arquivo).write_text("3")
                self.assert_parou(texto)

    def test_pr_que_mudou_de_base_ou_de_head_ou_ilegivel_nao_mescla(self):
        mudou = "não é mais o de promocao/0.9.0 para a homolog no commit da marca"
        for arquivo, valor, texto in (("base_final", "develop", mudou), ("head_final", "0" * 40, mudou), ("falha_estado", "3", "não consegui ler o PR #7")):
            with self.subTest(arquivo=arquivo):
                self.setUp()
                (self.estado / arquivo).write_text(valor)
                self.assert_parou(texto)

    def test_push_cancelado_so_segue_com_os_verdes_do_pr(self):
        # ataque 8 e o caso de sempre: o cancelado e o failure superados do push saem da conta; os exigidos vêm só da rodada do PR
        push = ["bateria\t1\tcompleted\tcancelled\t66", "checagem rápida\t2\tcompleted\tfailure\t66", "checagem rápida\t9\tcompleted\tskipped\t77"]
        for suite, rc in ((77, 0), (88, 1)):
            with self.subTest(suite_do_pr=suite):
                self.setUp()
                (self.estado / f"runs_{self.marca}").write_text("95\tcompleted\tcancelled\n")
                self.cenario(self.rodada(suite, self.PR7), runs=[*push, *VERDES_77])
                if rc:
                    self.assert_parou("check sem rodada de PR (#7, base homolog)")
                else:
                    r = self.promover("--espera", "0")
                    self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
                    self.assertIn("decide o CI do PR de promoção", r.stderr)


class PrazoUnico(unittest.TestCase):
    """E114.5 (A3 do review): a espera do passo 6 conta o --espera do início do passo 4, sem recomeçar o prazo.

    E124.1: determinístico. O passo 4 gasta o --espera inteiro numa leitura dos checks que demora (o `gh` falso dorme e responde tudo
    verde), não numa volta do laço com prazo de 1 s: o passo 4 só confere o prazo com exigido pendente ou ausente, então a carga da máquina
    não o faz parar antes do passo 6 (a falha antiga: "o check exigido catraca não passou ... ausente após 1s"); carga só alonga o tempo
    gasto, e o passo 6 continua achando o prazo esgotado. Com o prazo recomeçado no passo 6 (mutante VU4), ele relê os check-runs.
    """
    tearDown, fechar, chamadas = base.Fechar.tearDown, base.Fechar.fechar, base.Fechar.chamadas
    git, merges = base.Fechar.git, base.Fechar.merges
    ESPERA = 3  # folga do mutante VU4: a 1.ª leitura do passo 6, com o prazo recomeçado, cabe em 3 s mesmo com a máquina carregada
    DORME = '    [ -f "$ESTADO/checks_dorme" ] && sleep "$(cat "$ESTADO/checks_dorme")"\n'

    def setUp(self):
        base.Fechar.setUp(self)
        gh = self.tmp / "gh"
        texto = gh.read_text(encoding="utf-8")
        self.assertEqual(texto.count(seq.LEITURA), 1)
        gh.write_text(texto.replace(seq.LEITURA, self.DORME + seq.LEITURA), encoding="utf-8")

    def test_espera_do_passo_4_desconta_o_prazo_do_passo_6(self):
        (self.estado / "checks_dorme").write_text(str(self.ESPERA))
        (self.estado / "check_runs_pendentes").write_text("99")
        r = self.fechar("p1", "--ref", "melhoria/x", "--espera", str(self.ESPERA), FORGE_FECHAR_INTERVALO="1")
        self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
        self.assertIn("checks verdes (exigidos em pass", r.stdout)  # o passo 4 passou, numa leitura só, depois do prazo inteiro
        self.assertEqual(len([c for c in self.chamadas() if c.startswith("gh pr checks")]), 1)
        sha = self.git("rev-parse", "melhoria/x")
        self.assertIn(f"o check obrigatório catraca do head {sha[:12]} não está verde (completed/success) na execução mais recente "
                      f"(lida: in_progress/-) após {self.ESPERA}s; nada foi mesclado", r.stderr)
        self.assertEqual(self.merges(), [])
        self.assertEqual(len([c for c in self.chamadas() if c.startswith("gh api repos/{owner}/{repo}/commits/") and "/check-runs?" in c]), 1)


if __name__ == "__main__":
    unittest.main()
