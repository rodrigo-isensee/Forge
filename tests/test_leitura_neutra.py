"""GIT-LIDO-CONFIG-DA-COPIA (v052 E900.1058): o `git()` do bin/forge-check lê a cópia com uma pasta de configuração vazia (o `Espelho`
do bin/forge_git.py). O que for gravado na config da cópia depois da leitura dela não vale; a cópia comum responde como no git cru,
e o que o git recusa (outro dono, formato desconhecido) segue recusado."""
import contextlib
import errno
import gc
import io
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from ambiente_git import remoto_sem_manutencao, sem_manutencao  # noqa: E402
from test_forge import carregar_forge_check  # noqa: E402

STATUS = ("status", "--porcelain", "--ignore-submodules=dirty")
OUTRO_DONO = {"GIT_TEST_ASSUME_DIFFERENT_OWNER": "1", "GIT_CONFIG_NOSYSTEM": "1"}  # a config de sistema do CI aceita qualquer dono


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fc = carregar_forge_check()
        cls.fg = cls.fc.modulo_do_bin("forge_git")

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="leitura-neutra-")).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.casa, self.marca, self.neutra = self.tmp / "casa", self.tmp / "marca", self.tmp / "m" / "a" / "neutro"
        self.casa.mkdir()
        limpo = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "FORGE_", "CLAUDE_", "XDG_"))}
        for troca in (mock.patch.dict(os.environ, {**limpo, "HOME": str(self.casa)}, clear=True),
                      mock.patch.object(self.fg, "PASTA_NEUTRA", self.neutra)):
            troca.start()
            self.addCleanup(troca.stop)
        self.esquecer()
        self.addCleanup(self.esquecer)
        self.isca = self.tmp / "isca"
        self.isca.write_text(f"#!/bin/sh\ntouch {self.marca}\ncat\n", encoding="utf-8")
        self.isca.chmod(0o755)
        self.rep = self.repo("r")

    def esquecer(self):
        self.fc.GIT_FILTROS_LIDOS.clear()
        getattr(self.fc, "GIT_ESPELHOS", {}).clear()  # a base não o tem: ali os casos reprovam pela resposta

    def cru(self, *args, em=None, certo=True, **ambiente):
        """O git sem proteção: a montagem, e a prova de que a isca roda."""
        env = sem_manutencao({**os.environ, "GIT_CONFIG_NOSYSTEM": "1", **ambiente})
        r = subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "protocol.file.allow=always", *map(str, args)],
                           cwd=em or self.rep, capture_output=True, text=True, env=env, stdin=subprocess.DEVNULL, timeout=60)
        if certo:
            self.assertEqual(r.returncode, 0, r.stderr)
        return r.returncode, r.stdout.strip()

    def repo(self, nome, *opcoes):
        pasta = self.tmp / nome
        self.cru("init", "-q", "-b", "main", *opcoes, pasta, em=self.tmp)
        (pasta / "d").mkdir()
        (pasta / "d" / "f").write_text("x\n", encoding="utf-8")
        (pasta / "z").write_text("z\n", encoding="utf-8")
        self.cru("add", ".", em=pasta)
        self.cru("commit", "-qm", "a", em=pasta)
        return pasta

    def config(self, texto, pasta=None):
        with (pasta or self.rep).joinpath(".git", "config").open("a", encoding="utf-8") as arquivo:
            arquivo.write(texto)

    def ler(self, *args, em=None, **opcoes):
        """(código, stdout, stderr) do `git()`, com a config relida."""
        self.esquecer()
        erro = io.StringIO()
        with contextlib.redirect_stderr(erro):
            cod, saida = self.fc.git(em or self.rep, *args, **opcoes)
        return cod, saida, erro.getvalue()


class ConfigMudadaDepoisDaLeitura(Base):
    def setUp(self):
        super().setUp()
        for lado in ("um", "outro"):
            self.cru("switch", "-q", "-c", lado, "main")
            (self.rep / "d" / "f").write_text(f"{lado}\n", encoding="utf-8")
            self.cru("commit", "-qam", lado)
        (self.rep / ".git" / "info").mkdir(exist_ok=True)
        (self.rep / ".git" / "info" / "attributes").write_text("d/f filter=x merge=x\n", encoding="utf-8")
        (self.rep / "d" / "f").write_text("OUTRO\n", encoding="utf-8")  # do tamanho do commitado: o git só lê o conteúdo, e o filtra, assim

    def armar(self):
        self.config(f'[filter "x"]\n\tclean = {self.isca}\n[merge "x"]\n\tdriver = {self.isca} %A\n')

    def confere(self, *args):
        self.assertFalse(self.marca.exists(), f"o programa da cópia rodou em {args}")
        self.cru(*args, certo=False)
        self.assertTrue(self.marca.exists(), f"a isca não roda no git cru com {args}: o caso não prova nada")
        self.marca.unlink()

    def test_filtro_gravado_entre_duas_chamadas_nao_roda(self):
        self.assertEqual(self.fc.git(self.rep, *STATUS), (0, "M d/f"))
        self.armar()
        self.assertEqual(self.fc.git(self.rep, *STATUS), (0, "M d/f"))
        self.confere(*STATUS)

    def na_janela(self, *args):
        """O programa é gravado depois da leitura da config e antes do comando."""
        ler, original = self.fc.git_sem_filtros, (self.rep / ".git" / "config").read_bytes()

        def ler_e_armar(*a):
            lidos = ler(*a)
            self.armar()
            return lidos
        with mock.patch.object(self.fc, "git_sem_filtros", ler_e_armar):
            cod, saida, _ = self.ler(*args)
        self.confere(*args)
        (self.rep / ".git" / "config").write_bytes(original)
        return cod, saida

    def test_filtro_gravado_na_janela_nao_roda_no_status_nem_no_diff(self):
        self.assertEqual(self.na_janela(*STATUS), (0, "M d/f"))
        self.assertEqual(self.na_janela("diff", "--name-only", "HEAD"), (0, "d/f"))

    def test_driver_de_merge_gravado_na_janela_nao_roda(self):
        self.assertEqual(self.na_janela("merge-tree", "--write-tree", "--name-only", "um", "outro")[0], 1)

    def test_config_da_copia_nao_esconde_mudanca(self):
        (self.rep / "novo").write_text("n", encoding="utf-8")
        outra = self.repo("outra")
        (outra / "d" / "f").write_text("outro\n", encoding="utf-8")
        self.config(f"[core]\n\tworktree = {outra}\n[status]\n\tshowUntrackedFiles = no\n")
        self.assertEqual(self.cru(*STATUS), (0, ""))
        self.assertEqual(self.ler(*STATUS)[:2], (0, "M d/f\n?? novo"))

    def test_leitura_que_falha_nao_deixa_valer_a_anterior(self):
        self.assertEqual(self.ler(*STATUS)[0], 0)
        self.config("[core\n")
        self.fc.GIT_FILTROS_LIDOS.clear()
        self.assertEqual(self.fc.git(self.rep, *STATUS), (128, ""))


class PastaNeutra(Base):
    def modos(self):
        return [p.stat().st_mode & 0o777 for p in (self.neutra.parents[1], self.neutra.parent, self.neutra)]

    def test_nasce_no_primeiro_uso_fechada_e_sai_com_o_espelho(self):
        mascara = os.umask(0o022)
        self.addCleanup(os.umask, mascara)
        self.cru("remote", "add", "origin", self.rep)
        self.assertEqual(self.ler("rev-parse", "HEAD")[0], 0)
        self.assertEqual(self.ler("fetch", "-q", "origin")[0], 0)
        self.assertFalse(self.neutra.parents[1].exists(), "nem o comando sem leitura nem a rede usam a pasta")
        self.assertEqual(self.ler(*STATUS)[0], 0)
        self.assertEqual(self.modos(), [0o700] * 3)
        pasta, = self.neutra.iterdir()
        self.assertEqual((pasta / "config").read_bytes(), b"")
        self.esquecer()
        gc.collect()
        self.assertEqual(list(self.neutra.iterdir()), [])
        self.assertTrue((self.rep / ".git" / "objects").is_dir(), "a limpeza não segue os links")

    def test_neutro_tambem_nasce_fechada(self):
        mascara = os.umask(0o022)
        self.addCleanup(os.umask, mascara)
        with self.fg.neutro():
            self.assertEqual(self.modos(), [0o700] * 3)

    def test_sem_poder_gravar_usa_a_temporaria_e_outro_erro_sobe(self):
        for numero in (errno.EROFS, errno.EACCES, errno.EPERM):
            with self.subTest(numero=numero), mock.patch.object(self.fg, "criar_neutra", side_effect=OSError(numero, "x")):
                self.assertIsNone(self.fg._onde_criar())
        with mock.patch.object(self.fg, "criar_neutra", side_effect=OSError(errno.ENOSPC, "x")), self.assertRaises(OSError):
            self.fg._onde_criar()
        with mock.patch.object(self.fg.os, "access", return_value=False):
            self.assertIsNone(self.fg._onde_criar())
            self.assertEqual(self.ler(*STATUS)[:2], (0, ""))
        self.assertEqual(self.fg._onde_criar(), self.neutra)


class RecusasDoGit(Base):
    """O que o git recusa hoje segue recusado: com o GIT_DIR dado, ele não conferiria o dono nem o formato."""

    def recusa(self, em=None, **ambiente):
        self.assertEqual(self.cru(*STATUS, em=em, certo=False, **ambiente)[0], 128, "o git cru não recusa: o caso não prova nada")
        cod, saida, erro = self.ler(*STATUS, em=em, ambiente=ambiente or None)
        self.assertEqual((cod, saida), (128, ""))
        return erro

    def trocar(self, de, para, mais=""):
        arquivo = self.rep / ".git" / "config"
        texto = arquivo.read_text(encoding="utf-8")
        self.assertIn(de, texto)
        arquivo.write_text(texto.replace(de, para) + mais, encoding="utf-8")

    def test_pasta_de_outro_dono(self):
        self.recusa(**OUTRO_DONO)

    def test_formato_desconhecido(self):
        self.trocar("version = 0", "version = 99")
        self.recusa()
        (self.casa / ".gitconfig").write_text("[core]\n\trepositoryformatversion = 0\n", encoding="utf-8")
        self.recusa()  # a chave do usuário não vale pela da cópia

    def test_extensao_desconhecida(self):
        self.trocar("version = 0", "version = 1", "[extensions]\n\tnova = x\n")
        self.recusa()

    def test_extensao_fora_do_formato_dela(self):
        self.config("[extensions]\n\tobjectformat = sha1\n")
        self.recusa()

    def test_copia_marcada_como_nua(self):
        for valor in ("bare = true", "bare"):
            with self.subTest(valor=valor):
                self.config(f"[core]\n\t{valor}\n")
                self.assertIn("Corrigir:", self.recusa())

    def test_dentro_da_pasta_do_git(self):
        self.assertIn("Corrigir:", self.recusa(em=self.rep / ".git"))

    def test_fora_de_repositorio(self):
        fora = self.tmp / "fora"
        fora.mkdir()
        self.assertEqual(self.recusa(em=fora), "")
        self.assertEqual(self.ler("hash-object", "--no-filters", "--", str(self.isca), em=fora)[0], 0)  # não precisa de repositório

    def test_init_cria_o_repositorio_e_a_leitura_seguinte_o_ve(self):
        """O `forge-mutante --trecho` cria a cópia temporária por aqui: a pasta que ainda não é repositório não o impede."""
        nova = self.tmp / "nova"
        nova.mkdir()
        self.assertEqual(self.ler("init", "-q", em=nova), (0, "", ""))
        (nova / "n").write_text("n", encoding="utf-8")
        self.assertEqual(self.ler(*STATUS, em=nova)[:2], (0, "?? n"))


class RecusasNovas(Base):
    """Os três formatos que a pasta neutra não cobre: 128 com a correção no stderr, e a rede segue."""

    def confere(self, pasta, *args):
        self.assertEqual(self.cru(*args, em=pasta)[0], 0)
        cod, saida, erro = self.ler(*args, em=pasta)
        self.assertEqual((cod, saida), (128, ""))
        self.assertIn("Corrigir:", erro)
        self.assertEqual(self.ler("ls-remote", str(pasta), em=pasta)[0], 0)

    def test_sha256(self):
        self.confere(self.repo("s", "--object-format=sha256"), *STATUS)

    def test_reftable(self):
        declarada = self.repo("declarada")  # só a config que o git grava: vale também no git que não cria reftable
        arquivo = declarada / ".git" / "config"
        texto = arquivo.read_text(encoding="utf-8")
        self.assertIn("version = 0", texto)
        arquivo.write_text(texto.replace("version = 0", "version = 1") + "[extensions]\n\trefstorage = reftable\n", encoding="utf-8")
        cod, saida, erro = self.ler(*STATUS, em=declarada)
        self.assertEqual((cod, saida), (128, ""))
        self.assertIn("git refs migrate", erro)
        if self.cru("init", "-q", "--ref-format=reftable", self.tmp / "sonda", em=self.tmp, certo=False)[0] == 0:
            self.confere(self.repo("t", "--ref-format=reftable"), *STATUS)

    def test_repositorio_nu(self):
        nu = self.tmp / "nu.git"
        self.cru("clone", "-q", "--bare", self.rep, nu, em=self.tmp)
        remoto_sem_manutencao(nu)
        self.confere(nu, "diff", "--name-only", "HEAD", "HEAD")


class CopiaComum(Base):
    """Guarda de regressão: a mesma saída do git cru."""

    def igual(self, *args, em=None, espera=None):
        cod, saida = self.cru(*args, em=em, certo=False)
        self.assertEqual(self.ler(*args, em=em)[:2], (cod, saida))
        self.assertEqual(self.ler(*args, em=em, bruto=True)[1].decode().strip(), saida)
        if espera is not None:
            self.assertEqual(saida, espera)

    def test_limpa_mudada_e_de_subpasta(self):
        self.igual(*STATUS, espera="")
        (self.rep / "d" / "f").write_text("y\n", encoding="utf-8")
        (self.rep / "novo").write_text("n", encoding="utf-8")
        self.igual(*STATUS, espera="M d/f\n?? novo")
        self.igual(*STATUS, "--", ".", em=self.rep / "d", espera="M d/f")
        (self.rep / ".git" / "info").mkdir(exist_ok=True)
        (self.rep / ".git" / "info" / "exclude").write_text("novo\n", encoding="utf-8")
        self.igual(*STATUS, espera="M d/f")

    def test_casa_que_e_repositorio_segue_limpa(self):
        with mock.patch.object(self.fg, "PASTA_NEUTRA", self.rep / ".forge" / "maquina" / "neutro"):
            self.igual(*STATUS, espera="")
            self.assertTrue((self.rep / ".forge").is_dir(), "a pasta neutra não nasceu na cópia: o caso não prova nada")

    def test_git_incompleto_na_subpasta_nao_e_repositorio(self):
        (self.rep / "v").mkdir()
        (self.rep / "v" / "n").write_text("n", encoding="utf-8")
        for partes in ((), ("objects", "refs"), ("HEAD", "refs"), ("HEAD", "objects")):
            pasta = self.rep / "v" / ".git"
            shutil.rmtree(pasta, ignore_errors=True)
            pasta.mkdir()
            for parte in partes:
                if parte == "HEAD":
                    (pasta / parte).write_text("ref: refs/heads/main\n", encoding="utf-8")
                else:
                    (pasta / parte).mkdir()
            with self.subTest(partes=partes):
                self.igual(*STATUS, em=self.rep / "v", espera="?? v/")

    def test_config_sem_a_chave_do_formato(self):
        (self.rep / ".git" / "config").write_text("", encoding="utf-8")
        (self.rep / "z").write_text("q\n", encoding="utf-8")
        self.igual(*STATUS, espera="M z")

    def test_worktree_ligada_e_refs_empacotadas(self):
        ligada = self.tmp / "w"
        self.cru("worktree", "add", "-q", "-b", "w", ligada)
        (ligada / "z").write_text("q\n", encoding="utf-8")
        self.cru("commit", "-qam", "w", em=ligada)
        (ligada / "z").write_text("r\n", encoding="utf-8")
        self.cru("pack-refs", "--all")
        self.igual(*STATUS, em=ligada, espera="M z")
        self.igual("diff", "--name-only", "main", "w", espera="z")
        self.igual("worktree", "list", "--porcelain", em=ligada)
        self.config("[core]\n\tbare = true\n")  # o git não a olha na worktree ligada
        self.igual(*STATUS, em=ligada, espera="M z")

    def test_chaves_que_sao_so_dado_seguem_valendo(self):
        os.chmod(self.rep / "z", 0o755)
        (self.rep / "ação").write_text("n", encoding="utf-8")
        (self.rep / "lixo").write_text("n", encoding="utf-8")
        (self.tmp / "ignora").write_text("lixo\n", encoding="utf-8")
        self.igual(*STATUS)
        self.config(f"[core]\n\tfilemode = false\n\tquotepath = false\n\texcludesFile = {self.tmp / 'ignora'}\n")
        self.igual(*STATUS, espera="?? ação")

    def test_chave_booleana_sem_valor_vale_verdadeiro(self):
        (self.rep / "z").write_bytes(b"z\r\n")
        self.igual("diff", "--name-only", "HEAD", espera="z")
        self.config("[core]\n\tautocrlf\n")
        self.igual("diff", "--name-only", "HEAD", espera="")

    def test_copia_esparsa_acusa_o_arquivo_mudado_fora_do_recorte(self):
        """A ferramenta lê antes do git cru: o cru regrava o índice e esconderia o defeito (sonda S1 da segurança, E900.1256)."""
        recortes = {"sem cone": ("--no-cone", "/z"), "cone": ("--cone", "e"), "índice esparso": ("--cone", "--sparse-index", "e")}
        for nome, recorte in recortes.items():
            for comando, espera in ((STATUS, "M d/f"), (("diff", "--name-only", "HEAD"), "d/f")):
                with self.subTest(recorte=nome, comando=comando[0]):
                    rep = self.repo(f"{nome} {comando[0]}")
                    self.cru("sparse-checkout", "set", *recorte, em=rep)
                    self.assertFalse((rep / "d").exists(), "o recorte não tirou a pasta: o caso não prova nada")
                    self.assertEqual(self.ler(*comando, em=rep)[:2], (0, ""))
                    (rep / "d").mkdir()
                    (rep / "d" / "f").write_text("mudado\n", encoding="utf-8")
                    self.assertEqual(self.ler(*comando, em=rep)[:2], (0, espera))
                    self.assertEqual(self.cru(*comando, em=rep), (0, espera))

    def test_modo_cone_da_copia_segue_valendo(self):
        self.cru("sparse-checkout", "set", "--cone", "e")
        self.assertEqual(self.ler("sparse-checkout", "list")[:2], (0, "e"))  # sem a chave, saem os padrões, não as pastas
        self.assertEqual(self.cru("sparse-checkout", "list"), (0, "e"))

    def test_arquivo_de_atributos_da_copia_vale_e_nao_roda_programa(self):
        atributos = self.tmp / "atributos"
        atributos.write_text("z text eol=lf\n", encoding="utf-8")
        (self.rep / "z").write_bytes(b"z\r\n")
        diff = ("diff", "--name-only", "HEAD")
        self.assertEqual(self.ler(*diff)[:2], (0, "z"))
        self.config(f"[core]\n\tattributesFile = {atributos}\n")
        self.assertEqual(self.ler(*diff)[:2], (0, ""))
        self.assertEqual(self.cru(*diff), (0, ""))
        atributos.write_text("z filter=x diff=x\n", encoding="utf-8")
        self.config(f'[filter "x"]\n\tclean = {self.isca}\n\tprocess = {self.isca}\n[diff "x"]\n\ttextconv = {self.isca}\n\tcommand = {self.isca}\n')
        for comando in (STATUS, diff, ("diff", "HEAD")):
            with self.subTest(comando=comando):
                (self.rep / "z").write_text("q\n", encoding="utf-8")  # do tamanho do commitado: o git lê o conteúdo, e o filtra
                self.ler(*comando)
                self.assertFalse(self.marca.exists(), "o programa da cópia rodou")
                self.cru(*comando, certo=False)
                self.assertTrue(self.marca.exists(), "a isca não roda no git cru: o caso não prova nada")
                self.marca.unlink()

    def test_worktree_add_nao_roda_o_filtro_da_copia(self):
        (self.rep / ".git" / "info").mkdir(exist_ok=True)
        (self.rep / ".git" / "info" / "attributes").write_text("z filter=x\n", encoding="utf-8")
        self.config(f'[filter "x"]\n\tsmudge = {self.isca}\n')
        self.assertEqual(self.ler("worktree", "add", "-q", "--detach", str(self.tmp / "w1"))[0], 0)
        self.assertEqual((self.tmp / "w1" / "z").read_text(encoding="utf-8"), "z\n")
        self.assertFalse(self.marca.exists(), "o filtro da cópia rodou")
        self.cru("worktree", "add", "-q", "--detach", self.tmp / "w2")
        self.assertTrue(self.marca.exists(), "a isca não roda no git cru: o caso não prova nada")

    def test_submodulo_e_formato_padrao_declarado(self):
        outra = self.repo("outra")
        self.cru("submodule", "add", "-q", outra, "m")
        self.cru("commit", "-qm", "m")
        (self.rep / "m" / "z").write_text("q\n", encoding="utf-8")
        self.igual(*STATUS, espera="")
        self.igual(*STATUS, em=self.rep / "m", espera="M z")
        texto = (self.rep / ".git" / "config").read_text(encoding="utf-8").replace("version = 0", "version = 1")
        (self.rep / ".git" / "config").write_text(texto + "[extensions]\n\tobjectformat = sha1\n", encoding="utf-8")
        self.igual(*STATUS, espera="")


if __name__ == "__main__":
    unittest.main()
