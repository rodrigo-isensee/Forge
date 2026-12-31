"""v051 E2.2: `forge-check arquivar-historico <pedido> --ate 'AAAA-MM-DD HH:MM'` move as linhas fechadas do `## Histórico` para
docs/pedidos/arquivo/<id>-historico-<n>.md (o nome que o `forge_erros` lê com a chave do pedido de origem, E2.1, PR 1404), inteiras e
na ordem, sem perder nem mudar linha; as protegidas pelo hook (`LINHA_PROTEGIDA`) ficam no pedido, que ganha a referência. Sem rede."""
import collections
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from apoio_carregar import carregar  # noqa: E402

COBRE = ("bin/forge-check", "bin/forge_check_provas.py", "bin/forge_erros.py")
RAIZ = Path(__file__).resolve().parent.parent
fc = carregar("forge_check_arquivar_historico", RAIZ / "bin" / "forge-check")
fe = fc.modulo_do_bin("forge_erros")
provas = fc.modulo_do_bin("forge_check_provas")  # onde o comando mora (v052 E900.1473)

SELO = "- 2026-01-01 09:05: brief selado docs/briefs/exemplo-dev-1.md " + "a" * 64
ERRO_VELHO = "- 2026-01-01 09:10: ERRO-JARVIS: forma: brief sem a marca. Prevenção: conferir antes."
ENTREGA = "- 2026-01-01 09:20: entrega conferida " + "b" * 40
DECISAO = '- 2026-01-01 09:30: DECISÃO DO DONO: "A".'
FECHADAS = ["- 2026-01-01 09:00: pedido aberto.", ERRO_VELHO, "- 2026-01-02: E0.9 entregue."]  # a E0.9 já saiu do ## Etapas
ABERTA = "- 2026-01-03 10:00: ERRO-JARVIS: hora: hora inventada. Prevenção: date na mesma chamada."
# A2 do review: as linhas que dão estado a uma etapa ainda listada (`entregue`, `em curso`) ficam, que o `proximo` as lê no pedido.
DA_ETAPA = ["- 2026-01-01 09:50: E1.1 entregue (dev-exemplo): feito.", "- 2026-01-01 09:55: E1.2 iniciada (dev-exemplo)."]
# A1 da segurança: o `LINHA_PROTEGIDA` casa, desde a linha em branco, a data vazia junto com a `DECISÃO DO DONO` seguinte; ficam.
DATA_VAZIA = ["", "- 2026-01-01 09:40:", "DECISÃO DO DONO: sem marca própria."]
HISTORICO = [FECHADAS[0], SELO, FECHADAS[1], ENTREGA, DECISAO, "  continuação sem marca", *DATA_VAZIA, *DA_ETAPA, FECHADAS[2], ABERTA]
FICAM = [SELO, ENTREGA, DECISAO, "  continuação sem marca", *DATA_VAZIA, *DA_ETAPA, ABERTA]
PEDIDO = ("---\nid: exemplo\n---\n# Pedido EXEMPLO\n\n## Etapas\n- E1.1 (dev-exemplo): o recurso X.\n"
          "- E1.2 (dev-exemplo): o recurso Y.\n\n## Histórico\n"
          + "\n".join(HISTORICO) + "\n\n## Depois\n- 2026-01-01 08:00: fora do Histórico.\n")
ATE = "2026-01-02 23:59"


class ArquivarHistorico(unittest.TestCase):
    def setUp(self):
        self.raiz = Path(tempfile.mkdtemp(prefix="forge-arquivar-historico-")).resolve()
        self.addCleanup(shutil.rmtree, self.raiz, True)
        self.pedido = self.raiz / "docs" / "pedidos" / "exemplo.md"
        self.pedido.parent.mkdir(parents=True)
        self.pedido.write_text(PEDIDO, encoding="utf-8")
        self.pasta = self.pedido.parent / "arquivo"

    def arquivar(self, ate=ATE, pedido="exemplo"):
        return fc.cmd_arquivar_historico(self.raiz, pedido, ate)

    def arquivo(self, n=1):
        return (self.pasta / f"exemplo-historico-{n}.md").read_text(encoding="utf-8")

    def historico_do_arquivo(self, n=1):
        return self.arquivo(n).split("## Histórico\n", 1)[1].splitlines()

    def test_move_as_fechadas_e_deixa_protegidas_posteriores_e_referencia(self):
        linhas, rc = self.arquivar()
        self.assertEqual(rc, 0, linhas)
        self.assertEqual(self.historico_do_arquivo(), FECHADAS)
        texto = self.pedido.read_text(encoding="utf-8")
        referencia = "Arquivo: docs/pedidos/arquivo/exemplo-historico-1.md (3 linhas do Histórico até 2026-01-02 23:59)."
        self.assertIn("## Histórico\n" + referencia + "\n" + "\n".join(FICAM), texto)
        self.assertIn("- 2026-01-01 08:00: fora do Histórico.", texto)  # só a seção do Histórico muda
        self.assertIn("arquivo/exemplo-historico-1.md", linhas[0])

    def test_nenhuma_linha_some_nem_muda(self):
        self.arquivar()
        depois = self.pedido.read_text(encoding="utf-8").split("\n")
        depois.remove(next(l for l in depois if l.startswith("Arquivo: ")))
        self.assertEqual(collections.Counter(PEDIDO.split("\n")), collections.Counter(depois + self.historico_do_arquivo()))

    def test_protegidas_pelo_hook_seguem_no_pedido(self):
        self.arquivar("2026-12-31 23:59")
        self.assertEqual(provas.linha_protegida_do_hook().findall(PEDIDO), provas.linha_protegida_do_hook().findall(self.pedido.read_text("utf-8")))
        self.assertEqual(self.historico_do_arquivo(), [*FECHADAS, ABERTA])

    def test_estado_das_etapas_listadas_nao_muda(self):  # A2 do review (S1): `entregue` e `em curso` seguem lidos no pedido
        def estados():
            texto = self.pedido.read_text(encoding="utf-8")
            historico = fc.secoes_por(texto, fc.CABECALHO_PEDIDO).get("Histórico", [])
            return [(e, estado) for e, _, _, estado in fc.etapas_do_proximo(texto, historico)]
        antes = estados()
        self.assertEqual(antes, [("E1.1", "entregue"), ("E1.2", "em curso")])
        self.assertEqual(self.arquivar("2026-12-31 23:59")[1], 0)
        self.assertEqual(estados(), antes)
        self.assertNotIn("E1.1 entregue", self.arquivo())

    def test_falha_ao_gravar_o_arquivo_deixa_o_pedido_igual(self):  # A2 da segurança: o arquivo é gravado e sincronizado antes
        with mock.patch.object(fc.os, "fsync", side_effect=OSError("disco")) as fsync:
            linhas, rc = self.arquivar()
        fsync.assert_called()
        self.assertEqual(rc, 2, linhas)
        self.assertEqual(self.pedido.read_bytes(), PEDIDO.encode())

    def test_erros_lidos_sao_os_mesmos_com_a_chave_do_pedido(self):
        antes, _ = fe.erros_dos_pedidos(self.raiz)
        self.arquivar()
        depois = fe.erros_dos_pedidos(self.raiz)[0]  # o E2.1 já lê docs/pedidos/arquivo com a chave do pedido de origem
        self.assertEqual(len(antes), 2)
        self.assertEqual(sorted(e["chave"] for e in antes), sorted(e["chave"] for e in depois))

    def test_segunda_vez_abre_o_arquivo_seguinte(self):
        self.arquivar()
        primeiro = self.arquivo()
        linhas, rc = self.arquivar("2026-01-03 10:00")
        self.assertEqual(rc, 0, linhas)
        self.assertEqual(self.arquivo(), primeiro)
        self.assertEqual(self.historico_do_arquivo(2), [ABERTA])
        self.assertEqual(self.pedido.read_text(encoding="utf-8").count("Arquivo: docs/pedidos/arquivo/exemplo-historico-"), 2)

    def test_sem_linha_fechada_nada_muda(self):
        linhas, rc = self.arquivar("2025-12-31 23:59")
        self.assertEqual(rc, 1, linhas)
        self.assertEqual(self.pedido.read_text(encoding="utf-8"), PEDIDO)
        self.assertFalse(self.pasta.exists())

    def test_sem_historico_nada_muda(self):
        self.pedido.write_text(PEDIDO.replace("## Histórico", "## Outra"), encoding="utf-8")
        self.assertEqual(self.arquivar()[1], 1)
        self.assertFalse(self.pasta.exists())

    def test_arquivo_acima_do_teto_da_leitura_recusa_e_nada_muda(self):
        with mock.patch.object(fe, "TETO", 100):
            linhas, rc = self.arquivar()
        self.assertEqual(rc, 2, linhas)
        self.assertIn("teto", linhas[0])
        self.assertEqual(self.pedido.read_text(encoding="utf-8"), PEDIDO)
        self.assertFalse((self.pasta / "exemplo-historico-1.md").exists())

    def test_pasta_do_arquivo_que_e_link_recusa(self):
        fora = self.raiz / "fora"
        fora.mkdir()
        self.pasta.symlink_to(fora)
        self.assertEqual(self.arquivar()[1], 2)
        self.assertEqual(self.pedido.read_text(encoding="utf-8"), PEDIDO)
        self.assertEqual(list(fora.iterdir()), [])

    def test_ate_fora_da_forma_recusa(self):
        for ate in ("2026-01-02", "amanhã", "2026-01-02 23:59x", ""):
            with self.subTest(ate=ate):
                self.assertEqual(self.arquivar(ate)[1], 2)
        self.assertEqual(self.pedido.read_text(encoding="utf-8"), PEDIDO)

    def test_pedido_por_caminho_ou_ausente_recusa(self):
        for pedido in ("../exemplo", "docs/pedidos/exemplo.md", "outro"):
            with self.subTest(pedido=pedido):
                self.assertEqual(self.arquivar(pedido=pedido)[1], 2)

    def test_pedido_que_e_link_recusa(self):
        real = self.raiz / "docs" / "pedidos" / "real.md"
        real.write_text(PEDIDO, encoding="utf-8")
        self.pedido.unlink()
        self.pedido.symlink_to(real)
        self.assertEqual(self.arquivar()[1], 2)
        self.assertEqual(real.read_text(encoding="utf-8"), PEDIDO)

    def test_hook_ilegivel_recusa(self):
        with mock.patch.object(provas, "linha_protegida_do_hook", return_value=None):
            self.assertEqual(self.arquivar()[1], 2)
        self.assertEqual(self.pedido.read_text(encoding="utf-8"), PEDIDO)

    def test_hook_que_nao_carrega_da_none_e_nada_muda(self):
        caminhos = list(sys.path)
        with mock.patch.dict(sys.modules, {"conformidade": None}):  # o import do hook falha
            self.assertIsNone(provas.linha_protegida_do_hook())
            self.assertEqual(self.arquivar()[1], 2)
        self.assertEqual(sys.path, caminhos)
        self.assertEqual(self.pedido.read_text(encoding="utf-8"), PEDIDO)

    def test_pela_linha_de_comando(self):
        env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(self.raiz), "LANG": "C.UTF-8"}
        r = subprocess.run([sys.executable, "-I", str(RAIZ / "bin" / "forge-check"), "--raiz", str(self.raiz), "arquivar-historico",
                            "exemplo", "--ate", ATE], capture_output=True, text=True, env=env, cwd=self.raiz, timeout=120)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.historico_do_arquivo(), FECHADAS)


if __name__ == "__main__":
    unittest.main()
