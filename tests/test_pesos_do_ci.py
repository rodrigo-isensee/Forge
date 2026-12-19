"""CI-RAPIDO (v047, A2 do parecer de segurança): `scripts/pesos-do-ci.py` refaz os pesos com as anotações de tempo das pernas do CI.

A leitura da API é injetada (sem rede). Classe do defeito: peso vindo de quem não deve (PR, fork, execução vermelha, perna
de outra parte), unidade inventada, número absurdo (NaN, negativo, acima do teto) ou conjunto parcial de pernas mexendo na
partição; e o script escrever no repositório sozinho.
"""
import importlib.util
import json
import math
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401

RAIZ = Path(__file__).resolve().parent.parent
SCRIPT = RAIZ / "scripts" / "pesos-do-ci.py"
REPO = "dono/forge"
CONHECIDAS = {"test_a", "test_b", "test_b.K"}
SHA = "a" * 40
PR_MESCLADO = {"number": 7, "merged_at": "2026-11-28T10:00:00Z", "base": {"ref": "develop"},
               "head": {"sha": SHA, "repo": {"full_name": REPO}}}


def carregar():
    spec = importlib.util.spec_from_file_location("pesos_do_ci", SCRIPT)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


def execucao(id_=1, **muda):
    base = {"id": id_, "event": "push", "head_branch": "develop", "path": ".github/workflows/ci.yml",
            "repository": {"full_name": REPO}, "head_repository": {"full_name": REPO}, "status": "completed",
            "conclusion": "success"}
    return {**base, **muda}


def job(id_, python="3.12", k=1, n=2, run_id=1, **muda):
    base = {"id": id_, "run_id": run_id, "conclusion": "success",
            "name": f"suíte (push na develop, python {python}, parte {k}/{n})"}
    return {**base, **muda}


def nota(parte="1/2", python="3.12", t=None, titulo=None, **muda):
    mensagem = {"v": 1, "parte": parte, "python": python, "bloco": [1, 1], "t": {"test_a": 10.0} if t is None else t}
    return {"title": titulo or f"forge-tempos {parte} bloco 1/1", "message": json.dumps({**mensagem, **muda})}


class FalsaApi:
    """GET por caminho: runs, jobs de cada run e anotações de cada job."""

    def __init__(self, execucoes, jobs_por_run, notas_por_job):
        self.execucoes, self.jobs, self.notas, self.pedidos = execucoes, jobs_por_run, notas_por_job, []

    def __call__(self, caminho):
        self.pedidos.append(caminho)
        if "/actions/workflows/ci.yml/runs" in caminho:
            return {"workflow_runs": self.execucoes}
        if "/jobs?" in caminho:
            return {"jobs": self.jobs.get(int(caminho.split("/runs/")[1].split("/")[0]), [])}
        if "/check-runs/" in caminho:
            return self.notas.get(int(caminho.split("/check-runs/")[1].split("/")[0]), [])
        raise AssertionError(caminho)


def api_completa(**muda_nota):
    """Um run válido com as 2 pernas do 3.12 (test_a 10 s e test_b 4 s) e as 2 do 3.14 (test_a 14 s)."""
    jobs = {1: [job(11, "3.12", 1), job(12, "3.12", 2), job(21, "3.14", 1), job(22, "3.14", 2)]}
    notas = {11: [nota("1/2", "3.12", {"test_a": 10.0})], 12: [nota("2/2", "3.12", {"test_b": 4.0})],
             21: [nota("1/2", "3.14", {"test_a": 14.0})], 22: [nota("2/2", "3.14", {"test_b": 6.0})]}
    return jobs, notas


class Leitura(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p = carregar()

    def coleta(self, execucoes, jobs, notas):
        return self.p.coletar(REPO, FalsaApi(execucoes, jobs, notas), CONHECIDAS)[0]

    def test_run_valido_junta_os_dois_pythons_pela_media(self):
        jobs, notas = api_completa()
        amostras = self.coleta([execucao()], jobs, notas)
        self.assertEqual(self.p.juntar(amostras), {"test_a": 12.0, "test_b": 5.0})

    def test_execucao_que_nao_e_push_na_develop_do_proprio_repositorio_nao_entra(self):  # A2: PR e fork
        jobs, notas = api_completa()
        ruins = {"evento de PR": {"event": "pull_request"}, "branch de PR": {"head_branch": "melhoria/x"},
                 "outro workflow": {"path": ".github/workflows/outro.yml"},
                 "fork": {"head_repository": {"full_name": "fork/forge"}},
                 "outro repositório": {"repository": {"full_name": "outro/forge"}},
                 "vermelha": {"conclusion": "failure"}, "cancelada": {"conclusion": "cancelled"},
                 "em andamento": {"status": "in_progress"}, "sem id": {"id": "1"}}
        for nome, muda in ruins.items():
            with self.subTest(nome):
                self.assertEqual(self.coleta([execucao(**muda)], jobs, notas), {})

    def test_perna_vermelha_pulada_ou_de_outro_nome_nao_entra(self):
        for muda in ({"conclusion": "failure"}, {"conclusion": "skipped"}, {"name": "suíte (python 3.12, parte 1/2)"},
                     {"name": "suíte (push na develop, python 3.12, parte 3/2)"}, {"run_id": 99}):
            with self.subTest(muda):
                jobs, notas = api_completa()
                jobs[1][0] = {**jobs[1][0], **muda}
                self.assertNotIn(("3.12", "test_a"), self.coleta([execucao()], jobs, notas))  # a perna 1 caiu: conjunto parcial

    def test_modulo_de_pacote_anotado_pelo_ultimo_nome_casa_com_o_do_plano(self):  # E1.1648: 0 conjuntos onde há 1
        conhecidas = {"test_a", "evals.test_x", "evals.test_y.Classe", "test_b.Classe.test_z"}
        jobs = {1: [job(11, "3.12", 1), job(12, "3.12", 2)]}
        notas = {11: [nota("1/2", "3.12", {"test_a": 10.0})], 12: [nota("2/2", "3.12", {"test_x": 4.0})]}
        amostras, resumo = self.p.coletar(REPO, FalsaApi([execucao()], jobs, notas), conhecidas)
        self.assertIn("1 conjunto(s) completo(s)", resumo)
        self.assertEqual(self.p.juntar(amostras), {"test_a": 10.0, "evals.test_x": 4.0})
        perna = ("3.12", 2, 2)
        for nome, t in {"classe pelo último nome": {"Classe": 1.0}, "teste pelo último nome": {"test_z": 1.0},
                        "nome de pacote sem dono": {"test_w": 1.0}}.items():
            with self.subTest(nome):
                self.assertIsNone(self.p.ler_anotacao(nota("2/2", "3.12", t), perna, conhecidas))
        dois = conhecidas | {"outro.test_x"}  # o último nome com dois donos não casa (falha fechada)
        self.assertIsNone(self.p.ler_anotacao(nota("2/2", "3.12", {"test_x": 1.0}), perna, dois))
        self.assertEqual(self.p.ler_anotacao(nota("2/2", "3.12", {"test_x": 1.0}), perna, dois | {"test_x"}),
                         {"test_x": 1.0})  # o nome exato do plano vale antes do último nome
        self.assertIsNone(self.p.ler_anotacao(nota("2/2", "3.12", {"a:b": 1.0}), perna, {"a:b"}))  # alfabeto antes do plano

    def test_conjunto_parcial_de_pernas_nao_entra(self):
        jobs, notas = api_completa()
        del jobs[1][1]  # falta a parte 2/2 do 3.12
        amostras = self.coleta([execucao()], jobs, notas)
        self.assertEqual({py for py, _ in amostras}, {"3.14"})

    def test_anotacao_fora_do_formato_e_descartada_inteira(self):
        base = {"test_a": 10.0}
        ruins = {"unidade inventada": {"test_a": 10.0, "test_inventado": 1.0},
                 "nome fora do alfabeto": {"test_a": 1.0, "a::b": 1.0}, "NaN": {"test_a": float("nan")},
                 "infinito": {"test_a": math.inf}, "negativo": {"test_a": -1.0}, "acima do teto": {"test_a": 901.0},
                 "texto": {"test_a": "10"}, "booleano": {"test_a": True}, "vazio": {}}
        for nome, t in ruins.items():
            with self.subTest(nome):
                jobs, notas = api_completa()
                notas[11] = [{"title": "forge-tempos 1/2 bloco 1/1", "message": json.dumps({"v": 1, "parte": "1/2",
                              "python": "3.12", "bloco": [1, 1], "t": t}, allow_nan=True)}]
                self.assertNotIn(("3.12", "test_a"), self.coleta([execucao()], jobs, notas))
        outras = {"parte de outra perna": nota("2/2", "3.12", base), "python de outra perna": nota("1/2", "3.14", base),
                  "versão": nota("1/2", "3.12", base, v=2), "título alheio": nota("1/2", "3.12", base, titulo="aviso"),
                  "JSON ilegível": {"title": "forge-tempos 1/2", "message": "{quebrado"},
                  "sem mensagem": {"title": "forge-tempos 1/2"}, "não é objeto": {"title": "forge-tempos 1/2", "message": "[1]"}}
        for nome, anotacao in outras.items():
            with self.subTest(nome):
                jobs, notas = api_completa()
                notas[11] = [anotacao]
                self.assertNotIn(("3.12", "test_a"), self.coleta([execucao()], jobs, notas))

    def test_blocos_da_mesma_perna_somam(self):
        jobs, notas = api_completa()
        notas[11] = [nota("1/2", "3.12", {"test_a": 10.0}), nota("1/2", "3.12", {"test_b": 2.0}, bloco=[2, 2])]
        amostras = self.coleta([execucao()], jobs, notas)
        self.assertEqual(amostras[("3.12", "test_b")], [2.0, 4.0])

    def test_so_as_n_ultimas_execucoes_validas(self):
        jobs, notas = api_completa()
        runs = [execucao(1), execucao(2), execucao(3)]
        for r in (2, 3):
            jobs[r] = [{**j, "run_id": r} for j in jobs[1]]
        api = FalsaApi(runs, jobs, notas)
        resumo = self.p.coletar(REPO, api, CONHECIDAS, 2)[1]
        self.assertIn("2 execução(ões) válida(s)", resumo)
        self.assertFalse([c for c in api.pedidos if "/runs/3/jobs" in c])


class Pesos(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p = carregar()

    def test_gerar_mantem_o_atual_sem_medida_e_tira_o_que_nao_e_mais_unidade(self):
        novos, sem = self.p.gerar({"test_a": 1.0, "test_b": 2.0, "test_velho": 9.0}, {"test_a": 5.5}, {"test_a", "test_b", "test_c"})
        self.assertEqual(novos, {"test_a": 5.5, "test_b": 2.0})
        self.assertEqual(sem, ["test_b"])

    def test_juntar_arredonda_e_ordena(self):
        self.assertEqual(self.p.juntar({("3.12", "test_b"): [1.0, 2.0], ("3.14", "test_b"): [4.0], ("3.12", "test_a"): [1.04]}),
                         {"test_a": 1.0, "test_b": 2.8})


class Principal(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p = carregar()

    def roda(self, *args, api=None, conhecidas=CONHECIDAS, env=None):
        jobs, notas = api_completa()
        api = api or FalsaApi([execucao()], jobs, notas)
        with unittest.mock.patch.object(self.p.sys, "stderr", new_callable=__import__("io").StringIO) as erro, \
                unittest.mock.patch.object(self.p.sys, "stdout", new_callable=__import__("io").StringIO) as saida:
            codigo = self.p.main(list(args), env or {}, api, conhecidas)
        return codigo, saida.getvalue(), erro.getvalue()

    def test_sem_saida_escreve_so_no_stdout_e_nao_toca_nos_pesos_do_repositorio(self):
        antes = self.p.PESOS.read_bytes()
        codigo, saida, erro = self.roda("--repo", REPO)
        self.assertEqual(codigo, 0, erro)
        self.assertEqual(json.loads(saida), {"test_a": 12.0, "test_b": 5.0})  # a conhecida sem medida só entra se já tinha peso
        self.assertEqual(self.p.PESOS.read_bytes(), antes)

    def test_saida_em_arquivo(self):
        with tempfile.TemporaryDirectory() as d:
            alvo = Path(d) / "pesos.json"
            self.assertEqual(self.roda("--repo", REPO, "--saida", str(alvo))[0], 0)
            self.assertEqual(json.loads(alvo.read_text()), {"test_a": 12.0, "test_b": 5.0})

    def test_sem_amostra_valida_nao_gera_nada(self):
        api = FalsaApi([execucao(event="pull_request")], *api_completa())
        codigo, saida, erro = self.roda("--repo", REPO, api=api)
        self.assertEqual((codigo, saida), (1, ""))
        self.assertIn("nenhuma amostra válida", erro)

    def test_repo_ou_execucoes_fora_do_formato_e_uso_invalido(self):
        for args in (("--repo", "sem-barra"), ("--repo", "a/b;c"), ("--repo", REPO, "--execucoes", "0"),
                     ("--repo", REPO, "--execucoes", "31"), ()):
            with self.subTest(args):
                self.assertEqual(self.roda(*args)[0], 2)

    def test_erro_da_api_sai_sem_detalhe_e_sem_o_token(self):
        def falha(_caminho):
            raise OSError("Authorization: Bearer ghp_segredo")

        codigo, _, erro = self.roda("--repo", REPO, api=falha, env={"GH_TOKEN": "ghp_segredo"})
        self.assertEqual(codigo, 1)
        self.assertNotIn("ghp_", erro)
        self.assertIn("OSError", erro)

    def test_leitor_manda_o_token_so_no_cabecalho(self):
        visto = {}

        def abre(pedido, timeout):
            visto.update(pedido.header_items())
            visto["url"] = pedido.full_url
            raise OSError

        with unittest.mock.patch.object(self.p.urllib.request, "urlopen", abre):
            with self.assertRaises(OSError):
                self.p.leitor_da_api({"GH_TOKEN": "t0k", "GITHUB_API_URL": "https://api.exemplo/"})("repos/x/y")
        self.assertEqual(visto["Authorization"], "Bearer t0k")
        self.assertEqual(visto["url"], "https://api.exemplo/repos/x/y")


class SemEscritaNoRepositorio(unittest.TestCase):
    def test_o_script_so_escreve_em_saida_e_nunca_chama_git_nem_gh(self):  # R-MAIN: nenhum caminho grava na árvore
        texto = SCRIPT.read_text(encoding="utf-8")
        self.assertEqual(texto.count(".write_text("), 1)
        for proibido in ("subprocess", "os.system", "git commit", "git push", "gh api"):
            self.assertNotIn(proibido, texto)


class DepoisDoF6(unittest.TestCase):
    """DONO-DA-GERACAO-DOS-TEMPOS (v048 E6.1): o push na develop pula a suíte (F6); os tempos vêm também do PR mesclado, e
    pesos velhos são acusados (`--conferir`, passo final da marca de versão do tech-lead)."""

    @classmethod
    def setUpClass(cls):
        cls.p = carregar()

    def api(self, pr, **muda):
        """A API real não preenche `pull_requests` na execução: o PR vem de `commits/<sha>/pulls` (`pr` mescla no PR válido)."""
        jobs, notas = api_completa()
        jobs = {1: [{**j, "name": j["name"].replace("push na develop, ", "")} for j in jobs[1]]}
        run = execucao(event="pull_request", head_branch="melhoria/x", head_sha=SHA, pull_requests=[], **muda)
        api = FalsaApi([run], jobs, notas)
        chamar = api.__call__
        return lambda c: [{**PR_MESCLADO, **pr}] if f"/commits/{SHA}/pulls" in c else chamar(c)

    def test_pr_mesclado_na_develop_entra(self):
        amostras = self.p.coletar(REPO, self.api({}), CONHECIDAS)[0]
        self.assertEqual(self.p.juntar(amostras), {"test_a": 12.0, "test_b": 5.0})

    def test_pr_nao_mesclado_de_fork_de_outra_base_ou_de_outro_sha_nao_entra(self):
        for nome, pr in {"não mesclado": {"merged_at": None}, "outra base": {"base": {"ref": "homolog"}},
                         "fork": {"head": {"sha": SHA, "repo": {"full_name": "fork/forge"}}},
                         "sha antigo": {"head": {"sha": "b" * 40, "repo": {"full_name": REPO}}}}.items():
            with self.subTest(nome):
                self.assertEqual(self.p.coletar(REPO, self.api(pr), CONHECIDAS)[0], {})

    def test_perna_de_push_nao_vale_em_execucao_de_pr_e_a_de_pr_nao_vale_em_push(self):
        self.assertIsNone(self.p.perna_valida(job(1), de_pr=True))
        self.assertIsNone(self.p.perna_valida(job(1, name="suíte (python 3.12, parte 1/2)")))
        self.assertEqual(self.p.perna_valida(job(1, name="suíte (python 3.12, parte 1/2)"), de_pr=True), ("3.12", 1, 2))

    def test_pesos_velhos_sao_acusados(self):
        velhos = self.p.pesos_velhos
        fantasma = velhos({"test_a": 1.0, "test_b": 1.0, "test_b.K": 1.0, "test_c": 2.0}, CONHECIDAS)  # M2: a chave que sobra
        self.assertEqual(len(fantasma), 1)
        self.assertTrue(fantasma[0].startswith("1 chave"), fantasma)
        sem_peso = velhos({"test_a": 1.0}, CONHECIDAS)  # M3: 2 de 3 sem peso, acima de 25%
        self.assertEqual(len(sem_peso), 1)
        self.assertIn("unidades sem peso", sem_peso[0])
        self.assertEqual(velhos({"test_a": 1.0, "test_b": 1.0, "test_b.K": 1.0}, CONHECIDAS), [])

    def test_teto_de_execucoes_conta_as_de_pr_ate_2_vezes_o_limite(self):  # M6
        runs = [execucao(i, event="pull_request", head_branch="melhoria/x", head_sha=SHA, pull_requests=[]) for i in (1, 2, 3)]
        jobs, notas = api_completa()
        jobs = {i: [{**j, "name": j["name"].replace("push na develop, ", ""), "run_id": i} for j in jobs[1]] for i in (1, 2, 3)}
        api = FalsaApi(runs, jobs, notas)
        chamar = api.__call__
        resumo = self.p.coletar(REPO, lambda c: [PR_MESCLADO] if "/commits/" in c else chamar(c), CONHECIDAS, 1)[1]
        self.assertIn("2 execução(ões) válida(s)", resumo)

    def pedidos_de(self, runs, prs):
        """(amostras, caminhos pedidos de commits/): `coletar` sobre `runs` com `prs` na rota `commits/<sha>/pulls`."""
        jobs, notas = api_completa()
        jobs = {1: [{**j, "name": j["name"].replace("push na develop, ", "")} for j in jobs[1]]}
        api, pedidos = FalsaApi(runs, jobs, notas), []

        def ler(caminho):
            if "/commits/" in caminho:
                pedidos.append(caminho)
                return prs
            return api(caminho)

        try:
            return self.p.coletar(REPO, ler, CONHECIDAS)[0], pedidos
        except Exception as erro:  # a guarda é não quebrar: falha de asserção, não erro do teste
            self.fail(f"coletar quebrou: {type(erro).__name__}")

    def test_execucao_de_pr_malformada_nao_quebra_nem_entra(self):  # M7: não é objeto; M8: sha fora do formato
        ruim = {"event": "pull_request", "head_branch": "melhoria/x", "pull_requests": []}
        casos = {"não é objeto": ["texto", None, 3], "sem sha": [execucao(1, **ruim)],
                 "sha de outro tipo": [execucao(1, head_sha=7, **ruim)], "sha curto": [execucao(1, head_sha="abc", **ruim)],
                 "sha com caminho": [execucao(1, head_sha="../" + "a" * 37, **ruim)],
                 "sha em maiúsculas": [execucao(1, head_sha="A" * 40, **ruim)]}
        for nome, runs in casos.items():
            with self.subTest(nome):
                amostras, pedidos = self.pedidos_de(runs, [PR_MESCLADO])
                self.assertEqual(amostras, {})
                self.assertEqual(pedidos, [])  # o sha ruim nunca vira caminho da API

    def test_resposta_de_prs_que_nao_e_lista_de_prs_validos_nao_entra(self):  # M9
        run = execucao(1, event="pull_request", head_branch="melhoria/x", head_sha=SHA, pull_requests=[])
        for nome, prs in {"objeto no lugar da lista": PR_MESCLADO, "lista vazia": [], "nulo": None, "texto": "x", "só não-objetos": ["x", 3]}.items():
            with self.subTest(nome):
                amostras, pedidos = self.pedidos_de([run], prs)
                self.assertEqual(amostras, {})
                self.assertEqual(len(pedidos), 1)

    def test_corpus_da_api_real_mostra_pull_requests_vazio_e_o_pr_pela_rota_do_commit(self):  # sondas S1 e S2 do review
        pasta = RAIZ / "tests" / "fixtures" / "pesos-do-ci"
        s1 = json.loads((pasta / "s1-runs-de-pr.json").read_text(encoding="utf-8"))
        s2 = json.loads((pasta / "s2-run-do-pr-958.json").read_text(encoding="utf-8"))
        rota = json.loads((pasta / "s2-commits-pulls.json").read_text(encoding="utf-8"))
        self.assertGreater(len({r["id"] for r in s1["runs"] if r["pull_requests"] == 0}), 90)  # a maioria vem vazia
        self.assertEqual(s2["run"]["pull_requests"], [])
        (pr,) = rota["prs"]
        self.assertEqual((pr["number"], pr["base"], pr["head"]["sha"]), (958, "develop", s2["run"]["head_sha"]))
        self.assertTrue(pr["merged_at"])

    def test_o_pr_e_achado_pelo_sha_mesmo_com_pull_requests_vazio_na_execucao(self):  # A1 do review: a API real vem vazia
        run = execucao(1, event="pull_request", head_branch="melhoria/x", head_sha=SHA, pull_requests=[])
        amostras, pedidos = self.pedidos_de([run], [PR_MESCLADO])
        self.assertEqual(self.p.juntar(amostras), {"test_a": 12.0, "test_b": 5.0})
        self.assertEqual(pedidos, [f"repos/{REPO}/commits/{SHA}/pulls?per_page=100"])

    def test_dois_prs_validos_no_mesmo_sha_descartam_a_execucao_e_o_de_fork_no_sha_nao_conta(self):  # M14 (exatamente um), M15 (fork)
        fork = {**PR_MESCLADO, "number": 8, "head": {"sha": SHA, "repo": {"full_name": "fork/forge"}}}
        nao_mesclado = {**PR_MESCLADO, "number": 9, "merged_at": None}
        outra_base = {**PR_MESCLADO, "number": 10, "base": {"ref": "homolog"}}
        outro_sha = {**PR_MESCLADO, "number": 11, "head": {"sha": "b" * 40, "repo": {"full_name": REPO}}}
        run = execucao(1, event="pull_request", head_branch="melhoria/x", head_sha=SHA, pull_requests=[])
        for nome, prs, entra in (("dois válidos", [PR_MESCLADO, {**PR_MESCLADO, "number": 12}], False),
                                 ("nenhum válido", [fork, nao_mesclado, outra_base, outro_sha], False),
                                 ("um válido e os outros barrados", [fork, PR_MESCLADO, nao_mesclado, outra_base, outro_sha], True)):
            with self.subTest(nome):
                amostras, _ = self.pedidos_de([run], prs)
                self.assertEqual(bool(amostras), entra)

    def test_guardas_de_fork_e_de_sha_do_pr_valem_cada_uma_sozinha(self):  # M15 (fork), M16 (sha)
        run = execucao(1, event="pull_request", head_branch="melhoria/x", head_sha=SHA, pull_requests=[])
        fork = {**PR_MESCLADO, "head": {"sha": SHA, "repo": {"full_name": "fork/forge"}}}
        velho = {**PR_MESCLADO, "head": {"sha": "b" * 40, "repo": {"full_name": REPO}}}
        sem_sha = {**PR_MESCLADO, "head": {"sha": "", "repo": {"full_name": REPO}}}
        for nome, pr in {"fork": fork, "sha do PR diferente do da execução": velho, "sha vazio": sem_sha}.items():
            with self.subTest(nome):
                self.assertFalse(self.p.execucao_de_pr_valida(run, REPO, pr))
        self.assertTrue(self.p.execucao_de_pr_valida(run, REPO, PR_MESCLADO))

    def test_conferir_sai_1_com_pesos_velhos_e_0_com_pesos_em_dia(self):
        p = carregar()
        for pesos, rc in (({"test_a": 1.0, "test_b": 1.0, "test_b.K": 1.0}, 0), ({"test_a": 1.0, "test_z": 1.0}, 1)):
            with self.subTest(pesos=pesos), tempfile.TemporaryDirectory() as d:
                p.PESOS = Path(d) / "pesos.json"
                p.PESOS.write_text(json.dumps(pesos), encoding="utf-8")
                with unittest.mock.patch("sys.stderr"):
                    self.assertEqual(p.main(["--repo", REPO, "--conferir"], env={}, ler=FalsaApi([], {}, {}),
                                            conhecidas=CONHECIDAS), rc)

    def test_conferir_com_a_api_fora_mostra_a_chave_fantasma_antes_do_erro(self):  # PESOS-CONFERIR-REDE-DOC
        p = carregar()

        def ler(caminho):
            raise OSError("rede fora")
        with tempfile.TemporaryDirectory() as d:
            p.PESOS = Path(d) / "pesos.json"
            p.PESOS.write_text(json.dumps({"test_a": 1.0, "test_b": 1.0, "test_fantasma": 1.0}), encoding="utf-8")
            with unittest.mock.patch("sys.stderr", new_callable=__import__("io").StringIO) as erro:
                rc = p.main(["--repo", REPO, "--conferir"], env={}, ler=ler, conhecidas=CONHECIDAS)
        self.assertEqual(rc, 1, erro.getvalue())
        self.assertIn("test_fantasma", erro.getvalue())
        self.assertIn("erro ao ler a API (OSError)", erro.getvalue())

    def conferir(self, pesos):
        """(rc, stderr) do --conferir com os pesos dados e a API completa: medidos test_a 12 s, test_b 5 s e test_b.K 0.3 s."""
        p = carregar()
        jobs, notas = api_completa()
        notas[12] = [nota("2/2", "3.12", {"test_b": 4.0, "test_b.K": 0.2})]
        notas[22] = [nota("2/2", "3.14", {"test_b": 6.0, "test_b.K": 0.4})]
        with tempfile.TemporaryDirectory() as d:
            p.PESOS = Path(d) / "pesos.json"
            p.PESOS.write_text(json.dumps(pesos), encoding="utf-8")
            with unittest.mock.patch("sys.stderr", new_callable=__import__("io").StringIO) as erro:
                rc = p.main(["--repo", REPO, "--conferir"], env={}, ler=FalsaApi([execucao(1)], jobs, notas),
                            conhecidas=CONHECIDAS)
        return rc, erro.getvalue()

    def test_conferir_sai_1_com_peso_fora_do_tempo_medido_e_nomeia_o_modulo(self):  # E1.687: fator 5 dava rc 0
        rc, erro = self.conferir({"test_a": 60.0, "test_b": 5.0, "test_b.K": 1.0})
        self.assertEqual(rc, 1, erro)
        self.assertIn("test_a: peso 60.0 s, medido 12.0 s", erro)
        self.assertNotIn("test_b:", erro)
        rc, erro = self.conferir({"test_a": 2.4, "test_b": 5.0, "test_b.K": 1.0})  # fator 5 para baixo também
        self.assertEqual(rc, 1, erro)
        self.assertIn("test_a: peso 2.4 s, medido 12.0 s", erro)

    def test_conferir_tolera_ate_o_fator_e_a_diferenca_abaixo_do_piso(self):
        for nome, pesos in {"dentro do fator 2": {"test_a": 20.0, "test_b": 3.0},
                            "fator 3 mas menos de 2 s de diferença": {"test_a": 12.0, "test_b": 5.0, "test_b.K": 1.0},
                            "peso igual ao medido": {"test_a": 12.0, "test_b": 5.0}}.items():
            with self.subTest(nome):
                rc, erro = self.conferir({"test_b.K": 0.3, **pesos})
                self.assertEqual(rc, 0, erro)

    def test_conferir_com_peso_que_nao_e_numero_nao_quebra_e_sem_amostra_avisa(self):
        rc, erro = self.conferir({"test_a": "60", "test_b": True, "test_b.K": 1.0})
        self.assertEqual(rc, 0, erro)
        p = carregar()
        with tempfile.TemporaryDirectory() as d:
            p.PESOS = Path(d) / "pesos.json"
            p.PESOS.write_text(json.dumps({"test_a": 60.0, "test_b": 5.0, "test_b.K": 1.0}), encoding="utf-8")
            with unittest.mock.patch("sys.stderr", new_callable=__import__("io").StringIO) as erro:
                rc = p.main(["--repo", REPO, "--conferir"], env={}, ler=FalsaApi([], {}, {}), conhecidas=CONHECIDAS)
        self.assertEqual(rc, 0)
        self.assertIn("sem amostra para conferir o tempo", erro.getvalue())

    def test_conferir_com_pesos_que_nao_sao_objeto_sai_1(self):  # M12: a lista com as mesmas chaves não pode passar por em dia
        with tempfile.TemporaryDirectory() as d:
            p = carregar()
            p.PESOS = Path(d) / "pesos.json"
            p.PESOS.write_text(json.dumps(sorted(CONHECIDAS)), encoding="utf-8")
            with unittest.mock.patch("sys.stderr", new_callable=__import__("io").StringIO) as erro:
                self.assertEqual(p.main(["--repo", REPO, "--conferir"], env={}, conhecidas=CONHECIDAS), 1)
            self.assertIn("arquivo não é um objeto", erro.getvalue())


if __name__ == "__main__":
    unittest.main()
