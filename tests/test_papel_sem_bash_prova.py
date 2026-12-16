"""E1.2394 PAPEL-SEM-BASH-PROVA-POR-ARQUIVO (v049, issues 1519 e 1523; interino até o gerador e o selo): o ux-designer e o
software-architect não têm Bash; brief com `PQ-N (cmd)` ou `forge-check proximo` não se roda por eles, e o agente diz
que entrega a prova equivalente por Glob/Read e a relata como `PQ-N: arquivo (equivalente a <cmd>)`.
Lê só o texto dos agentes (é regra de texto). Sem rede."""
import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
AGENTES = (RAIZ / "agents" / "ux-designer.md", RAIZ / "agents" / "software-architect.md")
TERMOS = ("Sem Bash", "`PQ-N (cmd)`", "`forge-check proximo`", "Glob/Read", "`PQ-N: arquivo (equivalente a <cmd>)`")


def linha_da_regra(texto):
    """A linha de item da lista que traz os cinco termos, ou None."""
    for linha in texto.splitlines():
        if linha.startswith("- ") and all(t in linha for t in TERMOS):
            return linha
    return None


def ferramentas(texto):
    achado = re.search(r"^tools:\s*(.+)$", texto, re.MULTILINE)
    return [t.strip() for t in achado.group(1).split(",")] if achado else []


class PapelSemBashProvaPorArquivo(unittest.TestCase):
    def test_os_dois_agentes_existem(self):
        self.assertEqual(len(AGENTES), 2)
        for agente in AGENTES:
            self.assertTrue(agente.is_file(), agente)

    def test_cada_agente_traz_a_regra(self):
        for agente in AGENTES:
            with self.subTest(agente=agente.name):
                texto = agente.read_text(encoding="utf-8")
                self.assertIsNotNone(linha_da_regra(texto), f"{agente}: falta a regra da prova por arquivo sem Bash")

    def test_a_regra_vale_porque_o_agente_nao_tem_bash(self):
        for agente in AGENTES:
            with self.subTest(agente=agente.name):
                lista = ferramentas(agente.read_text(encoding="utf-8"))
                self.assertIn("Read", lista)
                self.assertIn("Glob", lista)
                self.assertNotIn("Bash", lista, "com Bash o agente roda a prova; tire a regra deste agente")

    def test_sem_um_termo_a_linha_nao_vale(self):
        regra = linha_da_regra(AGENTES[0].read_text(encoding="utf-8"))
        self.assertIsNotNone(regra)
        for termo in TERMOS:
            self.assertIsNone(linha_da_regra(regra.replace(termo, "")), f"sem '{termo}' a linha não vale")


if __name__ == "__main__":
    unittest.main()
