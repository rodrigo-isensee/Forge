"""BRIEF-SEM-PR-PROVA-PENDENTE (v052 E900.892): a folga dos tetos de texto, que o `brief gerar` mostra ao autor antes de ele escrever.
Os tetos vêm das fontes que a recusa lê (test_metricas_texto e test_orcamento_instrucao); aqui, numa árvore temporária."""
import importlib.util
import json
import shutil
import tempfile
import unittest
from pathlib import Path

COBRE = ("bin/forge_tamanho.py", "docs/regras/orcamento.json")

RAIZ = Path(__file__).resolve().parent.parent
METRICAS = "tests/fixtures/metricas-texto.json"
ORCAMENTO = "docs/regras/orcamento.json"
_spec = importlib.util.spec_from_file_location("forge_tamanho_da_folga", RAIZ / "bin" / "forge_tamanho.py")
tamanho = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tamanho)


def do_disco(raiz):
    """O `ler` do módulo na forma do `git show`: (código, bytes)."""
    def ler(nome):
        caminho = Path(raiz) / nome
        return (0, caminho.read_bytes()) if caminho.is_file() else (128, b"")
    return ler


class FolgaDosTetos(unittest.TestCase):
    def setUp(self):
        self.raiz = Path(tempfile.mkdtemp(prefix="forge-folga-")).resolve()
        self.addCleanup(shutil.rmtree, self.raiz, True)
        self.gravar(METRICAS, json.dumps({"skills/a/SKILL.md": {"caracteres": 10}, "agents/x.md": {"caracteres": 20}}))
        self.gravar(ORCAMENTO, json.dumps({"agentes": {"x": {"teto": {"agente_caracteres": 15}},
                                                       "y": {"teto": {"agente_caracteres": 30}}}}))
        self.gravar("skills/a/SKILL.md", "ação")
        self.gravar("agents/x.md", "x" * 5)
        self.gravar("agents/y.md", "y" * 5)

    def gravar(self, rel, texto):
        caminho = self.raiz / rel
        caminho.parent.mkdir(parents=True, exist_ok=True)
        caminho.write_text(texto, encoding="utf-8")

    def tetos(self):
        return tamanho.tetos_dos_textos(do_disco(self.raiz))

    def linhas(self, texto):
        return tamanho.linhas_da_folga(do_disco(self.raiz), texto)

    def test_a_folga_vem_das_duas_fontes_em_caracteres_e_vale_o_teto_mais_apertado(self):
        self.assertEqual(self.tetos(), {"skills/a/SKILL.md": 10, "agents/x.md": 15, "agents/y.md": 30})
        self.assertEqual(self.linhas("skills/a/SKILL.md"), ["- folga do teto (na Base-sha): skills/a/SKILL.md: cabem 6 caracteres"])
        self.gravar(METRICAS, json.dumps({"agents/x.md": {"caracteres": 8}}))
        self.assertEqual(self.tetos()["agents/x.md"], 8, "o mais apertado, venha de que fonte vier")

    def test_arquivo_sem_teto_nao_ganha_linha(self):
        self.gravar("docs/livre.md", "z" * 500)
        self.assertNotIn("docs/livre.md", self.tetos())
        self.assertEqual(self.linhas("mudar docs/livre.md"), [])

    def test_no_limite_cabem_zero(self):
        self.gravar("skills/a/SKILL.md", "a" * 10)
        self.assertEqual(self.linhas("mudar skills/a/SKILL.md"), ["- folga do teto (na Base-sha): skills/a/SKILL.md: cabem 0 caracteres"])

    def test_acima_do_teto_diz_quanto_passou(self):
        self.gravar("skills/a/SKILL.md", "a" * 13)
        self.assertEqual(self.linhas("mudar skills/a/SKILL.md"), ["- folga do teto (na Base-sha): skills/a/SKILL.md: acima do teto em 3 caracteres"])

    def test_arquivo_ilegivel_sai_sem_medida(self):
        (self.raiz / "skills/a/SKILL.md").write_bytes(b"\xff\xfe")
        (self.raiz / "agents/y.md").unlink()
        self.assertEqual(self.linhas("skills/a/SKILL.md e agents/y.md"),
                         ["- folga do teto (na Base-sha): agents/y.md: sem medida (arquivo ilegível)",
                          "- folga do teto (na Base-sha): skills/a/SKILL.md: sem medida (arquivo ilegível)"])

    def test_fonte_ausente_ou_ilegivel_nao_da_teto_e_a_outra_segue(self):
        (self.raiz / METRICAS).unlink()
        self.assertEqual(self.tetos(), {"agents/x.md": 15, "agents/y.md": 30})
        self.gravar(ORCAMENTO, "{")
        self.assertEqual(self.tetos(), {})

    def test_so_o_arquivo_citado_inteiro_ganha_linha(self):
        esperada = ["- folga do teto (na Base-sha): agents/x.md: cabem 10 caracteres"]
        for texto in ("agents/x.md", "o texto de `agents/x.md`.", "(agents/x.md:12), com testes", "em **agents/x.md**."):
            with self.subTest(texto=texto):
                self.assertEqual(self.linhas(texto), esperada)
        for texto in ("", "agents/x.mdx", "copia/agents/x.md", "agents/"):
            with self.subTest(texto=texto):
                self.assertEqual(self.linhas(texto), [])

    def test_no_forge_todo_arquivo_com_teto_da_recusa_tem_folga(self):
        """O formato das fontes de verdade: se um nome mudar lá, a folga não some calada."""
        com_teto = set(json.loads((RAIZ / METRICAS).read_text(encoding="utf-8")))
        com_teto |= {f"agents/{a}.md" for a in json.loads((RAIZ / ORCAMENTO).read_text(encoding="utf-8"))["agentes"]}
        linhas = tamanho.linhas_da_folga(do_disco(RAIZ), " ".join(com_teto))
        self.assertGreaterEqual(len(com_teto), 30)
        self.assertEqual({linha.split(": ")[1] for linha in linhas}, com_teto)
        self.assertEqual([linha for linha in linhas if "sem medida" in linha], [])


if __name__ == "__main__":
    unittest.main()
