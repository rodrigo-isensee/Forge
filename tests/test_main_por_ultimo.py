"""TESTE-CLASSE-DEPOIS-DO-MAIN (v049 E1.709): nenhum `def` ou `class` de topo fica depois do `if __name__ == "__main__":`.

Rodado direto (`python3 tests/test_x.py`), o `unittest.main()` sai antes de o Python chegar ao que vem depois dele: a classe
de teste abaixo do bloco não roda, e a função auxiliar abaixo dele não existe quando os testes de cima a chamam.
"""
import ast
import unittest
from pathlib import Path

PASTA = Path(__file__).resolve().parent
MINIMO_DE_ARQUIVOS = 100  # a pasta tem centenas de `test_*.py`; menos que isso é glob errado, não pasta limpa


def eh_bloco_main(no):
    return isinstance(no, ast.If) and "__main__" in ast.unparse(no.test) and "__name__" in ast.unparse(no.test)


def depois_do_main(fonte):
    """Nomes dos `def`/`class` de topo que vêm depois do primeiro bloco `if __name__ == "__main__":`."""
    corpo = ast.parse(fonte).body
    for i, no in enumerate(corpo):
        if eh_bloco_main(no):
            return [n.name for n in corpo[i + 1:] if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))]
    return []


class MainPorUltimo(unittest.TestCase):
    def test_nenhum_arquivo_de_teste_define_algo_depois_do_main(self):
        arquivos = sorted(PASTA.glob("test_*.py"))
        self.assertGreaterEqual(len(arquivos), MINIMO_DE_ARQUIVOS)
        achados = {p.name: nomes for p in arquivos if (nomes := depois_do_main(p.read_text(encoding="utf-8")))}
        self.assertEqual(achados, {}, "mova o `if __name__ == \"__main__\":` para o fim do arquivo")

    def test_classe_e_funcao_depois_do_main_sao_achadas(self):
        fonte = 'import unittest\nclass A: pass\nif __name__ == "__main__":\n    unittest.main()\nclass B: pass\ndef c(): pass\n'
        self.assertEqual(depois_do_main(fonte), ["B", "c"])

    def test_main_no_fim_ou_ausente_nao_acusa(self):
        self.assertEqual(depois_do_main('class A: pass\nif __name__ == "__main__":\n    pass\nX = 1\n'), [])
        self.assertEqual(depois_do_main("class A: pass\ndef b(): pass\n"), [])


if __name__ == "__main__":
    unittest.main()
