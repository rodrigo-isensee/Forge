"""PREVIO-AVISOS-OUTROS-PEDIDOS, PR-A (v049 E1.1354; desenho 50, ataques 288): a linha única dos `parecer conferido` que o git não lê
mostra primeiro o sha da própria branch e conta à parte os de outros itens do pedido. A atribuição só ordena e conta: o veredito, o rc e
o prefixo e o sufixo da linha não mudam. Só o brief **selado** atribui (`Cobre:` e `Branch:` do cabeçalho); sem brief selado legível ou
sem etapa na linha, o sha fica sem dono e a linha sai como antes. Os testes marcados "guarda" passam na base: provam o desenho, não o
defeito (A1 a A5, sondas S1 a S10)."""
import hashlib
import os
import re
import subprocess
import sys
import unittest
from contextlib import redirect_stderr
from io import StringIO
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_forge import git  # noqa: E402
from test_revisor_wt import ComParecer, PARECER, QA  # noqa: E402
import test_volta_por_delta as volta  # noqa: E402 (o módulo: os testes de lá não rodam de novo)
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401

FALSOS = ("1" * 40, "2" * 40, "3" * 40)
SUFIXO = ": o git não lê o commit nem o pai dele; rode git fetch (VOLTAS-REVISOR-WT)"
MARCA = "o git não lê o commit nem o pai dele"
COPIA = volta.RAIZ / "bin" / "forge-copia"
PREVIO_NO_AMBIENTE = ("FORGE_PREVIO", "FORGE_CHECK_PREVIO", "PREVIO")


def linha(sha, desta=False, mais=0, outros=0):
    """A linha esperada: `<sha[:7]>[ desta branch][ e mais <n>][ (<k> de outros itens do pedido)]` entre o prefixo e o sufixo de hoje."""
    texto = sha[:7] + (" desta branch" if desta else "") + (f" e mais {mais}" if mais else "")
    texto += f" ({outros} de outros itens do pedido)" if outros else ""
    return f"docs/pedidos: parecer conferido {texto}{SUFIXO}"


def conferido(sha, cita, minuto=0):
    """A forma real da linha (`docs/pedidos/v049.md:1327`): cita a etapa, não o arquivo do parecer."""
    return f"- 2026-12-05 04:{minuto:02d}: parecer conferido {sha} ({cita})\n"


class AvisosDaBranch(ComParecer):
    """Pedido `p1` com briefs selados de duas branches: `melhoria/x` (a da ref) cobre E1.2; `melhoria/outra` cobre E1.9."""

    def setUp(self):
        super().setUp()
        self.briefs = self.home / ".forge-contrib" / "docs" / "briefs"
        self.n = 0

    def brief(self, branch, cobre, etapa="codigo"):
        """Grava um brief do pedido p1 e devolve a linha `brief selado` dele (o sha256 do conteúdo, como o `brief selar`)."""
        self.n += 1
        nome = f"p1-tech-lead-{100 + self.n}.md"
        dados = (f"Agente destino: forge:tech-lead\nPedido: p1\nTipo: codigo\nBranch: {branch}   Base: develop\n"
                 f"Etapa: {etapa}   Cobre: {cobre}\n\n## Objetivo\nx\n").encode("utf-8")
        (self.briefs / nome).write_bytes(dados)
        return self.selo(nome, hashlib.sha256(dados).hexdigest())

    @staticmethod
    def selo(nome, sha256):
        return f"- 2026-12-05 03:00: brief selado docs/briefs/{nome} {sha256}\n"

    def dois_briefs(self):
        return self.brief("melhoria/x", "E1.2") + self.brief("melhoria/outra", "E1.9")

    def historico_do_teste_1(self):
        """FALSOS[0] e FALSOS[1] de outro item (E1.9), FALSOS[2] da branch (E1.2), nesta ordem no Histórico."""
        return (conferido(FALSOS[0], "review E1.9, PR 1", 1) + conferido(FALSOS[1], "review E1.9, PR 2", 2)
                + conferido(FALSOS[2], "review E1.2, PR 3", 3))

    def pr(self, *extra, raiz=None, ref="melhoria/x", pedido="x"):
        r = subprocess.run([sys.executable, "-I", volta.FORGE_CHECK, "--raiz", str(raiz or self.repo), "pr", pedido, "--ref", ref, *extra],
                           env=dict(volta.ambiente_limpo(), HOME=str(self.home)), capture_output=True, text=True)
        return r.returncode, r.stdout, r.stderr

    def ilegiveis(self, *extra, **kw):
        rc, saida, erro = self.pr(*extra, **kw)
        self.assertNotIn("Traceback", erro)
        return rc, [l for l in saida.splitlines() if MARCA in l]

    def carregar(self, ambiente=None):
        """O forge-check no processo, com o HOME do teste (as raízes de brief e de pedido saem dele na carga)."""
        novo = {"HOME": str(self.home), **(ambiente or {})}
        antes = {n: os.environ.get(n) for n in novo}
        self.addCleanup(lambda: [os.environ.pop(n, None) if v is None else os.environ.__setitem__(n, v) for n, v in antes.items()])
        os.environ.update(novo)
        return volta.carregar_forge_check()


class OShaDaBranchVemPrimeiro(AvisosDaBranch):
    def test_o_sha_da_branch_vem_primeiro_e_os_de_outros_sao_contados(self):  # desenho, teste 1; MA.1, MA.3, MA.5, MA.8
        self.gravar_pedido(extra=self.dois_briefs() + self.historico_do_teste_1())
        rc, linhas = self.ilegiveis()
        self.assertEqual(linhas, [linha(FALSOS[2], desta=True, mais=2, outros=2)])
        self.assertNotEqual(rc, 0)  # ordenar e contar não afrouxa: a branch de trabalho segue reprovada

    def test_no_previo_a_linha_que_reprova_aparece(self):  # desenho, teste 2: o parecer desatualizado não some no meio dos ilegíveis
        self.commitar({"docs/reviews/x.md": PARECER.format(branch="melhoria/x", commit=self.c1, parecer="aprovado", data="2026-11-06"),
                       "docs/qa/x.md": QA.format(commit=self.c1, parecer="aprovado")}, "pareceres")
        c2 = self.commitar({"src/app.txt": "v3\n"}, "o head andou")
        self.gravar_pedido(conferidas=(c2,), extra=self.dois_briefs() + self.historico_do_teste_1())
        rc, saida, erro = self.pr("--previo")
        self.assertEqual(rc, 1, saida + erro)
        self.assertIn("docs/reviews/x.md: commit: desatualizado", saida)
        self.assertEqual([l for l in saida.splitlines() if MARCA in l], [linha(FALSOS[2], desta=True, mais=2, outros=2)])

    def test_etapa_das_duas_branches_e_da_branch_e_sem_etapa_e_sem_dono(self):  # desenho, teste 4; MA.2, MA.7
        extra = (self.dois_briefs() + conferido(FALSOS[0], "review E1.9, PR 1", 1) + conferido(FALSOS[1], "review, PR 2", 2)
                 + conferido(FALSOS[2], "review E1.2 e E1.9, PR 3", 3))
        self.gravar_pedido(extra=extra)
        _, linhas = self.ilegiveis()
        # da branch (basta uma etapa dela), depois o sem dono, por último o de outro item; só o de outro item conta nos parênteses
        self.assertEqual(linhas, [linha(FALSOS[2], desta=True, mais=2, outros=1)])

    def test_brief_nao_selado_nao_atribui(self):  # guarda (passa na base): desenho, teste 3; A1, S4, MA.6
        selados = self.dois_briefs()
        for caso, selos in (("sem selo", ""), ("sha256 trocado", re.sub(r"[0-9a-f]{64}", "f" * 64, selados))):
            with self.subTest(caso):
                self.gravar_pedido(extra=selos + self.historico_do_teste_1())
                _, linhas = self.ilegiveis()
                self.assertEqual(linhas, [linha(FALSOS[0], mais=2)])  # a linha de hoje, sem rótulo nem contagem


class AtribuicaoPorEtapaEBranch(AvisosDaBranch):
    def test_s1_etapa_de_duas_branches_nao_perde_para_o_ultimo_selo(self):  # S1 (A1.1): etapa -> conjunto de branches; MA.9
        da_x, da_outra = self.brief("melhoria/x", "E1.2"), self.brief("melhoria/outra", "E1.2")
        nove = self.brief("melhoria/outra", "E1.9")
        for ordem, selos in (("x selada antes", da_x + da_outra), ("x selada depois", da_outra + da_x)):  # o dicionário perde numa das duas
            with self.subTest(ordem):
                self.gravar_pedido(extra=selos + nove + conferido(FALSOS[0], "review E1.9", 1) + conferido(FALSOS[1], "review E1.2", 2))
                _, linhas = self.ilegiveis()
                self.assertEqual(linhas, [linha(FALSOS[1], desta=True, mais=1, outros=1)])

    def test_s2_etapa_por_palavra_inteira(self):  # guarda (passa na base): S2 (A1.2); MA.10
        for cita, cobre in (("review E1.23", "E1.2"), ("review E1.2a", "E1.2"), ("review XE1.2", "E1.2"), ("review E1.2.3", "E1.2"),
                            ("review E1.2", "E1.2,E1.9")):  # o `Cobre:` fora da forma ETAPA_DO_BRIEF não atribui
            with self.subTest(cita=cita, cobre=cobre):
                self.gravar_pedido(extra=self.brief("melhoria/outra", cobre) + conferido(FALSOS[0], cita, 1))
                _, linhas = self.ilegiveis()
                self.assertEqual(linhas, [linha(FALSOS[0])])  # sem dono: a linha de hoje

    def test_s3_particao_por_sha_e_nao_por_linha(self):  # S3 (A1.3): o mesmo sha em duas linhas; a da branch vence; MA.11
        extra = (self.dois_briefs() + conferido(FALSOS[0], "review E1.2", 1) + conferido(FALSOS[0], "review E1.9", 2)
                 + conferido(FALSOS[1], "review", 3))
        self.gravar_pedido(extra=extra)
        _, linhas = self.ilegiveis()
        self.assertEqual(linhas, [linha(FALSOS[0], desta=True, mais=1)])  # 2 sha distintos; nenhum de outro item

    def test_branch_por_igualdade_exata(self):  # guarda (passa na base): A5, a `Branch:` não é normalizada nem casada por prefixo
        for branch in ("melhoria/x-REV", "melhoria/x-rev", "melhoria/X", "melhoria/xy", "x"):
            with self.subTest(branch):
                self.gravar_pedido(extra=self.brief(branch, "E1.2") + conferido(FALSOS[0], "review E1.2", 1))
                _, linhas = self.ilegiveis()
                self.assertEqual(linhas, [linha(FALSOS[0])])


class SoShaENumerosNaLinha(AvisosDaBranch):
    def test_s5_sem_caractere_de_controle_na_saida(self):  # guarda (passa na base): S5 (A2)
        selos = self.brief("melhoria/x\x1b]0;x\x07", "E1.2") + self.brief("melhoria/x", "E1.2")
        self.gravar_pedido(extra=selos + f"- 2026-12-05 04:01: parecer conferido {FALSOS[0]} (review E1.2\x1b[2K\r)\n"
                           + conferido(FALSOS[1], "review E1.9\x1b[31m", 2))
        for extra in ((), ("--previo",)):
            with self.subTest(extra=extra):
                _, saida, erro = self.pr(*extra)
                for c in ("\x1b", "\r", "\x07"):
                    self.assertNotIn(c, saida + erro)
                ilegiveis = [l for l in saida.splitlines() if MARCA in l]
                self.assertEqual(len(ilegiveis), 1, saida)
                self.assertRegex(ilegiveis[0], r"^docs/pedidos: parecer conferido [0-9a-f]{7}( desta branch)?( e mais \d+)?"
                                               r"( \(\d+ de outros itens do pedido\))?" + re.escape(SUFIXO) + "$")


class HelperSemGitEFalhaFechada(AvisosDaBranch):
    def subprocessos(self, extra):
        """Quantos processos o `cmd_pr` abre (o `Popen` por baixo do `subprocess.run` do `git`), com o Histórico `extra`."""
        self.gravar_pedido(extra=extra)
        fc = self.carregar()
        with mock.patch.object(fc.subprocess, "Popen", wraps=fc.subprocess.Popen) as popen, redirect_stderr(StringIO()):
            fc.cmd_pr(str(self.repo), "x", "melhoria/x", None)
        return popen.call_count

    def test_s6_duzentos_selos_nao_abrem_processo(self):  # guarda (passa na base): S6 (A3), o helper sem git por selo nem por linha
        tres = conferido(FALSOS[0], "review E1.9", 1) + conferido(FALSOS[1], "review E1.2", 2) + conferido(FALSOS[2], "review", 3)
        base = self.subprocessos(tres)
        selos = self.brief("melhoria/x", "E1.2") + "".join(self.brief("melhoria/outra", f"E1.{9 + i}") for i in range(199))
        self.assertGreater(base, 0)
        self.assertEqual(self.subprocessos(selos + tres), base)

    def test_s7_selo_que_e_pasta_devolve_a_linha_de_hoje(self):  # guarda (passa na base): S7 (A3), qualquer falha dá ([], ilegiveis, [])
        (self.briefs / "p1-pasta.md").mkdir()
        self.gravar_pedido(extra=self.selo("p1-pasta.md", "a" * 64) + self.historico_do_teste_1())
        rc, linhas = self.ilegiveis()
        self.assertEqual(linhas, [linha(FALSOS[0], mais=2)])
        self.assertNotEqual(rc, 0)


class PrevioSoPeloArgumento(AvisosDaBranch):
    def test_s8_ambiente_nao_liga_o_previo(self):  # S8 (A4): a linha vai a `violacoes`, nunca a aviso no stderr
        self.gravar_pedido(extra=self.dois_briefs() + self.historico_do_teste_1())
        fc = self.carregar({n: "1" for n in PREVIO_NO_AMBIENTE})
        erro = StringIO()
        with redirect_stderr(erro):
            violacoes = fc.cmd_pr(str(self.repo), "x", "melhoria/x", None)
        self.assertIn(linha(FALSOS[2], desta=True, mais=2, outros=2), violacoes)
        self.assertNotIn(MARCA, erro.getvalue())


class CopiaDeRevisaoEIntegracao(AvisosDaBranch):
    def test_s9_clone_de_revisao_mantem_a_branch(self):  # S9 (A5): o clone `--revisao` de melhoria/x casa a `Branch:` dos briefs
        git("remote", "add", "origin", str(self.repo), cwd=self.repo)
        git("fetch", "-q", "origin", cwd=self.repo)
        destino = self.home / ".forge-contrib" / "wt" / "x-rev"
        r = subprocess.run([sys.executable, "-I", str(COPIA), "clone", str(destino), "--branch", "melhoria/x", "--origem", str(self.repo),
                            "--revisao"], cwd=self.repo, env=dict(volta.ambiente_limpo(), HOME=str(self.home)), capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.gravar_pedido(extra=self.dois_briefs() + self.historico_do_teste_1())
        _, linhas = self.ilegiveis(raiz=destino)
        self.assertEqual(linhas, [linha(FALSOS[2], desta=True, mais=2, outros=2)])

    def test_s10_na_integracao_nenhuma_linha(self):  # guarda (passa na base): S10 (A5), fora do `de_trabalho` o helper nem roda
        self.gravar_pedido(extra=self.dois_briefs() + self.historico_do_teste_1())
        _, linhas = self.ilegiveis(ref="develop", pedido="p1")
        self.assertEqual(linhas, [])


if __name__ == "__main__":
    unittest.main()
