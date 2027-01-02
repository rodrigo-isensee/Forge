"""K14 (v052 E900.2065): o `anotar --tipo decisao` acha os briefs em voo pelo `id:` do pedido, também quando o arquivo do pedido tem
outro nome. Na dúvida (id ausente, inválido ou de mais de um pedido), a busca segue pelo argumento. Sem rede."""
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from apoio_carregar import carregar  # noqa: E402

fc = carregar("forge_check_brief_pelo_id", Path(__file__).resolve().parent.parent / "bin" / "forge-check")

CORPO = "# Pedido\n\n## Decisões do usuário (registro literal)\n\n## Histórico\n- 2026-01-01 09:00: pedido aberto.\n"
BRIEF = "Agente destino: forge:review\nPedido: {}\n\n## Decisões e restrições\n- nenhuma\n\n## Relatório\nX.\n"


def com_id(id_):
    return f"---\ntipo: pedido\nid: {id_}\n---\n{CORPO}"


class BriefPeloId(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="forge-brief-pelo-id-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        raizes = fc.RAIZES_DE_BRIEF
        fc.RAIZES_DE_BRIEF = ()  # nunca lê nem grava nos pedidos de verdade da máquina
        self.addCleanup(setattr, fc, "RAIZES_DE_BRIEF", raizes)
        for pasta in ("pedidos", "briefs"):
            (self.tmp / "docs" / pasta).mkdir(parents=True)

    def pedido(self, nome, texto):
        (self.tmp / "docs" / "pedidos" / f"{nome}.md").write_text(texto, encoding="utf-8")

    def brief(self, nome, pedido):
        arq = self.tmp / "docs" / "briefs" / f"{nome}.md"
        arq.write_text(BRIEF.format(pedido), encoding="utf-8")
        arq.chmod(0o444)

    def anotar(self, pedido, propagar=False):
        linhas, rc = fc.cmd_anotar(self.tmp, pedido, "decisao", "B", propagar=propagar, confere="mede")
        self.assertEqual(rc, 0, linhas)
        return linhas[1:]

    def em_voo(self, pedido):
        return [linha.removeprefix("decisao: em voo ") for linha in self.anotar(pedido)]

    def test_arquivo_com_nome_diferente_do_id_acha_o_brief(self):
        self.pedido("v9-local", com_id("v9"))
        self.brief("v9-review-1", "v9")
        self.brief("v90-review-1", "v90")  # o id é o começo de outro
        self.brief("v9-b-review-1", "v9-b")
        self.assertEqual(self.em_voo("v9-local"), ["v9-review-1.md"])

    def test_propagar_grava_o_seguinte_com_o_id(self):
        self.pedido("v9-local", com_id("v9"))
        self.brief("v9-review-1", "v9")
        linhas = self.anotar("v9-local", propagar=True)
        self.assertEqual([linha.split()[2] for linha in linhas], ["docs/briefs/v9-review-2.md"])
        self.assertIn("DECISÃO DO DONO", (self.tmp / "docs" / "briefs" / "v9-review-2.md").read_text(encoding="utf-8"))

    def test_argumento_igual_ao_id_segue_como_antes(self):
        self.pedido("v9", com_id("v9"))
        self.pedido("v90", com_id("v90"))
        self.brief("v9-review-1", "v9")
        self.brief("v90-review-1", "v90")
        self.assertEqual(self.em_voo("v9"), ["v9-review-1.md"])
        self.assertEqual(self.em_voo("v90"), ["v90-review-1.md"])

    def test_id_de_mais_de_um_pedido_segue_pelo_argumento(self):
        outros = {"mesmo id": ("v9-outro", com_id("v9")), "sem id, com o nome do arquivo": ("v9", CORPO),
                  "nome do arquivo igual, com outro id": ("v9", com_id("v8")),
                  "cabeçalho sem fechar": ("v9-outro", f"---\nid: v9\n{CORPO}")}
        self.brief("v9-review-1", "v9")
        self.brief("v9-local-review-1", "v9-local")
        for caso, (nome, texto) in outros.items():
            with self.subTest(caso=caso):
                self.pedido("v9-local", com_id("v9"))
                self.pedido(nome, texto)
                self.assertEqual(self.em_voo("v9-local"), ["v9-local-review-1.md"])
                (self.tmp / "docs" / "pedidos" / f"{nome}.md").unlink()

    def test_id_ausente_ou_invalido_segue_pelo_argumento(self):
        self.brief("v9-review-1", "v9")
        self.brief("v9-local-review-1", "v9-local")
        casos = {"sem cabeçalho": CORPO, "sem id": f"---\ntipo: pedido\n---\n{CORPO}", "id vazio": com_id(""),
                 "id só no texto": f"---\ntipo: pedido\n---\n{CORPO}\nid: v9\n", "cabeçalho sem fechar": f"---\nid: v9\n{CORPO}",
                 "id no texto entre réguas": f"---\ntipo: pedido\n---\n{CORPO}\n---\nid: v9\n---\n",
                 "dois ids": com_id("v9\nid: v8"), "dois ids, o primeiro vazio": com_id("\nid: v9"), "com barra": com_id("x/v9"), "sobe de pasta": com_id("../briefs/v9"),
                 "absoluto": com_id("/v9"), "curinga": com_id("v*")}
        for caso, texto in casos.items():
            with self.subTest(caso=caso):
                self.pedido("v9-local", texto)
                self.assertEqual(self.em_voo("v9-local"), ["v9-local-review-1.md"])

    def test_id_vazio_antes_do_id_de_outro_pedido_segue_pelo_argumento(self):
        self.pedido("v9-local", com_id("\nid: v9"))
        self.brief("v9-review-1", "v9")
        self.brief("v9-local-review-1", "v9-local")
        for caso, texto in {"outro sem id": CORPO, "outro com id": com_id("v9")}.items():
            with self.subTest(caso=caso):
                self.pedido("v9", texto)  # com o arquivo do outro na pasta, só o cabeçalho segura a dúvida
                self.assertEqual(self.em_voo("v9-local"), ["v9-local-review-1.md"])

    def test_pedido_que_nao_se_le_segue_pelo_argumento(self):
        self.pedido("v9-local", com_id("v9"))
        self.brief("v9-review-1", "v9")
        self.brief("v9-local-review-1", "v9-local")
        (self.tmp / "docs" / "pedidos" / "quebrado.md").symlink_to(self.tmp / "ausente.md")
        self.assertEqual(self.em_voo("v9-local"), ["v9-local-review-1.md"])

    def test_ponto_no_id_e_literal(self):
        self.pedido("local", com_id("v9.1"))
        self.brief("v9.1-review-1", "v9.1")
        self.brief("v9x1-review-1", "v9x1")
        self.assertEqual(self.em_voo("local"), ["v9.1-review-1.md"])
        for id_ in (".", ".."):
            with self.subTest(id=id_):
                self.pedido("local", com_id(id_))
                self.assertEqual(self.em_voo("local"), [])


if __name__ == "__main__":
    unittest.main()
