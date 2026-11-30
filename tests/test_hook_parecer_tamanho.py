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
import _comum  # noqa: E402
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

    def test_head_solto_sem_head_recusa_e_diz_o_que_fazer(self):
        """A7 do review (E14.584): o HEAD solto e sem `--head` recusa dizendo para passar o `--head`."""
        raiz = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, raiz)
        git("init", "-q", "-b", "develop", cwd=raiz)
        git("-c", "user.email=t@example.com", "-c", "user.name=T", "commit", "-q", "--allow-empty", "-m", "base", cwd=raiz)
        git("switch", "-q", "--detach", cwd=raiz)
        erro = io.StringIO()
        with contextlib.redirect_stderr(erro), self.assertRaises(SystemExit) as saida:
            parecer.tamanho_na_abertura(raiz, raiz, "develop", None, None)
        self.assertEqual(saida.exception.code, 2)
        self.assertIn("HEAD solto", erro.getvalue())
        self.assertIn("passe --head <branch>", erro.getvalue())

    def test_git_que_nao_le_o_diff_recusa(self):
        """Falha fechada (E14.576): a develop e o head existem, mas sem base comum (branch órfã) o `git diff a...b` falha e recusa."""
        raiz = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, raiz)
        autor = ("-c", "user.email=t@example.com", "-c", "user.name=T")
        git("init", "-q", "-b", "develop", cwd=raiz)
        git(*autor, "commit", "-q", "--allow-empty", "-m", "base", cwd=raiz)
        git("switch", "-q", "--orphan", "feature/x", cwd=raiz)
        git(*autor, "commit", "-q", "--allow-empty", "-m", "órfã", cwd=raiz)
        erro = io.StringIO()
        try:
            with contextlib.redirect_stderr(erro):
                parecer.tamanho_na_abertura(raiz, raiz, "develop", None, None)
            resultado = "liberou"
        except SystemExit as saida:
            resultado = saida.code
        except Exception as falha:  # noqa: BLE001 - o mutante que tira a guarda quebra adiante; a afirmação o mostra
            resultado = repr(falha)
        self.assertEqual(resultado, 2)
        self.assertIn("o git não leu o diff develop...feature/x", erro.getvalue())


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
        try:
            pasta = parecer.corpo_do_arquivo(self.raiz, self.raiz, "pasta")
        except OSError as falha:  # ler a pasta levanta erro: vira afirmação, não erro do teste (A4 do review)
            pasta = repr(falha)
        self.assertEqual(pasta, "")
        fifo = Path(self.raiz, "fifo")
        os.mkfifo(fifo)
        # A4 do review (E14.576): o FIFO com escritor aberto e a exceção escrita nele; ler o FIFO devolveria o MOTIVO
        leitor = os.open(fifo, os.O_RDONLY | os.O_NONBLOCK)
        self.addCleanup(os.close, leitor)
        escritor = os.open(fifo, os.O_WRONLY)
        self.addCleanup(os.close, escritor)
        os.write(escritor, MOTIVO.encode())
        self.assertEqual(parecer.corpo_do_arquivo(self.raiz, self.raiz, "fifo"), "", "o FIFO não trava nem libera")
        self.assertEqual(os.read(leitor, 1024).decode(), MOTIVO, "o hook não leu o FIFO")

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


class LeituraDoCreate(unittest.TestCase):
    """`analisar` lê o `gh pr create` como o gh (pflag): a última ocorrência, o valor de outra opção pulado e o alias `new`."""

    def pr(self, linha):
        return parecer.analisar(linha.split())

    def test_ultima_ocorrencia_e_repetidas(self):
        self.assertEqual(self.pr("gh pr create --base homolog --base develop")[2], "develop")
        self.assertEqual(self.pr("gh pr create -B homolog -Bdevelop")[2], "develop")
        self.assertEqual(self.pr("gh pr create -dB=develop")[2], "develop")  # o grupo de curtas; o `bandeira` o lê desligado
        self.assertEqual(self.pr("gh pr create --base develop")[7], ())
        self.assertEqual(self.pr("gh pr create -B a --base=b -H x --head y -F c --body-file d")[7], ("--base", "--body-file", "--head"))

    def test_opcao_sem_valor_no_fim(self):
        """`--base` ou `-B` sem valor no fim da linha: sem base lida e sem erro (o gh recusa a linha)."""
        for linha in ("gh pr create --base", "gh pr create -B", "gh pr create --base develop -B"):
            try:
                base = self.pr(linha)[2]
            except Exception as falha:  # noqa: BLE001 - o índice fora da lista vira afirmação, não erro do teste
                base = repr(falha)
            self.assertIsNone(base, linha)

    def test_valor_de_outra_opcao_nao_conta(self):
        self.assertEqual(self.pr("gh pr create --title -B --base develop")[2], "develop")
        self.assertIsNone(self.pr("gh pr create --base develop --title --body-file corpo.md")[6])
        self.assertEqual(self.pr("gh pr create --base develop -- -B homolog")[2:3], ("develop",))

    def test_outro_corpo_tira_a_excecao_e_new_e_create(self):
        self.assertEqual(self.pr("gh pr create -F corpo.md")[6], "corpo.md")
        for outro in ("--body x", "-f", "--fill-first", "-T modelo", "--web"):
            self.assertIsNone(self.pr(f"gh pr create -F corpo.md {outro}")[6], outro)
        self.assertEqual(self.pr("gh pr new --draft --base develop")[:5], ("pr", None, "develop", None, True))


class RecusaCurta(unittest.TestCase):
    """A2 do review (E14.576): a recusa cabe na linha do hook com o comando do corte inteiro e a exceção no `--body-file`."""

    def test_cabe_com_o_comando_e_a_excecao(self):
        tamanho = parecer.forge_check().modulo_do_bin("forge_tamanho")
        longo = [(150, [("bin/" + "x" * 80 + ".py", 150)]), (1, [("bin/" + "y" * 80 + ".py", 1)])]
        for corte in ([(150, [("bin/a.py", 150)]), (1, [("bin/b.py", 1)])], longo, None):  # None: o cálculo do corte falhou
            try:
                linha = _comum.mensagem("R-REVIEW", tamanho.recusa_curta(151, corte))
            except Exception as falha:  # noqa: BLE001 - o corte None que quebra a função vira afirmação, não erro do teste
                linha = repr(falha)
            self.assertLessEqual(len(linha), _comum.LIMITE_MENSAGEM, linha)
            self.assertIn("forge-check pr <pedido> --previo", linha)
            self.assertTrue(linha.endswith("`teto: excedido, 151 linhas, <motivo>` no --body-file"), linha)
        self.assertIn("PR 1: bin/a.py; PR 2: bin/b.py", _comum.mensagem("R-REVIEW", tamanho.recusa_curta(151, [
            (150, [("bin/a.py", 150)]), (1, [("bin/b.py", 1)])])))


if __name__ == "__main__":
    unittest.main()
