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
ENSINO = "use `test -e|-f|-d|-s <caminho>`, um caminho por PQ (R-PROVA)"


class Selo(unittest.TestCase):
    def reprovas(self, linha):
        return [texto for texto, reprova in fc.conferir_pq([linha])[0] if reprova]

    def test_as_quatro_formas_passam(self):
        for comando in ACEITAS + ("test -e /abs/x", "test -e ~/x"):
            with self.subTest(comando):
                self.assertEqual(self.reprovas(f"- PQ-1 (arquivo): `{comando}` · existe"), [])

    def test_outra_forma_reprova_e_ensina_a_certa(self):
        for prova in [f"`{c}`" for c in RECUSADAS] + ["bin/app sem crase"]:
            with self.subTest(prova):
                self.assertEqual(self.reprovas(f"- PQ-1 (arquivo): {prova}"),
                                 [f"forma: PQ-1 (arquivo) que a entrega não sabe conferir; {ENSINO}"])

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
        return fc.prova_do_arquivo(self.proj, self.base, comando)

    def test_o_gerador_so_escreve_forma_aceita(self):
        rc, saida = self.rodar("brief", "gerar", "--pedido", "exemplo", "--destino", "forge:node-backend", "--branch", "melhoria/x",
                               "--etapa", "codigo")
        self.assertEqual(rc, 0, saida)
        comandos = re.findall(r"PQ-N \(arquivo\): `([^`]+)`", saida)
        self.assertGreaterEqual(len(comandos), 1, saida)
        self.assertEqual([c for c in comandos if fc.caminho_da_prova(c) is None], [])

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
        for comando in RECUSADAS + ("",):
            with self.subTest(comando):
                linha, reprova = self.prova(comando)
                self.assertTrue(reprova, linha)
                self.assertIn(ENSINO, linha)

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
