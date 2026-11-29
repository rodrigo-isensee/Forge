"""F5-TAMANHO-PELA-FERRAMENTA, parte do hook (v048 E14.531, ordem do dono de 26/11): no clone do Forge, o `gh pr create` (com ou sem
`--draft`) para a `develop` com mais de 150 linhas de código (testes e documentação fora; a conta do H1 do `forge-check`) é recusado
com o corte sugerido, salvo a exceção `teto: excedido, <n> linhas, <motivo>` lida só do `--body-file` literal, comum, dentro da cópia
e de até 64 KiB. O corpus `tamanho-*` (tests/hooks/parecer/) roda a mesma máquina do `tests/test_hooks.py`; existe à parte para os
mutantes de `tests/mutantes/` rodarem rápido."""
import contextlib
import io
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_forge import git, minimo  # noqa: E402
import test_hooks  # noqa: E402
from test_hooks import FIXTURES, Fixture  # noqa: E402
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "hooks"))
import parecer  # noqa: E402

MOTIVO = "teto: excedido, 151 linhas, cortar mais deixa a suíte vermelha\n"


class TamanhoNaAbertura(unittest.TestCase):
    executar_em_lote = test_hooks.Hooks.executar_em_lote
    executar_fixture = test_hooks.Hooks.executar_fixture
    _pasta_temporaria = test_hooks.Hooks._pasta_temporaria
    depende_de_pid_ou_trava = staticmethod(test_hooks.Hooks.depende_de_pid_ou_trava)

    def test_corpus_tamanho_libera_e_bloqueia(self):
        fixtures = minimo([Fixture(p) for p in sorted((FIXTURES / "parecer").glob("tamanho-*.json"))], 13, "tamanho-*")
        lados = {(f.caminho.stem.rsplit("-", 1)[1], f.dados["esperado"]["codigo"]) for f in fixtures}
        self.assertEqual(lados, {("libera", 0), ("bloqueia", 2)}, "os dois lados, e o nome diz o esperado")
        casos = [(f"parecer/{f.caminho.stem}", f) for f in fixtures]
        self.assertEqual(self.executar_em_lote(casos), len(fixtures), "toda fixture é verificada")

    def test_sem_develop_recusa(self):
        """Falha fechada: sem `origin/develop` nem `develop` (o corpus sempre tem a `develop`), a conta não se faz e recusa."""
        raiz = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, raiz)
        git("init", "-q", "-b", "main", cwd=raiz)
        git("-c", "user.email=t@example.com", "-c", "user.name=T", "commit", "-q", "--allow-empty", "-m", "base", cwd=raiz)
        erro = io.StringIO()
        with contextlib.redirect_stderr(erro), self.assertRaises(SystemExit) as saida:
            parecer.tamanho_na_abertura(raiz, raiz, "develop", None, None)
        self.assertEqual(saida.exception.code, 2)
        self.assertIn("develop não existe localmente", erro.getvalue())


class CorpoDoArquivo(unittest.TestCase):
    """`corpo_do_arquivo` direto: o teto de 64 KiB e o arquivo que não é comum."""

    def setUp(self):
        self.raiz = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.raiz)

    def gravar(self, nome, texto):
        Path(self.raiz, nome).write_text(texto, encoding="utf-8")

    def test_no_teto_le_e_acima_nao(self):
        Path(self.raiz, "no-teto.md").write_bytes(MOTIVO.encode().ljust(parecer.TETO_DO_CORPO, b"x"))
        Path(self.raiz, "acima.md").write_bytes(MOTIVO.encode().ljust(parecer.TETO_DO_CORPO + 1, b"x"))
        self.assertTrue(parecer.corpo_do_arquivo(self.raiz, self.raiz, "no-teto.md").startswith("teto: excedido"))
        self.assertEqual(parecer.corpo_do_arquivo(self.raiz, self.raiz, "acima.md"), "")

    def test_pasta_e_fifo_nao_liberam(self):
        os.mkdir(Path(self.raiz, "pasta"))
        self.assertEqual(parecer.corpo_do_arquivo(self.raiz, self.raiz, "pasta"), "")
        if hasattr(os, "mkfifo"):
            os.mkfifo(Path(self.raiz, "fifo"))
            self.assertEqual(parecer.corpo_do_arquivo(self.raiz, self.raiz, "fifo"), "", "o FIFO não trava nem libera")

    def test_link_e_expansao_nao_liberam(self):
        self.gravar("corpo.md", MOTIVO)
        os.symlink("corpo.md", Path(self.raiz, "link.md"))
        self.assertEqual(parecer.corpo_do_arquivo(self.raiz, self.raiz, "corpo.md"), MOTIVO)
        self.assertEqual(parecer.corpo_do_arquivo(self.raiz, self.raiz, "link.md"), "")
        for caminho in ("$HOME", "corpo.m?", "~", "-"):  # o nome literal existe, mas o shell lê outro (ou o stdin)
            self.gravar(caminho, MOTIVO)
            self.assertEqual(parecer.corpo_do_arquivo(self.raiz, self.raiz, caminho), "", caminho)

    def test_caminho_relativo_a_pasta_do_gh(self):
        Path(self.raiz, "sub").mkdir()
        self.gravar("sub/corpo.md", MOTIVO)
        self.assertEqual(parecer.corpo_do_arquivo(self.raiz, str(Path(self.raiz, "sub")), "corpo.md"), MOTIVO)

    def test_fora_da_copia_nao_libera(self):
        self.gravar("fora.md", MOTIVO)
        copia = Path(self.raiz, "copia")
        copia.mkdir()
        self.assertEqual(parecer.corpo_do_arquivo(str(copia), str(copia), "../fora.md"), "")
        self.assertEqual(parecer.corpo_do_arquivo(str(copia), str(copia), str(Path(self.raiz, "fora.md"))), "")


if __name__ == "__main__":
    unittest.main()
