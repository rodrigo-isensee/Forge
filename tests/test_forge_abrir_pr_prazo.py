"""bin/forge-abrir-pr (ABRIR-PR-PORTOES, v049 E1.4319): o prazo estourado da conferência de mutantes é falta legível, as outras
conferências seguem e o PR não nasce. Só a chamada do `forge-mutante` e a do `gh` são falsas; git, catraca, remoto e conflito rodam
num repositório temporário. Nenhum teste espera o prazo real."""
import contextlib
import importlib.machinery
import importlib.util
import io
import os
import subprocess
import sys
import types
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from test_forge_abrir_pr import CORPO, FERRAMENTA, Repo  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401  (guarda do .git/config comum)

FALTA = "mutante: a conferência passou de 300 s e foi interrompida: nada foi conferido"
APROVACAO = "conferidas: o trecho de cada spec do diff está no lugar\n".encode()


def estouro(stdout=None, stderr=None):
    def rodar(cmd, **k):
        raise subprocess.TimeoutExpired(cmd, k["timeout"], output=stdout, stderr=stderr)
    return rodar


class AbrirPrPrazo(Repo):
    def setUp(self):
        super().setUp()
        self.salvar("if x > 9:")
        self.prazos, self.gh = [], []

    def rodar(self, mutante):
        """(rc, saída) do `main` real, com a chamada do forge-mutante trocada por `mutante` e a do gh só anotada."""
        carregador = importlib.machinery.SourceFileLoader("forge_abrir_pr_prazo", str(FERRAMENTA))
        modulo = importlib.util.module_from_spec(importlib.util.spec_from_loader(carregador.name, carregador))
        carregador.exec_module(modulo)

        def run(cmd, **k):
            if cmd[0] == "gh":
                self.gh.append(cmd)
                return subprocess.CompletedProcess(cmd, 0, "", "")
            self.assertEqual(cmd[1:4], ["-I", str(FERRAMENTA.parent / "forge-mutante"), "--conferir"])
            self.prazos.append(k["timeout"])
            return mutante(cmd, **k)

        modulo.subprocess = types.SimpleNamespace(run=run, TimeoutExpired=subprocess.TimeoutExpired)
        saida = io.StringIO()
        with unittest.mock.patch.dict(os.environ, self.env, clear=True), contextlib.chdir(self.dir), \
                contextlib.redirect_stdout(saida), contextlib.redirect_stderr(saida):
            rc = modulo.main(["x", "--corpo", "corpo.md", "--titulo", "feat: x"])
        return rc, saida.getvalue()

    def so_a_falta_do_prazo(self, mutante):
        rc, saida = self.rodar(mutante)
        self.assertEqual((rc, self.gh), (1, []), saida)
        self.assertEqual(saida, f"forge-abrir-pr: x: falta resolver antes do PR (nada foi criado):\n{FALTA}\n")

    def test_conferencia_que_termina_abre_o_pr(self):  # controle: sem o estouro, este arranjo chega ao gh
        rc, saida = self.rodar(lambda cmd, **k: subprocess.CompletedProcess(cmd, 0, "", ""))
        self.assertEqual((rc, len(self.gh)), (0, 1), saida)

    def test_t1_estouro_com_o_resto_verde_e_falta_com_o_prazo_e_sem_gh(self):
        self.so_a_falta_do_prazo(estouro())
        self.assertEqual(self.prazos, [300])

    def test_t2_as_outras_conferencias_rodam_e_aparecem(self):
        (self.dir / "corpo.md").write_text(CORPO.split("## Como medir")[0], encoding="utf-8")
        self.git("commit", "-q", "--allow-empty", "-m", "sem push")
        rc, saida = self.rodar(estouro())
        self.assertEqual((rc, self.gh), (1, []), saida)
        self.assertEqual([ln for ln in saida.splitlines() if ln.startswith("mutante:")], [FALTA])
        self.assertIn("\ncatraca pr-texto: ", saida)
        self.assertIn("\nremoto: origin/melhoria/x", saida)

    def test_t3_saida_parcial_que_parece_aprovacao_nao_aparece(self):
        self.so_a_falta_do_prazo(estouro(APROVACAO))

    def test_t4_estouro_mudo_em_bytes_e_com_caractere_cortado_dao_a_mesma_falta(self):
        for nome, partes in {"mudo": (None, None), "bytes": (b"a\n", b"b\n"), "cortado": (b"est\xc3", None)}.items():
            with self.subTest(nome):
                self.so_a_falta_do_prazo(estouro(*partes))

    def test_t5_filho_que_sai_com_0_e_neto_que_segura_a_saida_e_falta(self):
        def neto(cmd, **k):  # processo de verdade: o filho aprova e sai; o `sleep` herda a saída e passa do prazo curto
            return subprocess.run(["sh", "-c", "echo conferidas: ok; sleep 4 & exit 0"], **{**k, "timeout": 1})
        self.so_a_falta_do_prazo(neto)

    def test_t6_caractere_de_controle_da_saida_parcial_nao_aparece(self):
        sujo = "mutante: x\x1b[2J\rconferidas\u202e\n".encode()
        self.so_a_falta_do_prazo(estouro(sujo, sujo))

    def test_t7_outro_erro_na_chamada_nao_conta_como_conferencia_feita(self):
        with self.assertRaises(OSError):
            self.rodar(unittest.mock.Mock(side_effect=OSError("sem processo")))
        self.assertEqual(self.gh, [])

    def test_t8_a_ajuda_avisa_a_duracao_e_o_prazo_da_chamada(self):
        r = subprocess.run([sys.executable, "-I", str(FERRAMENTA), "--help"], env=self.env, capture_output=True, text=True, timeout=60)
        ajuda = " ".join(r.stdout.split())  # o argparse quebra as linhas pela largura do terminal
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("pode passar de 120 s", ajuda)
        self.assertIn("prazo de 600 s", ajuda)


if __name__ == "__main__":
    unittest.main()
