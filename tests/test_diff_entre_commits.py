"""GIT-LIDO-CONFIG-DA-COPIA (v052 E900.581): `arquivos_da_entrega`, `mudancas_da_entrega`, `linhas_do_diff` e `commit_vale`
(bin/forge-check) comparam commits pelo `diff-tree`, que não lê os filtros da config (um processo a menos por leitura) nem segue
o `diff.ignoreSubmodules`, o `diff.algorithm`, o `diff.orderFile` e o `diff.relative` do usuário, nem o `ignore` do submódulo. Sem
essas chaves, a resposta é a do `git diff`, conferida aqui caso a caso; a falha do git nunca vira diferença vazia."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from ambiente_git import sem_manutencao  # noqa: E402
from test_forge import carregar_forge_check  # noqa: E402

REPETIDO = "\n".join(["a", "b", "c", "a", "b", "b", "a"] * 3) + "\n"  # o histogram conta outras linhas que o padrão
TROCADO = "\n".join(["c", "b", "a", "b", "a", "c"] * 3) + "\n"


class Repositorio(unittest.TestCase):
    """main: raiz; branch x: raiz <- mudado. A pasta do usuário é própria: a config dele é o `.gitconfig` dela."""
    @classmethod
    def setUpClass(cls):
        cls.fc = carregar_forge_check()

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="diff-entre-commits-")).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.casa, self.rep, self.relogio = self.tmp / "casa", self.tmp / "r", 1_700_000_000
        self.casa.mkdir()
        self.rep.mkdir()
        limpo = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "FORGE_", "CLAUDE_", "XDG_"))}
        ambiente = mock.patch.dict(os.environ, {**limpo, "HOME": str(self.casa)}, clear=True)
        ambiente.start()
        self.addCleanup(ambiente.stop)
        self.git("init", "-q", "-b", "main")

    def git(self, *args, cwd=None):
        self.relogio += 60  # data fixa e crescente: a escolha entre várias bases comuns não depende do relógio
        quando = f"{self.relogio} +0000"
        env = sem_manutencao({**os.environ, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull,
                              "GIT_AUTHOR_DATE": quando, "GIT_COMMITTER_DATE": quando})
        r = subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *args], cwd=cwd or self.rep,
                           capture_output=True, env=env)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    def gravar(self, nome, conteudo):
        alvo = self.rep / nome
        alvo.parent.mkdir(parents=True, exist_ok=True)
        alvo.write_bytes(conteudo if isinstance(conteudo, bytes) else conteudo.encode())

    def commit(self, msg="c", cwd=None):
        self.git("add", "-A", cwd=cwd)
        self.git("commit", "-q", "--allow-empty", "-m", msg, cwd=cwd)
        return self.git("rev-parse", "HEAD", cwd=cwd).decode().strip()

    def montar(self, antes, depois):
        """`main` com o que `antes()` grava; a branch `x`, aberta dela, com o que `depois()` muda. Devolve os dois shas."""
        antes()
        raiz = self.commit("raiz")
        self.git("checkout", "-q", "-b", "x")
        depois()
        return raiz, self.commit("mudado")

    def do_git_diff(self, intervalo):
        """Os nomes que o `git diff` da montagem, sem config do usuário, dá para o intervalo: a resposta de sempre."""
        saida = self.git("diff", "--name-only", "-z", "--no-renames", intervalo, "--")
        return [n.decode() for n in saida.split(b"\0") if n]


class MesmaResposta(Repositorio):
    def conferir(self, antes, depois, mudancas, linhas):
        """`mudancas`: {nome: (apagado, pasta_nova, modo_incomum)}; `linhas`: (total, binário) de todos os nomes juntos."""
        de, ate = self.montar(antes, depois)
        nomes = sorted(mudancas, key=str.encode)
        self.assertEqual(self.fc.arquivos_da_entrega(self.rep, "x", "main"), nomes)
        self.assertEqual(self.do_git_diff("main...x"), nomes)
        lidas, mb = self.fc.mudancas_da_entrega(self.rep, "x", "main")
        self.assertEqual({m[0]: tuple(m[1:]) for m in lidas}, mudancas)
        self.assertEqual(mb, de)
        self.assertEqual(self.fc.linhas_do_diff(self.rep, de, ate, nomes), linhas)

    def test_renomeado_sai_como_apagado_e_novo(self):
        self.conferir(lambda: self.gravar("velho.py", "x\n" * 20), lambda: (self.rep / "velho.py").rename(self.rep / "novo.py"),
                      {"velho.py": (True, False, False), "novo.py": (False, False, False)}, (40, False))

    def test_copia_sai_so_como_arquivo_novo(self):
        self.conferir(lambda: self.gravar("a.py", "x\n" * 20), lambda: self.gravar("b.py", "x\n" * 20),
                      {"b.py": (False, False, False)}, (20, False))

    def test_apagado(self):
        self.conferir(lambda: self.gravar("a.py", "1\n2\n"), lambda: (self.rep / "a.py").unlink(),
                      {"a.py": (True, False, False)}, (2, False))

    def test_so_o_modo(self):
        self.conferir(lambda: self.gravar("a.sh", "1\n"), lambda: (self.rep / "a.sh").chmod(0o755),
                      {"a.sh": (False, False, False)}, (0, False))

    def test_binario(self):
        self.conferir(lambda: self.gravar("a.bin", b"\0\1" * 50), lambda: self.gravar("a.bin", b"\0\2" * 50),
                      {"a.bin": (False, False, False)}, (0, True))

    def test_link_novo_e_arquivo_que_vira_link(self):
        def depois():
            (self.rep / "a").unlink()
            (self.rep / "a").symlink_to("b")
            (self.rep / "l").symlink_to("b")
        self.conferir(lambda: self.gravar("a", "1\n"), depois, {"a": (False, False, True), "l": (False, False, True)}, (3, False))

    def test_nome_com_espaco_e_acento_em_pasta_nova(self):
        self.conferir(lambda: self.gravar("a", "1\n"), lambda: self.gravar("pasta é/ção um.py", "1\n"),
                      {"pasta é/ção um.py": (False, True, False)}, (1, False))

    def test_diferenca_vazia(self):
        de, ate = self.montar(lambda: self.gravar("a", "1\n"), lambda: None)
        self.assertEqual(self.fc.arquivos_da_entrega(self.rep, "x", "main"), [])
        self.assertEqual(self.fc.mudancas_da_entrega(self.rep, "x", "main"), ([], None))
        self.assertEqual(self.fc.linhas_do_diff(self.rep, de, ate, ["a"]), (0, False))
        self.assertIsNone(self.fc.commit_vale(self.rep, de, ate))

    def test_sem_ref_vale_o_head(self):
        self.montar(lambda: self.gravar("a", "1\n"), lambda: self.gravar("a", "2\n"))
        self.assertEqual(self.fc.arquivos_da_entrega(self.rep, None, "main"), ["a"])
        self.assertEqual([m.nome for m in self.fc.mudancas_da_entrega(self.rep, None, "main")[0]], ["a"])

    def test_primeiro_commit(self):
        """A base parada no primeiro commit do repositório, e a entrega que é o próprio primeiro commit."""
        de, _ = self.montar(lambda: self.gravar("a", "1\n"), lambda: self.gravar("b", "1\n"))
        self.assertEqual(self.fc.arquivos_da_entrega(self.rep, "x", de), ["b"])
        self.assertEqual(self.fc.arquivos_da_entrega(self.rep, de, "x"), [])

    def test_caminho_limitado_vale_ao_pe_da_letra(self):
        """O nome com curinga não casa com outro arquivo; a pasta vale pelo que há nela; o ausente não soma."""
        def gravar(texto):
            for nome in ("[ab]*", "a", "d/f"):
                self.gravar(nome, texto)
        de, ate = self.montar(lambda: gravar("1\n"), lambda: gravar("2\n3\n"))
        for nomes, total in ((["[ab]*"], 3), (["a"], 3), (["d"], 3), (["ausente"], 0), (["a", "d/f"], 6)):
            with self.subTest(nomes):
                self.assertEqual(self.fc.linhas_do_diff(self.rep, de, ate, nomes), (total, False))

    def test_merge_e_varias_bases_comuns(self):
        """O merge da base não entra na entrega; com duas bases comuns, vale a mesma que o `git diff base...ref` escolhe."""
        self.gravar("a", "1\n")
        self.commit()
        self.git("checkout", "-q", "-b", "x")
        self.gravar("x1", "1\n")
        x1 = self.commit()
        self.git("checkout", "-q", "main")
        self.gravar("m1", "1\n")
        m1 = self.commit()
        self.git("checkout", "-q", "x")
        self.git("merge", "-q", "--no-ff", "-m", "traz a base", m1)
        self.assertEqual(self.fc.arquivos_da_entrega(self.rep, "x", "main"), ["x1"])
        self.git("checkout", "-q", "main")
        self.git("merge", "-q", "--no-ff", "-m", "traz x1", x1)
        self.git("checkout", "-q", "x")
        self.gravar("x2", "1\n")
        self.commit()
        self.assertEqual(len(self.git("merge-base", "--all", "main", "x").split()), 2)
        for base, ref in (("main", "x"), ("x", "main")):
            with self.subTest(base=base):
                esperado = self.do_git_diff(f"{base}...{ref}")
                self.assertTrue(esperado)
                self.assertEqual(self.fc.arquivos_da_entrega(self.rep, ref, base), esperado)
                self.assertEqual([m[0] for m in self.fc.mudancas_da_entrega(self.rep, ref, base)[0]], esperado)


class FalhaNuncaViraVazio(Repositorio):
    def setUp(self):
        super().setUp()
        self.de, self.ate = self.montar(lambda: self.gravar("a.py", "1\n"), lambda: self.gravar("a.py", "2\n"))

    def test_ref_ausente(self):
        self.assertIsNone(self.fc.arquivos_da_entrega(self.rep, "ausente", "main"))
        self.assertIsNone(self.fc.arquivos_da_entrega(self.rep, "x", "ausente"))
        self.assertEqual(self.fc.mudancas_da_entrega(self.rep, "ausente", "main"), (None, None))
        self.assertIsNone(self.fc.linhas_do_diff(self.rep, self.de, "ausente", ["a.py"]))
        self.assertEqual(self.fc.commit_vale(self.rep, self.de, "ausente"), "não foi possível comparar com ausente")
        self.assertEqual(self.fc.commit_vale(self.rep, "ausente", self.ate), "commit não existe no repositório")

    def test_sem_base_comum(self):
        self.git("checkout", "-q", "--orphan", "solta")
        self.commit("solta")
        self.assertIsNone(self.fc.arquivos_da_entrega(self.rep, "solta", "main"))
        self.assertEqual(self.fc.mudancas_da_entrega(self.rep, "solta", "main"), (None, None))

    def test_nome_de_arquivo_no_lugar_da_ref_e_recusado(self):
        """O `diff-tree <commit> <arquivo>` sem o `--` sai com 0 e vazio, e o parecer velho valeria."""
        self.assertEqual(self.fc.commit_vale(self.rep, self.de, "a.py"), "não foi possível comparar com a.py")
        self.assertIsNone(self.fc.arquivos_da_entrega(self.rep, "a.py", "main"))
        self.assertIsNone(self.fc.linhas_do_diff(self.rep, self.de, "a.py", ["a.py"]))

    def test_opcao_no_lugar_da_ref_e_recusada(self):
        """O `diff-tree <commit> --stat` sem o `--end-of-options` também sai com 0 e vazio."""
        for opcao in ("--stat", "-s", "--cached", "--all"):
            with self.subTest(opcao):
                self.assertEqual(self.fc.commit_vale(self.rep, self.de, opcao), f"não foi possível comparar com {opcao}")
                self.assertIsNone(self.fc.arquivos_da_entrega(self.rep, opcao, "main"))
                self.assertIsNone(self.fc.linhas_do_diff(self.rep, self.de, opcao, ["a.py"]))
                with mock.patch.object(self.fc, "arquivos_da_entrega", return_value=["a.py"]):
                    self.assertEqual(self.fc.mudancas_da_entrega(self.rep, opcao, "main"), (None, None))

    def test_so_um_commit_vale_como_ref(self):
        """O intervalo e o `--` dariam 0 e vazio no `diff-tree`; o `x^@` compararia com o pai, e não com o `x`."""
        for ref in ("main..x", "main...x", "x^!", "x^@", "--"):
            with self.subTest(ref):
                self.assertEqual(self.fc.commit_vale(self.rep, self.de, ref), f"não foi possível comparar com {ref}")
                self.assertEqual(self.fc.commit_vale(self.rep, ref, self.ate), "commit não existe no repositório")
                self.assertIsNone(self.fc.linhas_do_diff(self.rep, self.de, ref, ["a.py"]))
                self.assertIsNone(self.fc.linhas_do_diff(self.rep, ref, self.ate, ["a.py"]))
                self.assertIsNone(self.fc.arquivos_da_entrega(self.rep, ref, "main"))
                self.assertEqual(self.fc.mudancas_da_entrega(self.rep, ref, "main"), (None, None))

    def test_ref_com_nome_de_arquivo_vale_como_ref(self):
        """O `--` diz que é ref: o arquivo de mesmo nome não troca a comparação nem a impede."""
        self.gravar("x", "1\n")
        self.assertIn("a.py mudou depois do parecer", self.fc.commit_vale(self.rep, self.de, "x"))

    def test_o_parecer_velho_segue_desatualizado(self):
        self.assertIn("a.py mudou depois do parecer", self.fc.commit_vale(self.rep, self.de, self.ate))
        self.gravar("docs/reviews/v1.md", "parecer\n")
        self.assertIsNone(self.fc.commit_vale(self.rep, self.ate, self.commit("docs: parecer")))

    def test_falha_do_diff_nas_quatro_leituras(self):
        real = self.fc.git

        def falha(raiz, *args, **kw):
            return (128, b"") if "diff-tree" in args or "diff" in args else real(raiz, *args, **kw)
        with mock.patch.object(self.fc, "git", falha):
            self.assertIsNone(self.fc.arquivos_da_entrega(self.rep, "x", "main"))
            self.assertIsNone(self.fc.linhas_do_diff(self.rep, self.de, self.ate, ["a.py"]))
            self.assertEqual(self.fc.commit_vale(self.rep, self.de, self.ate), f"não foi possível comparar com {self.ate}")
            with mock.patch.object(self.fc, "arquivos_da_entrega", return_value=["a.py"]):
                self.assertEqual(self.fc.mudancas_da_entrega(self.rep, "x", "main"), (None, None))


class SemAConfigDoUsuario(Repositorio):
    """Um caso por chave: a mesma resposta com e sem ela, no `.gitconfig` do usuário."""
    def setUp(self):
        super().setUp()
        self.sub = self.rep / "sub"
        self.sub.mkdir()
        self.git("init", "-q", cwd=self.sub)
        self.commit("s1", cwd=self.sub)

        def antes():
            self.gravar("a.txt", REPETIDO)
            self.gravar("z.txt", "1\n")

        def depois():
            self.commit("s2", cwd=self.sub)
            self.gravar("a.txt", TROCADO)
            self.gravar("d/f.py", "1\n")
            self.gravar("z.txt", "2\n")
        self.de, self.ate = self.montar(antes, depois)

    def respostas(self):
        tudo = ["a.txt", "d/f.py", "sub", "z.txt"]
        return {
            "arquivos": self.fc.arquivos_da_entrega(self.rep, "x", "main"),
            "arquivos na subpasta": self.fc.arquivos_da_entrega(self.rep / "d", "x", "main"),
            "mudanças": self.fc.mudancas_da_entrega(self.rep, "x", "main"),
            "mudanças na subpasta": self.fc.mudancas_da_entrega(self.rep / "d", "x", "main"),
            "linhas": self.fc.linhas_do_diff(self.rep, self.de, self.ate, tudo),
            "linhas do submódulo": self.fc.linhas_do_diff(self.rep, self.de, self.ate, ["sub"]),
            "parecer": self.fc.commit_vale(self.rep, self.de, self.ate),
            "parecer, só o submódulo conta": self.fc.commit_vale(self.rep, self.de, self.ate, livres=("a.txt", "d/", "z.txt")),
            "parecer na subpasta": self.fc.commit_vale(self.rep / "d", self.de, self.ate, livres=("f.py", "a.txt", "sub", "z.txt")),
        }

    def conferir(self, chave, valor):
        sem = self.respostas()
        self.assertEqual(sem["arquivos"], ["a.txt", "d/f.py", "sub", "z.txt"])
        self.assertIn("sub mudou", sem["parecer, só o submódulo conta"])
        (self.casa / ".gitconfig").write_text(f"[diff]\n\t{chave} = {valor}\n", encoding="utf-8")
        lida = self.fc.git(self.rep, "config", "--get", f"diff.{chave}")
        self.assertEqual(lida, (0, str(valor)), "a chave chega ao git da leitura")
        com = self.respostas()
        for leitura, resposta in sem.items():
            with self.subTest(leitura):
                self.assertEqual(com[leitura], resposta)

    def test_ignore_submodules(self):
        self.conferir("ignoreSubmodules", "all")

    def conferir_ignore_do_submodulo(self, arquivo):
        """O `submodule.<nome>.ignore` vale pelo caminho que o `.gitmodules` da cópia dá ao nome."""
        sem = self.respostas()
        modulos = '[submodule "sub"]\n\tpath = sub\n\turl = ./nada\n'
        (self.rep / ".gitmodules").write_text(modulos, encoding="utf-8")
        with arquivo.open("a", encoding="utf-8") as f:
            f.write('[submodule "sub"]\n\tignore = all\n')
        self.assertNotIn("sub", self.fc.git(self.rep, "diff-tree", "-r", "--name-only", self.de, self.ate)[1].split(),
                         "a chave chega ao git da leitura")
        com = self.respostas()
        for leitura, resposta in sem.items():
            with self.subTest(leitura):
                self.assertEqual(com[leitura], resposta)

    def test_ignore_do_submodulo_no_gitconfig(self):
        self.conferir_ignore_do_submodulo(self.casa / ".gitconfig")

    def test_ignore_do_submodulo_no_gitmodules(self):
        self.conferir_ignore_do_submodulo(self.rep / ".gitmodules")

    def test_submodulo_apagado_com_ignore_segue_apagado(self):
        """O status vem do `--raw` de `mudancas_da_entrega`, que não é a leitura dos nomes."""
        shutil.rmtree(self.sub)
        self.commit("apaga o submódulo")
        (self.rep / ".gitmodules").write_text('[submodule "sub"]\n\tpath = sub\n\tignore = all\n', encoding="utf-8")
        apagados = [m.nome for m in self.fc.mudancas_da_entrega(self.rep, "x", "main")[0] if m.removido]
        self.assertEqual(apagados, ["sub"])

    def test_algorithm(self):
        self.conferir("algorithm", "histogram")

    def test_order_file(self):
        ordem = self.casa / "ordem"
        ordem.write_text("z*\n", encoding="utf-8")
        self.conferir("orderFile", ordem)

    def test_relative(self):
        self.conferir("relative", "true")


class SemRelerAConfig(Repositorio):
    def test_nenhuma_das_quatro_leituras_le_a_config(self):
        """O custo: a leitura dos filtros (`git config`) é um processo a mais por pasta, contado no teto do corpus dos hooks."""
        de, ate = self.montar(lambda: self.gravar("docs/reviews/v1.md", "1\n"), lambda: self.gravar("docs/reviews/v1.md", "2\n"))
        feitos, real = [], subprocess.run

        def anotar(cmd, *a, **kw):
            feitos.append(self.fc.subcomando_do_git(cmd).split()[0])
            return real(cmd, *a, **kw)
        self.fc.GIT_FILTROS_LIDOS.clear()
        with mock.patch.object(self.fc.subprocess, "run", anotar):
            self.assertEqual(self.fc.arquivos_da_entrega(self.rep, "x", "main"), ["docs/reviews/v1.md"])
            self.assertEqual(feitos.count("merge-base"), 0, "uma base comum só: nenhum processo a mais")
            self.assertEqual(len(self.fc.mudancas_da_entrega(self.rep, "x", "main")[0]), 1)
            self.assertEqual(self.fc.linhas_do_diff(self.rep, de, ate, ["docs/reviews/v1.md"]), (2, False))
            self.assertIsNone(self.fc.commit_vale(self.rep, de, ate))
        self.assertEqual(feitos.count("diff-tree"), 5)
        self.assertNotIn("config", feitos)


if __name__ == "__main__":
    unittest.main()
