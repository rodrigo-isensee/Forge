"""v049 E1.3650: o teto de leitura do pedido (DECISÃO DO DONO 21/12 08:36, 2 MB até 10/01/2027) vale também nos leitores do
`bin/forge-check`, pela função do `bin/forge_erros.py`. Os ataques: data vencida, fuso, 2 MB mais 1 byte e o que não é pedido. Sem rede."""
import datetime
import importlib.util
import subprocess
import sys
import tempfile
import unittest
from importlib.machinery import SourceFileLoader
from pathlib import Path
from unittest import mock

RAIZ = Path(__file__).resolve().parent.parent
CARREGADOR = SourceFileLoader("forge_check_teto_do_registro", str(RAIZ / "bin" / "forge-check"))
fc = importlib.util.module_from_spec(importlib.util.spec_from_loader(CARREGADOR.name, CARREGADOR))
CARREGADOR.exec_module(fc)
fe = fc.modulo_do_bin("forge_erros")

DECISAO = 'DECISÃO DO DONO (2026-01-05): "x".\n'
DOIS_MB, HOJE = 2_000_000, 1024 * 1024  # literais de propósito: o teste não lê o número do código que confere
NO_PRAZO, VENCIDO = datetime.date(2027, 1, 10), datetime.date(2027, 1, 11)


class TetoDoRegistro(unittest.TestCase):
    def setUp(self):
        self.raiz = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.enterContext(mock.patch.object(fc, "RAIZES_DE_BRIEF", ()))
        self.enterContext(mock.patch.object(fc, "raiz_principal", lambda raiz: Path(raiz)))
        self.no_dia(NO_PRAZO)

    def no_dia(self, data):
        self.enterContext(mock.patch.object(fe, "hoje", lambda: data))

    def gravar(self, rel, tamanho):
        arq = self.raiz / rel
        arq.parent.mkdir(parents=True, exist_ok=True)
        arq.write_bytes(DECISAO.encode().ljust(tamanho, b"a"))
        return arq

    def motivo(self, rel="docs/pedidos/v049.md", **k):
        return fc.ler_registro(self.raiz, rel, **k)[1]

    def citada(self, rel):
        return fc.linhas_da_fonte(self.raiz, f"{rel}:1")[0] is not None

    def test_pedido_de_2_mb_e_lido_ate_o_ultimo_dia_e_mais_1_byte_nao(self):
        for tamanho, motivo in ((DOIS_MB, None), (DOIS_MB + 1, "grande")):
            self.gravar("docs/pedidos/v049.md", tamanho)
            self.assertEqual((self.motivo(), self.citada("docs/pedidos/v049.md")), (motivo, motivo is None), tamanho)

    def test_vencido_o_prazo_volta_sozinho_ao_teto_de_hoje(self):
        self.no_dia(VENCIDO)
        for tamanho, motivo in ((HOJE, None), (HOJE + 1, "grande")):
            self.gravar("docs/pedidos/v049.md", tamanho)
            self.assertEqual((self.motivo(), self.citada("docs/pedidos/v049.md")), (motivo, motivo is None), tamanho)

    def test_historico_arquivado_e_citado_com_o_teto_do_pedido(self):
        self.gravar("docs/pedidos/arquivo/v049.md", DOIS_MB)
        self.assertTrue(self.citada("docs/pedidos/arquivo/v049.md"))

    def test_o_que_nao_e_pedido_fica_no_teto_de_hoje(self):
        for rel in ("docs/pedidos/_modelo.md", "docs/pedidos/v049/fala-20261221-083600-01.md", "docs/arquitetura/desenho.md",
                    "docs/arquitetura/docs/pedidos/v049.md"):
            for tamanho, motivo in ((HOJE, None), (HOJE + 1, "grande")):
                with self.subTest(rel=rel, tamanho=tamanho):
                    self.gravar(rel, tamanho)
                    self.assertEqual((self.motivo(rel, pastas=("docs",)), self.citada(rel)), (motivo, motivo is None))

    def test_link_com_nome_de_pedido_para_outra_pasta_nao_amplia(self):
        alvo = self.gravar("docs/pedidos/v049/fala-20261221-083600-01.md", HOJE + 1)
        (self.raiz / "docs/pedidos/v049.md").symlink_to(alvo)
        self.assertEqual((self.motivo(), self.citada("docs/pedidos/v049.md")), ("grande", False))

    def test_retomada_nao_e_pedido(self):
        self.gravar("docs/pedidos/retomada.md", HOJE + 1)
        self.assertIn("grande demais", fc.avisos_da_retomada(self.raiz, "docs/pedidos/retomada.md", "v049", "")[0])

    def avisos(self, pedido_txt):
        return [a for a, reprova in fc.decisoes_cobradas(self.raiz, self.raiz / "docs/pedidos/p.md", pedido_txt)["avisos"] if reprova]

    def test_a_recusa_diz_o_teto_do_dia(self):
        self.gravar("docs/pedidos/r.md", DOIS_MB + 1)
        for data, teto in ((NO_PRAZO, DOIS_MB), (VENCIDO, HOJE)):
            self.no_dia(data)
            for texto in ("DECISÃO DO DONO (2026-01-06): ver docs/pedidos/r.md\n", "---\nid: p\n---\nDepende de: r\n"):
                with self.subTest(data=data, texto=texto):
                    self.assertEqual(self.avisos(texto), [f'decisões: registro grande demais "docs/pedidos/r.md" (mais de {teto} bytes)'])

    def test_fuso_e_variavel_de_ambiente_nao_adiam_o_prazo(self):
        """Em subprocesso, com o relógio real em UTC: vencimento ontem dá o teto de hoje; vencimento hoje dá o ampliado."""
        prova = ("import datetime,sys\nfrom importlib.machinery import SourceFileLoader\n"
                 "fc=SourceFileLoader('fc','bin/forge-check').load_module();fe=fc.modulo_do_bin('forge_erros')\n"
                 "d=datetime.datetime.now(datetime.timezone.utc).date()\n"
                 "for fim in (d-datetime.timedelta(days=1),d):fe.FIM_DO_AMPLIADO=fim;print(fc.teto_de_leitura('docs/pedidos/v049.md'))")
        for fuso in ("AAA+24:59", "AAA-24:59"):
            with self.subTest(fuso=fuso):
                env = {"PATH": "/usr/bin:/bin", "TZ": fuso, "FIM_DO_AMPLIADO": "2099-01-01", "TETO_DE_REGISTRO": "9000000"}
                feito = subprocess.run([sys.executable, "-I", "-W", "ignore", "-c", prova], cwd=RAIZ, env=env, capture_output=True, text=True, timeout=60)
                self.assertEqual((feito.returncode, feito.stdout), (0, f"{HOJE}\n{DOIS_MB}\n"), feito.stderr)


if __name__ == "__main__":
    unittest.main()
