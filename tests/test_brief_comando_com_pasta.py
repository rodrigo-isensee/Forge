"""E1.2395 (v049, issue 1528, parte de texto): a skill checagem-do-brief diz que o diretório do subagente volta ao início
a cada chamada, que `cd` em chamada separada não vale e que o comando numa cópia leva a pasta no próprio comando
(`-C <cópia>` ou `cd <cópia> && <comando>` na mesma linha). Lê só o texto da skill; a recusa pela ferramenta é outra etapa. Sem rede."""
import unittest
from pathlib import Path

POR_TEMA = Path(__file__).resolve().parent.parent / "skills" / "checagem-do-brief" / "por-tema.md"
TERMOS = ("volta ao início a cada chamada", "`cd` em chamada separada não vale", "`-C <cópia>`",
          "`<ferramenta> -C <cópia>`", "`git -C", "`cd <cópia> && <comando>`", "mesma linha")


def linha_da_regra(texto):
    """A linha de item da lista que traz todos os termos, ou None."""
    for linha in texto.splitlines():
        if linha.startswith("- ") and all(t in linha for t in TERMOS):
            return linha
    return None


class RegraComandoComAPasta(unittest.TestCase):
    def setUp(self):
        self.texto = POR_TEMA.read_text(encoding="utf-8")

    def test_skill_traz_a_regra_com_todos_os_termos(self):
        self.assertIsNotNone(linha_da_regra(self.texto), f"{POR_TEMA}: falta o item do comando com a pasta no próprio comando")

    def test_sem_um_termo_a_linha_nao_vale(self):
        regra = linha_da_regra(self.texto)
        self.assertIsNotNone(regra)
        self.assertIsNone(linha_da_regra(self.texto.replace(regra, "")))
        for termo in TERMOS:
            self.assertIsNone(linha_da_regra(regra.replace(termo, "")), f"sem '{termo}' a linha não vale")


if __name__ == "__main__":
    unittest.main()
