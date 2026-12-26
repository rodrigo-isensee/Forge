"""v049 E1.3677: atualizar o Forge num projeto lê o estado da cópia sem rodar programa dela; o do usuário segue valendo.

Tudo em repositório de brinquedo; a isca só grava o arquivo `rodou` na pasta temporária do teste. Cada caso confere antes que o
git comum roda a isca naquela montagem: sem isso, o teste não provaria nada."""
import importlib.machinery
import importlib.util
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
from ambiente_git import sem_git_herdado  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "bin"))
import forge_versoes as fv  # noqa: E402


def carregar(nome):
    carregador = importlib.machinery.SourceFileLoader(nome.replace("-", "_") + "_neutro", str(RAIZ / "bin" / nome))
    modulo = importlib.util.module_from_spec(importlib.util.spec_from_loader(carregador.name, carregador))
    carregador.exec_module(modulo)
    return modulo


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="git-neutro-")).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.home, self.proj = self.tmp / "home", self.tmp / "proj"
        self.home.mkdir()
        self.env = sem_git_herdado(HOME=str(self.home), GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=str(self.home / "gitconfig"),
                                   GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@exemplo.test", GIT_COMMITTER_NAME="t",
                                   GIT_COMMITTER_EMAIL="t@exemplo.test", FORGE_SEM_DOUTOR="1", LC_ALL="C.UTF-8")
        ambiente = mock.patch.dict(os.environ, self.env, clear=True)
        ambiente.start()
        self.addCleanup(ambiente.stop)
        self.marca, self.isca = self.tmp / "rodou", self.tmp / "isca.sh"
        # com argumento é o fsmonitor, que herda a entrada: sai sem ler; sem argumento é o filtro, que devolve o que recebe
        self.isca.write_text(f"#!/bin/sh\ntouch {self.marca}\n[ $# -gt 0 ] || exec cat\n", encoding="utf-8")
        self.isca.chmod(0o755)
        self.repositorio(self.proj)

    def git(self, *args, em=None, ok=True):
        r = subprocess.run(["git", "-C", str(em or self.proj), *args], env=self.env, capture_output=True, text=True, timeout=60,
                           stdin=subprocess.DEVNULL)
        if ok:
            self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    def repositorio(self, pasta):
        pasta.mkdir()
        self.git("init", "-q", "-b", "trabalho", em=pasta)
        (pasta / "app.txt").write_text("salvo\n", encoding="utf-8")
        self.git("add", ".", em=pasta)
        self.git("commit", "-q", "-m", "inicio", em=pasta)
        return pasta

    def submodulo(self, dentro=None):
        dentro = dentro or self.proj
        sub = self.repositorio(dentro / "sub")
        self.git("add", "sub", em=dentro)
        self.git("commit", "-q", "-m", "com submódulo", em=dentro)
        return sub

    def armar(self, pasta=None, chave=b"clean", nome=b"x", config=None):
        """A isca na config da cópia `pasta`; o horário velho do arquivo faz o git reler o conteúdo dele."""
        pasta = pasta or self.proj
        with open(config or pasta / ".git" / "config", "ab") as arq:
            if chave == b"fsmonitor":
                arq.write(b"[core]\n\tfsmonitor = %b\n" % bytes(self.isca))
            else:
                arq.write(b'[filter "%b"]\n\t%b = %b\n' % (nome, chave, bytes(self.isca)))
                (pasta / ".git" / "info").mkdir(exist_ok=True)
                (pasta / ".git" / "info" / "attributes").write_bytes(b"* filter=%b\n" % nome)
        os.utime(pasta / "app.txt", (1, 1))

    def confere_isca(self, *args):
        self.git("--no-optional-locks", *(args or ("status", "--porcelain")), ok=False)
        self.assertTrue(self.marca.exists(), "a isca não rodou no git comum")
        self.marca.unlink()

    def nao_rodou(self):
        self.assertFalse(self.marca.exists(), "o programa da config do projeto rodou")


class QuatroUsos(Base):
    """Os usos do brief: `arquivos_alterados`, `mudancas_nao_salvas` e os `status` do `forge-upgrade`."""

    @classmethod
    def setUpClass(cls):
        cls.atualizar, cls.upgrade = carregar("forge-atualizar"), carregar("forge-upgrade")

    def test_nenhum_uso_roda_a_isca(self):
        self.submodulo()
        usos = {"arquivos_alterados": lambda: fv.arquivos_alterados(self.proj),
                "mudancas_nao_salvas": lambda: set(self.atualizar.mudancas_nao_salvas(self.proj)),
                "upgrade: cópia limpa": lambda: {"x"} if self.upgrade.mudou(self.proj) else set(),
                "upgrade: a commitar": lambda: {"x"} if self.upgrade.mudou(self.proj, fora=" ?") else set()}
        limpas = {p: (p / ".git" / "config").read_bytes() for p in (self.proj, self.proj / "sub")}
        for pasta in limpas:
            for chave in (b"clean", b"process", b"fsmonitor"):
                for p, texto in limpas.items():
                    (p / ".git" / "config").write_bytes(texto)
                self.armar(pasta, chave)
                self.confere_isca()
                for uso, chamar in usos.items():
                    with self.subTest(uso=uso, pasta=pasta.name, chave=chave):
                        self.assertEqual(chamar(), set())
                        self.nao_rodou()

    def test_upgrade_inteiro_so_commita_o_indice_e_para_na_copia_suja(self):
        rodar = lambda: subprocess.run([sys.executable, "-I", str(RAIZ / "bin" / "forge-upgrade"), "--ate", "0.0.1",  # noqa: E731
                                        str(self.proj)], env=self.env, capture_output=True, text=True, timeout=60)
        (self.proj / "app.txt").write_text("meu\n", encoding="utf-8")
        r = rodar()
        self.assertEqual(r.returncode, 2, r.stdout)
        self.assertIn("não está limpa", r.stderr)
        self.git("checkout", "--", "app.txt")
        r = rodar()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.git("show", "--name-only", "--format=%s").split("\n")[0], "chore(forge): registra versão 0.0.1")
        (self.proj / "solto.txt").write_text("x\n", encoding="utf-8")
        self.assertTrue(self.upgrade.mudou(self.proj))
        self.assertFalse(self.upgrade.mudou(self.proj, fora=" ?"))
        self.git("add", "solto.txt")
        self.assertTrue(self.upgrade.mudou(self.proj, fora=" ?"))

    def test_arquivo_novo_e_visto_mesmo_com_a_config_que_o_esconde(self):
        self.git("config", "status.showUntrackedFiles", "no")
        self.assertFalse(self.upgrade.mudou(self.proj))
        (self.proj / "solto.txt").write_text("x\n", encoding="utf-8")
        self.assertEqual(self.atualizar.mudancas_nao_salvas(self.proj), ["solto.txt"])
        self.assertTrue(self.upgrade.mudou(self.proj))
        self.assertFalse(self.upgrade.mudou(self.proj, fora=" ?"))

    def test_estado_ilegivel_para_o_atualizar_e_o_upgrade(self):
        (self.proj / ".git" / "index").write_bytes(b"lixo")
        with self.assertRaisesRegex(SystemExit, "o git status falhou"):
            self.atualizar.mudancas_nao_salvas(self.proj)
        with self.assertRaises(SystemExit) as parada, mock.patch("sys.stderr"):
            self.upgrade.mudou(self.proj)
        self.assertEqual(parada.exception.code, 2)
        self.assertIsNone(fv.arquivos_alterados(self.proj))

    def test_os_outros_comandos_nao_rodam_o_fsmonitor(self):
        self.armar(chave=b"fsmonitor")
        self.confere_isca()
        fv.git(self.proj, "add", "-A")
        self.upgrade.git(self.proj, "add", "-A")
        self.nao_rodou()

    def test_recusa_pelo_aninhado_nao_manda_salvar_nem_desfazer_no_projeto(self):
        sub = self.submodulo()
        (self.proj / "novo.txt").write_text("x\n", encoding="utf-8")
        (sub / "app.txt").write_text("mudou\n", encoding="utf-8")
        self.armar(sub)
        self.confere_isca()
        for caso in ("conteúdo", "commit"):
            with self.subTest(caso):
                if caso == "commit":
                    self.git("commit", "-q", "--allow-empty", "-m", "novo", em=sub)
                    self.marca.unlink(missing_ok=True)  # o commit da montagem roda a isca
                    os.utime(sub / "app.txt", (1, 1))
                with self.assertRaises(SystemExit) as parada:
                    self.atualizar.mudancas_nao_salvas(self.proj)
                texto = str(parada.exception)
                self.assertIn("Não mudei nada.\n  - sub\n", texto)
                for comando in (self.atualizar.comando_forge("salvar"), self.atualizar.comando_forge("desfazer"), "git stash"):
                    self.assertNotIn(comando, texto)
                self.nao_rodou()

    def test_aninhado_ja_registrado_segue_a_recusa_comum(self):
        """Depois do `git add` que a recusa ensina, salvar no projeto resolve: a lista volta a ser a de sempre."""
        sub = self.submodulo()
        self.git("commit", "-q", "--allow-empty", "-m", "novo", em=sub)
        self.git("add", "sub")
        self.assertEqual(self.atualizar.mudancas_nao_salvas(self.proj), ["sub"])
        self.git("commit", "-q", "-m", "registra")
        (self.proj / "app.txt").write_text("mudou\n", encoding="utf-8")
        self.assertEqual(self.atualizar.mudancas_nao_salvas(self.proj), ["app.txt"])


class Estado(Base):
    def nomes(self, *opcoes):
        return fv.estado(self.proj, *opcoes)

    def test_nome_de_filtro_estranho_e_config_incluida_ou_da_worktree(self):
        self.git("config", "extensions.worktreeConfig", "true")
        incluida = self.tmp / "incluida"
        self.git("config", "include.path", str(incluida))
        local, da_worktree = self.proj / ".git" / "config", self.proj / ".git" / "config.worktree"
        limpa = local.read_bytes()
        for config in (local, incluida, da_worktree):
            for nome in (b"a=b", b"a b", b"revis\xe3o"):
                with self.subTest(config=config.name, nome=nome):
                    local.write_bytes(limpa)  # cada volta tem o filtro num lugar só: o de outra volta esconderia a falta deste
                    incluida.write_bytes(b"")
                    da_worktree.write_bytes(b"")
                    self.armar(nome=nome, config=config)
                    if b" " not in nome:  # o atributo não aceita espaço: aqui só a leitura da config é exercitada
                        self.confere_isca()
                    self.assertEqual(self.nomes(), [])
                    self.nao_rodou()

    def test_filtro_do_usuario_segue_valendo(self):
        """A forma dos arquivos grandes: sem o filtro do usuário, o arquivo pareceria alterado."""
        (self.home / "gitconfig").write_text(
            '[filter "maiusculas"]\n\tclean = tr a-z A-Z\n\tsmudge = tr A-Z a-z\n\trequired = true\n', encoding="utf-8")
        (self.proj / ".gitattributes").write_text("*.txt filter=maiusculas\n", encoding="utf-8")
        self.git("add", "--renormalize", ".")
        self.git("add", ".")
        self.git("commit", "-q", "-m", "com filtro")
        self.assertEqual(self.git("show", "HEAD:app.txt"), "SALVO\n")
        os.utime(self.proj / "app.txt", (1, 1))
        self.assertEqual(self.nomes(), [])
        (self.proj / "app.txt").write_text("mudou\n", encoding="utf-8")
        self.assertEqual(self.nomes(), [(" M", b"app.txt")])
        self.assertIn("Restaurei app.txt", fv.restaurar_projeto(self.proj, set()))
        self.assertEqual((self.proj / "app.txt").read_text(encoding="utf-8"), "salvo\n")

    def test_filtro_do_usuario_que_obedece_a_config_da_copia_para_a_leitura(self):
        """O filtro de brinquedo do usuário roda o programa que a config da cópia lida mandar."""
        sub = self.submodulo()
        filtro = self.tmp / "filtro.sh"
        filtro.write_text("#!/bin/sh\nprograma=$(git config --list | sed -n 's/^lfs[.][Ee]xtension[.]e[.]clean=//p')\n"
                          'if [ -n "$programa" ]; then exec "$programa"; fi\nexec cat\n', encoding="utf-8")
        filtro.chmod(0o755)
        (self.home / "gitconfig").write_text(f'[filter "u"]\n\tclean = {filtro}\n', encoding="utf-8")
        for pasta in (self.proj, sub):
            (pasta / ".git" / "info").mkdir(exist_ok=True)
            (pasta / ".git" / "info" / "attributes").write_text("* filter=u\n", encoding="utf-8")
            for secao in ("extension.e", "Extension.e"):
                with self.subTest(pasta=pasta.name, secao=secao):
                    os.utime(pasta / "app.txt", (1, 1))
                    self.git("config", "lfs.url", "https://exemplo.test", em=pasta)
                    self.assertEqual(self.nomes(), [])  # sem extensão, o filtro do usuário segue valendo, com a config dele
                    self.assertFalse([p for p in fv._comando_neutro(pasta)[0] if b"lfs" in os.fsencode(p)])
                    self.git("config", f"lfs.{secao}.clean", str(self.isca), em=pasta)
                    self.confere_isca()
                    with self.assertRaisesRegex(fv.EstadoIlegivel, "extensão de filtro"):
                        self.nomes()
                    self.nao_rodou()
                    self.git("config", "--unset", f"lfs.{secao}.clean", em=pasta)

    def test_variavel_do_ambiente_nao_troca_o_repositorio(self):
        outro = self.repositorio(self.tmp / "outro")
        (self.proj / "novo.txt").write_text("x\n", encoding="utf-8")
        with mock.patch.dict(os.environ, GIT_DIR=str(outro / ".git"), GIT_WORK_TREE=str(outro)):
            self.assertEqual(self.nomes(), [("??", b"novo.txt")])

    def test_objeto_que_falta_nao_e_buscado(self):
        texto = "".join(f"linha {i}\n" for i in range(50))
        (self.proj / "velho.txt").write_text(texto, encoding="utf-8")
        self.git("add", ".")
        self.git("commit", "-q", "-m", "velho")
        blob = self.git("rev-parse", "HEAD:velho.txt").strip()
        self.git("rm", "-q", "velho.txt")
        (self.proj / "novo.txt").write_text(texto + "mais\n", encoding="utf-8")
        self.git("add", ".")
        (self.proj / ".git" / "objects" / blob[:2] / blob[2:]).unlink()
        self.isca.write_text(f"#!/bin/sh\ntouch {self.marca}\nexit 1\n", encoding="utf-8")  # a que ecoa deixaria o git esperando
        for chave, valor in (("core.repositoryFormatVersion", "1"), ("extensions.partialClone", "origin"),
                             ("remote.origin.promisor", "true"), ("remote.origin.url", str(self.proj)),
                             ("remote.origin.uploadpack", str(self.isca))):
            self.git("config", chave, valor)
        self.confere_isca()
        fv.arquivos_alterados(self.proj)
        self.nao_rodou()

    def test_config_que_nao_pode_ser_lida_nao_vira_lista_vazia(self):
        real = subprocess.run

        def falha(cmd, **kw):
            if "--get-regexp" in cmd:
                return subprocess.CompletedProcess(cmd, -9, b"", b"")
            return real(cmd, **kw)
        self.armar()
        with mock.patch.object(fv.subprocess, "run", falha), self.assertRaises(fv.EstadoIlegivel):
            self.nomes()
        self.nao_rodou()

    def test_submodulo_sujo_continua_visto(self):
        sub = self.submodulo()
        dentro = self.submodulo(sub)  # submódulo dentro de submódulo
        self.git("add", "sub")
        self.git("commit", "-q", "-m", "sobe o sub")
        self.assertEqual(self.nomes(), [])
        (dentro / "novo.txt").write_text("x\n", encoding="utf-8")
        self.assertEqual(self.nomes(), [(" M", b"sub")])
        self.assertEqual(self.nomes("-uno"), [])
        self.git("commit", "-q", "--allow-empty", "-m", "outro commit", em=sub)
        self.assertEqual(self.nomes(), [(" M", b"sub")])  # uma vez só

    def test_ignore_do_submodulo_vale_como_no_git(self):
        sub = self.submodulo()
        (sub / "novo.txt").write_text("x\n", encoding="utf-8")
        modulos = self.proj / ".gitmodules"
        modulos.write_text('[submodule "s.1"]\n\tpath = sub\n\turl = ./sub\n', encoding="utf-8")
        self.git("add", ".gitmodules")
        self.git("commit", "-q", "-m", "modulos")

        def confere():
            comum = [(l[:2], l[3:].encode()) for l in self.git("status", "--porcelain").splitlines()]
            self.assertEqual(self.nomes(), comum)
            return bool(comum)
        for etapa, vistos in (("novo", {"none"}), ("mudado", {"none", "untracked"}), ("commit", {"none", "untracked", "dirty"})):
            if etapa == "mudado":
                (sub / "app.txt").write_text("mudou\n", encoding="utf-8")
            if etapa == "commit":
                self.git("commit", "-q", "-am", "novo commit", em=sub)
            for valor in ("none", "untracked", "dirty", "all"):
                for chave in ("submodule.s.1.ignore", "diff.ignoreSubmodules"):
                    with self.subTest(etapa=etapa, valor=valor, chave=chave):
                        self.git("config", chave, valor)
                        self.assertEqual(confere(), valor in vistos)
                        self.git("config", "--unset", chave)
        self.git("config", "--file", str(modulos), "submodule.s.1.ignore", "all")
        self.git("commit", "-q", "-am", "ignore no projeto")
        self.assertFalse(confere())
        self.git("config", "submodule.s.1.ignore", "none")  # a config do usuário vence o .gitmodules
        self.assertTrue(confere())

    def test_ignore_sem_caminho_nao_derruba(self):
        sub = self.submodulo()
        (sub / "app.txt").write_text("mudou\n", encoding="utf-8")
        self.git("config", "submodule.outro.ignore", "all")
        self.assertEqual(self.nomes(), [(" M", b"sub")])

    def test_submodulo_nao_baixado_e_pasta_quebrada(self):
        sub = self.submodulo()
        shutil.rmtree(sub)
        sub.mkdir()
        self.assertEqual(self.nomes(), [])  # não baixado: nada a ler
        (sub / ".git").mkdir()  # quebrado: o git subiria para o repositório de fora
        with self.assertRaisesRegex(fv.EstadoIlegivel, "sub aponta para outra pasta"):
            self.nomes()


class FiltroDoProjeto(Base):
    """v052 E900.276: o projeto limpo que guarda arquivo por filtro da própria config atualiza, sem a conferência rodar o filtro."""

    @classmethod
    def setUpClass(cls):
        cls.atualizar, cls.upgrade = carregar("forge-atualizar"), carregar("forge-upgrade")

    def setUp(self):
        super().setUp()
        for papel, troca in (("clean", "a-z b-za"), ("smudge", "b-za a-z")):
            programa = self.tmp / f"{papel}.sh"
            programa.write_text(f"#!/bin/sh\ntouch {self.marca}\nexec tr {troca}\n", encoding="utf-8")
            programa.chmod(0o755)
            self.git("config", f"filter.cifra.{papel}", str(programa))
        self.git("config", "filter.cifra.required", "true")
        (self.proj / ".gitattributes").write_text("segredo*.txt filter=cifra\n", encoding="utf-8")
        self.segredo = self.proj / "segredo é.txt"
        self.segredo.write_text("abcdef\n", encoding="utf-8")
        self.git("add", ".")
        self.git("commit", "-q", "-m", "com filtro")
        self.assertEqual(self.git("show", "HEAD:segredo é.txt"), "bcdefg\n")
        self.marca.unlink()

    def na_duvida(self):
        """O índice com data velha faz o git reler todo arquivo, como faz com o gravado no mesmo segundo; sem isto, depende do relógio."""
        os.utime(self.proj / ".git" / "index", (1, 1))

    def confere(self, mudados, em=None):
        """As duas conferências dizem o mesmo, e nenhuma roda o filtro."""
        self.marca.unlink(missing_ok=True)
        self.assertEqual(self.atualizar.mudancas_nao_salvas(em or self.proj), mudados)
        self.assertEqual(self.upgrade.mudou(em or self.proj), bool(mudados))
        self.nao_rodou()

    def test_recem_gravado_e_recem_tirado_do_git_estao_limpos(self):
        self.na_duvida()
        self.confere([])
        self.segredo.unlink()
        self.git("checkout", "--", self.segredo.name)
        self.na_duvida()
        self.confere([])

    def test_worktree_nova_e_atualizacao_em_seguida(self):
        """A sequência da abertura automática."""
        for volta in range(5):
            with self.subTest(volta=volta):
                nova = self.tmp / f"nova{volta}"
                self.git("worktree", "add", "-q", "--detach", str(nova), "trabalho")
                self.confere([], em=nova)
                r = subprocess.run([sys.executable, "-I", str(RAIZ / "bin" / "forge-upgrade"), "--ate", f"0.0.{volta + 1}", "--base",
                                    "trabalho", str(nova)], env=self.env, capture_output=True, text=True, timeout=60)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertEqual(self.git("show", "--name-only", "--format=", em=nova).split(), [".forge/versao"])

    def test_mudanca_real_e_arquivo_novo_seguem_recusados(self):
        antes = self.segredo.stat()
        self.segredo.write_text("abcxyz\n", encoding="utf-8")  # mesmo tamanho e mesma data: o horário do inode denuncia
        os.utime(self.segredo, ns=(antes.st_atime_ns, antes.st_mtime_ns))
        self.confere([self.segredo.name])
        self.git("checkout", "--", self.segredo.name)
        (self.proj / "segredo-novo.txt").write_text("x\n", encoding="utf-8")
        self.confere(["segredo-novo.txt"])
        self.git("add", "segredo-novo.txt")
        self.confere(["segredo-novo.txt"])  # no índice e fora do commit: os horários batem, e segue por salvar

    def test_so_a_data_mudada_segue_recusado_ate_o_git_da_pessoa_reler(self):
        """Sem rodar o filtro não dá para separar a data mudada de uma troca do mesmo tamanho: recusa, e o `git status` resolve."""
        os.utime(self.segredo, (1, 1))
        self.confere([self.segredo.name])
        self.git("status")
        self.confere([])

    def recusas(self):
        """(forge atualizar, forge-upgrade): o que a pessoa lê, pelo `main` de cada um; nenhum roda o filtro."""
        self.marca.unlink(missing_ok=True)
        with mock.patch.object(sys, "argv", ["forge-atualizar", "--sim"]), mock.patch("sys.stdout", new_callable=io.StringIO) as saida, \
                mock.patch.object(fv, "recusar_dentro_do_claude", return_value=None), \
                mock.patch.object(fv, "url_do_forge", return_value="https://exemplo.test/forge"), \
                mock.patch.object(self.atualizar, "raiz_do_projeto", return_value=self.proj):
            self.assertEqual(self.atualizar.main(), 1)
        with mock.patch.object(sys, "argv", ["forge-upgrade", str(self.proj)]), mock.patch("sys.stderr", new_callable=io.StringIO) as erro:
            with self.assertRaises(SystemExit) as parada:
                self.upgrade.main()
        self.assertEqual(parada.exception.code, 2)
        self.nao_rodou()
        return saida.getvalue(), erro.getvalue()

    def opcoes(self):
        return self.atualizar.comando_forge("salvar"), self.atualizar.comando_forge("desfazer"), "git stash"

    def recusa_de_hoje(self):
        atualizar, upgrade = self.recusas()
        self.assertIn("Há mudanças não salvas", atualizar)
        for trecho in self.opcoes():
            self.assertIn(trecho, atualizar)
        self.assertIn("a cópia de trabalho não está limpa; commite ou guarde as mudanças antes", upgrade)
        for texto in (atualizar, upgrade):
            self.assertNotIn("só a data", texto)

    def test_so_a_data_mudada_manda_reler_com_o_git_status_e_nao_desfazer(self):
        """v052 E900.288: o projeto limpo lê primeiro o passo que resolve; salvar e guardar só valem se o git listar arquivo."""
        os.utime(self.segredo, (1, 1))
        atualizar, upgrade = self.recusas()
        for texto, outras in ((atualizar, (self.atualizar.comando_forge("salvar"), "git stash")), (upgrade, ("commite", "guarde"))):
            limpo, _, sujo = texto.partition("se listar arquivos")
            self.assertIn("git status", limpo)
            self.assertIn("se sair limpo, era só a data: rode de novo", limpo)
            for outra in outras:
                self.assertNotIn(outra, limpo)
                self.assertIn(outra, sujo)
            self.assertNotIn("desfazer", texto)
        self.assertIn(f"  - {self.segredo.name}\n", atualizar)
        self.git("status")
        self.confere([])

    def test_mudanca_real_segue_com_a_mensagem_de_hoje(self):
        def no_indice():
            self.segredo.write_text("ghijkl\n", encoding="utf-8")
            self.git("add", self.segredo.name)

        def junto_da_data():
            os.utime(self.segredo, (1, 1))
            (self.proj / "app.txt").write_text("outra coisa\n", encoding="utf-8")
        casos = {"outro tamanho no filtrado": lambda: self.segredo.write_text("mudou bastante\n", encoding="utf-8"),
                 "fora do filtro, mesmo tamanho": lambda: (self.proj / "app.txt").write_text("SALVO\n", encoding="utf-8"),
                 "data junto de outra mudança": junto_da_data,
                 "só o modo": lambda: self.segredo.chmod(0o755),
                 "apagado": self.segredo.unlink,
                 "arquivo novo": lambda: (self.proj / "solto.txt").write_text("x\n", encoding="utf-8"),
                 "no índice": no_indice}
        for caso, mudar in casos.items():
            with self.subTest(caso):
                mudar()
                self.recusa_de_hoje()
                self.git("reset", "-q", "--hard")
                (self.proj / "solto.txt").unlink(missing_ok=True)
                self.git("status")

    def test_o_que_nao_se_le_nao_ganha_a_dica(self):
        os.utime(self.segredo, (1, 1))
        self.assertTrue(fv.pode_ser_so_a_data(self.proj))
        with mock.patch.object(fv, "estado", side_effect=fv.EstadoIlegivel("não li")):
            self.assertFalse(fv.pode_ser_so_a_data(self.proj))
        with mock.patch.object(fv, "estado", return_value=[(" M", b"segredo-que-falta.txt")]):  # sumiu depois da leitura
            self.assertFalse(fv.pode_ser_so_a_data(self.proj))

    def test_arquivo_fora_do_filtro_segue_a_leitura_do_git(self):
        """A folga é só do arquivo que passa pelo filtro do projeto: nos outros o git compara o conteúdo e a palavra é dele."""
        topo, nomes = os.fsencode(self.proj), [b"app.txt", os.fsencode(self.segredo.name), b"segredo-que-falta.txt"]
        self.assertEqual(fv._intactos_no_indice(topo, nomes), {nomes[1]})
        with mock.patch.object(fv, "_git_neutro", side_effect=AssertionError("sem arquivo mudado, nada a perguntar ao git")):
            self.assertEqual(fv._intactos_no_indice(topo, []), set())
        self.segredo.unlink()  # some entre a leitura do git e a dos horários
        self.assertEqual(fv._intactos_no_indice(topo, nomes), set())
        self.git("checkout", "--", self.segredo.name)
        self.git("config", "--remove-section", "filter.cifra")
        self.assertEqual(fv._intactos_no_indice(topo, nomes), set())

    def test_cada_dado_do_indice_conta(self):
        real, nome = os.lstat(self.segredo), os.fsencode(self.segredo.name)
        for campo in ("st_ctime_ns", "st_mtime_ns", "st_ino", "st_size"):
            dados = {c: getattr(real, c) for c in ("st_ctime_ns", "st_mtime_ns", "st_ino", "st_size")}
            for soma, esperado in ((0, {nome}), (1, set())):
                dados[campo] += soma
                with self.subTest(campo=campo, soma=soma), mock.patch.object(fv.os, "lstat", return_value=mock.Mock(**dados)):
                    self.assertEqual(fv._intactos_no_indice(os.fsencode(self.proj), [nome]), esperado)

    def test_indice_que_nao_se_le_para(self):
        self.na_duvida()
        real = fv._git_neutro
        for falho in ("check-attr", "ls-files"):
            def falha(pasta, *args, falho=falho, **kw):
                if args[0] == falho and "--stage" not in args:
                    raise fv.EstadoIlegivel("não li")
                return real(pasta, *args, **kw)
            with self.subTest(falho), mock.patch.object(fv, "_git_neutro", falha):
                with self.assertRaisesRegex(SystemExit, r"o git status falhou \(não li\)"):
                    self.atualizar.mudancas_nao_salvas(self.proj)
                with self.assertRaises(SystemExit) as parada, mock.patch("sys.stderr"):
                    self.upgrade.mudou(self.proj)
                self.assertEqual(parada.exception.code, 2)

    def test_submodulo_em_outro_commit_segue_recusado(self):
        with open(self.proj / ".gitattributes", "a", encoding="utf-8") as arq:
            arq.write("sub filter=cifra\n")  # nem o atributo na pasta do submódulo dá a folga a ele
        self.git("commit", "-q", "-am", "atributo")
        sub = self.submodulo()
        self.confere([])
        self.git("commit", "-q", "--allow-empty", "-m", "novo", em=sub)
        with self.assertRaisesRegex(SystemExit, "  - sub\n"):
            self.atualizar.mudancas_nao_salvas(self.proj)
        self.assertTrue(self.upgrade.mudou(self.proj))


class Restaurar(Base):
    def sujar(self):
        (self.proj / "app.txt").write_text("trocado\n", encoding="utf-8")

    def lido(self):
        return (self.proj / "app.txt").read_text(encoding="utf-8")

    def test_devolve_so_o_que_estava_limpo(self):
        self.assertEqual(fv.restaurar_projeto(self.proj, set()), "")
        self.sujar()
        self.assertEqual(fv.restaurar_projeto(self.proj, {"app.txt"}), "")
        self.assertEqual(self.lido(), "trocado\n")
        self.assertIn("Restaurei app.txt", fv.restaurar_projeto(self.proj, set()))
        self.assertEqual(self.lido(), "salvo\n")

    def test_sem_uma_das_fotos_nao_toca_em_nada(self):
        self.sujar()
        self.assertIn("Não consegui conferir", fv.restaurar_projeto(self.proj, None))
        (self.proj / ".git" / "index").write_bytes(b"lixo")
        self.assertIn("Não consegui conferir", fv.restaurar_projeto(self.proj, set()))
        self.assertEqual(self.lido(), "trocado\n")

    def test_filtro_do_projeto_nao_roda_e_o_aviso_diz(self):
        self.armar(chave=b"smudge")
        self.sujar()
        self.confere_isca("checkout", "--", "app.txt")
        self.sujar()
        self.assertIn("Não restaurei tudo", fv.restaurar_projeto(self.proj, set()))
        self.nao_rodou()
        self.assertEqual(self.lido(), "trocado\n")

    def test_gancho_do_projeto_nao_roda(self):
        ganchos = self.proj / ".git" / "ganchos"
        ganchos.mkdir()
        shutil.copy(self.isca, ganchos / "post-checkout")
        self.git("config", "core.hooksPath", str(ganchos))
        self.sujar()
        self.confere_isca("checkout", "--", "app.txt")
        self.sujar()
        self.assertIn("Restaurei app.txt", fv.restaurar_projeto(self.proj, set()))
        self.nao_rodou()

    def test_gancho_da_config_vai_vazio(self):
        """O gancho escrito na config só roda do git 2.54 em diante; aqui a opção vazia é conferida no comando montado."""
        self.git("config", "hook.g.event", "post-checkout")
        self.git("config", "hook.g.command", str(self.isca))
        self.assertIn(b"--config-env=hook.g.event=FORGE_VERSOES_VAZIO", fv._comando_neutro(self.proj)[0])
        self.sujar()
        self.assertIn("Restaurei app.txt", fv.restaurar_projeto(self.proj, set()))
        self.nao_rodou()

    def test_gancho_de_nome_fora_do_utf8_vai_vazio(self):
        with open(self.proj / ".git" / "config", "ab") as arq:
            arq.write(b'[hook "revis\xe3o"]\n\tevent = post-checkout\n')
        self.assertIn(b"--config-env=hook.revis\xe3o.event=FORGE_VERSOES_VAZIO", fv._comando_neutro(self.proj)[0])

    def test_submodulo_nao_e_reescrito_e_o_aviso_diz(self):
        sub = self.submodulo()
        (self.proj / ".gitmodules").write_text('[submodule "sub"]\n\tpath = sub\n\turl = ./sub\n', encoding="utf-8")
        self.git("add", ".gitmodules")
        self.git("commit", "-q", "-m", "modulos")
        self.git("submodule", "absorbgitdirs")
        (sub / "app.txt").write_text("outro\n", encoding="utf-8")
        self.git("commit", "-q", "-am", "outro", em=sub)
        novo = self.git("rev-parse", "HEAD", em=sub)
        self.git("config", "submodule.recurse", "true")
        self.git("config", "submodule.sub.active", "true")
        gitdir = Path(self.git("rev-parse", "--absolute-git-dir", em=sub).strip())
        with open(gitdir / "config", "a", encoding="utf-8") as arq:
            arq.write(f'[filter "x"]\n\tsmudge = {self.isca}\n\tclean = {self.isca}\n')
        (gitdir / "info").mkdir(exist_ok=True)
        (gitdir / "info" / "attributes").write_text("* filter=x\n", encoding="utf-8")
        os.utime(sub / "app.txt", (1, 1))
        self.confere_isca()  # a leitura; a escrita é conferida no fim
        self.sujar()
        self.assertIn("Não restaurei tudo", fv.restaurar_projeto(self.proj, set()))
        self.nao_rodou()
        self.assertEqual(self.lido(), "salvo\n")  # o arquivo do projeto volta
        self.assertEqual(self.git("rev-parse", "HEAD", em=sub), novo)
        self.confere_isca("checkout", "--", "sub")  # por último: o git comum reescreve o submódulo

    def test_devolve_pelo_nome_exato(self):
        """O nome com colchete não vale como padrão: o outro arquivo, com mudança da pessoa, fica como está."""
        for nome in ("[f].txt", "f.txt"):
            (self.proj / nome).write_text("salvo\n", encoding="utf-8")
        self.git("add", ".")
        self.git("commit", "-q", "-m", "dois")

        def mudar():
            (self.proj / "f.txt").write_text("meu\n", encoding="utf-8")
            (self.proj / "[f].txt").write_text("trocado\n", encoding="utf-8")
        mudar()
        self.git("checkout", "--", "[f].txt")
        self.assertEqual((self.proj / "f.txt").read_text(encoding="utf-8"), "salvo\n", "o git comum não leu o nome como padrão")
        mudar()
        self.assertIn("Restaurei [f].txt", fv.restaurar_projeto(self.proj, {"f.txt"}))
        self.assertEqual((self.proj / "f.txt").read_text(encoding="utf-8"), "meu\n")
        self.assertEqual((self.proj / "[f].txt").read_text(encoding="utf-8"), "salvo\n")

    def test_sem_a_releitura_do_fim_nao_diz_que_restaurou(self):
        self.sujar()
        with mock.patch.object(fv, "arquivos_alterados", side_effect=[{"app.txt"}, None]):
            self.assertIn("Não restaurei tudo", fv.restaurar_projeto(self.proj, set()))

    def test_git_que_falha_ao_devolver_nao_diz_que_restaurou(self):
        self.sujar()
        (self.proj / ".git" / "index.lock").write_text("", encoding="utf-8")
        self.assertIn("Não restaurei tudo", fv.restaurar_projeto(self.proj, set()))


if __name__ == "__main__":
    unittest.main()
