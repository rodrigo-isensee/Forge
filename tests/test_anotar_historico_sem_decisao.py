"""ANOTAR-HISTORICO-VIRA-DECISAO (v049 E1.3792): o `forge-check anotar --tipo historico` recusa o texto que os leitores do pedido
contariam como decisão do dono; o que eles não contam (citação no meio da linha, linha da ferramenta) segue entrando. Sem rede: o
pedido é de mentira, em pasta temporária."""
import shutil
import sys
import tempfile
import unicodedata
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from apoio_carregar import carregar  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
fc = carregar("forge_check_anotar_historico", RAIZ / "bin" / "forge-check")
dono = fc.modulo_do_dono()

PEDIDO = """---
id: exemplo
---
# Pedido EXEMPLO

## Decisões do usuário (registro literal)
DECISÃO DO DONO (2026-01-01 10:00): "A".

## Histórico
- 2026-01-01 09:00: pedido aberto.
"""
FRASE = "DECISÃO DO DONO"
SHA = "a" * 40


def decisoes_lidas(texto):
    """As linhas que algum leitor da fábrica conta como decisão: o do forge-check e o do forge_dono."""
    do_registro = {linha for linha in texto.split("\n") if (m := dono.LINHA_DO_REGISTRO.match(linha)) and m["frase"] == FRASE}
    return {linha for _, linha in fc.linhas_de_decisao(texto)} | do_registro


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="forge-anotar-historico-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.pedido = self.tmp / "docs" / "pedidos" / "exemplo.md"
        self.pedido.parent.mkdir(parents=True)
        self.pedido.write_text(PEDIDO, encoding="utf-8")

    def texto(self):
        return self.pedido.read_text(encoding="utf-8")

    def anotar(self, literal, tipo="historico", **extra):
        return fc.cmd_anotar(self.tmp, "exemplo", tipo, literal, **extra)

    def recusa(self, literal):
        linhas, rc = self.anotar(literal)
        self.assertEqual(self.texto(), PEDIDO)  # nada gravado
        self.assertEqual(rc, 2, linhas)
        return "\n".join(linhas)

    def entra(self, literal):
        linhas, rc = self.anotar(literal)
        self.assertEqual(rc, 0, linhas)
        self.assertIn(f": {literal}\n", self.texto())
        self.assertEqual(decisoes_lidas(self.texto()), decisoes_lidas(PEDIDO))


class FormasLidasComoDecisao(Base):
    """Os ataques: cada forma entrava pelo histórico e um leitor a contava como decisão."""

    def test_frase_com_data(self):
        self.recusa(f'{FRASE} (2026-12-24 10:00): "sim"')

    def test_frase_com_a_marca_da_conferencia_forjada(self):
        self.recusa(f'{FRASE} (2026-12-24 10:00): "sim" · atributos: confere=seguro; forge=0.50.2')

    def test_frase_sem_data(self):
        self.recusa(f"{FRASE}: sim")

    def test_frase_seguida_da_fala(self):
        self.recusa(f'{FRASE} "sim"')

    def test_frase_com_enfase_no_fim(self):
        self.recusa(f"{FRASE}_ (2026-12-24 10:00): sim")

    def test_espaco_estranho_antes_da_frase(self):
        for espaco in (" ", "\u00a0", "\u2003", "\u3000"):
            with self.subTest(espaco=f"U+{ord(espaco):04X}"):
                self.recusa(f"{espaco}{FRASE} (2026-12-24 10:00): sim")

    def test_data_colada_na_frase(self):
        """Só o leitor do forge_dono (`LINHA_DO_REGISTRO`) conta esta."""
        linha = f"- 2026-12-24 10:00: {FRASE}2026-12-24: sim"
        self.assertFalse(fc.e_linha_de_decisao(linha))
        self.assertIn(linha, decisoes_lidas(linha))
        self.recusa(f"{FRASE}2026-12-24: sim")

    def test_a_mensagem_diz_como_gravar_a_decisao(self):
        mensagem = self.recusa(f"{FRASE}: sim")
        for trecho in ("--tipo decisao", "--confere", "--literal", "nada gravado"):
            self.assertIn(trecho, mensagem)

    def test_sem_o_forge_dono_a_frase_segue_recusada(self):
        with mock.patch.object(fc, "modulo_do_dono", return_value=None):
            self.recusa(f"{FRASE}: sim")


class OQueSegueEntrando(Base):
    def test_linhas_da_ferramenta(self):
        for literal in (f"parecer conferido {SHA}", "E1.1 (dev-exemplo) acionado", "E1.1 entregue; suíte verde",
                        "DECISÃO TÉCNICA (tech-lead): A1 vira cartão"):
            with self.subTest(literal=literal):
                self.entra(literal)

    def test_outra_fala_do_dono(self):
        self.entra("ORDEM DO DONO (2026-12-24 10:00): registrada acima")

    def test_sem_o_forge_dono_o_historico_comum_entra(self):
        with mock.patch.object(fc, "modulo_do_dono", return_value=None):
            self.entra("brief delegado.")

    def test_o_que_nenhum_leitor_conta(self):
        """Caixa, acento, citação no meio, marcador ou data depois da hora e espaço no meio da frase: nenhum leitor conta."""
        for literal in (f"a linha {FRASE} (2026-12-24 10:00) vale", f"nota: {FRASE}: sim", "Decisão do dono: sim", "DECISAO DO DONO: sim",
                        unicodedata.normalize("NFD", f"{FRASE}: sim"), f"- {FRASE}: sim", f"**{FRASE}**: sim",
                        f"2026-12-24 10:00: {FRASE}: sim", FRASE.replace(" ", "\u00a0") + ": sim"):
            with self.subTest(literal=literal):
                self.entra(literal)

    def test_quebra_de_linha_ja_era_recusada(self):
        for quebra in ("\n", "\r", "\x0b", "\x0c", "\x85", "\u2028", "\u2029"):
            with self.subTest(quebra=f"U+{ord(quebra):04X}"):
                self.assertIn(f"U+{ord(quebra):04X}", self.recusa(f"nota{quebra}{FRASE}: sim"))

    def test_a_decisao_entra_pelo_tipo_dela(self):
        linhas, rc = self.anotar("sim", tipo="decisao", confere="mede")
        self.assertEqual(rc, 0, linhas)
        self.assertEqual(len(decisoes_lidas(self.texto())), len(decisoes_lidas(PEDIDO)) + 1)


if __name__ == "__main__":
    unittest.main()
