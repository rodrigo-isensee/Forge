"""E1.1726 BRIEF-REPO-DE-CODIGO-FORA-SEM-PUSH-NEM-CLONE (v049, 1ª parte): a skill checagem-do-brief diz que, com o código
do pedido num repositório diferente do que guarda o pedido e os briefs, o brief não manda `git push` nem `forge-copia clone` e usa a forma local.
Lê só o texto da skill (é regra de texto; o gerador é a 2ª parte). Sem rede."""
import unittest
from pathlib import Path

POR_TEMA = Path(__file__).resolve().parent.parent / "skills" / "checagem-do-brief" / "por-tema.md"
TERMOS = ("outro repositório", "sem git push", "sem forge-copia clone", "forma local")


def linha_da_regra(texto):
    """A linha de item da lista que traz os quatro termos, ou None."""
    for linha in texto.splitlines():
        if linha.startswith("- ") and all(t in linha for t in TERMOS):
            return linha
    return None


class RegraRepoDeCodigoFora(unittest.TestCase):
    def setUp(self):
        self.texto = POR_TEMA.read_text(encoding="utf-8")

    def test_skill_traz_a_regra_com_os_quatro_termos(self):
        self.assertIsNotNone(linha_da_regra(self.texto), f"{POR_TEMA}: falta o item do repositório de código fora do de controle")

    def test_gatilho_e_o_repositorio_de_controle_nao_o_forge(self):
        regra = linha_da_regra(self.texto)
        self.assertIsNotNone(regra)
        self.assertNotIn("que não o Forge", regra, "o gatilho não pode valer para todo projeto")
        self.assertIn("diferente do que guarda o pedido e os briefs", regra)

    def test_worktree_diz_a_base(self):
        regra = linha_da_regra(self.texto)
        self.assertIsNotNone(regra)
        self.assertIn("`git worktree add --no-track -b <b> <destino> <base>`", regra)

    def test_regra_fica_ao_lado_da_copia_nova(self):
        itens = [l for l in self.texto.splitlines() if l.startswith("- ")]
        copia = next(i for i, l in enumerate(itens) if l.startswith("- **Cópia nova:**"))
        regra = itens.index(linha_da_regra(self.texto))
        self.assertEqual(abs(regra - copia), 1, "o item deve ficar logo ao lado de 'Cópia nova'")

    def test_sem_a_linha_a_checagem_falha(self):
        regra = linha_da_regra(self.texto)
        self.assertIsNotNone(regra)
        self.assertIsNone(linha_da_regra(self.texto.replace(regra, "")))
        for termo in TERMOS:
            self.assertIsNone(linha_da_regra(regra.replace(termo, "")), f"sem '{termo}' a linha não vale")


if __name__ == "__main__":
    unittest.main()
