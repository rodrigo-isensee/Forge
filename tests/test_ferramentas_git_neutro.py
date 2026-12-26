"""v049 E1.3700: as leituras do git de bin/forge-testes, bin/forge-mutante e bin/forge_erros.py não rodam programa definido na
cópia lida nem num submódulo dela, dão na cópia comum o mesmo que o git cru e avisam do submódulo que deixam de abrir.

O programa plantado (`apoio_git_armadilha`) só cria um arquivo-marca, sempre em repositório temporário. Cada caso prova antes, com
o git cru, que a isca está viva: sem isso, o teste passaria com uma isca que nunca dispara."""
import contextlib
import importlib.machinery
import importlib.util
import io
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from ambiente_git import remoto_sem_manutencao, sem_git_herdado  # noqa: E402
from apoio_git_armadilha import QUEM, env_limpo, sh_git  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "bin"))
import forge_pronto  # noqa: E402

SPEC = "tests/mutantes/s.json"
SUB = "tests/mutantes/sub"
TIPOS = ("monitor", "filtro", "gancho")


def carregar(nome):
    """bin/<nome> como módulo novo (o `forge-testes` e o `forge-mutante` não têm `.py`), com os caches dele vazios."""
    carregador = importlib.machinery.SourceFileLoader(nome.replace("-", "_").removesuffix(".py") + "_neutro", str(RAIZ / "bin" / nome))
    modulo = importlib.util.module_from_spec(importlib.util.spec_from_loader(carregador.name, carregador))
    carregador.exec_module(modulo)
    return modulo


class Base(unittest.TestCase):
    """Repositório `r` com a base num commit e a troca de `a.py` e da spec no HEAD; a pasta atual é ele."""
    idade = 0

    def setUp(self):
        temporaria = tempfile.TemporaryDirectory(prefix="ferramentas-neutro-")
        self.addCleanup(temporaria.cleanup)
        self.tmp = Path(temporaria.name).resolve()
        limpo = env_limpo() | {"HOME": str(self.tmp), "XDG_CONFIG_HOME": str(self.tmp)}
        ambiente = mock.patch.dict(os.environ, limpo, clear=True)
        ambiente.start()
        self.addCleanup(ambiente.stop)
        self.rep = self.tmp / "r"
        self.rep.mkdir()
        sh_git("init", "-q", cwd=self.rep)
        self.commit(self.rep, {"a.py": "um\n", SPEC: "{}\n"})
        self.base = sh_git("rev-parse", "HEAD", cwd=self.rep).stdout.strip()
        self.commit(self.rep, {"a.py": "dois\n", SPEC: "{ }\n"})
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.rep)
        self.testes, self.mutante, self.erros = map(carregar, ("forge-testes", "forge-mutante", "forge_erros.py"))

    @staticmethod
    def commit(repositorio, arquivos):
        for nome, texto in arquivos.items():
            (repositorio / nome).parent.mkdir(parents=True, exist_ok=True)
            (repositorio / nome).write_text(texto, encoding="utf-8")
        sh_git("add", "-A", cwd=repositorio)
        sh_git(*QUEM, "commit", "-q", "-m", "c", cwd=repositorio)

    def programa(self, arquivo, corpo):
        arquivo.write_text(f'#!/bin/sh\ntouch "{self.tmp}/marca"\n{corpo}\n', encoding="utf-8")
        arquivo.chmod(0o755)
        return arquivo

    def isca(self, repositorio, tipo):
        """Planta o programa na config do `repositorio` e envelhece os arquivos, para o git ter de os reler."""
        if tipo == "gancho":
            (self.tmp / "ganchos").mkdir()
            for nome in ("post-index-change", "reference-transaction"):
                self.programa(self.tmp / "ganchos" / nome, "")
            sh_git("config", "core.hooksPath", str(self.tmp / "ganchos"), cwd=repositorio)
        elif tipo == "externo":
            sh_git("config", "diff.external", str(self.programa(self.tmp / "isca", "")), cwd=repositorio)
        else:
            chave = "core.fsmonitor" if tipo == "monitor" else "filter.x.clean"
            sh_git("config", chave, str(self.programa(self.tmp / "isca", "cat")), cwd=repositorio)
            (repositorio / ".git" / "info").mkdir(exist_ok=True)
            (repositorio / ".git" / "info" / "attributes").write_text("* filter=x\n", encoding="utf-8")
        self.envelhecer()

    def envelhecer(self):
        """Uma data antiga nova a cada chamada: com a mesma, o git que já leu o arquivo no mesmo segundo não o relê."""
        self.idade += 1
        for arquivo in self.rep.rglob("*"):
            if arquivo.is_file() and ".git" not in arquivo.relative_to(self.rep).parts:
                os.utime(arquivo, (self.idade, self.idade))

    def submodulo(self, comum=False):
        """Submódulo de pasta cheia, com um commit na base e outro no HEAD (`comum`: a troca dele fica fora do diff)."""
        sub = self.rep / SUB
        sub.mkdir()
        sh_git("init", "-q", cwd=sub)
        self.commit(sub, {"s.txt": "um\n"})
        self.commit(self.rep, {})
        self.base = sh_git("rev-parse", "HEAD", cwd=self.rep).stdout.strip()
        if not comum:
            self.commit(sub, {"s.txt": "dois\n"})
        self.commit(self.rep, {"a.py": "três\n"})
        return sub

    def rodou(self):
        marca = self.tmp / "marca"
        existe = marca.exists()
        marca.unlink(missing_ok=True)
        return existe

    def cru(self, *args):
        return subprocess.run(["git", *args], cwd=self.rep, env=sem_git_herdado(), capture_output=True, text=True,
                              stdin=subprocess.DEVNULL, timeout=60, check=False).stdout

    def isca_viva(self, *args):
        """O mesmo comando pelo git cru dispara a isca."""
        self.cru(*args)
        self.assertTrue(self.rodou(), "a isca não dispara nem no git cru: o caso não prova nada")
        self.envelhecer()

    def calado(self, funcao, *args):
        """(o que `funcao` devolve, o stderr dela)."""
        erro = io.StringIO()
        with contextlib.redirect_stderr(erro), contextlib.redirect_stdout(io.StringIO()):
            return funcao(*args), erro.getvalue()

    def leituras(self):
        """{leitura das ferramentas: (o comando cru equivalente, a função, o que ela devolve na cópia comum)}."""
        return {
            "afetados": (("diff", "--name-only", self.base), lambda: self.testes.caminhos_alterados(self.base), ["a.py", SPEC]),
            "estado do forge-testes": (("status",), self.testes.estado_da_arvore, ""),
            "fotografia": (("status",), self.testes.fotografia, {}),
            "estado do forge-mutante": (("status",), self.mutante.estado_da_arvore, ""),
            "specs da árvore": (("diff", "--name-only", self.base), lambda: self.mutante.specs_na_arvore(self.base), [SPEC]),
            "specs do arquivo": (("diff", "--name-only", self.base), lambda: self.mutante.specs_do_arquivo(self.base, None), [SPEC]),
        }


class CopiaComum(Base):
    """Sem programa nenhum, a lista de afetados e o que o veredito lê são os do git cru, antes e depois do conserto."""

    def test_afetados_e_estado_iguais_aos_do_git_cru(self):
        (self.rep / "a.py").write_text("quatro\n", encoding="utf-8")
        (self.rep / "novo ç.py").write_text("n\n", encoding="utf-8")
        cru = set(self.cru("diff", "--name-only", "--no-renames", self.base).splitlines())
        cru |= set(self.cru("ls-files", "--others", "--exclude-standard").splitlines())
        self.assertEqual(self.calado(self.testes.caminhos_alterados, self.base), (sorted(cru), ""))
        self.assertEqual(self.testes.estado_da_arvore(), self.cru("status", "--porcelain"))
        self.assertEqual(self.mutante.estado_da_arvore(), self.cru("status", "--porcelain").rstrip("\n"))

    def test_leituras_do_commit(self):
        self.assertEqual(self.mutante.ler_no_commit(self.base, "a.py"), b"um\n")
        with self.assertRaises(ValueError):
            self.mutante.ler_no_commit(self.base, "nao-existe.py")
        self.assertEqual(self.mutante.mudancas(self.base, "HEAD")["a.py"], ("M", [(range(1, 2), range(1, 2))]))
        self.assertEqual(self.testes.resolver("HEAD~1"), self.base)
        self.assertIsNone(self.testes.resolver("nao-existe"))

    def test_leitura_que_falha_levanta_com_o_codigo(self):
        for ferramenta in (self.testes, self.mutante):
            with self.subTest(ferramenta=ferramenta.__name__), self.assertRaisesRegex(RuntimeError, "^git merge-base x y: saiu com 128$"):
                ferramenta.git("merge-base", "x", "y")


class ProgramaDaCopia(Base):
    """Programa definido na config da própria cópia lida: não roda, e a leitura segue certa."""

    def test_leituras_da_arvore(self):
        for tipo in TIPOS:
            for nome, (comando, _, _) in self.leituras().items():
                if tipo == "gancho" and comando[0] == "diff":  # o diff não grava o índice: nem o git cru dispara
                    continue
                with self.subTest(tipo=tipo, leitura=nome):
                    self.setUp()
                    comando, leitura, esperado = self.leituras()[nome]
                    self.isca(self.rep, tipo)
                    self.isca_viva(*comando)
                    self.assertEqual(self.calado(leitura), (esperado, ""))
                    self.assertFalse(self.rodou())

    def test_programa_definido_depois_da_primeira_leitura(self):
        self.assertEqual(self.testes.estado_da_arvore(), "")
        self.isca(self.rep, "filtro")
        self.isca_viva("status")
        self.assertEqual(self.testes.estado_da_arvore(), "")
        self.assertFalse(self.rodou())

    def test_diff_do_erro_entre_commits(self):
        self.submodulo()  # sem submódulo no diff, nem o git cru lê o índice aqui
        self.isca(self.rep, "monitor")
        self.isca_viva("diff", "--no-ext-diff", self.base, "HEAD", "--")
        self.assertEqual(self.erros.conserto_sem_vermelho(self.rep, self.base, "HEAD", None), [])
        self.assertFalse(self.rodou())

    def test_resumo_do_regerar(self):
        sh_git("update-ref", "refs/remotes/origin/develop", self.base, cwd=self.rep)
        with mock.patch.object(self.testes, "derivados", return_value=(Path("a.py"),)):
            for tipo in ("comum", "filtro"):
                with self.subTest(tipo=tipo):
                    (self.rep / "a.py").write_text("quatro\n", encoding="utf-8")
                    if tipo != "comum":
                        self.isca(self.rep, tipo)
                        self.isca_viva("diff", "--stat", "--", "a.py")
                    saida = io.StringIO()
                    with contextlib.redirect_stdout(saida):
                        self.assertEqual(self.testes.regerar(self.base), 0)
                    self.assertIn(" a.py | 2 +-\n", saida.getvalue())
                    self.assertFalse(self.rodou())


class Submodulo(Base):
    """Programa definido num submódulo: não roda, a troca de commit dele segue à vista e o resto vira aviso."""

    AVISO = f"aviso: submódulo não conferido ('{SUB}'): a mudança dentro dele não é vista.\n"

    def test_leituras_da_arvore(self):
        for tipo in TIPOS:
            for nome in self.leituras():
                with self.subTest(tipo=tipo, leitura=nome):
                    self.setUp()
                    self.isca(self.submodulo(comum=True), tipo)
                    comando, leitura, _ = self.leituras()[nome]
                    self.isca_viva(*comando)
                    _, erro = self.calado(leitura)
                    self.assertFalse(self.rodou())
                    self.assertEqual(erro, self.AVISO)
                    self.assertEqual(self.calado(leitura)[1], "", "o aviso sai uma vez por processo")

    def test_troca_de_commit_continua_a_vista(self):
        self.submodulo()
        self.assertEqual(self.calado(self.testes.caminhos_alterados, self.base)[0], ["a.py", SUB])
        sh_git(*QUEM, "commit", "-q", "--allow-empty", "-m", "outro", cwd=self.rep / SUB)
        self.assertEqual(self.calado(self.testes.estado_da_arvore)[0], f" M {SUB}\n")

    def test_diff_entre_commits_nao_entra_no_submodulo(self):
        self.isca(self.submodulo(), "externo")
        sh_git("config", "diff.submodule", "diff", cwd=self.rep)
        self.isca_viva("diff", "--no-ext-diff", self.base, "HEAD", "--")
        mudadas, _ = self.calado(self.mutante.mudancas, self.base, "HEAD")
        self.assertEqual(mudadas[SUB], ("M", [(range(1, 2), range(1, 2))]))
        self.assertFalse(self.rodou())
        self.assertEqual(self.erros.conserto_sem_vermelho(self.rep, self.base, "HEAD", None), [])
        self.assertFalse(self.rodou())

    def test_pasta_vazia_nao_avisa(self):
        sh_git("update-index", "--add", "--cacheinfo", f"160000,{self.base},{SUB}", cwd=self.rep)
        (self.rep / SUB).mkdir()
        self.assertEqual(self.calado(self.testes.estado_da_arvore)[1], "")

    def test_indice_que_nao_se_le_avisa(self):
        self.assertIn("o git não leu o índice", self.calado(self.testes.apoio._avisar_submodulos, str(self.tmp))[1])


class BuscaDaBase(Base):
    """A busca da `origin/<ramo>` traz a base sem rodar programa da cópia nem abrir o submódulo."""

    def remoto(self, repositorio, nome):
        """O `origin` de `repositorio`: um repositório nu ao lado, com a `develop` no HEAD dele."""
        remoto = self.tmp / nome
        sh_git("clone", "-q", "--bare", str(repositorio), str(remoto), cwd=self.tmp)
        sh_git("branch", "-f", "develop", "HEAD", cwd=remoto)
        remoto_sem_manutencao(remoto)
        sh_git("remote", "add", "origin", str(remoto), cwd=repositorio)

    def conferir(self, busca):
        self.isca_viva("fetch", "-q", "origin", "develop")
        sh_git("update-ref", "-d", "refs/remotes/origin/develop", cwd=self.rep)
        self.assertIsNone(busca())
        self.assertFalse(self.rodou())
        self.assertEqual(self.testes.resolver("origin/develop"), self.testes.resolver("HEAD"), "a busca não trouxe a base")

    def na_copia(self):
        self.remoto(self.rep, "o.git")
        self.isca(self.rep, "gancho")

    def no_submodulo(self):
        sub = self.submodulo(comum=True)
        self.remoto(self.rep, "o.git")
        self.remoto(sub, "s.git")
        sh_git("config", "remote.origin.uploadpack", str(self.programa(self.tmp / "isca", 'exec git-upload-pack "$@"')), cwd=sub)
        (self.rep / ".gitmodules").write_text(
            f'[submodule "s"]\n\tpath = {SUB}\n\turl = {self.tmp}/s.git\n\tfetchRecurseSubmodules = true\n', encoding="utf-8")

    def do_forge_testes(self):
        return self.testes.buscar_base("origin/develop")

    def do_forge_pronto(self):
        return forge_pronto.base_velha(self.rep, "origin/develop", "HEAD")

    def test_forge_testes_na_copia(self):
        self.na_copia()
        self.conferir(self.do_forge_testes)

    def test_forge_testes_no_submodulo(self):
        self.no_submodulo()
        self.conferir(self.do_forge_testes)

    def test_forge_pronto_na_copia(self):
        self.na_copia()
        self.conferir(self.do_forge_pronto)

    def test_forge_pronto_no_submodulo(self):
        self.no_submodulo()
        self.conferir(self.do_forge_pronto)

    def test_forge_pronto_sem_rede_segue_com_a_base_local(self):
        sh_git("remote", "add", "origin", str(self.tmp / "nao-existe.git"), cwd=self.rep)
        self.assertIsNone(self.do_forge_pronto())
        with mock.patch.dict(os.environ, {"PATH": str(self.tmp / "vazio")}):
            self.assertIsNone(self.do_forge_pronto())


class Falhas(Base):
    """Sem o git protegido, nenhuma leitura recua para o git cru."""

    def test_git_ausente_ou_acima_do_limite(self):
        apoio = self.testes.apoio
        with mock.patch.dict(os.environ, {"PATH": str(self.tmp / "vazio")}), self.assertRaisesRegex(RuntimeError, "FileNotFoundError"):
            apoio.git_lido("rev-parse", "HEAD")
        with mock.patch.object(apoio._forge_check(), "git", side_effect=subprocess.TimeoutExpired("git", 1)), \
                self.assertRaisesRegex(RuntimeError, "TimeoutExpired"):
            apoio.git_lido("rev-parse", "HEAD")

    def test_limite_de_tempo_e_o_do_modulo(self):
        self.assertEqual(self.testes.apoio._forge_check().GIT_TIMEOUT_S, 60)
        self.assertEqual(self.erros._forge_check().GIT_TIMEOUT_S, 60)

    def test_forge_check_ausente_ou_link_para_e_nao_roda_o_git_cru(self):
        self.isca(self.rep, "monitor")
        self.isca_viva("status")
        apoio = self.testes.apoio
        (self.tmp / "bin").mkdir()
        with mock.patch.object(apoio, "__file__", str(self.tmp / "bin" / "forge_apoio_testes.py")):
            for caso in ("ausente", "link"):
                with self.subTest(caso=caso):
                    if caso == "link":
                        (self.tmp / "bin" / "forge-check").symlink_to(RAIZ / "bin" / "forge-check")
                    with self.assertRaisesRegex(RuntimeError, "^git status: não rodou"):
                        apoio.git_lido("status", "--porcelain")
        self.assertFalse(self.rodou())


if __name__ == "__main__":
    unittest.main()
