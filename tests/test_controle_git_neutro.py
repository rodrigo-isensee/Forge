"""v049 E1.3678: as leituras do git de bin/forge_controle.py, bin/forge_decisor.py e scripts/suite-paralela.py não rodam programa
definido na cópia lida nem num submódulo dela, devolvem o mesmo de antes na cópia comum e avisam ou recusam o que deixam de ver.

O programa plantado (`apoio_git_armadilha`) só cria um arquivo-marca, sempre em repositório temporário. Cada caso prova antes, com
o git cru, que a isca está viva: sem isso, o teste passaria com uma isca que nunca dispara."""
import contextlib
import importlib.util
import io
import itertools
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from ambiente_git import sem_git_herdado  # noqa: E402
from apoio_git_armadilha import QUEM, env_limpo, sh_git  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "bin"))
import forge_controle as C  # noqa: E402
import forge_decisor as D  # noqa: E402

DOC = "docs/security/p.md"
SUB = "docs/sub"
DATAS = itertools.count(1)  # antiga e nunca repetida: com a data que o índice já guarda, o git não relê o arquivo


def suite():
    """O scripts/suite-paralela.py como módulo novo (o nome tem hífen), com o cache dele vazio."""
    spec = importlib.util.spec_from_file_location("suite_paralela_neutro", RAIZ / "scripts" / "suite-paralela.py")
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


class Base(unittest.TestCase):
    def setUp(self):
        temporaria = tempfile.TemporaryDirectory(prefix="controle-neutro-")
        self.addCleanup(temporaria.cleanup)
        self.tmp = Path(temporaria.name).resolve()
        limpo = env_limpo() | {"HOME": str(self.tmp), "XDG_CONFIG_HOME": str(self.tmp)}
        ambiente = mock.patch.dict(os.environ, limpo, clear=True)
        ambiente.start()
        self.addCleanup(ambiente.stop)
        (self.tmp / ".gitconfig").write_text("[user]\n\tname = t\n\temail = t@t\n", encoding="utf-8")
        # os módulos tiram as `GIT_*`: a config de sistema da máquina só sai por um `git` à frente no PATH
        real = subprocess.run(["sh", "-c", "command -v git"], capture_output=True, text=True, check=True,
                              env=sem_git_herdado()).stdout.strip()
        (self.tmp / "bin").mkdir()
        self.programa(self.tmp / "bin" / "git", f'GIT_CONFIG_NOSYSTEM=1 exec "{real}" "$@"')
        os.environ["PATH"] = f"{self.tmp / 'bin'}{os.pathsep}{os.environ['PATH']}"
        self.rep = self.tmp / "r"
        self.repositorio(self.rep, {DOC: "p\n", "KANBAN.md": "k\n"})
        self.suite = suite()
        self.suite.controle()  # o caminho real, antes de um teste trocar a RAIZ

    @staticmethod
    def programa(arquivo, corpo):
        arquivo.write_text(f"#!/bin/sh\n{corpo}\n", encoding="utf-8")
        arquivo.chmod(0o755)
        return arquivo

    @staticmethod
    def repositorio(pasta, arquivos):
        pasta.mkdir(parents=True, exist_ok=True)
        sh_git("init", "-q", cwd=pasta)
        for nome, texto in arquivos.items():
            (pasta / nome).parent.mkdir(parents=True, exist_ok=True)
            (pasta / nome).write_text(texto, encoding="utf-8")
        sh_git("add", "-A", cwd=pasta)
        sh_git(*QUEM, "commit", "-q", "-m", "c", cwd=pasta)

    def isca(self, repositorio, tipo):
        """Planta o programa na config do `repositorio` e envelhece os arquivos, para o git ter de os reler."""
        programa = self.programa(self.tmp / "isca", f'touch "{self.tmp}/marca"\ncat')
        if tipo == "monitor":
            sh_git("config", "core.fsmonitor", str(programa), cwd=repositorio)
        elif tipo == "filtro":
            sh_git("config", "filter.x.clean", str(programa), cwd=repositorio)
            (repositorio / ".git" / "info").mkdir(exist_ok=True)
            (repositorio / ".git" / "info" / "attributes").write_text("* filter=x\n", encoding="utf-8")
        else:
            (self.tmp / "ganchos").mkdir()
            self.programa(self.tmp / "ganchos" / "post-index-change", f'touch "{self.tmp}/marca"')
            sh_git("config", "core.hooksPath", str(self.tmp / "ganchos"), cwd=repositorio)
        self.envelhecer(repositorio)

    @staticmethod
    def envelhecer(repositorio):
        data = next(DATAS)
        for arquivo in repositorio.rglob("*"):
            if arquivo.is_file() and ".git" not in arquivo.relative_to(repositorio).parts:
                os.utime(arquivo, (data, data))

    def objeto_ausente(self, objeto):
        """Clone parcial de brinquedo: falta o `objeto`, e quem o buscaria é o programa plantado (sai sem responder)."""
        programa = self.programa(self.tmp / "isca-busca", f'touch "{self.tmp}/marca"\nexit 1')
        sha = sh_git("rev-parse", objeto, cwd=self.rep).stdout.strip()
        (self.rep / ".git" / "objects" / sha[:2] / sha[2:]).unlink()
        for chave, valor in (("core.repositoryformatversion", "1"), ("extensions.partialClone", "o"), ("remote.o.promisor", "true"),
                             ("remote.o.url", str(self.tmp)), ("remote.o.uploadpack", str(programa))):
            sh_git("config", chave, valor, cwd=self.rep)

    def submodulo(self, em=SUB):
        """Repositório registrado no índice como submódulo, com a pasta cheia."""
        self.repositorio(self.rep / em, {"a.md": "a\n"})
        sh_git("add", em, cwd=self.rep)
        sh_git(*QUEM, "commit", "-q", "-m", "sub", cwd=self.rep)
        return self.rep / em

    def rodou(self):
        marca = self.tmp / "marca"
        existe = marca.exists()
        marca.unlink(missing_ok=True)
        return existe

    def isca_viva(self, *args):
        """O mesmo comando pelo git cru dispara a isca."""
        subprocess.run(["git", *args], cwd=self.rep, env=sem_git_herdado(), capture_output=True, stdin=subprocess.DEVNULL,
                       timeout=60, check=False)
        self.assertTrue(self.rodou(), "a isca não dispara nem no git cru: o caso não prova nada")
        self.envelhecer(self.rep)

    def status(self):
        """`status_da_arvore` da suíte sobre o brinquedo: (código, saída)."""
        return self.suite.status_da_arvore(self.rep)[:2]

    def estado(self):
        """`estado_da_arvore` da suíte sobre o brinquedo: (código, saída), o que foi ao stderr."""
        erro = io.StringIO()
        with mock.patch.object(self.suite, "RAIZ", self.rep), contextlib.redirect_stderr(erro):
            return self.suite.estado_da_arvore()[0], erro.getvalue()


class ProgramaDaCopia(Base):
    """Programa definido na config da própria cópia lida: não roda, e a leitura segue certa."""

    def conferir(self, comando, leitura, esperado):
        for tipo in ("monitor", "filtro", "gancho"):
            with self.subTest(tipo=tipo):
                self.setUp()
                self.isca(self.rep, tipo)
                self.isca_viva(*comando)
                self.assertEqual(leitura(), esperado)
                self.assertFalse(self.rodou())

    def test_mudados_do_controle(self):
        self.conferir(("status",), lambda: C._mudados(self.rep), [])

    def test_parecer_do_decisor(self):
        self.conferir(("diff", "--quiet", "HEAD", "--", DOC), lambda: D.parecer_no_git(self.rep, DOC), "p\n")

    def test_status_da_suite(self):
        self.conferir(("status",), self.status, (0, b""))

    def test_estado_da_suite(self):
        self.conferir(("status",), self.estado, ((0, ""), ""))

    def test_hash_da_suite(self):
        esperado = self.suite.hash_da_arvore(self.rep)  # só dos objetos: igual em todo brinquedo novo
        self.assertIsNotNone(esperado)
        self.conferir(("status",), lambda: self.suite.hash_da_arvore(self.rep), esperado)

    def test_programa_definido_depois_da_primeira_leitura(self):
        self.assertEqual(self.status(), (0, b""))
        self.isca(self.rep, "filtro")
        self.isca_viva("status")
        self.assertEqual(self.status(), (0, b""))
        self.assertFalse(self.rodou())

    def test_programa_definido_depois_do_primeiro_estado_da_suite(self):
        self.assertEqual(self.estado(), ((0, ""), ""))
        self.isca(self.rep, "filtro")
        self.isca_viva("status")
        self.assertEqual(self.estado(), ((0, ""), ""))
        self.assertFalse(self.rodou())


class ComparadorDaCopia(Base):
    """Comparador definido na config da cópia ou do submódulo: não roda nem responde "igual" no lugar do git, e o parecer mudado
    não confirma."""

    def configurar(self, repositorio, *config, atributos=""):
        """Grava as chaves no `repositorio`; a de valor None recebe o programa plantado."""
        comparador = self.programa(self.tmp / "comparador", f'touch "{self.tmp}/marca"')
        for chave, valor in config:
            sh_git("config", chave, valor or str(comparador), cwd=repositorio)
        (repositorio / ".git" / "info").mkdir(exist_ok=True)
        (repositorio / ".git" / "info" / "attributes").write_text(atributos, encoding="utf-8")

    def conferir(self):
        self.isca_viva("diff", "--quiet", "HEAD", "--", DOC)
        texto = D.parecer_no_git(self.rep, DOC)
        self.assertFalse(self.rodou())
        self.assertIsNone(texto)

    def test_comparador_geral(self):
        (self.rep / DOC).write_text("q\n", encoding="utf-8")
        self.configurar(self.rep, ("diff.external", None), ("diff.trustExitCode", "true"))
        self.conferir()

    def test_comparador_por_atributo(self):
        (self.rep / DOC).write_text("q\n", encoding="utf-8")
        self.configurar(self.rep, ("diff.x.command", None), ("diff.x.trustExitCode", "true"), atributos="* diff=x\n")
        self.conferir()

    def test_parecer_trocado_por_submodulo_com_comparador(self):
        (self.rep / DOC).unlink()
        self.repositorio(self.rep / DOC, {"a.md": "a\n"})
        sh_git("add", DOC, cwd=self.rep)
        self.configurar(self.rep / DOC, ("diff.external", None), ("diff.x.textconv", None), atributos="* diff=x\n")
        self.configurar(self.rep, ("diff.submodule", "diff"))
        self.conferir()


class ObjetoAusente(Base):
    """Clone parcial: a leitura falha fechada em vez de rodar o programa que buscaria o objeto."""

    def test_parecer_do_decisor(self):
        self.objeto_ausente(f"HEAD:{DOC}")
        self.isca_viva("cat-file", "blob", f"HEAD:{DOC}")
        self.assertIsNone(D.parecer_no_git(self.rep, DOC))
        self.assertFalse(self.rodou())

    def test_hash_da_suite(self):
        self.objeto_ausente("HEAD:docs")
        self.isca_viva("ls-tree", "-r", "HEAD")
        self.assertIsNone(self.suite.hash_da_arvore(self.rep))
        self.assertFalse(self.rodou())

    def test_salvar_do_controle(self):
        self.objeto_ausente("HEAD:docs")
        (self.rep / "KANBAN.md").write_text("k2\n", encoding="utf-8")
        self.isca_viva("ls-tree", "-r", "HEAD")
        antes = sh_git("rev-parse", "HEAD", cwd=self.rep).stdout
        self.assertEqual(C.salvar(self.rep)[0], "erro")
        self.assertFalse(self.rodou())
        self.assertEqual(sh_git("rev-parse", "HEAD", cwd=self.rep).stdout, antes)


class Submodulo(Base):
    """Programa definido num submódulo: não roda, e o conteúdo que deixou de ser lido vira recusa ou aviso."""

    def test_salvar_recusa_e_nao_roda(self):
        for tipo in ("monitor", "filtro", "gancho"):
            with self.subTest(tipo=tipo):
                self.setUp()
                self.isca(self.submodulo(), tipo)
                self.isca_viva("status")
                self.assertEqual(C.salvar(self.rep), ("nao-verificavel", f"submódulo não conferido: {SUB}"))
                self.assertFalse(self.rodou())

    def test_salvar_ignora_submodulo_fora_dos_caminhos(self):
        self.submodulo("fora/sub")
        self.assertEqual(C.salvar(self.rep), ("nada", "nada mudou"))
        (self.rep / "KANBAN.md").write_text("k2\n", encoding="utf-8")
        self.assertEqual(C.salvar(self.rep)[0], "salvo")

    def test_salvar_com_a_pasta_do_submodulo_vazia_segue(self):
        self.submodulo()
        self.esvaziar()
        self.assertEqual(C.salvar(self.rep), ("nada", "nada mudou"))

    def test_salvar_grava_a_remocao_do_submodulo_de_pasta_apagada(self):
        shutil.rmtree(self.submodulo())
        self.assertEqual(C.salvar(self.rep)[0], "salvo")
        self.assertEqual(sh_git("ls-tree", "-r", "--name-only", "HEAD", cwd=self.rep).stdout.split(), ["KANBAN.md", DOC])

    def test_arquivo_no_lugar_do_submodulo_nao_conta_como_vazio(self):
        shutil.rmtree(self.submodulo())
        (self.rep / SUB).write_text("a\n", encoding="utf-8")
        self.assertEqual(C.submodulos_nao_conferidos(self.rep), [SUB])

    def test_salvar_sem_o_indice_e_erro(self):
        with mock.patch.object(C, "submodulos_nao_conferidos", return_value=None):
            self.assertEqual(C.salvar(self.rep), ("erro", "git ls-files falhou"))

    def test_leitura_do_indice_que_falha_nao_vira_lista_vazia(self):
        self.assertEqual(C.submodulos_nao_conferidos(self.rep), [])
        self.assertIsNone(C.submodulos_nao_conferidos(self.tmp / "nao-existe"))

    def test_parecer_trocado_por_submodulo_nao_confirma(self):
        for tipo in ("monitor", "filtro"):  # só o filtro cai sem a guarda: o monitor o `git()` já desliga
            with self.subTest(tipo=tipo):
                self.setUp()
                (self.rep / DOC).unlink()
                self.repositorio(self.rep / DOC, {"a.md": "a\n"})
                sh_git("add", DOC, cwd=self.rep)
                self.isca(self.rep / DOC, tipo)
                self.isca_viva("diff", "--quiet", "HEAD", "--", DOC)
                self.assertIsNone(D.parecer_no_git(self.rep, DOC))
                self.assertFalse(self.rodou())

    def quadro_desfeito(self, tipo):
        """O quadro mudado só no índice, com a isca num submódulo fora de `CAMINHOS`: o commit dele sairia vazio."""
        self.isca(self.submodulo("fora/sub"), tipo)
        (self.rep / "KANBAN.md").write_text("k2\n", encoding="utf-8")
        sh_git("add", "KANBAN.md", cwd=self.rep)
        (self.rep / "KANBAN.md").write_text("k\n", encoding="utf-8")
        self.isca_viva("commit", "-q", "-m", "x", "--only", "--", "KANBAN.md")
        return sh_git("rev-parse", "HEAD", cwd=self.rep).stdout

    def test_salvar_sem_diferenca_do_head_e_nada_e_nao_roda(self):
        for tipo in ("monitor", "filtro", "gancho"):
            with self.subTest(tipo=tipo):
                self.setUp()
                antes = self.quadro_desfeito(tipo)
                resultado = C.salvar(self.rep)
                self.assertFalse(self.rodou())  # primeiro: sem o conserto, é a isca que derruba o caso
                self.assertEqual(resultado, ("nada", "nada mudou"))
                self.assertEqual(sh_git("rev-parse", "HEAD", cwd=self.rep).stdout, antes)

    def test_commit_que_fica_vazio_depois_da_conferencia_nao_roda(self):
        self.quadro_desfeito("monitor")
        with mock.patch.object(C, "igual_ao_head", return_value=False):  # a pasta mudou entre a conferência e o commit
            self.assertEqual(C.salvar(self.rep)[0], "salvo")
        self.assertFalse(self.rodou())

    def test_salvar_com_mudanca_e_submodulo_fora_salva_e_nao_roda(self):
        self.quadro_desfeito("monitor")
        (self.rep / "KANBAN.md").write_text("k3\n", encoding="utf-8")
        self.assertEqual(C.salvar(self.rep)[0], "salvo")
        self.assertFalse(self.rodou())
        self.assertEqual(sh_git("show", "HEAD:KANBAN.md", cwd=self.rep).stdout, "k3\n")

    def test_suite_avisa_nao_reusa_e_nao_roda(self):
        for tipo in ("monitor", "filtro"):  # só o filtro cai sem a guarda: o monitor o `git()` já desliga
            with self.subTest(tipo=tipo):
                self.setUp()
                self.isca(self.submodulo(), tipo)
                self.isca_viva("status")
                self.assertEqual(self.suite.status_da_arvore(self.rep), (0, b"", [SUB]))
                self.assertIsNone(self.suite.hash_da_arvore(self.rep))
                self.assertFalse(self.rodou())

    def test_estado_da_suite_com_submodulo_nao_roda(self):
        for tipo in ("monitor", "filtro"):
            with self.subTest(tipo=tipo):
                self.setUp()
                self.isca(self.submodulo(), tipo)
                self.isca_viva("status")
                self.assertEqual(self.estado(), ((0, ""), ""))
                self.assertFalse(self.rodou())

    def test_troca_de_commit_do_submodulo_continua_a_vista(self):
        sub = self.submodulo()
        sh_git(*QUEM, "commit", "-q", "--allow-empty", "-m", "outro", cwd=sub)
        self.assertEqual(self.status(), (0, f" M {SUB}\n".encode()))
        self.assertEqual(C._mudados(self.rep), [SUB])

    def test_troca_de_commit_do_submodulo_aparece_no_estado_da_suite(self):
        sub = self.submodulo()
        sh_git(*QUEM, "commit", "-q", "--allow-empty", "-m", "outro", cwd=sub)
        self.assertEqual(self.estado()[0], (0, f" M {SUB}\n"))

    def esvaziar(self):
        sh_git("rm", "-rq", "--cached", ".", cwd=self.rep / SUB)
        for raiz, pastas, arquivos in os.walk(self.rep / SUB, topdown=False):
            for nome in arquivos:
                (Path(raiz) / nome).unlink()
            for nome in pastas:
                (Path(raiz) / nome).rmdir()


class DuranteASuite(Base):
    """O que muda entre as duas leituras da árvore reprova, também no que o `git status` protegido não vê, e nenhum programa roda."""

    def conferir(self, mudar=lambda: None):
        """As reprovações da conferência com `mudar()` entre as duas leituras; a marca que a própria mudança deixa não conta."""
        with mock.patch.object(self.suite, "RAIZ", self.rep):
            antes = self.suite.estado_da_arvore()
            self.assertFalse(self.rodou())
            mudar()
            self.rodou()
            erros = self.suite.conferir_arvore(antes, self.suite.estado_da_arvore())
        self.assertFalse(self.rodou())
        return erros

    def cheio(self, em=SUB):
        """Submódulo com pasta, atalho para fora dele e fila (abri-la prenderia a leitura)."""
        sub = self.submodulo(em)
        (sub / "pasta").mkdir()
        (sub / "pasta" / "b.md").write_text("b\n", encoding="utf-8")
        (self.tmp / "fora").mkdir(exist_ok=True)
        (self.tmp / "fora" / "c.md").write_text("c\n", encoding="utf-8")
        (sub / "atalho").symlink_to(self.tmp / "fora")
        os.mkfifo(sub / "fila")
        return sub

    def trocar_atalho(self, sub):
        (sub / "atalho").unlink()
        (sub / "atalho").symlink_to(self.tmp)

    def test_mudanca_dentro_do_submodulo_reprova_e_nao_roda(self):
        mudancas = {
            "editado": (lambda sub: (sub / "a.md").write_text("z\n", encoding="utf-8"), "a.md"),
            "criado": (lambda sub: (sub / "pasta" / "novo").write_text("n\n", encoding="utf-8"), "pasta/novo"),
            "apagado": (lambda sub: (sub / "a.md").unlink(), "a.md"),
            "modo": (lambda sub: (sub / "a.md").chmod(0o755), "a.md"),
            "atalho": (self.trocar_atalho, "atalho"),
            "índice": (lambda sub: sh_git("rm", "-q", "--cached", "a.md", cwd=sub), ".git/index"),
        }
        for tipo, (nome, (mudar, caminho)) in itertools.product(("monitor", "filtro"), mudancas.items()):
            with self.subTest(tipo=tipo, mudanca=nome):
                self.setUp()
                sub = self.cheio()
                self.isca(sub, tipo)
                self.isca_viva("status")
                self.assertEqual(self.conferir(lambda mudar=mudar, sub=sub: mudar(sub)),
                                 [f"o conteúdo mudou durante a suíte: {SUB}/{caminho}"])

    def test_indice_do_submodulo_com_a_pasta_do_git_fora_dele(self):
        sub = self.submodulo()
        (self.rep / ".git" / "modules").mkdir()
        (sub / ".git").rename(self.rep / ".git" / "modules" / "sub")
        (sub / ".git").write_text("gitdir: ../../.git/modules/sub\n", encoding="utf-8")
        self.assertEqual(self.conferir(), [])
        self.assertEqual(self.conferir(lambda: sh_git("rm", "-q", "--cached", "a.md", cwd=sub)),
                         ["o conteúdo mudou durante a suíte: .git/modules/sub/index"])

    def test_submodulo_dentro_de_submodulo(self):
        sub = self.submodulo()
        self.repositorio(sub / "neto", {"a.md": "a\n"})
        self.assertEqual(self.conferir(lambda: (sub / "neto" / "a.md").write_text("z\n", encoding="utf-8")),
                         [f"o conteúdo mudou durante a suíte: {SUB}/neto/a.md"])
        self.assertEqual(self.conferir(lambda: sh_git("rm", "-q", "--cached", "a.md", cwd=sub / "neto")),
                         [f"o conteúdo mudou durante a suíte: {SUB}/neto/.git/index"])
        erros = self.conferir(lambda: sh_git(*QUEM, "commit", "-q", "--allow-empty", "-m", "outro", cwd=sub / "neto"))
        self.assertEqual(len(erros), 1)
        self.assertIn(f"{SUB}/neto/.git/refs/heads/", erros[0])

    def test_regra_de_ignorar_do_submodulo_mudada_reprova(self):
        sub = self.submodulo()
        (sub / ".git" / "info").mkdir(exist_ok=True)
        self.assertEqual(self.conferir(lambda: (sub / ".git" / "info" / "exclude").write_text("nada\n", encoding="utf-8")),
                         [f"o conteúdo mudou durante a suíte: {SUB}/.git/info/exclude"])

    def test_objeto_novo_no_git_do_submodulo_nao_conta(self):
        sub = self.cheio()
        self.assertEqual(self.conferir(lambda: sh_git("hash-object", "-w", str(self.tmp / "fora" / "c.md"), cwd=sub)), [])

    def test_atalho_no_git_do_submodulo_e_seguido(self):
        """O git segue o atalho posto no lugar do índice, das referências ou dos objetos: o que some no destino reprova."""
        for nome in ("index", "refs", "objects"):
            with self.subTest(nome=nome):
                self.setUp()
                item = self.armado() / ".git" / nome
                destino = item.rename(self.tmp / nome)
                item.symlink_to(destino)
                self.assertEqual(self.conferir(), [])
                erros = self.conferir(lambda destino=destino: destino.unlink() if destino.is_file() else shutil.rmtree(destino))
                self.assertEqual(len(erros), 1)
                self.assertIn(f"o conteúdo mudou durante a suíte: ../{nome}", erros[0])

    def test_atalho_no_git_que_volta_ao_submodulo_reprova(self):
        sub = self.submodulo()
        shutil.rmtree(sub / ".git" / "info", ignore_errors=True)
        (sub / ".git" / "info").symlink_to(sub)
        self.assertEqual(self.conferir(), ["a árvore de trabalho não foi conferida: a leitura dos arquivos falhou"])

    def test_atalho_do_submodulo_nao_e_seguido(self):
        self.cheio()
        self.assertEqual(self.conferir(lambda: (self.tmp / "fora" / "c.md").write_text("z\n", encoding="utf-8")), [])

    def test_atalho_no_lugar_do_submodulo_nao_e_seguido(self):
        sub = self.cheio()
        self.assertNotEqual(self.conferir(lambda: sub.rename(self.tmp / "saiu") and sub.symlink_to(self.tmp / "saiu")), [])
        self.assertEqual(self.conferir(lambda: (self.tmp / "saiu" / "a.md").write_text("z\n", encoding="utf-8")), [])

    def test_arquivo_ja_listado_e_editado_de_novo_reprova(self):
        for nome in ("KANBAN.md", "novo com espaço\te acento é.md"):  # um do índice e um fora dele
            with self.subTest(nome=nome):
                (self.rep / nome).write_text("k2\n", encoding="utf-8")
                self.assertEqual(self.conferir(), [])
                self.assertEqual(self.conferir(lambda nome=nome: (self.rep / nome).write_text("k3\n", encoding="utf-8")),
                                 [f"o conteúdo mudou durante a suíte: {self.suite.neutro(nome)}"])

    def test_arquivo_com_filtro_e_data_vencida_editado_reprova_e_nao_roda(self):
        programa = self.programa(self.tmp / "isca-filtro", f'touch "{self.tmp}/marca"\ntr a-z A-Z')
        sh_git("config", "filter.x.clean", str(programa), cwd=self.rep)
        (self.rep / ".gitattributes").write_text("KANBAN.md filter=x\n", encoding="utf-8")
        (self.rep / "KANBAN.md").write_text("filtrado\n", encoding="utf-8")
        sh_git("add", "-A", cwd=self.rep)
        sh_git(*QUEM, "commit", "-q", "-m", "filtro", cwd=self.rep)
        self.envelhecer(self.rep)
        self.isca_viva("status")
        self.assertEqual(self.estado()[0], (0, " M KANBAN.md\n"))  # sem o filtro, a data vencida já o lista
        self.assertEqual(self.conferir(lambda: self.envelhecer(self.rep)), [])
        self.assertEqual(self.conferir(lambda: (self.rep / "KANBAN.md").write_text("mudado\n", encoding="utf-8")),
                         ["o conteúdo mudou durante a suíte: KANBAN.md"])

    def test_arquivo_com_filtro_que_vira_o_texto_do_indice_reprova(self):
        """O filtro troca `a` por `b`: o arquivo mudado para `b` fica igual ao índice, e só o filtro, que não roda, o acusaria."""
        sh_git("config", "filter.x.clean", "tr a-y b-z", cwd=self.rep)
        (self.rep / ".gitattributes").write_text("KANBAN.md filter=x\n", encoding="utf-8")
        (self.rep / "KANBAN.md").write_text("a\n", encoding="utf-8")
        self.envelhecer(self.rep)
        sh_git("add", "-A", cwd=self.rep)
        sh_git(*QUEM, "commit", "-q", "-m", "filtro", cwd=self.rep)
        self.assertEqual(self.estado()[0], (0, ""))
        self.assertEqual(self.conferir(lambda: (self.rep / "KANBAN.md").write_text("b\n", encoding="utf-8")),
                         ["o conteúdo mudou durante a suíte: KANBAN.md"])

    def commitar(self, nome, texto):
        (self.rep / nome).write_text(texto, encoding="utf-8")
        sh_git("add", "-A", cwd=self.rep)
        sh_git(*QUEM, "commit", "-q", "-m", nome, cwd=self.rep)

    def test_commit_com_filtro_na_config_que_nenhum_arquivo_usa_nao_reprova(self):
        """Uma extensão do git instalada na máquina define o filtro para todo repositório: o commit durante a suíte segue aceito."""
        for onde, atributos in (("--global", ""), ("--local", ""), ("--local", "* -filter\n")):
            with self.subTest(onde=onde, atributos=atributos):
                self.setUp()
                subprocess.run(["git", "config", onde, "filter.lfs.clean", "cat"], cwd=self.rep, env=sem_git_herdado(), check=True)
                self.commitar(".gitattributes", atributos)
                self.assertIn("filter.lfs.clean", subprocess.run(["git", "config", "--list"], cwd=self.rep, env=sem_git_herdado(),
                                                                 capture_output=True, text=True, check=True).stdout)
                self.assertEqual(self.conferir(lambda: self.commitar("novo.txt", "n\n")), [])
                self.assertEqual(self.conferir(lambda: self.commitar("KANBAN.md", "k2\n")), [])

    def test_commit_de_outro_arquivo_com_um_que_usa_o_filtro_nao_reprova(self):
        sh_git("config", "filter.x.clean", "cat", cwd=self.rep)
        self.commitar(".gitattributes", "KANBAN.md filter=x\n")
        self.assertEqual(self.conferir(lambda: self.commitar("novo.txt", "n\n")), [])
        self.assertEqual(self.conferir(lambda: self.commitar("KANBAN.md", "k2\n")), ["o conteúdo mudou durante a suíte: KANBAN.md"])

    def armado(self):
        """Submódulo com o programa plantado vivo: `conferir` prova que ele não roda."""
        sub = self.submodulo()
        self.isca(sub, "monitor")
        self.isca_viva("status")
        return sub

    def aninhar(self, sub, pasta):
        """Registra `pasta`, um repositório dentro do submódulo, no índice dele, e o submódulo no da cópia."""
        for repositorio, nome in ((sub, pasta.name), (self.rep, SUB)):
            sh_git("add", nome, cwd=repositorio)
            sh_git(*QUEM, "commit", "-q", "-m", "aninhado", cwd=repositorio)

    def test_commit_em_worktree_ligada_dentro_do_submodulo_reprova(self):
        sub = self.armado()
        self.repositorio(self.tmp / "principal", {"b.md": "b\n"})
        sh_git("worktree", "add", "-q", "-b", "ligada", str(sub / "ligada"), cwd=self.tmp / "principal")
        self.aninhar(sub, sub / "ligada")
        self.assertEqual(self.conferir(), [])
        self.assertEqual(self.conferir(lambda: sh_git(*QUEM, "commit", "-q", "--allow-empty", "-m", "outro", cwd=sub / "ligada")),
                         ["o conteúdo mudou durante a suíte: ../principal/.git/refs/heads/ligada"])

    def test_pasta_de_trabalho_do_submodulo_desviada_reprova(self):
        sub = self.armado()
        sh_git("config", "core.worktree", "../../sub", cwd=sub)  # a volta à própria pasta, como o `git submodule add` grava
        self.assertEqual(self.conferir(), [])
        falhou = ["a árvore de trabalho não foi conferida: a leitura dos arquivos falhou"]
        sh_git("config", "extensions.worktreeConfig", "true", cwd=sub)
        (self.tmp / "desvio").mkdir()
        for arquivo in ("config.worktree", "config"):
            with self.subTest(arquivo=arquivo):
                sh_git("config", "--file", str(sub / ".git" / arquivo), "core.worktree", str(self.tmp / "desvio"), cwd=self.rep)
                self.assertEqual(self.conferir(lambda: (self.tmp / "desvio" / "a.md").write_text("z\n", encoding="utf-8")), falhou)
                (sub / ".git" / "config.worktree").unlink(missing_ok=True)

    def test_worktree_ligada_ao_submodulo_nao_passa_por_desviada(self):
        """A `core.worktree` da pasta comum é a do principal: o git não a usa na worktree ligada."""
        sub = self.armado()
        sh_git("worktree", "add", "-q", "-b", "ligada", str(sub / "ligada"), cwd=sub)
        sh_git("config", "core.worktree", "../../sub", cwd=sub)
        self.assertEqual(self.conferir(), [])

    def test_config_da_worktree_do_submodulo_mudada_reprova(self):
        sub = self.armado()
        sh_git("config", "extensions.worktreeConfig", "true", cwd=sub)
        self.assertEqual(self.conferir(lambda: sh_git("config", "--worktree", "core.fileMode", "false", cwd=sub)),
                         [f"o conteúdo mudou durante a suíte: {SUB}/.git/config.worktree"])

    def test_objetos_apagados_ou_estragados_reprovam(self):
        def estragar(objetos):
            for arquivo in [a for a in objetos.rglob("*") if a.is_file()]:
                arquivo.chmod(0o644)
                arquivo.write_bytes(b"x")

        for onde, (nome, mudar) in itertools.product(("submódulo", "aninhado", "emprestados"),
                                                     (("apagados", shutil.rmtree), ("estragados", estragar))):
            with self.subTest(onde=onde, mudanca=nome):
                self.setUp()
                sub = self.armado()
                objetos = sub / ".git" / "objects"
                if onde == "aninhado":
                    self.repositorio(sub / "neto", {"b.md": "b\n"})
                    self.aninhar(sub, sub / "neto")
                    objetos = sub / "neto" / ".git" / "objects"
                elif onde == "emprestados":  # como no clone com `--reference`
                    objetos = objetos.rename(self.tmp / "emprestados")
                    (sub / ".git" / "objects" / "info").mkdir(parents=True)
                    (sub / ".git" / "objects" / "info" / "alternates").write_text(f"{objetos}\n", encoding="utf-8")
                    (objetos / "info").mkdir(exist_ok=True)  # as duas pastas se citam: a leitura tem de terminar
                    (objetos / "info" / "alternates").write_text(f"{sub / '.git' / 'objects'}\n", encoding="utf-8")
                self.assertEqual(self.conferir(), [])
                erros = self.conferir(lambda mudar=mudar, objetos=objetos: mudar(objetos))
                self.assertEqual(len(erros), 1)
                self.assertIn(f"o conteúdo mudou durante a suíte: {os.path.relpath(objetos, self.rep)}", erros[0])

    def test_indice_dividido_do_submodulo_apagado_reprova(self):
        sub = self.armado()
        sh_git("update-index", "--split-index", cwd=sub)
        [dividido] = (sub / ".git").glob("sharedindex.*")
        self.assertEqual(self.conferir(dividido.unlink), [f"o conteúdo mudou durante a suíte: {SUB}/.git/{dividido.name}"])

    def test_arquivo_de_fora_citado_na_config_do_submodulo_mudado_reprova(self):
        for chave in ("core.excludesFile", "core.attributesFile", "include.path", "includeIf.gitdir:/x/.path"):
            with self.subTest(chave=chave):
                self.setUp()
                sub = self.armado()
                (self.tmp / "citado").write_text("# a\n", encoding="utf-8")
                sh_git("config", chave, str(self.tmp / "citado"), cwd=sub)
                self.assertEqual(self.conferir(), [])
                self.assertEqual(self.conferir(lambda: (self.tmp / "citado").write_text("# b\n", encoding="utf-8")),
                                 ["o conteúdo mudou durante a suíte: ../citado"])

    def test_config_do_usuario_mudada_reprova_so_com_submodulo(self):
        """O que ela manda ignorar vale também dentro do submódulo; sem submódulo, o próprio `git status` a aplica."""
        subprocess.run(["git", "config", "--global", "core.excludesFile", str(self.tmp / "citado")], env=sem_git_herdado(), check=True)
        for com_submodulo in (False, True):
            if com_submodulo:
                self.armado()
            for nome, xdg in (("citado", str(self.tmp)), ("git/ignore", str(self.tmp)), (".config/git/ignore", "")):
                with self.subTest(com_submodulo=com_submodulo, nome=nome), mock.patch.dict(os.environ, XDG_CONFIG_HOME=xdg):
                    arquivo = self.tmp / nome
                    arquivo.parent.mkdir(parents=True, exist_ok=True)
                    arquivo.write_text("a\n", encoding="utf-8")
                    self.assertEqual(self.conferir(lambda arquivo=arquivo: arquivo.write_text("b\n", encoding="utf-8")),
                                     [f"o conteúdo mudou durante a suíte: ../{nome}"] * com_submodulo)

    def test_leitura_da_config_ou_do_indice_que_falha_reprova(self):
        sh_git("config", "filter.x.clean", "cat", cwd=self.rep)
        real = self.suite._git
        self.assertEqual(self.conferir(), [])
        for passo in ("config", "ls-files"):
            with self.subTest(passo=passo), mock.patch.object(
                    self.suite, "_git", lambda raiz, *a, passo=passo: (1, b"") if a[0] == passo else real(raiz, *a)):
                self.assertEqual(self.conferir(),
                                 ["a árvore de trabalho não foi conferida: a leitura dos arquivos falhou"])

    def test_leitura_que_so_falha_antes_da_suite_reprova(self):
        with mock.patch.object(self.suite, "RAIZ", self.rep):
            depois = self.suite.estado_da_arvore()
            with mock.patch.object(self.suite, "itens_do_git", side_effect=OSError):
                antes = self.suite.estado_da_arvore()
            self.assertEqual(self.suite.conferir_arvore(antes, depois),
                             ["a árvore de trabalho não foi conferida: a leitura dos arquivos falhou"])

    def test_mudanca_que_o_status_mostra_sai_uma_vez_so(self):
        self.assertEqual(self.conferir(lambda: (self.rep / "novo.md").write_text("n\n", encoding="utf-8")),
                         ["a árvore de trabalho mudou durante a suíte (git status):\n?? novo.md\n"])

    def test_arvore_suja_e_parada_nao_reprova(self):
        self.cheio()
        (self.rep / DOC).unlink()
        sh_git("mv", "KANBAN.md", "QUADRO.md", cwd=self.rep)
        self.assertEqual(self.conferir(), [])

    def test_arquivo_no_lugar_do_submodulo_so_reprova_se_muda(self):
        shutil.rmtree(self.submodulo())
        (self.rep / SUB).write_text("a\n", encoding="utf-8")
        self.assertEqual(self.conferir(), [])
        self.assertEqual(self.conferir(lambda: (self.rep / SUB).write_text("z\n", encoding="utf-8")),
                         [f"o conteúdo mudou durante a suíte: {SUB}"])

    def test_pasta_que_nao_da_para_ler_reprova(self):
        self.cheio()
        real = os.scandir

        def negar(caminho):
            if str(caminho).endswith("pasta"):
                raise PermissionError(caminho)
            return real(caminho)

        with mock.patch.object(os, "scandir", negar):  # quem roda como root lê tudo: a recusa é simulada
            self.assertEqual(self.conferir(), ["a árvore de trabalho não foi conferida: a leitura dos arquivos falhou"])


class Falhas(Base):
    """Sem o git protegido, nenhuma leitura recua para o git cru."""

    def test_git_ausente_e_falha(self):
        with mock.patch.dict(os.environ, {"PATH": str(self.tmp / "vazio")}):
            self.assertEqual(C.git_neutro(self.rep, "status"), (1, b""))

    def test_git_que_passa_do_limite_e_falha(self):
        with mock.patch.object(C._forge_check(), "git", side_effect=subprocess.TimeoutExpired("git", 1)):
            self.assertEqual(C.git_neutro(self.rep, "status"), (1, b""))

    def test_limite_de_tempo_e_o_do_modulo(self):
        self.assertEqual(C._forge_check().GIT_TIMEOUT_S, C.LIMITE_S)

    def test_decisor_carrega_o_controle_vizinho_com_outra_pasta_antes_na_busca(self):
        outra = self.tmp / "outra" / "bin"
        outra.mkdir(parents=True)
        (outra / "forge_controle.py").write_text("", encoding="utf-8")  # sem o git_neutro: quem o carregar falha
        spec = importlib.util.spec_from_file_location("forge_decisor_novo", RAIZ / "bin" / "forge_decisor.py")
        novo = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(novo)
        with mock.patch.object(sys, "path", [str(outra), *sys.path]), mock.patch.dict(sys.modules):
            sys.modules.pop("forge_controle", None)  # o já carregado por este teste esconderia a busca
            self.assertEqual(novo.parecer_no_git(self.rep, DOC), "p\n")
        self.assertEqual(Path(novo._controle().__file__), RAIZ / "bin" / "forge_controle.py")

    def test_suite_sem_o_modulo_reprova_e_nao_roda_o_git_cru(self):
        self.isca(self.rep, "monitor")
        self.isca_viva("status")
        nova = suite()
        with mock.patch.object(nova, "RAIZ", self.rep):  # o brinquedo não tem bin/forge_controle.py
            estado = nova.estado_da_arvore()
            self.assertIsNone(nova.hash_da_arvore(self.rep))
            self.assertIsNone(nova.caminho_do_carimbo(self.rep))
        self.assertEqual(estado[0], (1, ""))
        self.assertEqual(nova.conferir_arvore(estado, estado), ["a árvore de trabalho não foi conferida: o git status falhou"])
        self.assertFalse(self.rodou())

    def test_suite_sem_o_indice_reprova(self):
        with mock.patch.object(self.suite.controle(), "submodulos_nao_conferidos", return_value=None):
            self.assertEqual(self.suite.status_da_arvore(self.rep), (1, b"", []))

    def test_hash_da_suite_com_uma_leitura_que_falha_e_nenhum(self):
        real = self.suite._git
        for passo in ("status", "ls-tree", "ls-files"):
            with self.subTest(passo=passo), mock.patch.object(  # o código de erro decide, mesmo com saída
                    self.suite, "_git", lambda raiz, *a, passo=passo: (1, real(raiz, *a)[1]) if a[0] == passo else real(raiz, *a)):
                self.assertIsNone(self.suite.hash_da_arvore(self.rep))

    def test_arvore_conferida_e_igual_nao_acusa(self):
        with mock.patch.object(self.suite, "RAIZ", self.rep):
            estado = self.suite.estado_da_arvore()
        self.assertEqual(self.suite.conferir_arvore(estado, estado), [])


if __name__ == "__main__":
    unittest.main()
