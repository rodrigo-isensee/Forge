"""v049 E1.1561 (PR-A do BRIEF-GERAR-LENTO, passo 2): o cache do `brief gerar` só dentro do processo (N1) e a conferência de
frescor antes de gravar, em `bin/forge_check_brief_cache.py`, ainda sem chamador. Cada guarda tem o teste do ramo de falha aqui
(mutantes em `tests/mutantes/v049-brief-cache-modulo.json`)."""
import os
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "bin"))
import forge_check_brief_cache as cache  # noqa: E402


class Pasta(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(os.path.realpath(tmp.name))


class Contexto(unittest.TestCase):
    def test_calcula_uma_vez_por_chave(self):
        ctx, contas = cache.Contexto(), []
        calcular = lambda: contas.append(1) or len(contas)  # noqa: E731
        self.assertEqual((ctx.obter("a", calcular), ctx.obter("a", calcular), ctx.obter("b", calcular)), (1, 1, 2))
        self.assertEqual(len(contas), 2)

    def test_descartar_recalcula(self):
        ctx, contas = cache.Contexto(), []
        calcular = lambda: contas.append(1) or len(contas)  # noqa: E731
        ctx.obter("a", calcular)
        ctx.descartar()
        self.assertEqual(ctx.obter("a", calcular), 2)

    def test_dois_contextos_nao_dividem_o_memo(self):  # T5: nada fica no módulo entre chamadas
        cache.Contexto().obter("a", lambda: "velho")
        self.assertEqual(cache.Contexto().obter("a", lambda: "novo"), "novo")


class ChaveDoPedido(Pasta):
    def test_mesmo_conteudo_em_raizes_diferentes_nao_colide(self):  # T8
        a, b = self.dir / "a" / "v1.md", self.dir / "b" / "v1.md"
        for p in (a, b):
            p.parent.mkdir()
            p.write_bytes(b"# pedido\n")
        self.assertNotEqual(cache.chave_do_pedido(a, b"# pedido\n"), cache.chave_do_pedido(b, b"# pedido\n"))

    def test_link_para_o_mesmo_pedido_da_a_mesma_chave(self):
        real, link = self.dir / "v1.md", self.dir / "atalho.md"
        real.write_bytes(b"x")
        link.symlink_to(real)
        self.assertEqual(cache.chave_do_pedido(link, b"x"), cache.chave_do_pedido(real, b"x"))
        self.assertEqual(cache.chave_do_pedido(link, b"x")[0], str(real))

    def test_bytes_diferentes_dao_chaves_diferentes(self):
        p = self.dir / "v1.md"
        self.assertNotEqual(cache.chave_do_pedido(p, b"x"), cache.chave_do_pedido(p, b"y"))


class BriefsDasRaizes(Pasta):
    def raiz(self, nome, *briefs):
        pasta = self.dir / nome / "docs" / "briefs"
        pasta.mkdir(parents=True)
        for b in briefs:
            (pasta / b).write_text("x", encoding="utf-8")
        return self.dir / nome

    def test_lista_os_briefs_de_cada_raiz_na_ordem_das_raizes(self):
        r1, r2 = self.raiz("r1", "b.md", "a.md"), self.raiz("r2", "0.md")
        self.assertEqual(cache.briefs_das_raizes([r2, r1]),
                         [r2 / "docs/briefs/0.md", r1 / "docs/briefs/a.md", r1 / "docs/briefs/b.md"])

    def test_nome_fora_da_forma_fica_de_fora(self):
        r = self.raiz("r", "ok.md", "com espaço.md", ".oculto.md", "sem-extensao")
        self.assertEqual(cache.briefs_das_raizes([r]), [r / "docs/briefs/ok.md"])

    def test_pasta_briefs_que_e_link_fica_de_fora(self):
        fora = self.raiz("fora", "a.md")
        r = self.dir / "r"
        (r / "docs").mkdir(parents=True)
        (r / "docs" / "briefs").symlink_to(fora / "docs" / "briefs")
        self.assertEqual(cache.briefs_das_raizes([r]), [])

    def test_pasta_docs_que_e_link_fica_de_fora(self):
        fora = self.raiz("fora", "a.md")
        r = self.dir / "r"
        r.mkdir()
        (r / "docs").symlink_to(fora / "docs")
        self.assertEqual(cache.briefs_das_raizes([r]), [])

    def test_brief_que_e_link_ou_pasta_fica_de_fora(self):
        fora = self.raiz("fora", "a.md")
        r = self.raiz("r", "ok.md")
        (r / "docs/briefs/link.md").symlink_to(fora / "docs/briefs/a.md")
        (r / "docs/briefs/pasta.md").mkdir()
        self.assertEqual(cache.briefs_das_raizes([r]), [r / "docs/briefs/ok.md"])

    def test_raiz_sem_briefs_nao_quebra(self):
        r = self.raiz("r", "ok.md")
        self.assertEqual(cache.briefs_das_raizes([self.dir / "vazia", r]), [r / "docs/briefs/ok.md"])

    def test_um_scandir_por_raiz(self):
        raizes = [self.raiz(n, "a.md", "b.md") for n in ("r1", "r2", "r3")]
        with unittest.mock.patch.object(cache.os, "scandir", wraps=os.scandir) as scandir:
            cache.briefs_das_raizes(raizes)
        self.assertEqual(scandir.call_count, 3)


CONFERIDA = "- 2026-12-11 10:00: entrega conferida " + "a" * 40
SELO = "- 2026-12-11 09:00: brief selado docs/briefs/x.md " + "b" * 64
eh_conferida = lambda linha: "entrega conferida" in linha  # noqa: E731


class Frescor(unittest.TestCase):
    def conferidas(self, resultado):
        chamadas = []

        def calcular(historico):
            chamadas.append(list(historico))
            return resultado
        return calcular, chamadas

    def test_linhas_novas_com_o_comeco_igual(self):
        self.assertEqual(cache.linhas_novas(["a", "b"], ["a", "b", "c"]), ["c"])
        self.assertEqual(cache.linhas_novas(["a"], ["a"]), [])

    def test_comeco_diferente_da_none(self):  # arquivamento (PR 1405) ou edição à mão
        self.assertIsNone(cache.linhas_novas(["a", "b"], ["b", "c"]))
        self.assertIsNone(cache.linhas_novas(["a", "b"], ["a"]))

    def test_sem_linha_que_confere_nao_recalcula(self):
        calcular, chamadas = self.conferidas({"E1.1"})
        self.assertEqual(cache.conferidas_desde(["E1.1"], [SELO], [SELO, SELO], calcular, eh_conferida), frozenset())
        self.assertEqual(chamadas, [])

    def test_conferida_nova_de_etapa_do_lote_recusa(self):  # T6
        calcular, chamadas = self.conferidas({"E1.1", "E1.9"})
        self.assertEqual(cache.conferidas_desde(["E1.1", "E1.2"], [SELO], [SELO, CONFERIDA], calcular, eh_conferida),
                         frozenset({"E1.1"}))
        self.assertEqual(chamadas, [[SELO, CONFERIDA]])

    def test_conferida_nova_de_etapa_fora_do_lote_grava(self):
        calcular, _ = self.conferidas({"E1.9"})
        self.assertEqual(cache.conferidas_desde(["E1.1"], [SELO], [SELO, CONFERIDA], calcular, eh_conferida), frozenset())

    def test_comeco_diferente_recalcula_tudo(self):  # T7: sem linha nova que confere, mas o Histórico foi arquivado
        calcular, chamadas = self.conferidas({"E1.1"})
        self.assertEqual(cache.conferidas_desde(["E1.1"], [SELO, "- velha"], [SELO], calcular, eh_conferida),
                         frozenset({"E1.1"}))
        self.assertEqual(chamadas, [[SELO]])


if __name__ == "__main__":
    unittest.main()
