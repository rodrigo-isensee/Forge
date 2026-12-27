"""PROVA-ARQUIVO-FORMA-SEM-CONFERIR (v049 E1.4058): a prova `arquivo` fora de `test -e|-f|-d|-s <caminho>` reprova no selo e na entrega.

Antes, a entrega dizia "não conferido" e cumpria. O brief antigo, já selado com a forma recusada, sai corrigindo a linha e selando de novo."""
import hashlib
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_selo_e_entrega as se  # noqa: E402

fc = se.fc
ACEITAS = ("test -e bin/app", "test -f ./bin/app", "test -d bin", "test -s bin/app", "test -e 'bin/app'")
RECUSADAS = ("test -x bin/app", "test bin/app", "test -e bin/app KANBAN.md", "test -e bin/app, KANBAN.md", "ls -e bin/app", "bin/app",
             "test -e", "test -e ''", "test -e 'bin/app")
SEMPRE_EXISTEM = ("./", "././", ".", "bin/..", "/", "//", "/./", "~", "~/", "~/.", str(Path.home()))
DOIS_COMANDOS = ("`test -e bin/app` e `test -e bin/nada`", "`test -e bin/app` e test -f bin/nada", "`test -e bin/app` e `test ! -e bin/nada`")
ENSINO = "use `test -e|-f|-d|-s <caminho>`, um caminho por PQ (R-PROVA)"
ENSINO_DO_COMECO = "fora do começo da linha; escreva uma prova por linha, começando por `- PQ-n (<tipo>):` (R-PROVA)"
PROVA = "PQ-2 (arquivo): `test -e bin/nada`"
FORA_DO_COMECO = [f"{marcador}{PROVA}" for marcador in ("1. ", "2) ", "+ ", "- [ ] ", "- [x] ", "> ", "> - ", "| ", "### ", "- `", "• ", "Ver ", "- a prova ")]


class Selo(unittest.TestCase):
    def reprovas(self, linha):
        return [texto for texto, reprova in fc.conferir_pq([linha])[0] if reprova]

    def test_as_quatro_formas_passam(self):
        for comando in ACEITAS + ("test -e /abs/x", "test -e ~/x"):
            with self.subTest(comando):
                self.assertEqual(self.reprovas(f"- PQ-1 (arquivo): `{comando}` · existe"), [])

    def test_outra_forma_reprova_e_ensina_a_certa(self):
        for prova in [f"`{c}`" for c in RECUSADAS] + ["bin/app sem crase"] + [f"`test -e {c}`" for c in SEMPRE_EXISTEM] + list(DOIS_COMANDOS):
            with self.subTest(prova):
                self.assertEqual(self.reprovas(f"- PQ-1 (arquivo): {prova}"),
                                 [f"forma: PQ-1 (arquivo) que a entrega não sabe conferir; {ENSINO}"])

    def test_prova_tipada_fora_do_comeco_reprova_e_ensina_a_forma(self):
        for linha in FORA_DO_COMECO + ["1. **PQ-2** (arquivo): x", "__PQ-2 (arquivo)__: x", "Ver PQ-1 e PQ-2 (arquivo): x", "1. PQ-2 ( Arquivo , do autor): x"]:
            with self.subTest(linha):
                self.assertEqual(self.reprovas(linha), [f"forma: PQ-2 (arquivo) {ENSINO_DO_COMECO}", "forma: sem PQ"])
        for tipo in fc.TIPOS_PROVA:
            with self.subTest(tipo):
                self.assertEqual(self.reprovas(f"1. PQ-2 ({tipo}): x")[0], f"forma: PQ-2 ({tipo}) {ENSINO_DO_COMECO}")

    def test_segunda_prova_na_mesma_linha_reprova(self):
        self.assertEqual(self.reprovas(f"- PQ-1 (arquivo): `test -e bin/app` · {PROVA.replace('test -e ', '')}"),
                         [f"forma: PQ-2 (arquivo) {ENSINO_DO_COMECO}"])

    def test_a_prova_no_comeco_e_a_mencao_sem_tipo_passam(self):
        boa = "PQ-1 (arquivo): `test -e bin/app`"
        for linhas in ([f"- {boa}"], [boa], [f"  * **{boa}"], [f"- {boa} · depois da PQ-2"], [f"- {boa}", "- a PQ-3 (do brief anterior) e a PQ-4 ficam com o QA"]):
            with self.subTest(linhas):
                self.assertEqual([t for t, reprova in fc.conferir_pq(linhas)[0] if reprova], [])

    def test_texto_depois_da_prova_nao_e_segundo_comando(self):
        for resto in ("`test -e bin/app` · com `commit:` e veredito", "`test -e bin/app` · o pytest -q e o unit-test -v ficam no CI"):
            with self.subTest(resto):
                self.assertEqual(self.reprovas(f"- PQ-1 (arquivo): {resto}"), [])

    def test_a_forma_so_e_cobrada_da_prova_de_arquivo(self):
        for linha in ("- PQ-1 (cmd): `git rev-parse HEAD` · espera: rc=0", "- PQ-1 (push): `git ls-remote origin refs/heads/x` igual ao head local"):
            with self.subTest(linha):
                self.assertEqual(self.reprovas(linha), [])


class SeloEEntrega(se.Repositorio):
    BOA = "- PQ-2 (arquivo): `test -e bin/app` · existe"

    def brief_com(self, comando):
        arq = self.brief()
        texto = arq.read_text(encoding="utf-8")
        self.assertIn(self.BOA, texto)
        arq.write_text(texto.replace(self.BOA, f"- PQ-2 (arquivo): `{comando}` · existe"), encoding="utf-8")
        return arq

    def conferir(self):
        return self.rodar("entrega", "--pedido", "exemplo", "--branch", "melhoria/x", "--etapa", "codigo")

    def prova(self, comando):
        return fc.prova_do_arquivo(self.proj, self.base, f": `{comando}` · existe")

    def test_o_gerador_so_escreve_forma_aceita(self):
        rc, saida = self.rodar("brief", "gerar", "--pedido", "exemplo", "--destino", "forge:node-backend", "--branch", "melhoria/x",
                               "--etapa", "codigo")
        self.assertEqual(rc, 0, saida)
        comandos = re.findall(r"PQ-N \(arquivo\): `([^`]+)`", saida)
        self.assertGreaterEqual(len(comandos), 1, saida)
        self.assertEqual([c for c in comandos if fc.caminho_da_prova(f"`{c}`") is None], [])

    def test_o_selo_recusa_a_forma_e_nao_grava(self):
        self.brief_com("test -x bin/app")
        rc, saida = self.selar()
        self.assertEqual(rc, 1, saida)
        self.assertIn(ENSINO, saida)
        self.assertIn("resultado: reprovado (sem selo)", saida)
        self.assertEqual(self.pedido(), se.PEDIDO)

    def test_a_entrega_confere_as_formas_aceitas(self):
        for comando in ACEITAS:
            with self.subTest(comando):
                self.assertEqual(self.prova(comando), ("ok", False))
        self.assertEqual(self.prova(f"test -f {self.proj}/bin/app"), ("ok", False))
        self.assertEqual(self.prova("test -e bin/nada"), ('"bin/nada" não existe', True))

    def test_a_entrega_reprova_as_outras_formas(self):
        for comando in RECUSADAS + ("",) + tuple(f"test -e {c}" for c in SEMPRE_EXISTEM):
            with self.subTest(comando):
                linha, reprova = self.prova(comando)
                self.assertTrue(reprova, linha)
                self.assertIn(ENSINO, linha)
        for resto in DOIS_COMANDOS:
            with self.subTest(resto):
                linha, reprova = fc.prova_do_arquivo(self.proj, self.base, resto)
                self.assertTrue(reprova, linha)
                self.assertIn(ENSINO, linha)

    def provas(self, linha):
        return fc.conferir_provas(self.proj, f"## Pronto quando\n{linha}\n", "melhoria/x", self.base, None)

    def test_a_entrega_le_a_prova_com_qualquer_marcador(self):
        """Como na develop: a linha que o selo recusa hoje, num brief já selado, segue conferida."""
        for linha in (self.BOA.replace("bin/app", "bin/nada"),) + tuple(FORA_DO_COMECO):
            with self.subTest(linha):
                self.assertEqual([p for p in self.provas(linha) if p[1]], [('prova: PQ-2 (arquivo): "bin/nada" não existe', True)])

    def test_sonda_s1_da_seguranca(self):
        """brief com uma prova válida e outra, de arquivo ausente, em linha fora do formato (entrada literal no relatório)"""
        for linha in FORA_DO_COMECO:
            with self.subTest(linha):
                arq = self.brief(pq_extra=linha.replace("PQ-2", "PQ-4") + "\n")
                rc, saida = self.selar()
                self.assertEqual(rc, 1, saida)
                self.assertIn(f"forma: PQ-4 (arquivo) {ENSINO_DO_COMECO}", saida)
                self.assertEqual(self.pedido(), se.PEDIDO)
                arq.unlink()

    def test_brief_ja_selado_com_a_prova_fora_do_comeco_nao_cumpre(self):
        arq = self.brief(pq_extra="1. PQ-4 (arquivo): `test -e bin/nada` · existe\n")
        selo = f"- 2026-01-01 10:00: brief selado docs/briefs/{arq.name} {hashlib.sha256(arq.read_bytes()).hexdigest()}\n"
        self.gravar("docs/pedidos/exemplo.md", se.PEDIDO + selo)
        self.entregar()
        self.enviar()
        rc, saida = self.conferir()
        self.assertEqual(rc, 1, saida)
        self.assertIn('prova: PQ-4 (arquivo): "bin/nada" não existe', saida)
        self.assertEqual(fc.entregas_conferidas(self.pedido()), [])

    def test_brief_antigo_ja_selado_reprova_e_sai_ao_corrigir_e_selar_de_novo(self):
        arq = self.brief_com("test -x bin/app")
        selo = f"- 2026-01-01 10:00: brief selado docs/briefs/{arq.name} {hashlib.sha256(arq.read_bytes()).hexdigest()}\n"
        self.gravar("docs/pedidos/exemplo.md", se.PEDIDO + selo)  # o selo de antes desta regra
        head = self.entregar()
        self.enviar()
        rc, saida = self.conferir()
        self.assertEqual(rc, 1, saida)
        self.assertIn(f"prova: PQ-2 (arquivo): forma que a ferramenta não sabe conferir; {ENSINO}", saida)
        self.assertIn("rode `forge-check brief selar` de novo", saida)
        self.assertEqual(fc.entregas_conferidas(self.pedido()), [])
        arq.write_text(arq.read_text(encoding="utf-8").replace("test -x bin/app", "test -e bin/app"), encoding="utf-8")
        rc, saida = self.selar(arq)
        self.assertEqual(rc, 0, saida)
        rc, saida = self.conferir()
        self.assertEqual(rc, 0, saida)
        self.assertEqual(fc.entregas_conferidas(self.pedido()), [head])


if __name__ == "__main__":
    unittest.main()
