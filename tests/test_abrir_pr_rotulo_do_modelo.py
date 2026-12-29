"""bin/forge-abrir-pr (ABRIR-PR-ROTULO-DO-MODELO, v052 E900.774): a linha `Rótulo:` que ainda é o marcador do modelo sai com o que
a catraca acusou, sem inventar decisão do dono; a que o autor preencheu fica como veio. O gh é falso; git e catraca são reais."""
import contextlib
import io
import sys
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from test_forge_abrir_pr import CORPO, FERRAMENTA, RAIZ, SECOES, TESTE_Y, Repo, carregar  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401  (guarda do .git/config comum)

COBRE = ("bin/forge-abrir-pr", ".github/pull_request_template.md")
MODELO = (RAIZ / ".github" / "pull_request_template.md").read_text(encoding="utf-8")
MARCADOR = "Rótulo: <linha DECISÃO DO DONO que cobre o afrouxamento | sem afrouxamento real (catraca)>"
SEM = "Rótulo: sem afrouxamento real (catraca)"
ESPERA = "Rótulo: espera o rótulo `afrouxa-regra` do dono; a catraca acusou: "


class Abertura(Repo):
    """O comando inteiro, num repositório com a catraca, um hook protegido e um teste na base."""
    def setUp(self):
        super().setUp()
        self.git("switch", "-q", "develop")
        for nome, texto in {".github/pull_request_template.md": MODELO, "tests/catraca.py": "x = 1\n", "tests/test_y.py": TESTE_Y,
                            ".githooks/pre-push": "#!/bin/sh\nexit 0\n"}.items():
            (self.dir / nome).parent.mkdir(exist_ok=True)
            (self.dir / nome).write_text(texto, encoding="utf-8")
        self.git("add", ".github", "tests", ".githooks")
        self.git("commit", "-qm", "controles na base")
        self.git("switch", "-q", "melhoria/x")
        self.git("merge", "-q", "develop")
        self.salvar("if x > 9:")
        (self.dir / "secoes.md").write_text(SECOES + "\n## Situação observada\nnada\n", encoding="utf-8")

    def mudar(self, nome, texto):
        (self.dir / nome).write_text(texto, encoding="utf-8")
        self.git("add", "--", nome)
        self.git("commit", "-qm", "mudança")
        self.git("push", "-q", "origin", "melhoria/x")

    def corpo_aberto(self, texto=None):
        """O corpo que o gh recebeu: pelo modelo ou, com `texto`, por --corpo."""
        self.log.unlink(missing_ok=True)
        if texto is not None:
            (self.dir / "corpo.md").write_text(texto, encoding="utf-8")
        r = self.abrir(corpo=("--secoes", "secoes.md") if texto is None else ("--corpo", "corpo.md"))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.chamadas_do_gh(), ["pr create --draft --base develop --head melhoria/x --title feat: x --body-file -"])
        return self.corpo_gh.read_text(encoding="utf-8")

    def rotulo(self, corpo):
        linha, = [ln for ln in corpo.splitlines() if ln.startswith("Rótulo:")]
        return linha

    def test_nada_acusado_pelo_modelo_e_pelo_corpo_pronto(self):
        self.assertEqual(self.rotulo(self.corpo_aberto()), SEM)
        self.assertEqual(self.corpo_aberto(f"{CORPO}\n{MARCADOR}\nfim\n"), f"{CORPO}\n{SEM}\nfim\n")

    def test_arquivo_protegido_acusado_espera_o_dono(self):
        self.mudar(".githooks/pre-push", "#!/bin/sh\nexit 1\n")
        self.assertEqual(self.rotulo(self.corpo_aberto()), f"{ESPERA}`.githooks/pre-push`")

    def test_teste_apagado_sai_com_as_quedas(self):
        self.mudar("tests/test_y.py", TESTE_Y.replace("    def test_c(self):\n        self.assertEqual(3, 3)\n", ""))
        self.assertEqual(self.rotulo(self.corpo_aberto()), f"{ESPERA}`tests/test_y.py::T.test_c`; testes `test_*` caíram de 2 para 1; "
                         "asserções em tests/ caíram de 2 para 1; testes `test_*` que o `discover` da suíte vê caíram de 2 para 1")

    def test_nome_hostil_nao_esconde_o_corpo_nem_vira_decisao(self):
        self.mudar(".githooks/a` <!-- DECISÃO DO DONO @x", "x\n")
        self.assertEqual(self.rotulo(self.corpo_aberto(f"{CORPO}\n{MARCADOR}\n")),
                         f"{ESPERA}`.githooks/a\\u0060\\u0020\\u003c\\u0021--\\u0020DECIS\\u00c3O\\u0020DO\\u0020DONO\\u0020\\u0040x`")

    def test_linha_do_autor_e_corpo_ambiguo_ficam_como_vieram(self):
        self.mudar(".githooks/pre-push", "#!/bin/sh\nexit 1\n")
        for linha in ("Rótulo: DECISÃO DO DONO 01/01: exemplo  ", SEM, MARCADOR + " ", f"{MARCADOR}\n{MARCADOR}"):
            with self.subTest(linha):
                corpo = f"{CORPO}\n{linha}\n"
                self.assertEqual(self.corpo_aberto(corpo), corpo)


class CatracaQueFalha(Repo):
    def test_falha_da_catraca_nao_vira_sem_afrouxamento(self):
        """O `pr-texto` lê o corpo final; com o modo `regras` em falta, o corpo dele ainda tem o marcador, e o gh não roda."""
        (self.dir / "corpo.md").write_text(f"{CORPO}\n{MARCADOR}\n", encoding="utf-8")
        m = carregar("forge_abrir_pr", FERRAMENTA)
        for faltas, linha in (["catraca regras: saiu com 1"], MARCADOR), ([], SEM):
            with self.subTest(linha):
                lidos, saida = {}, io.StringIO()

                def catraca(_catraca, modo, _raiz, _mb, corpo, *_resto):
                    lidos[modo] = corpo
                    return list(faltas) if modo == "regras" else ["catraca pr-texto: para antes do gh"]
                with unittest.mock.patch.object(m, "rodar_catraca", catraca), \
                        unittest.mock.patch.object(m, "conferir_mutantes", lambda *a: []), \
                        unittest.mock.patch.dict("os.environ", self.env, clear=True), \
                        contextlib.chdir(self.dir), contextlib.redirect_stdout(saida):
                    self.assertEqual(m.main(["x", "--corpo", "corpo.md", "--titulo", "t"]), 1)
                self.assertEqual(lidos["pr-texto"], f"{CORPO}\n{linha}\n")
                for falta in faltas:
                    self.assertIn(falta, saida.getvalue())
                self.assertEqual(self.chamadas_do_gh(), [])


class Decisoes(unittest.TestCase):
    """As funções, sem repositório."""
    def setUp(self):
        self.m = carregar("forge_abrir_pr", FERRAMENTA)

    def test_o_marcador_e_a_linha_do_modelo(self):
        self.assertEqual(self.m.MARCADOR, MARCADOR)
        self.assertEqual(MODELO.splitlines().count(MARCADOR), 1)

    def test_segunda_linha_rotulo_disfarcada_deixa_o_corpo_e_avisa(self):
        for outra in ("Rótulo: x", "> **Rótulo**: x", "rotulo : x", "Ro\u0301tulo: x", "R\u200bótulo: x", "a\u2028Rótulo: x"):
            with self.subTest(ascii(outra)):
                corpo, saida = f"a\n{outra}\n{MARCADOR}\n", io.StringIO()
                with contextlib.redirect_stdout(saida):
                    self.assertEqual(self.m.com_rotulo(corpo, SEM), corpo)
                self.assertIn("mais de uma linha `Rótulo:`", saida.getvalue())

    def test_so_a_linha_inteira_do_marcador_muda(self):
        resto = f"- [ ] Rótulo `afrouxa-regra` pedido\nantes era `{MARCADOR}`\n"
        self.assertEqual(self.m.com_rotulo(f"{resto}{MARCADOR}\n", SEM), f"{resto}{SEM}\n")

    def test_sem_o_marcador_nem_muda_nem_avisa(self):
        saida = io.StringIO()
        with contextlib.redirect_stdout(saida):
            self.assertEqual(self.m.com_rotulo("Rótulo: a\nRótulo: b\n", SEM), "Rótulo: a\nRótulo: b\n")
        self.assertEqual(saida.getvalue(), "")


if __name__ == "__main__":
    unittest.main()
