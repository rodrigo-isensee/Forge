"""E14.1473 (v048): acima de `GREP_DIRETO_ATE` commits, `versoes_que_citam` (bin/forge-check) lê cada árvore e cada blob distinto das
pastas de parecer uma vez e passa ao `git grep` só os caminhos com um blob que cite o veredito `reprovado` e a branch: a mesma saída
do grep sobre as árvores inteiras, sem esgotar os 5 s do git com a leva de ~230 commits contra a main; até ele, o grep direto (2
subprocessos, o custo do corpus dos hooks). O `rev-list` ou o `cat-file` que falha dá 2 (falha fechada); nenhum blob que cite dá 1
sem rodar o grep. A mensagem de tempo esgotado mostra o subcomando do git, não as opções globais."""
import contextlib
import io
import os
import subprocess
import sys
import tempfile
import unittest
from importlib.machinery import SourceFileLoader
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from ambiente_git import sem_manutencao  # noqa: E402

AQUI = Path(__file__).resolve().parent
fc = SourceFileLoader("forge_check_versoes_citam", str(AQUI.parent / "bin" / "forge-check")).load_module()

BRANCH = "melhoria/x"
PASTAS = ("docs/reviews/", "docs/qa/")


class VersoesQueCitam(unittest.TestCase):
    """A leitura por blob (a leva acima de `GREP_DIRETO_ATE`, aqui -1: também a leva vazia)."""
    def setUp(self):
        troca = mock.patch.object(fc, "GREP_DIRETO_ATE", -1)
        troca.start()
        self.addCleanup(troca.stop)
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        self.git("init", "-q", "-b", "develop")
        self.escreve("docs/reviews/antigo.md", f"parecer: reprovado\nbranch: {BRANCH}\n")
        self.escreve("docs/qa/outro.md", "parecer: reprovado\nbranch: melhoria/y\n")
        self.escreve("src.txt", f"reprovado {BRANCH}\n")  # fora das pastas: nunca entra
        self.base = self.commit("base")
        self.escreve("docs/reviews/sub/[a]*.md", f"parecer: reprovado\nbranch: {BRANCH}\n")  # subpasta e nome com glob
        self.commit("parecer na subpasta")
        self.escreve("docs/reviews/antigo.md", f"parecer: aprovado\nbranch: {BRANCH}\n")
        self.escreve("docs/qa/novo.md", f"parecer: reprovado\nbranch: {BRANCH}\n")
        self.escreve("docs/qa/aprovado.md", f"parecer: aprovado\nbranch: {BRANCH}\n")  # cita só a branch: o grep não o recebe
        self.commit("aprova o antigo")
        self.escreve("src.txt", "só código\n")
        self.head = self.commit("fora das pastas")

    def git(self, *args):
        env = sem_manutencao({k: v for k, v in os.environ.items() if not k.startswith("GIT_")})
        r = subprocess.run(["git", "-C", str(self.dir), "-c", "user.name=t", "-c", "user.email=t@t",
                            "-c", "commit.gpgsign=false", *args], capture_output=True, text=True, env=env)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.strip()

    def escreve(self, nome, texto):
        (self.dir / nome).parent.mkdir(parents=True, exist_ok=True)
        (self.dir / nome).write_text(texto)

    def commit(self, msg):
        self.git("add", "-A")
        self.git("commit", "-q", "-m", msg)
        return self.git("rev-parse", "HEAD")

    def citam(self, branch=BRANCH):
        return fc.versoes_que_citam(self.dir, self.base, self.head, branch, *PASTAS)

    def grep_das_arvores_inteiras(self, branch=BRANCH):
        """O grep de antes: todas as árvores da leva, sem corte de caminho."""
        shas = self.git("rev-list", "--full-history", f"{self.base}..{self.head}", "--", *PASTAS).split()
        return fc.git(self.dir, "grep", "-l", "--all-match", "-F", "-e", "reprovado", "-e", branch, *shas, self.base, "--", *PASTAS)

    def chamadas(self, falhar=None):
        """Grava os subcomandos do git; `falhar` (o começo dos argumentos) devolve 128 sem rodar o git."""
        feitas, original = [], fc.git

        def git(raiz, *args, **kw):
            feitas.append(args)
            return (128, b"" if kw.get("bruto") else "") if falhar and args[:len(falhar)] == falhar else original(raiz, *args, **kw)
        return feitas, mock.patch.object(fc, "git", git)

    def test_mesma_saida_do_grep_sobre_as_arvores_inteiras(self):
        cod, saida = self.citam()
        self.assertEqual((cod, saida), self.grep_das_arvores_inteiras())
        self.assertEqual(cod, 0)
        self.assertIn(f"{self.base}:docs/reviews/antigo.md", saida)
        self.assertIn("docs/reviews/sub/[a]*.md", saida)
        self.assertIn("docs/qa/novo.md", saida)
        self.assertNotIn("src.txt", saida)
        self.assertNotIn("outro.md", saida)

    def test_grep_recebe_so_os_caminhos_que_citam(self):
        feitas, troca = self.chamadas()
        with troca:
            self.assertEqual(self.citam()[0], 0)
        grep = [a for a in feitas if a[:1] == ("grep",)]
        self.assertEqual(len(grep), 1)
        caminhos = grep[0][grep[0].index("--") + 1:]
        self.assertEqual(sorted(caminhos), [":(literal)docs/qa/novo.md", ":(literal)docs/reviews/antigo.md",
                                            ":(literal)docs/reviews/sub/[a]*.md"])

    def test_nenhum_blob_que_cite_da_1_sem_rodar_o_grep(self):
        feitas, troca = self.chamadas()
        with troca:
            self.assertEqual(self.citam("melhoria/nenhuma"), (1, ""))
        self.assertEqual(self.grep_das_arvores_inteiras("melhoria/nenhuma")[0], 1)
        self.assertFalse([a for a in feitas if a[:1] == ("grep",)])

    def test_cat_file_que_falha_da_2(self):
        _, troca = self.chamadas(falhar=("cat-file",))
        with troca:
            self.assertEqual(self.citam(), (2, ""))

    def test_batch_check_que_falha_da_2(self):
        _, troca = self.chamadas(falhar=("cat-file", "--batch-check"))
        with troca:
            self.assertEqual(self.citam(), (2, ""))

    def test_leva_ate_o_limite_vai_ao_grep_direto_e_acima_dele_por_blob(self):
        leva = len(self.git("rev-list", "--full-history", f"{self.base}..{self.head}", "--", *PASTAS).split())
        for limite, esperado in ((leva, ["rev-list", "grep"]), (leva - 1, ["rev-list", "cat-file"])):
            feitas, troca = self.chamadas()
            with self.subTest(limite=limite), troca, mock.patch.object(fc, "GREP_DIRETO_ATE", limite):
                self.assertEqual(self.citam(), self.grep_das_arvores_inteiras())
                self.assertEqual([a[0] for a in feitas[:2]], esperado)

    def test_rev_list_que_falha_da_2(self):
        _, troca = self.chamadas(falhar=("rev-list",))
        with troca:
            self.assertEqual(self.citam(), (2, ""))

    def test_lote_fora_do_pedido_da_2(self):
        original = fc.git

        def git(raiz, *args, **kw):
            if args[:2] == ("cat-file", "--batch") and kw.get("bruto"):
                return 0, b"0000000000000000000000000000000000000000 blob 3\nabc\n"
            return original(raiz, *args, **kw)
        with mock.patch.object(fc, "git", git):
            self.assertEqual(self.citam(), (2, ""))

    def test_batch_check_fora_do_pedido_da_2(self):
        original = fc.git

        def git(raiz, *args, **kw):
            if args[:2] == ("cat-file", "--batch-check"):
                return 0, "\n".join("lixo" for _ in kw["entrada"].splitlines())
            return original(raiz, *args, **kw)
        with mock.patch.object(fc, "git", git):
            self.assertEqual(self.citam(), (2, ""))

    def test_pasta_ausente_na_base_nao_falha(self):
        self.assertEqual(fc.versoes_que_citam(self.dir, self.base, self.head, BRANCH, "docs/security/")[0], 1)

    def test_pasta_que_e_arquivo_da_1_como_o_grep(self):
        self.assertEqual(fc.versoes_que_citam(self.dir, self.base, self.head, BRANCH, "src.txt/"), (1, ""))
        self.assertEqual(fc.git(self.dir, "grep", "-l", "-F", "-e", "reprovado", self.base, "--", "src.txt/")[0], 1)

    def test_submodulo_na_pasta_fica_de_fora(self):
        self.git("update-index", "--add", "--cacheinfo", f"160000,{self.base},docs/reviews/modulo")
        self.git("commit", "-q", "-m", "submódulo na pasta")
        self.head = self.git("rev-parse", "HEAD")
        cod, saida = self.citam()
        self.assertEqual((cod, saida), self.grep_das_arvores_inteiras())
        self.assertEqual(cod, 0)
        self.assertNotIn("modulo", saida)


class LoteDoGit(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        env = sem_manutencao({k: v for k, v in os.environ.items() if not k.startswith("GIT_")})
        subprocess.run(["git", "init", "-q", str(self.dir)], check=True, env=env)
        r = subprocess.run(["git", "-C", str(self.dir), "hash-object", "-w", "--stdin"], input="abc\n", capture_output=True,
                           text=True, env=env, check=True)
        self.blob = r.stdout.strip()

    def test_le_o_blob(self):
        self.assertEqual(fc.lote_do_git(self.dir, [self.blob], "blob"), {self.blob: b"abc\n"})

    def test_conteudo_mais_curto_que_o_cabecalho_da_none(self):
        with mock.patch.object(fc, "git", return_value=(0, f"{self.blob} blob 9\nabc\n".encode())):
            self.assertIsNone(fc.lote_do_git(self.dir, [self.blob], "blob"))

    def test_cabecalho_sem_quebra_de_linha_da_none(self):
        with mock.patch.object(fc, "git", return_value=(0, f"{self.blob} blob 12".encode())):
            self.assertIsNone(fc.lote_do_git(self.dir, [self.blob], "blob"))

    def test_git_que_falha_da_none(self):
        with mock.patch.object(fc, "git", return_value=(128, f"{self.blob} blob 4\nabc\n\n".encode())):
            self.assertIsNone(fc.lote_do_git(self.dir, [self.blob], "blob"))


class TempoEsgotado(unittest.TestCase):
    def test_mensagem_mostra_o_subcomando_do_git(self):
        cmd = ["git", "-C", "/r", *fc.GIT_NEUTRO, "--config-env=filter.x.clean=FORGE_GIT_VAZIO", "grep", "-l", "--all-match"]
        saida = io.StringIO()
        with mock.patch.object(fc, "executar", side_effect=subprocess.TimeoutExpired(cmd, fc.GIT_TIMEOUT_S)), \
                mock.patch.object(sys, "argv", ["forge-check", "fontes"]), contextlib.redirect_stdout(saida):
            self.assertEqual(fc.main(), 1)
        self.assertIn(f"git: tempo esgotado ({fc.GIT_TIMEOUT_S} s) em `grep -l`", saida.getvalue())

    def test_subcomando_sem_o_c_da_raiz(self):
        self.assertEqual(fc.subcomando_do_git(["git", "rev-list", "--count"]), "rev-list --count")


if __name__ == "__main__":
    unittest.main()
