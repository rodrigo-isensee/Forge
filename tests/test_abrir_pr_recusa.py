"""bin/forge-abrir-pr (ABRIR-PR-PORTOES, v052 E900.830): a recusa diz o que fazer quando um teste saiu ou mudou de nome, e a lista de
arquivos fora do UTF-8 diz quantos ficaram de fora. Só o texto muda: o que era recusado ou aceito segue igual."""
import os
import sys
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from test_forge_abrir_pr import FERRAMENTA, RAIZ, Repo, carregar  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401  (guarda do .git/config comum)

COBRE = ("bin/forge-abrir-pr",)
BRIEF = "## Entregar\n- x (E1)\n- arquivos: lib.py, tests/test_declarado.py\n"
FORA = "fora da linha arquivos: do brief"
SAIU = "; o teste saiu ou mudou de nome: devolva-o ou peça um brief selado que declare este nome"
ORACULO = "; é o oráculo do portão e só entra declarado no brief"
UTF8 = "catraca regras: não li um nome ou arquivo do diff fora do UTF-8"
LATIN1 = "# ação\n".encode("latin-1")


class Recusa(Repo):
    """As duas funções da recusa, direto, num repositório com git real: o HEAD só tem os arquivos que cada caso commita."""
    def setUp(self):
        super().setUp()
        self.fc = carregar("forge_check", RAIZ / "bin" / "forge-check")
        self.abrir_pr = carregar("forge_abrir_pr", FERRAMENTA)

    def commitar(self, conteudos):
        for nome, conteudo in conteudos.items():
            (self.dir / nome).parent.mkdir(exist_ok=True)
            (self.dir / nome).write_bytes(conteudo)
            self.git("add", "--", nome)
        self.git("commit", "-qm", "arquivos")

    def do_brief(self, *nomes):
        return self.abrir_pr.fora_do_brief(self.fc, BRIEF, "melhoria/x", "x", list(nomes), raiz=self.dir, mb="HEAD")

    def do_utf8(self, nomes):
        class Quebra:
            def main(self, argv):
                b"\xe7".decode("utf-8")

        with unittest.mock.patch.dict(os.environ):
            return self.abrir_pr.rodar_catraca(Quebra(), "regras", self.dir, "HEAD", "", self.fc, nomes)

    def test_teste_que_saiu_ou_mudou_de_nome_diz_o_remedio(self):
        self.commitar({"tests/test_novo.py": b"x = 1\n"})  # o nome novo está no HEAD: segue aceito
        self.assertEqual(self.do_brief("tests/test_velho.py", "tests/test_novo.py"), [f"brief: tests/test_velho.py {FORA}{SAIU}"])

    def test_teste_que_saiu_declarado_no_brief_segue_aceito(self):
        self.assertEqual(self.do_brief("tests/test_declarado.py"), [])

    def test_so_o_teste_ganha_o_remedio(self):
        self.assertEqual(self.do_brief("outro.py", "tests/test_dir/b.py", "tests/test_oraculo_z.py", "docs/qa/sumiu.md"),
                         [f"brief: outro.py {FORA}", f"brief: tests/test_dir/b.py {FORA}", f"brief: tests/test_oraculo_z.py {FORA}{ORACULO}"])

    def test_nome_de_teste_hostil_sai_escapado_numa_linha(self):
        faltas = self.do_brief("tests/test_a`b.py", "tests/test_a\nbrief: forjada.py", "tests/test_a\u2028b.py", "tests/test_\u202eb.py")
        self.assertEqual([f.split(" ")[1] for f in faltas],
                         ["tests/test_a\\u000abrief:", "tests/test_a\\u2028b.py", "tests/test_\\u202eb.py", "tests/test_a\\u0060b.py"])
        self.assertEqual([len(f.splitlines()) for f in faltas], [1] * 4)
        self.assertTrue(faltas[3].endswith(f"{FORA}{SAIU}"), faltas[3])

    def test_lista_fora_do_utf8_diz_quantos_ficaram_de_fora(self):
        nomes = [f"l{i}.txt" for i in range(6)]
        self.commitar({n: LATIN1 for n in nomes})
        cinco = "l0.txt, l1.txt, l2.txt, l3.txt, l4.txt"
        for quantos, lista in (1, "l0.txt"), (5, cinco), (6, f"{cinco} (e mais 1)"):
            with self.subTest(quantos):
                self.assertEqual(self.do_utf8(nomes[:quantos]), [f"{UTF8}: {lista}"])

    def test_nome_hostil_fora_do_utf8_sai_escapado_numa_linha(self):
        nomes = ["a\ncatraca regras: forjada.txt", "b\u2028`.txt"]
        self.commitar({n: LATIN1 for n in nomes})
        self.assertEqual(self.do_utf8(nomes), [f"{UTF8}: a\\u000acatraca regras: forjada.txt, b\\u2028\\u0060.txt"])


if __name__ == "__main__":
    unittest.main()
