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
    """O que muda entre as duas leituras da árvore reprova, também no que o `git status` protegido não vê, e nenhum programa roda.
    Os casos de submódulo são os que o `git status` cru reprova, medidos lado a lado com ele."""

    ILEGIVEL = "a árvore de trabalho não foi conferida: a leitura dos arquivos falhou em "
    STATUS = f"{SUB}/(git status)"

    def conferir(self, mudar=lambda: None, raiz=None):
        """As reprovações da conferência com `mudar()` entre as duas leituras; a marca que a própria mudança deixa não conta."""
        with mock.patch.object(self.suite, "RAIZ", raiz or self.rep):
            antes = self.suite.estado_da_arvore()
            self.assertFalse(self.rodou())
            mudar()
            self.rodou()
            erros = self.suite.conferir_arvore(antes, self.suite.estado_da_arvore())
        self.assertFalse(self.rodou())
        return erros

    def ilegivel(self, onde, motivo):
        return [f"{self.ILEGIVEL}{onde} ({motivo}); conserte esse caminho e rode de novo"]

    @staticmethod
    def mudou(*caminhos):
        return [f"o conteúdo mudou durante a suíte: {', '.join(caminhos)}"]

    @staticmethod
    def escrever(arquivo, texto="z\n"):
        arquivo.parent.mkdir(parents=True, exist_ok=True)
        arquivo.write_text(texto, encoding="utf-8")

    @staticmethod
    def do_usuario(*args):
        subprocess.run(["git", "config", "--global", *args], env=sem_git_herdado(), check=True)

    def commitar(self, nome, texto, em=None):
        self.escrever((em or self.rep) / nome, texto)
        sh_git("add", "-A", cwd=em or self.rep)
        sh_git(*QUEM, "commit", "-q", "-m", nome, cwd=em or self.rep)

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

    def alvo(self, onde):
        """O repositório a mudar: o submódulo ou o aninhado nele, com o programa plantado no submódulo."""
        sub = self.armado()
        if onde == "submódulo":
            return sub
        self.repositorio(sub / "neto", {"a.md": "a\n"})
        self.aninhar(sub, sub / "neto")
        return sub / "neto"

    def reprova_em_cada(self, trecho, casos):
        """Um subteste por caso, no submódulo e no aninhado, com brinquedo novo: `preparar(repositório)` devolve a mudança (ou nada,
        se o repositório já fica quebrado antes), e a 1.ª reprovação traz o `trecho`."""
        for onde, (nome, preparar) in itertools.product(("submódulo", "aninhado"), casos.items()):
            with self.subTest(onde=onde, caso=nome):
                self.setUp()
                self.assertIn(trecho, self.conferir(preparar(self.alvo(onde)) or (lambda: None))[0])

    def test_mudanca_dentro_do_submodulo_reprova_e_nao_roda(self):
        mudancas = {
            "editado": (lambda sub: self.escrever(sub / "a.md"), "a.md"),
            "criado": (lambda sub: self.escrever(sub / "pasta" / "novo"), "pasta/novo"),
            "apagado": (lambda sub: (sub / "a.md").unlink(), "a.md"),
            "modo": (lambda sub: (sub / "a.md").chmod(0o755), "a.md"),
            "índice": (lambda sub: sh_git("rm", "-q", "--cached", "a.md", cwd=sub), "(git status)"),
        }
        for tipo, (nome, (mudar, caminho)) in itertools.product(("monitor", "filtro"), mudancas.items()):
            with self.subTest(tipo=tipo, mudanca=nome):
                self.setUp()
                sub = self.submodulo()
                self.isca(sub, tipo)
                self.isca_viva("status")
                [erro] = self.conferir(lambda mudar=mudar, sub=sub: mudar(sub))
                self.assertIn(self.mudou(self.STATUS)[0], erro)
                self.assertIn(f"{SUB}/{caminho}", erro)

    def test_submodulo_dentro_de_submodulo(self):
        neto = self.alvo("aninhado")
        self.assertEqual(self.conferir(), [])
        self.assertEqual(self.conferir(lambda: self.escrever(neto / "a.md")),
                         self.mudou(f"{SUB}/neto/(git status)", f"{SUB}/neto/a.md"))
        self.assertEqual(self.conferir(lambda: self.escrever(neto / "a.md", "y\n")), self.mudou(f"{SUB}/neto/a.md"))
        self.assertEqual(self.conferir(lambda: sh_git(*QUEM, "commit", "-q", "--allow-empty", "-m", "outro", cwd=neto)),
                         self.mudou(self.STATUS, f"{SUB}/neto"))

    def test_submodulo_com_a_pasta_do_git_fora_dele(self):
        sub = self.submodulo()
        (self.rep / ".git" / "modules").mkdir()
        (sub / ".git").rename(self.rep / ".git" / "modules" / "sub")
        self.escrever(sub / ".git", "gitdir: ../../.git/modules/sub\n")
        sh_git("config", "core.worktree", "../../../docs/sub", cwd=sub)  # como o `git submodule add` grava
        self.assertEqual(self.conferir(), [])
        self.assertEqual(self.conferir(lambda: self.escrever(sub / "a.md")), self.mudou(self.STATUS, f"{SUB}/a.md"))

    def test_o_que_o_git_status_do_submodulo_nao_mostra_nao_reprova(self):
        """Como na leitura crua: arquivo ignorado, objeto novo e pasta sem repositório."""
        sub = self.armado()
        self.escrever(sub / ".git" / "info" / "exclude", "*.log\n")
        self.assertEqual(self.conferir(lambda: self.escrever(sub / "x.log")), [])
        self.assertEqual(self.conferir(lambda: sh_git("hash-object", "-w", "a.md", cwd=sub)), [])
        (sub / ".git").rename(self.tmp / "saiu")
        self.assertEqual(self.conferir(lambda: self.escrever(sub / "a.md")), [])

    def test_regra_de_ignorar_que_esconde_o_arquivo_novo_do_submodulo_reprova(self):
        esconde = "*.log\n"

        def citada(chave, usuario=False, relativo=False, incluida=False):
            def preparar(alvo):
                self.escrever(alvo / "x.log")
                regra = self.tmp / "regras"
                self.escrever(regra, "#\n")
                valor = os.path.relpath(regra, alvo) if relativo else str(regra)
                if incluida:
                    self.escrever(self.tmp / "incluida", f"[core]\n\texcludesFile = {regra}\n")
                    valor = str(self.tmp / "incluida")
                nome = chave.replace("GIT", str(alvo / ".git"))
                self.do_usuario(nome, valor) if usuario else sh_git("config", nome, valor, cwd=alvo)
                return lambda: self.escrever(regra, esconde)
            return preparar

        def propria(alvo):
            self.escrever(alvo / "x.log")
            return lambda: self.escrever(alvo / ".git" / "info" / "exclude", esconde)

        def por_atalho(alvo):
            self.escrever(alvo / "x.log")
            self.escrever(self.tmp / "regras", "#\n")
            (alvo / ".git" / "info").mkdir(exist_ok=True)
            (alvo / ".git" / "info" / "exclude").unlink(missing_ok=True)
            (alvo / ".git" / "info" / "exclude").symlink_to(self.tmp / "regras")
            return lambda: self.escrever(self.tmp / "regras", esconde)

        self.reprova_em_cada("(git status)", {
                "a do repositório": propria, "a do repositório, por atalho": por_atalho, "citada": citada("core.excludesFile"),
                "citada por caminho relativo": citada("core.excludesFile", relativo=True),
                "citada na config do usuário": citada("core.excludesFile", usuario=True),
                "de config incluída": citada("include.path", incluida=True),
                "de config incluída pela pasta": citada("includeIf.gitdir:GIT.path", incluida=True),
                "de config incluída pelo ramo": citada("includeIf.onbranch:**.path", incluida=True),
                "de config do usuário incluída pela pasta": citada("includeIf.gitdir:GIT.path", usuario=True, incluida=True)})

    def test_repositorio_do_submodulo_estragado_reprova(self):
        """Some ou se estraga durante a suíte o que o git lê do submódulo, também por atalho ou emprestado de outra pasta."""
        def estragar(pasta):
            for arquivo in [a for a in pasta.rglob("*") if a.is_file()]:
                arquivo.chmod(0o644)
                arquivo.write_bytes(b"x")

        def por_atalho(nome, some=shutil.rmtree):
            def preparar(alvo):
                sh_git("repack", "-adq", cwd=alvo)
                destino = (alvo / ".git" / nome).rename(self.tmp / "destino")
                (alvo / ".git" / nome).symlink_to(destino)
                return lambda: some(destino)
            return preparar

        def emprestados(alvo):  # como no clone com `--reference`
            objetos = (alvo / ".git" / "objects").rename(self.tmp / "emprestados")
            self.escrever(alvo / ".git" / "objects" / "info" / "alternates", f"{objetos}\n")
            return lambda: shutil.rmtree(objetos)

        def dividido(alvo):
            sh_git("update-index", "--split-index", cwd=alvo)
            [parte] = (alvo / ".git").glob("sharedindex.*")
            return parte.unlink

        self.reprova_em_cada("a árvore de trabalho não foi conferida", {
                "HEAD ilegível": lambda alvo: lambda: self.escrever(alvo / ".git" / "HEAD"),
                "índice ilegível": lambda alvo: lambda: self.escrever(alvo / ".git" / "index"),
                "índice dividido": dividido,
                "config ilegível": lambda alvo: lambda: self.escrever(alvo / ".git" / "config", "[z\n"),
                "objetos apagados": lambda alvo: lambda: shutil.rmtree(alvo / ".git" / "objects"),
                "objetos estragados": lambda alvo: lambda: estragar(alvo / ".git" / "objects"),
                "objetos emprestados": emprestados,
                "objetos por atalho": por_atalho("objects"), "pacotes por atalho": por_atalho("objects/pack"),
                "referências por atalho": por_atalho("refs")})

    def test_indice_ou_ramo_do_submodulo_que_some_reprova(self):
        self.reprova_em_cada("(git status)", {
                "índice": lambda alvo: (alvo / ".git" / "index").unlink,
                "ramo": lambda alvo: lambda: shutil.rmtree(alvo / ".git" / "refs" / "heads")})

    def test_submodulo_ilegivel_antes_da_suite_e_parado_reprova(self):
        def sem_nada(alvo):
            (alvo / ".git").rename(self.tmp / "saiu")
            (alvo / ".git").mkdir()

        def aponta_para_o_nada(alvo):
            (alvo / ".git").rename(self.tmp / "saiu")
            self.escrever(alvo / ".git", "gitdir: /nao/existe\n")

        self.reprova_em_cada(self.ILEGIVEL + SUB, {
                "HEAD": lambda alvo: self.escrever(alvo / ".git" / "HEAD"),
                "índice": lambda alvo: self.escrever(alvo / ".git" / "index"),
                "objetos": lambda alvo: shutil.rmtree(alvo / ".git" / "objects"),
                "referências": lambda alvo: shutil.rmtree(alvo / ".git" / "refs"),
                "pasta do git vazia": sem_nada, "pasta do git que não existe": aponta_para_o_nada})

    def test_pasta_de_trabalho_do_submodulo_desviada_reprova(self):
        sub = self.armado()
        sh_git("config", "core.worktree", "../../sub", cwd=sub)  # a volta à própria pasta, como o `git submodule add` grava
        self.assertEqual(self.conferir(), [])
        (self.tmp / "desvio").mkdir()
        ilegivel = self.ilegivel(SUB, "submódulo sem repositório legível nele")
        self.assertEqual(self.conferir(lambda: sh_git("config", "core.worktree", str(self.tmp / "desvio"), cwd=sub)), ilegivel)
        self.assertEqual(self.conferir(), ilegivel)

    def test_worktree_ligada_dentro_do_submodulo(self):
        sub = self.armado()
        self.repositorio(self.tmp / "principal", {"b.md": "b\n"})
        sh_git("worktree", "add", "-q", "-b", "ligada", str(sub / "ligada"), cwd=self.tmp / "principal")
        self.aninhar(sub, sub / "ligada")
        self.assertEqual(self.conferir(), [])
        self.assertEqual(self.conferir(lambda: self.escrever(sub / "ligada" / "b.md")),
                         self.mudou(f"{SUB}/ligada/(git status)", f"{SUB}/ligada/b.md"))
        self.assertEqual(self.conferir(lambda: sh_git(*QUEM, "commit", "-q", "--allow-empty", "-m", "outro", cwd=sub / "ligada")),
                         self.mudou(self.STATUS, f"{SUB}/ligada"))

    def test_config_que_a_leitura_protegida_troca_reprova_se_muda(self):
        """O que se lista e o que se ignora valem para a leitura crua do submódulo; a protegida usa opções fixas."""
        for chave, valor in (("status.showUntrackedFiles", "no"), ("diff.ignoreSubmodules", "all")):
            with self.subTest(chave=chave):
                self.setUp()
                self.assertEqual(self.conferir(lambda: self.do_usuario("x.y", "1")), [])  # sem submódulo nem filtro, não conta
                self.escrever(self.alvo("aninhado") / "novo")
                self.assertEqual(self.conferir(lambda chave=chave, valor=valor: self.do_usuario(chave, valor)),
                                 self.mudou("(git config)", f"{SUB}/(git config)", f"{SUB}/neto/(git config)"))

    def test_marca_ou_regra_que_esconde_o_submodulo_sujo_reprova(self):
        for onde in ("submódulo", "aninhado"):
            with self.subTest(onde=onde):
                self.setUp()
                alvo = self.alvo(onde)
                pai = self.rep if onde == "submódulo" else self.rep / SUB
                nome = os.path.relpath(alvo, pai)
                prefixo = "" if onde == "submódulo" else f"{SUB}/"
                self.escrever(alvo / "a.md")
                self.assertEqual(self.conferir(lambda pai=pai, nome=nome: sh_git("update-index", "--assume-unchanged", nome, cwd=pai)),
                                 self.mudou(f"{prefixo}(índice)"))
                regra = f'[submodule "s"]\n\tpath = {nome}\n\turl = ./s\n\tignore = all\n'
                [erro] = self.conferir(lambda pai=pai, regra=regra: self.commitar(".gitmodules", regra, em=pai))
                self.assertIn(".gitmodules" if pai == self.rep else f" M {SUB}\n", erro)  # o commit no submódulo já o muda na cópia

    def test_atalho_no_lugar_do_submodulo_nao_e_seguido(self):
        sub = self.submodulo()
        self.assertNotEqual(self.conferir(lambda: sub.rename(self.tmp / "saiu") and sub.symlink_to(self.tmp / "saiu")), [])
        self.assertEqual(self.conferir(lambda: self.escrever(self.tmp / "saiu" / "a.md")), [])

    def test_arquivo_no_lugar_do_submodulo_so_reprova_se_muda(self):
        shutil.rmtree(self.submodulo())
        self.escrever(self.rep / SUB, "a\n")
        self.assertEqual(self.conferir(), [])
        self.assertEqual(self.conferir(lambda: self.escrever(self.rep / SUB)), self.mudou(SUB))

    def plantar(self, alvo, incluida):
        """Todo programa que a config pode dar ao git, na do `alvo` ou numa que ela inclui; devolve o comando cru que dispara cada um."""
        programa = self.programa(self.tmp / "isca", f'touch "{self.tmp}/marca"\ncat')
        self.programa(self.tmp / "ganchos" / "post-index-change", f'touch "{self.tmp}/marca"')
        config = str(self.tmp / "incluida") if incluida else str(alvo / ".git" / "config")
        iscas = {"monitor": ({"core.fsmonitor": programa}, ("status",)),
                 "filtro": ({"filter.x.clean": programa}, ("status",)),
                 "filtro por processo": ({"filter.x.process": programa}, ("status",)),
                 "gancho": ({"core.hooksPath": self.tmp / "ganchos"}, ("status",)),
                 "comparador": ({"diff.external": programa}, ("diff", "HEAD")),
                 "comparador por texto": ({"diff.x.textconv": programa}, ("diff", "HEAD")),
                 "assinatura": ({"gpg.program": programa, "log.showSignature": "true"}, ("log", "-1"))}
        if incluida:
            sh_git("config", f"includeIf.gitdir:{alvo / '.git'}.path", config, cwd=alvo)
        self.escrever(alvo / ".git" / "info" / "attributes", "* filter=x diff=x\n")
        self.commitar("b.md", "b\n", em=alvo)  # limpo e de data vencida: o git o relê e grava o índice, o que dispara o gancho
        dados = sh_git("cat-file", "commit", "HEAD", cwd=alvo).stdout.replace(
            "\n\n", "\ngpgsig -----BEGIN PGP SIGNATURE-----\n \n eA==\n -----END PGP SIGNATURE-----\n\n", 1)
        self.escrever(self.tmp / "assinado", dados)
        sha = sh_git("hash-object", "-w", "-t", "commit", str(self.tmp / "assinado"), cwd=alvo).stdout.strip()
        sh_git("update-ref", "HEAD", sha, cwd=alvo)
        return config, iscas

    def test_nenhum_programa_da_config_do_submodulo_roda(self):
        for onde, incluida in itertools.product(("submódulo", "aninhado"), (False, True)):
            self.setUp()
            sub = self.submodulo()
            alvo = sub
            if onde == "aninhado":
                self.repositorio(sub / "neto", {"a.md": "a\n"})
                self.aninhar(sub, sub / "neto")
                alvo = sub / "neto"
            (self.tmp / "ganchos").mkdir()
            config, iscas = self.plantar(alvo, incluida)
            self.escrever(alvo / "a.md", "z\n")  # do mesmo tamanho: o git só sabe que mudou se o ler
            for nome, (chaves, comando) in iscas.items():
                with self.subTest(onde=onde, incluida=incluida, programa=nome):
                    for chave, valor in chaves.items():
                        sh_git("config", "--file", config, chave, str(valor), cwd=alvo)
                    self.envelhecer(alvo)
                    subprocess.run(["git", *comando], cwd=alvo, env=sem_git_herdado(), capture_output=True, stdin=subprocess.DEVNULL,
                                   timeout=60, check=False)
                    self.assertTrue(self.rodou(), "a isca não dispara nem no git cru: o caso não prova nada")
                    self.envelhecer(alvo)
                    self.assertEqual(self.conferir(lambda alvo=alvo: self.envelhecer(alvo)), [])
                    for chave in chaves:
                        sh_git("config", "--file", config, "--unset", chave, cwd=alvo)

    def test_arquivo_ja_listado_e_editado_de_novo_reprova(self):
        for nome in ("KANBAN.md", "novo com espaço\te acento é.md"):  # um do índice e um fora dele
            with self.subTest(nome=nome):
                self.escrever(self.rep / nome, "k2\n")
                self.assertEqual(self.conferir(), [])
                self.assertEqual(self.conferir(lambda nome=nome: self.escrever(self.rep / nome, "k3\n")),
                                 self.mudou(self.suite.neutro(nome)))

    def test_arquivo_renomeado_e_editado_reprova(self):
        texto = "".join(f"{i}\n" for i in range(50))
        self.commitar("velho", texto)
        sh_git("mv", "velho", "novo", cwd=self.rep)
        self.escrever(self.rep / "novo", texto + "a\n")
        self.escrever(self.rep / "KANBAN.md", "k2\n")
        self.assertEqual(self.suite.listados("R  novo\0velho\0 M KANBAN.md\0"), ["novo", "KANBAN.md"])
        self.assertEqual(self.estado()[0], (0, " M KANBAN.md\nRM novo\nvelho\n"))
        self.assertEqual(self.conferir(lambda: self.escrever(self.rep / "novo", texto + "b\n")), self.mudou("novo"))
        self.assertEqual(self.conferir(lambda: self.escrever(self.rep / "KANBAN.md", "k3\n")), self.mudou("KANBAN.md"))

    def test_objeto_do_renomeado_do_submodulo_apagado_reprova(self):
        """O git lê o objeto antigo para achar o renomeado: sem ele, a leitura falha, como a crua."""
        sub = self.armado()
        texto = "".join(f"{i}\n" for i in range(50))
        self.commitar("velho", texto, em=sub)
        objeto = sh_git("rev-parse", "HEAD:velho", cwd=sub).stdout.strip()
        sh_git("mv", "velho", "novo", cwd=sub)
        self.commitar_so_no_indice(sub / "novo", texto + "a\n")
        self.assertEqual(self.conferir((sub / ".git" / "objects" / objeto[:2] / objeto[2:]).unlink),
                         self.ilegivel(SUB, "git status falhou no submódulo"))

    def commitar_so_no_indice(self, arquivo, texto):
        self.escrever(arquivo, texto)
        sh_git("add", arquivo.name, cwd=arquivo.parent)

    def filtrado(self, em=None, programa="tr a-y b-z", usuario=False):
        """KANBAN.md (ou a.md do submódulo) com um filtro que troca `a` por `b`, e a data já vencida: o status protegido o lista."""
        em = em or self.rep
        arquivo = em / ("KANBAN.md" if em == self.rep else "a.md")
        self.do_usuario("filter.x.clean", programa) if usuario else sh_git("config", "filter.x.clean", programa, cwd=em)
        self.escrever(em / ".git" / "info" / "attributes", f"{arquivo.name} filter=x\n")
        self.escrever(arquivo, "a\n")
        for comando in (("add", arquivo.name), ("commit", "-q", "-m", "filtro")):
            subprocess.run(["git", *comando], cwd=em, env=sem_git_herdado(), check=True, capture_output=True)
        self.envelhecer(em)
        return arquivo

    def test_arquivo_com_filtro_e_data_vencida_editado_reprova_e_nao_roda(self):
        programa = self.programa(self.tmp / "isca-filtro", f'touch "{self.tmp}/marca"\ntr a-y b-z')
        arquivo = self.filtrado(programa=str(programa))
        self.isca_viva("status")
        self.assertEqual(self.estado()[0], (0, " M KANBAN.md\n"))  # sem o filtro, a data vencida já o lista
        self.assertEqual(self.conferir(lambda: self.envelhecer(self.rep)), [])
        self.assertEqual(self.conferir(lambda: self.escrever(arquivo, "mudado\n")), self.mudou("KANBAN.md"))

    def test_arquivo_com_filtro_que_vira_o_texto_do_indice_reprova(self):
        """O filtro troca `a` por `b`: o arquivo mudado para `b` fica igual ao índice, e só o filtro, que não roda, o acusaria."""
        arquivo = self.filtrado()
        sh_git("add", "KANBAN.md", cwd=self.rep)  # o índice passa a ter a data de agora: o git não relê o arquivo
        self.assertEqual(self.estado()[0], (0, ""))
        self.assertEqual(self.conferir(lambda: self.escrever(arquivo, "b\n")), self.mudou("KANBAN.md"))

    def test_filtro_que_muda_sem_o_arquivo_mudar_reprova(self):
        """A definição na config do usuário, o atributo que escolhe o filtro e o objeto do índice: o status protegido não os distingue."""
        def definicao(arquivo):
            self.do_usuario("filter.x.clean", "cat")

        def atributo(arquivo):
            self.escrever(arquivo.parent / ".git" / "info" / "attributes", f"{arquivo.name} filter=y\n")

        def objeto(arquivo):
            self.escrever(self.tmp / "outro", "zz\n")
            sha = sh_git("hash-object", "-w", str(self.tmp / "outro"), cwd=arquivo.parent).stdout.strip()
            sh_git("update-index", "--cacheinfo", f"100644,{sha},{arquivo.name}", cwd=arquivo.parent)
            sh_git(*QUEM, "commit", "-q", "-m", "outro", cwd=arquivo.parent)

        for com_submodulo, (mudar, onde) in itertools.product((False, True), ((definicao, "(git config)"), (atributo, "(índice)"),
                                                                              (objeto, "(índice)"))):
            with self.subTest(com_submodulo=com_submodulo, mudanca=mudar.__name__):
                self.setUp()
                self.do_usuario("filter.y.clean", "cat")
                sub = self.submodulo() if com_submodulo else None
                arquivo = self.filtrado(em=sub, usuario=True)
                self.assertEqual(self.conferir(), [])
                [erro] = self.conferir(lambda mudar=mudar, arquivo=arquivo: mudar(arquivo))
                self.assertIn(f"{SUB}/{onde}" if com_submodulo else onde, erro)

    def test_falha_ou_resposta_do_filtro_com_a_config_igual_nao_e_vista(self):
        """O que se perde por não rodar o filtro: a leitura crua o acusa, e aqui passa, sem perder mudança do arquivo."""
        for nome in ("processo que não responde", "dado de fora que muda"):
            with self.subTest(caso=nome):
                self.setUp()
                chave = self.tmp / "chave"
                self.escrever(chave, "b-z\n")
                programa = self.programa(self.tmp / "filtro", f'read -r para < "{chave}"\ntr a-y "$para"')
                arquivo = self.filtrado(programa=str(programa))
                cru = lambda: subprocess.run(["git", "status", "--porcelain"], cwd=self.rep, env=sem_git_herdado(),  # noqa: E731
                                             capture_output=True, text=True, check=False).stdout
                if nome.startswith("processo"):  # o git cru às vezes falha aqui, às vezes não: depende de quem termina antes
                    sh_git("config", "filter.x.process", str(self.programa(self.tmp / "processo", "exit 0")), cwd=self.rep)
                    self.assertEqual(self.conferir(), [])
                else:
                    self.assertEqual(cru(), "")
                    self.envelhecer(self.rep)  # o git cru gravou a data de agora no índice
                    self.assertEqual(self.conferir(lambda: self.escrever(chave, "c-zz\n") or self.envelhecer(self.rep)), [])
                    self.assertEqual(cru(), " M KANBAN.md\n")
                self.assertEqual(self.conferir(lambda: self.escrever(arquivo, "mudado\n")), self.mudou("KANBAN.md"))

    def test_atributo_trocado_depois_do_primeiro_lote_reprova(self):
        self.suite.LOTE = 1
        self.filtrado()
        atributos = self.rep / ".git" / "info" / "attributes"
        self.escrever(atributos, f"KANBAN.md filter=x\n{DOC} filter=x\n")
        self.assertEqual(self.conferir(), [])
        self.assertEqual(self.conferir(lambda: self.escrever(atributos, f"KANBAN.md filter=x\n{DOC} filter=y\n")),
                         self.mudou("(índice)"))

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
        self.assertEqual(self.conferir(lambda: self.commitar("KANBAN.md", "k2\n")), self.mudou("(índice)", "KANBAN.md"))

    def test_copia_em_subpasta_confere_o_repositorio_inteiro(self):
        (self.rep / "copia").mkdir()
        sub = self.armado()
        self.assertEqual(self.conferir(raiz=self.rep / "copia"), [])
        self.assertEqual(self.conferir(lambda: self.escrever(sub / "a.md"), raiz=self.rep / "copia"),
                         self.mudou(f"../{self.STATUS}", f"../{SUB}/a.md"))
        arquivo = self.filtrado()
        self.assertEqual(self.conferir(lambda: self.escrever(arquivo, "c\n"), raiz=self.rep / "copia"), self.mudou("../KANBAN.md"))

    def test_leitura_que_falha_reprova(self):
        self.filtrado()
        self.armado()
        real = self.suite._git
        self.assertEqual(self.conferir(), [])
        for passo, onde, motivo in (("config", self.rep, "git config falhou"), ("ls-files", self.rep, "git ls-files falhou"),
                                    ("check-attr", self.rep, "git check-attr falhou"),
                                    ("hash-object", self.rep, "git hash-object falhou"),
                                    ("rev-parse", self.rep / SUB, "git rev-parse falhou"),
                                    ("status", self.rep / SUB, "git status falhou no submódulo")):
            def falha(raiz, *args, passo=passo, onde=onde):
                return (1, b"") if args[0] == passo and str(raiz) == str(onde) else real(raiz, *args)

            with self.subTest(passo=passo), mock.patch.object(self.suite, "_git", falha):
                self.assertEqual(self.conferir(), self.ilegivel(os.path.relpath(onde, self.rep), motivo))

    def test_topo_do_repositorio_ilegivel_reprova(self):
        real = self.suite._git
        with mock.patch.object(self.suite, "_git", lambda raiz, *args: (1, b"") if args[0] == "rev-parse" else real(raiz, *args)):
            self.assertEqual(self.conferir(), ["a árvore de trabalho não foi conferida: o git status falhou"])

    def test_leitura_que_so_falha_antes_da_suite_reprova(self):
        with mock.patch.object(self.suite, "RAIZ", self.rep):
            depois = self.suite.estado_da_arvore()
            with mock.patch.object(self.suite, "ler_do_git", side_effect=OSError(5, "erro de leitura")):  # sem o caminho
                antes = self.suite.estado_da_arvore()
            self.assertEqual(self.suite.conferir_arvore(antes, depois), self.ilegivel(".", "erro de leitura"))

    def tirar(self, sub, como):
        """O submódulo cheio, com a pasta vazia ou com ela apagada."""
        if como != "cheio":
            shutil.rmtree(sub)
        if como == "vazio":
            sub.mkdir()

    def test_gitmodules_que_o_git_nao_le_reprova_com_submodulo(self):
        """Como na leitura crua: só com submódulo no índice, e também quando o erro é de valor, não de sintaxe."""
        ruins = {"sintaxe": "[z\n", "valor": f'[submodule "s"]\n\tpath = {SUB}\n\tshallow = talvez\n'}
        for (nome, texto), como in itertools.product(ruins.items(), ("cheio", "vazio", "apagado")):
            with self.subTest(erro=nome, submodulo=como):
                self.setUp()
                self.commitar(".gitmodules", texto)
                self.assertEqual(self.conferir(), [])
                sub = self.submodulo()
                self.isca(sub, "monitor")
                self.isca_viva("-C", SUB, "status")  # na cópia, o git cru para no `.gitmodules` antes de o rodar
                self.tirar(sub, como)
                self.assertEqual(self.conferir(), self.ilegivel(".gitmodules", "o git não consegue ler as regras de submódulo"))

    def test_gitmodules_do_submodulo_que_o_git_nao_le_reprova(self):
        neto = self.alvo("aninhado")
        shutil.rmtree(neto)
        self.escrever(self.rep / SUB / ".gitmodules", "[z\n")
        self.assertEqual(self.conferir(), self.ilegivel(f"{SUB}/.gitmodules", "o git não consegue ler as regras de submódulo"))

    def test_submodulo_vazio_ou_apagado_que_passa_a_ser_escondido_reprova(self):
        """A pasta já faltava antes da suíte; durante ela, a config, o `.gitmodules` ou a marca do índice passa a esconder isso."""
        def commit(regra):
            self.escrever(self.rep / ".gitmodules", regra)
            sh_git("add", ".gitmodules", cwd=self.rep)
            sh_git(*QUEM, "commit", "-q", "-m", "regra", "--", ".gitmodules", cwd=self.rep)

        def so_no_indice(regra):  # sem commit: o HEAD não o tem
            self.escrever(self.rep / ".gitmodules", regra)
            sh_git("add", ".gitmodules", cwd=self.rep)
            (self.rep / ".gitmodules").unlink()

        def so_no_head(regra):
            commit(regra)
            (self.rep / ".gitmodules").unlink()
            sh_git("update-index", "--force-remove", ".gitmodules", cwd=self.rep)

        regra = f'[submodule "s"]\n\tpath = {SUB}\n\turl = ./s\n'
        esconder = regra + "\tignore = all\n"
        casos = {"config": (lambda: None, lambda: self.do_usuario("diff.ignoreSubmodules", "all"), "(git config)"),
                 "commit do .gitmodules": (lambda: commit(regra), lambda: commit(esconder), ".gitmodules"),
                 ".gitmodules só no índice": (lambda: so_no_indice(regra), lambda: so_no_indice(esconder), "(índice)"),
                 ".gitmodules só no HEAD": (lambda: so_no_head(regra), lambda: so_no_head(esconder), "(índice)"),
                 "marca": (lambda: None, lambda: sh_git("update-index", "--assume-unchanged", SUB, cwd=self.rep), "")}
        for (nome, (preparar, mudar, onde)), como in itertools.product(casos.items(), ("vazio", "apagado")):
            with self.subTest(caso=nome, submodulo=como):
                self.setUp()
                self.tirar(self.submodulo(), como)
                preparar()
                self.assertEqual(self.conferir(), [])
                [erro] = self.conferir(mudar)
                self.assertIn(onde, erro)

    def test_submodulo_apagado_e_parado_aceita_o_commit_de_outro_arquivo(self):
        self.tirar(self.submodulo(), "vazio")
        self.assertEqual(self.conferir(lambda: self.commitar("novo.txt", "n\n")), [])

    def test_mudanca_que_o_status_mostra_sai_uma_vez_so(self):
        self.assertEqual(self.conferir(lambda: self.escrever(self.rep / "novo.md", "n\n")),
                         ["a árvore de trabalho mudou durante a suíte (git status):\n?? novo.md\n"])

    def test_arvore_suja_e_parada_nao_reprova(self):
        """Com atalho e fila entre os arquivos novos: o atalho não é seguido, e abrir a fila prenderia a leitura."""
        for pasta in (self.rep, self.submodulo()):
            (pasta / "atalho").symlink_to(self.tmp)
            os.mkfifo(pasta / "fila")
            self.repositorio(pasta / "solto", {"a.md": "a\n"})
        (self.rep / DOC).unlink()
        sh_git("mv", "KANBAN.md", "QUADRO.md", cwd=self.rep)
        self.assertEqual(self.conferir(), [])
        self.assertEqual(self.conferir(lambda: (self.rep / "atalho").unlink() or (self.rep / "atalho").symlink_to("x")),
                         self.mudou("atalho"))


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
