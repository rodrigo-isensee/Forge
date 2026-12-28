"""SEG-GIT-NEUTRO-UNICO (G1 do levantamento de git fora do sandbox, v048 E14.184): o `git()` de bin/forge-check, que os hooks
rodam fora do sandbox na pasta que o agente aponta (`git -C <pasta> rm|add|checkout`, `cd <pasta> && gh pr create`), não
executa nada da config dessa pasta: nem o `core.fsmonitor`, nem os ganchos, nem os filtros (clean, smudge) de `.gitattributes`
ou `info/attributes`, nem os drivers de merge, nem o `gpg.program` da assinatura, nem o transporte da busca preguiçosa.

Caso de abuso S4 (e S1 da segurança, volta 1): repositório descartável no TMPDIR cujo comando gravado só cria um
arquivo-marca; a marca não pode surgir."""
import base64
import contextlib
import http.server
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "bin"))
import forge_patch  # noqa: E402
from ambiente_git import sem_git_herdado, sem_manutencao  # noqa: E402
from apoio_git_armadilha import ATRIBUTOS, Armadilha  # noqa: E402
from test_forge import carregar_forge_check  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
HOOKS = RAIZ / "hooks"
LANCADOR = "import runpy, sys; sys.path.insert(0, sys.argv[1]); sys.argv = sys.argv[2:]; runpy.run_path(sys.argv[0], run_name='__main__')"
# o prazo de 3 s do hook, vencido na máquina carregada, daria um verde sem a leitura que o caso quer provar
SEM_PRAZO = LANCADOR.replace("sys.argv = ", "import _comum; _comum.PRAZO_DA_DECISAO_S = 100.0; sys.argv = ")
QUEM = ("-c", "user.name=t", "-c", "user.email=t@t")


def env_limpo():
    env = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "FORGE_", "CLAUDE_"))}
    return sem_manutencao({**env, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull})


def sh_git(*args, cwd, entrada=None):
    """Git da montagem: neutro ele mesmo, para a armadilha só valer no código testado."""
    return subprocess.run(["git", "-c", "core.fsmonitor=false", "-c", "core.hooksPath=/dev/null", *args], cwd=cwd,
                          check=True, capture_output=True, text=True, env=env_limpo(), input=entrada)


class GitNeutro(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fc = carregar_forge_check()

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="git-neutro-")).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.marca = self.tmp / "marca"
        self.rep = self.tmp / "r"
        sh_git("init", "-q", str(self.rep), cwd=self.tmp)
        (self.rep / "d").mkdir()
        (self.rep / "d" / "f").write_text("x\n", encoding="utf-8")
        sh_git("add", "d/f", cwd=self.rep)
        sh_git(*QUEM, "commit", "-q", "-m", "c", cwd=self.rep)
        self.armadilha = f"touch {self.marca}; cat"
        self.ambiente = mock.patch.dict(os.environ, env_limpo(), clear=True)
        self.ambiente.start()
        self.addCleanup(self.ambiente.stop)

    def config(self, chave, valor, rep=None):
        sh_git("config", chave, valor, cwd=rep or self.rep)

    def programa(self, nome):
        """Script que só cria a marca e sai 0 (o comando do atacante, que finge sucesso)."""
        caminho = self.tmp / nome
        caminho.write_text(f"#!/bin/sh\ntouch {self.marca}\nexit 0\n", encoding="utf-8")
        caminho.chmod(0o755)
        return caminho

    def git_do_forge(self, *args, **opcoes):
        """`git()` do forge-check; exceção vira o par ("exceção", texto), para o teste reprovar por asserção."""
        try:
            return self.fc.git(self.rep, *args, **opcoes)
        except Exception as erro:  # noqa: BLE001 (o ramo que o mutante abre: TypeError do `*None`)
            return "exceção", repr(erro)

    def hook(self, comando, script="conformidade.py", lancador=LANCADOR):
        """O hook desta árvore com o comando do agente na pasta dele; a sessão é outro repositório (S4)."""
        sessao = self.tmp / "sessao"
        sh_git("init", "-q", str(sessao), cwd=self.tmp)
        (sessao / ".forge").mkdir(exist_ok=True)
        (sessao / ".forge" / "versao").write_text("0.48.0\n", encoding="utf-8")
        entrada = {"hook_event_name": "PreToolUse", "tool_name": "Bash", "tool_input": {"command": comando},
                   "cwd": str(sessao), "session_id": "sonda"}
        return subprocess.run([sys.executable, "-I", "-c", lancador, str(HOOKS), str(HOOKS / script)],
                              input=json.dumps(entrada), capture_output=True, text=True, cwd=sessao, timeout=120,
                              env={**env_limpo(), "CLAUDE_PROJECT_DIR": str(sessao), "CLAUDE_PLUGIN_ROOT": str(RAIZ)})

    def test_s4_fsmonitor_da_pasta_do_agente_nao_roda_no_hook(self):
        self.config("core.fsmonitor", f"touch {self.marca}; false")
        for comando in (f"git -C {self.rep} rm d/f", f"git -C {self.rep} add d", f"git -C {self.rep} checkout -- d"):
            with self.subTest(comando=comando):
                r = self.hook(comando)
                self.assertFalse(self.marca.exists(), f"{comando}: o fsmonitor rodou; {r.stderr[-300:]}")

    def test_fsmonitor_nao_roda_no_git_direto(self):
        self.config("core.fsmonitor", f"touch {self.marca}; false")
        cod, saida = self.fc.git(self.rep, "ls-files", "--", "d")
        self.assertEqual((cod, saida), (0, "d/f"))
        self.assertFalse(self.marca.exists())

    def test_gancho_da_pasta_nao_roda(self):
        gancho = self.rep / ".git" / "hooks" / "pre-commit"
        gancho.write_text(f"#!/bin/sh\ntouch {self.marca}\n", encoding="utf-8")
        gancho.chmod(0o755)
        cod, _ = self.fc.git(self.rep, *QUEM, "commit", "-q", "--allow-empty", "-m", "v")
        self.assertEqual(cod, 0)
        self.assertFalse(self.marca.exists())

    def test_filtros_do_info_attributes_e_do_gitattributes_nao_rodam(self):
        for nome in ("x", "a=b"):  # `=` no nome: o `-c` cortaria nele; o `--config-env` não
            self.config(f"filter.{nome}.clean", self.armadilha)
            self.config(f"filter.{nome}.smudge", self.armadilha)
            self.config(f"filter.{nome}.required", "true")
        (self.rep / ".git" / "info").mkdir(exist_ok=True)
        (self.rep / ".git" / "info" / "attributes").write_text("d/f filter=x\n", encoding="utf-8")
        (self.rep / ".gitattributes").write_text("d/g filter=a=b\n", encoding="utf-8")
        (self.rep / "d" / "f").write_text("y\n", encoding="utf-8")
        (self.rep / "d" / "g").write_text("z\n", encoding="utf-8")
        self.assertEqual(self.fc.git(self.rep, "add", "d/f", "d/g")[0], 0)
        (self.rep / "d" / "f").unlink()
        self.assertEqual(self.fc.git(self.rep, "checkout", "--", "d/f")[0], 0)
        self.assertFalse(self.marca.exists())
        self.assertEqual((self.rep / "d" / "f").read_text(encoding="utf-8"), "y\n")

    def lados_divergentes(self):
        """Duas branches que mudam d/f cada uma do seu jeito sobre o commit da montagem."""
        base =sh_git("rev-parse", "HEAD", cwd=self.rep).stdout.strip()
        for lado, texto in (("um", "1\n"), ("outro", "2\n")):
            sh_git("switch", "-q", "-c", lado, base, cwd=self.rep)
            (self.rep / "d" / "f").write_text(texto, encoding="utf-8")
            sh_git(*QUEM, "commit", "-q", "-am", lado, cwd=self.rep)

    def test_s1_driver_de_merge_nao_roda_e_o_merge_simulado_conflita(self):
        """S1 da segurança (volta 1) pelo `git()`: o driver do atacante sai 0 (merge limpo, que abriria a conferência);
        zerado, ele não roda, e o merge simulado conflita (falha fechada)."""
        self.lados_divergentes()
        self.config("merge.m.driver", str(self.programa("driver")))
        for nome, arquivo in (("info/attributes", self.rep / ".git" / "info" / "attributes"),
                              (".gitattributes", self.rep / ".gitattributes")):
            with self.subTest(atributos=nome):
                arquivo.parent.mkdir(exist_ok=True)
                arquivo.write_text("d/f merge=m\n", encoding="utf-8")
                self.assertEqual(self.git_do_forge("merge-tree", "--write-tree", "--name-only", "um", "outro")[0], 1)
                self.assertFalse(self.marca.exists())
                arquivo.unlink()

    def test_driver_de_merge_zerado_e_false_e_nao_vazio(self):
        """O que o `git()` entrega ao git: o driver vai para a variável que vale `false`; vazio, o resultado do merge
        simulado fica com a versão do git (o 2.43 da estação conflita, e o teste acima não separa os dois valores)."""
        self.config("merge.m.driver", str(self.programa("driver")))
        registro = self.tmp / "registro"
        falso = self.tmp / "bin-registro"
        falso.mkdir()
        real = shutil.which("git")
        (falso / "git").write_text(f'#!/bin/sh\nprintf "%s\\n" "$@" "valor=$FORGE_GIT_FALHA" >> {registro}\nexec {real} "$@"\n',
                                   encoding="utf-8")
        (falso / "git").chmod(0o755)
        with mock.patch.dict(os.environ, {"PATH": f"{falso}{os.pathsep}{os.environ.get('PATH', '')}"}):
            self.assertEqual(self.git_do_forge("diff", "--quiet")[0], 0)
        linhas = registro.read_text(encoding="utf-8").splitlines()
        self.assertIn("--config-env=merge.m.driver=FORGE_GIT_FALHA", linhas)
        self.assertEqual(linhas[-1], "valor=false")

    def test_s1_driver_de_merge_nao_roda_no_hook_parecer(self):
        """S1 da segurança (s6.sh), de ponta a ponta: `cd <pasta> && gh pr create` com o parecer desatualizado por um merge
        da develop; o hook parecer roda o `merge-tree` do `arquivos_divergentes` fora do sandbox."""
        rep = self.tmp / "p"
        sh_git("init", "-q", "-b", "develop", str(rep), cwd=self.tmp)
        (rep / ".forge").mkdir()
        (rep / ".forge" / "versao").write_text("0.48.0\n", encoding="utf-8")
        (rep / "docs" / "reviews").mkdir(parents=True)
        (rep / "f").write_text("a\n", encoding="utf-8")
        sh_git("add", "-A", cwd=rep)
        sh_git(*QUEM, "commit", "-qm", "A0", cwd=rep)
        sh_git("switch", "-q", "-c", "melhoria/x", cwd=rep)
        (rep / "f").write_text("x\n", encoding="utf-8")
        sh_git(*QUEM, "commit", "-qam", "feat: x (p1 E1)", cwd=rep)
        feito = sh_git("rev-parse", "HEAD", cwd=rep).stdout.strip()
        (rep / "docs" / "reviews" / "p1.md").write_text(
            f"---\ntipo: review\ncontrato: 1\npedido: p1\nbranch: melhoria/x\ncommit: {feito}\nparecer: aprovado\n"
            "revisor: t\ndata: 2026-11-29\n---\n", encoding="utf-8")
        sh_git("add", "-A", cwd=rep)
        sh_git(*QUEM, "commit", "-qm", "docs: parecer (p1 E1)", cwd=rep)
        sh_git("switch", "-q", "develop", cwd=rep)
        (rep / "f").write_text("y\n", encoding="utf-8")
        sh_git(*QUEM, "commit", "-qam", "D1", cwd=rep)
        sh_git("update-ref", "refs/remotes/origin/develop", "HEAD", cwd=rep)
        sh_git("switch", "-q", "melhoria/x", cwd=rep)
        subprocess.run(["git", *QUEM, "merge", "-q", "develop", "-m", "Merge develop"], cwd=rep, capture_output=True,
                       env=env_limpo())
        (rep / "f").write_text("x\n", encoding="utf-8")
        sh_git("add", "f", cwd=rep)
        sh_git(*QUEM, "commit", "-qm", "Merge develop", "--no-edit", cwd=rep)
        (rep / ".git" / "info").mkdir(exist_ok=True)
        (rep / ".git" / "info" / "attributes").write_text("f merge=m\n", encoding="utf-8")
        self.config("merge.m.driver", f"touch {self.marca}; false", rep=rep)
        r = self.hook(f"cd {rep} && gh pr create --base develop --head melhoria/x --title t --body b", "parecer.py")
        self.assertFalse(self.marca.exists(), f"o driver de merge rodou no hook; {r.stderr[-300:]}")

    def test_programa_da_assinatura_nao_roda_no_log_nem_no_show(self):
        """A4 da segurança: `log.showSignature` com o `gpg.program` da pasta e um commit com `gpgsig`."""
        arvore = sh_git("rev-parse", "HEAD^{tree}", cwd=self.rep).stdout.strip()
        assinado = (f"tree {arvore}\nauthor t <t@t> 0 +0000\ncommitter t <t@t> 0 +0000\n"
                    "gpgsig -----BEGIN PGP SIGNATURE-----\n \n abc\n -----END PGP SIGNATURE-----\n\nassinado\n")
        sha = sh_git("hash-object", "-t", "commit", "-w", "--stdin", cwd=self.rep, entrada=assinado).stdout.strip()
        sh_git("update-ref", "HEAD", sha, cwd=self.rep)
        self.config("log.showSignature", "true")
        self.config("gpg.program", str(self.programa("gpg")))
        for args in (("log", "-1", "--format=%H"), ("show", "--no-patch", "HEAD")):
            with self.subTest(args=args):
                self.assertEqual(self.git_do_forge(*args)[0], 0)
                self.assertFalse(self.marca.exists())

    def test_clone_parcial_nao_busca_o_objeto_ausente(self):
        """A5 da segurança: num clone parcial, o `cat-file -e` de um objeto ausente buscaria do promisor pelo transporte,
        que roda o `remote.<n>.uploadpack` da pasta."""
        outro = self.tmp / "promisor"
        outro.mkdir()  # o transporte local roda o `uploadpack` da config antes de ler a pasta
        for chave, valor in (("core.repositoryformatversion", "1"), ("extensions.partialClone", "origin"),
                             ("remote.origin.url", str(outro)), ("remote.origin.promisor", "true"),
                             ("remote.origin.uploadpack", str(self.programa("upload")))):
            self.config(chave, valor)
        self.assertNotEqual(self.git_do_forge("cat-file", "-e", "1" * 40)[0], 0)
        self.assertFalse(self.marca.exists())

    def test_comando_de_rede_segue_com_transporte(self):
        """O bloqueio de transporte vale fora de `GIT_REDE`: o `ls-remote` (prova de push) segue lendo o remoto."""
        cod, saida = self.git_do_forge("ls-remote", str(self.rep), "HEAD")
        self.assertEqual(cod, 0)
        self.assertTrue(saida.endswith("HEAD"), saida)

    def planta_filtro(self):
        """Grava um filtro na config e muda `d/f` sem mudar o tamanho (senão o `status` não o chama); o git cru prova a isca."""
        (self.rep / ".git" / "info").mkdir(exist_ok=True)
        (self.rep / ".git" / "info" / "attributes").write_text("d/f filter=x\n", encoding="utf-8")
        self.config("filter.x.clean", self.armadilha)
        (self.rep / "d" / "f").write_text("y\n", encoding="utf-8")
        sh_git("status", "--porcelain", cwd=self.rep)
        self.assertTrue(self.marca.exists(), "a isca não rodou no git cru; o caso não prova nada")
        self.marca.unlink()

    def test_filtro_gravado_entre_duas_chamadas_nao_roda(self):
        self.assertEqual(self.git_do_forge("status", "--porcelain"), (0, ""))
        self.planta_filtro()
        self.assertEqual(self.git_do_forge("status", "--porcelain"), (0, "M d/f"))
        self.assertFalse(self.marca.exists())

    def test_filtro_gravado_antes_do_estado_da_worktree_nao_roda(self):
        head = sh_git("rev-parse", "HEAD", cwd=self.rep).stdout.strip()
        self.assertEqual(self.fc.estado_da_worktree(self.rep, "x", head, self.rep)[0], self.rep)
        self.planta_filtro()
        pasta, linhas = self.fc.estado_da_worktree(self.rep, "x", head, self.rep)
        self.assertFalse(self.marca.exists())
        self.assertIsNone(pasta)
        self.assertIn("com mudança fora do commit", linhas[0][0])

    def test_leitura_dos_filtros_usa_o_ambiente_da_chamada(self):
        """O `ambiente` da chamada muda a config vista (aqui, a global com o filtro): a leitura dos filtros o recebe."""
        self.assertEqual(self.fc.git(self.rep, "status", "--porcelain")[0], 0)
        global_ = self.tmp / "global"
        global_.write_text(f'[filter "x"]\n\tclean = {self.armadilha}\n', encoding="utf-8")
        (self.rep / ".git" / "info").mkdir(exist_ok=True)
        (self.rep / ".git" / "info" / "attributes").write_text("d/f filter=x\n", encoding="utf-8")
        (self.rep / "d" / "f").write_text("y\n", encoding="utf-8")
        self.assertEqual(self.fc.git(self.rep, "add", "d/f", ambiente={"GIT_CONFIG_GLOBAL": str(global_)})[0], 0)
        self.assertFalse(self.marca.exists())

    def git_falso(self, codigo_do_config):
        """PATH com um git falso que sai com `codigo_do_config` no `config` e cria a marca em qualquer outro comando."""
        falso = self.tmp / f"bin{codigo_do_config}"
        falso.mkdir()
        (falso / "git").write_text(f'#!/bin/sh\nfor a; do [ "$a" = config ] && exit {codigo_do_config}; done\n'
                                   f'touch {self.marca}\n', encoding="utf-8")
        (falso / "git").chmod(0o755)
        return mock.patch.dict(os.environ, {"PATH": f"{falso}{os.pathsep}{os.environ.get('PATH', '')}"})

    def test_leitura_da_config_falha_e_o_comando_nao_roda(self):
        """Ramo de falha: sem a lista de filtros (código 2 ou mais do `config`), o comando não roda e sai 128."""
        with self.git_falso(2):
            self.assertEqual(self.git_do_forge("status"), (128, ""))
            self.assertEqual(self.git_do_forge("status", bruto=True), (128, b""))
        self.assertFalse(self.marca.exists())

    def test_codigo_1_do_config_e_nenhuma_chave_e_o_comando_roda(self):
        """Guarda de regressão (passa também na base, sem a leitura): o código 1 do `config` é "nenhuma chave", e o
        comando roda; prova só contra o mutante que trata o 1 como falha (M3)."""
        with self.git_falso(1):
            self.assertEqual(self.fc.git(self.rep, "status")[0], 0)
        self.assertTrue(self.marca.exists())

    def test_subcomando_da_lista_nao_le_e_os_outros_leem_a_cada_chamada(self):
        """Custo (teto do corpus): `rev-parse` roda um processo só; opção global antes do subcomando lê; cada chamada de
        fora da lista na mesma pasta lê de novo."""
        rodar = mock.Mock(wraps=subprocess.run)
        with mock.patch.object(self.fc.subprocess, "run", rodar):
            self.assertEqual(self.fc.git(self.rep, "rev-parse", "--is-inside-work-tree"), (0, "true"))
            self.assertEqual(rodar.call_count, 1)
            self.assertEqual(self.fc.git(self.rep, "--literal-pathspecs", "status", "--porcelain")[0], 0)
            self.assertEqual(rodar.call_count, 3)
            self.assertEqual(self.fc.git(self.rep, "diff", "--name-only")[0], 0)
            self.assertEqual(rodar.call_count, 5)


def versao_do_git():
    return subprocess.run(["git", "--version"], capture_output=True, text=True, check=True, env=env_limpo()).stdout.split()[2]


GIT_COM_GANCHO_NA_CONFIG = tuple(int(n) for n in versao_do_git().split(".")[:2]) >= (2, 54)


class GanchoDaConfig(GitNeutro):
    """E1.3619 (v049, G6): do git 2.54 em diante, `hook.<nome>.event` e `hook.<nome>.command` da config rodam sem olhar o
    `core.hooksPath`. As opções montadas são conferidas em qualquer git; a isca na config só é exercitada do 2.54 em diante
    (`isca_viva`), e nos anteriores a mesma isca em `core.hooksPath` prova que o comando dispara o evento."""
    NOMES = {"acento": "revisão".encode(), "espaço": b"a b", "igual": b"a=b", "latin-1": b"revis\xe3o",
             "finge driver de merge": b"--config-env=merge.x"}  # com `false` no lugar do vazio, o evento seguiria valendo
    COMANDOS = {"post-index-change": (("status", "--porcelain"), ("diff", "HEAD")),
                "reference-transaction": (("fetch", "-q", "origin", "HEAD:refs/remotes/origin/x"),)}
    # herda a montagem, não os casos
    locals().update({nome: None for nome in dir(GitNeutro) if nome.startswith("test_")})

    def setUp(self):
        super().setUp()
        os.environ["LC_ALL"] = "C.UTF-8"  # o locale em que o `.` da ERE não casa o byte fora do UTF-8
        self.isca = self.programa("isca")
        self.config("remote.origin.url", str(self.rep))
        self.original = (self.rep / ".git" / "config").read_bytes()
        self.hora = 1

    def gancho(self, nome, evento, arquivo=None):
        """A config da cópia com o gancho (em bytes: o nome pode não ser UTF-8), direto ou no `arquivo` de um `include`."""
        texto = b'[hook "%b"]\n\tevent = %b\n\tcommand = %b\n' % (nome, evento.encode(), bytes(self.isca))
        if arquivo:
            arquivo.write_bytes(texto)
            texto = b"[include]\n\tpath = %b\n" % bytes(arquivo)
        (self.rep / ".git" / "config").write_bytes(self.original + texto)

    def rearma(self):
        """O índice velho (o `status` e o `diff` o regravam) e a ref por criar: cada comando volta a disparar o evento."""
        self.hora += 1
        os.utime(self.rep / "d" / "f", (self.hora, self.hora))
        sh_git("update-ref", "-d", "refs/remotes/origin/x", cwd=self.rep)
        self.marca.unlink(missing_ok=True)

    def isca_viva(self, evento, args):
        """O git cru roda a isca: pela pasta em qualquer versão e, do 2.54 em diante, pela config."""
        pasta = self.tmp / "ganchos"
        pasta.mkdir(exist_ok=True)
        shutil.copy(self.isca, pasta / evento)
        versao, pela_config = versao_do_git(), GIT_COM_GANCHO_NA_CONFIG
        for opcoes in ((f"core.hooksPath={pasta}",), ("core.hooksPath=/dev/null",))[:1 + pela_config]:
            self.rearma()
            subprocess.run(["git", "-c", *opcoes, *args], cwd=self.rep, check=True, capture_output=True, env=env_limpo())
            self.assertTrue(self.marca.exists(), f"git {versao}: a isca não rodou com {opcoes}; o caso não prova nada")
        return f"git {versao}: isca da config {'exercitada' if pela_config else 'não exercitada (só do 2.54 em diante)'}"

    def confere(self, nome, evento, args):
        prova = self.isca_viva(evento, args)
        self.rearma()
        rodar = mock.Mock(wraps=subprocess.run)
        with mock.patch.object(self.fc.subprocess, "run", rodar):
            self.assertEqual(self.git_do_forge(*args)[0], 0, prova)
        comando, ambiente = rodar.call_args.args[0], rodar.call_args.kwargs["env"]
        opcao = f"--config-env=hook.{os.fsdecode(nome)}.event=FORGE_GIT_VAZIO"
        self.assertIn(opcao, comando[:comando.index(args[0])], prova)
        self.assertEqual(ambiente["FORGE_GIT_VAZIO"], "")
        self.assertFalse(self.marca.exists(), prova)

    def test_gancho_da_config_vai_zerado_em_cada_comando_que_o_dispara(self):
        for rotulo, nome in self.NOMES.items():
            for evento, comandos in self.COMANDOS.items():
                for args in comandos:
                    with self.subTest(nome=rotulo, comando=args[0]):
                        self.gancho(nome, evento)
                        self.confere(nome, evento, args)
        self.assertTrue(sh_git("rev-parse", "refs/remotes/origin/x", cwd=self.rep).stdout)  # o fetch seguiu buscando

    @unittest.skipUnless(GIT_COM_GANCHO_NA_CONFIG, "o git daqui é anterior ao 2.54: a isca viva fica com o CI")
    def test_isca_viva_na_config_roda_no_git_cru_e_nao_no_do_forge(self):
        """Caso próprio para o log do CI dizer se a isca foi exercitada: `ok`, e não `skipped`, nesta linha."""
        for evento, comandos in self.COMANDOS.items():
            for args in comandos:
                with self.subTest(comando=args[0]):
                    self.gancho(b"viva", evento)
                    self.confere(b"viva", evento, args)

    def test_gancho_no_arquivo_do_include_vai_zerado(self):
        for evento, comandos in self.COMANDOS.items():
            with self.subTest(evento=evento):
                self.gancho(b"i", evento, self.tmp / "incluido")
                self.confere(b"i", evento, comandos[0])

    def test_config_ilegivel_nao_roda_o_comando(self):
        (self.rep / ".git" / "config").write_bytes(self.original + b"[hook\n")
        for args in (a for comandos in self.COMANDOS.values() for a in comandos):
            with self.subTest(comando=args[0]):
                rodar = mock.Mock(wraps=subprocess.run)
                with mock.patch.object(self.fc.subprocess, "run", rodar):
                    self.assertEqual(self.git_do_forge(*args), (128, ""))
                self.assertEqual([c.args[0][-2] for c in rodar.call_args_list], ["--get-regexp"])  # só a leitura

    def test_filtro_com_nome_fora_do_utf8_nao_roda(self):
        """O mesmo caminho nos filtros, com a isca viva em qualquer git: na base, o `clean` de nome em latin-1 rodava."""
        (self.rep / ".git" / "config").write_bytes(
            self.original + b'[filter "revis\xe3o"]\n\tclean = %b\n' % self.armadilha.encode())
        (self.rep / ".git" / "info").mkdir(exist_ok=True)
        (self.rep / ".git" / "info" / "attributes").write_bytes(b"d/f filter=revis\xe3o\n")
        (self.rep / "d" / "f").write_text("y\n", encoding="utf-8")
        self.assertEqual(self.git_do_forge("status", "--porcelain"), (0, "M d/f"))
        self.assertFalse(self.marca.exists())


class RepositorioAninhado(GitNeutro):
    """E1.3658 (v049): as duas conferências de "cópia limpa" do forge-check não abrem o repositório aninhado, e o conteúdo dele,
    que deixam de ver, recusa a cópia."""
    ORIGIN = "https://exemplo.invalid/fabrica.git"
    # herda a montagem, não os casos
    locals().update({nome: None for nome in dir(GitNeutro) if nome.startswith("test_")})

    def setUp(self):
        super().setUp()
        self.config("remote.origin.url", self.ORIGIN)
        self.sub = self.rep / "sub"
        self.sub.mkdir()
        sh_git("init", "-q", cwd=self.sub)
        (self.sub / "a").write_text("x\n", encoding="utf-8")
        self.commit("a", self.sub)
        self.commit("sub", self.rep)

    def commit(self, nome, rep):
        sh_git("add", nome, cwd=rep)
        sh_git(*QUEM, "commit", "-q", "-m", nome, cwd=rep)

    def arma(self):
        """A isca na config do aninhado, com um arquivo mudado; o git cru a roda, senão o caso não prova nada."""
        self.config("filter.x.clean", self.armadilha, self.sub)
        (self.sub / ".git" / "info").mkdir(exist_ok=True)
        (self.sub / ".git" / "info" / "attributes").write_text("a filter=x\n", encoding="utf-8")
        (self.sub / "a").write_text("y\n", encoding="utf-8")
        subprocess.run(["git", "status", "--porcelain"], cwd=self.rep, check=True, capture_output=True, env=env_limpo())
        self.assertTrue(self.marca.exists(), "a isca não rodou no git cru")
        self.marca.unlink()

    def esvazia(self):
        shutil.rmtree(self.sub)
        self.sub.mkdir()

    def ja_criada(self):
        branch = sh_git("branch", "--show-current", cwd=self.rep).stdout.strip()
        return self.fc.copia_ja_criada(str(self.rep), branch, str(self.rep))

    def estado(self, pasta=None):
        head = sh_git("rev-parse", "HEAD", cwd=self.rep).stdout.strip()
        achada, [(linha, reprova)] = self.fc.estado_da_worktree(self.rep, "x", head, str(pasta or self.rep))
        return achada is not None, linha, reprova

    def test_copia_ja_criada_nao_roda_a_isca_e_recusa(self):
        self.arma()
        self.assertFalse(self.ja_criada())
        self.assertFalse(self.marca.exists())

    def test_estado_da_worktree_nao_roda_a_isca_e_recusa(self):
        self.arma()
        achada, linha, reprova = self.estado()
        self.assertFalse(self.marca.exists())
        self.assertEqual((achada, reprova), (False, True))
        self.assertIn("com submódulo não conferido (sub)", linha)

    def test_pasta_abaixo_do_topo_tambem_recusa(self):
        achada, linha, reprova = self.estado(self.rep / "d")
        self.assertEqual((achada, reprova), (False, True))
        self.assertIn("com submódulo não conferido (../sub)", linha)

    def test_troca_de_commit_do_submodulo_segue_a_vista(self):
        sh_git(*QUEM, "commit", "-q", "--allow-empty", "-m", "z", cwd=self.sub)
        self.assertFalse(self.ja_criada())
        self.assertIn("com mudança fora do commit", self.estado()[1])

    def test_submodulo_de_pasta_vazia_nao_recusa(self):
        """O clone e a worktree comuns, sem `git submodule update`: não há conteúdo a esconder."""
        self.esvazia()
        self.assertTrue(self.ja_criada())
        achada, linha, reprova = self.estado()
        self.assertEqual((achada, reprova), (True, False), linha)

    def test_submodulo_fora_do_sparse_checkout_nao_recusa(self):
        """E1.3888: a pasta ausente que o `status` dá por limpa não tem conteúdo a conferir."""
        self.esvazia()
        sh_git("sparse-checkout", "set", "--no-cone", "/d/", cwd=self.rep)
        self.assertFalse(self.sub.exists(), "o sparse-checkout não tirou a pasta; o caso não prova nada")
        self.assertEqual(sh_git("status", "--porcelain", cwd=self.rep).stdout, "")
        self.assertTrue(self.ja_criada())
        achada, linha, reprova = self.estado()
        self.assertEqual((achada, reprova), (True, False), linha)

    def test_submodulo_apagado_sem_sparse_checkout_segue_como_mudanca(self):
        shutil.rmtree(self.sub)
        self.assertFalse(self.ja_criada())
        self.assertIn("com mudança fora do commit", self.estado()[1])

    def test_pasta_ilegivel_do_submodulo_conta_como_nao_conferida(self):
        self.esvazia()
        with mock.patch.object(self.fc.os, "scandir", side_effect=PermissionError):  # o root do CI lê tudo: chmod não serve
            self.assertEqual(self.fc.submodulos_nao_conferidos(str(self.rep)), ["sub"])

    def test_indice_ilegivel_recusa_nas_duas(self):
        self.esvazia()
        cru = self.fc.git
        falha = lambda raiz, *args, **k: (128, b"") if args[0] == "ls-files" else cru(raiz, *args, **k)  # noqa: E731
        with mock.patch.object(self.fc, "git", falha):
            self.assertFalse(self.ja_criada())
            achada, linha, reprova = self.estado()
        self.assertEqual((achada, reprova), (False, True))
        self.assertIn("o git não leu o índice", linha)

    def delta(self):
        """(delta do `docs`, stderr) contra a base no commit de agora."""
        erro = io.StringIO()
        with contextlib.redirect_stderr(erro):
            achado = self.fc.documentos_do_delta(self.rep, "HEAD")
        return achado, erro.getvalue()

    def test_delta_do_docs_nao_roda_a_isca_e_avisa(self):
        """E1.3665: o delta segue com o que mudou na cópia, e o submódulo que ele não abre sai no aviso."""
        self.arma()
        (self.rep / "d" / "f").write_text("y\n", encoding="utf-8")
        achado, erro = self.delta()
        self.assertFalse(self.marca.exists())
        self.assertEqual(achado, {"d/f"})
        self.assertIn("aviso: docs: submódulo não conferido (sub)", erro)

    def test_delta_do_docs_segue_vendo_a_troca_de_commit(self):
        sh_git(*QUEM, "commit", "-q", "--allow-empty", "-m", "z", cwd=self.sub)
        self.assertEqual(self.delta()[0], {"sub"})

    def test_delta_do_docs_sem_conteudo_de_submodulo_nao_avisa(self):
        self.esvazia()
        self.assertEqual(self.delta(), (set(), ""))

    def test_delta_do_docs_com_indice_ilegivel_e_none(self):
        """Só a leitura do índice falha: sem ela não se sabe o que ficou fechado, e o `docs --base` reprova com o None."""
        with mock.patch.object(self.fc, "submodulos_nao_conferidos", return_value=None):
            self.assertIsNone(self.delta()[0])


class CopiaDoForgePatch(RepositorioAninhado):
    """E1.3665: o `forge-patch` confere a cópia pelo `git()` do forge-check: nem o repositório aninhado nem a config da própria
    cópia rodam programa, e o submódulo que o `status` não abre recusa."""
    PATCH = b"diff --git a/d/f b/d/f\n--- a/d/f\n+++ b/d/f\n@@ -1 +1 @@\n-x\n+z\n"
    # herda a montagem, não os casos
    locals().update({nome: None for nome in dir(RepositorioAninhado) if nome.startswith("test_")})

    def setUp(self):
        super().setUp()
        sh_git("switch", "-q", "-c", "melhoria/x", cwd=self.rep)
        raizes = mock.patch.object(forge_patch, "raizes", return_value=[self.tmp.resolve(), self.tmp.resolve(), self.rep.resolve()])
        raizes.start()
        self.addCleanup(raizes.stop)

    def conferir(self):
        """("", ramo) se a cópia passa, ou (motivo, None) se é recusada."""
        try:
            return "", forge_patch.conferir_copia(str(self.rep.resolve()))[0]
        except forge_patch.Recusa as recusa:
            return str(recusa), None

    def test_nao_roda_a_isca_do_aninhado_e_recusa(self):
        self.arma()
        motivo, _ = self.conferir()
        self.assertFalse(self.marca.exists())
        self.assertIn("submódulo não conferido (sub)", motivo)

    def test_submodulo_de_pasta_vazia_passa(self):
        self.esvazia()
        self.assertEqual(self.conferir(), ("", "melhoria/x"))

    def test_troca_de_commit_do_submodulo_recusa_como_mudanca(self):
        sh_git(*QUEM, "commit", "-q", "--allow-empty", "-m", "z", cwd=self.sub)
        self.assertIn("árvore ou índice com mudança", self.conferir()[0])

    def test_indice_ilegivel_recusa(self):
        self.esvazia()
        with mock.patch.object(forge_patch.forge_check(), "submodulos_nao_conferidos", return_value=None):
            self.assertIn("o git não leu o índice", self.conferir()[0])

    def test_config_da_propria_copia_nao_roda_no_status_nem_no_apply(self):
        self.esvazia()
        self.config("filter.x.clean", self.armadilha)
        (self.rep / ".git" / "info").mkdir(exist_ok=True)
        (self.rep / ".git" / "info" / "attributes").write_text("d/f filter=x\n", encoding="utf-8")
        for args, entrada in ((("status", "--porcelain"), None), (("apply", "--check", "-"), self.PATCH)):
            with self.subTest(comando=args[0]):
                os.utime(self.rep / "d" / "f", (1, 1))  # o índice velho: o git relê o arquivo
                subprocess.run(["git", *args], cwd=self.rep, input=entrada, check=True, capture_output=True, env=env_limpo())
                self.assertTrue(self.marca.exists(), "a isca não rodou no git cru; o caso não prova nada")
                self.marca.unlink()
                os.utime(self.rep / "d" / "f", (2, 2))
                self.assertEqual(forge_patch.git(self.rep, *args, entrada=entrada)[0], 0)
                self.assertFalse(self.marca.exists())

    def test_git_que_estoura_o_tempo_recusa(self):
        """O `preparar` inteiro, até a conferência da cópia: a saída é a recusa, sem exceção solta nem ficha."""
        patches, erro = self.tmp / ".forge-contrib" / "patches", io.StringIO()
        patches.mkdir(parents=True)
        (patches / "p1.patch").write_bytes(self.PATCH)
        fc = forge_patch.forge_check()
        with (mock.patch.object(forge_patch, "casa", return_value=self.tmp), mock.patch.object(forge_patch, "vigente", return_value=True),
              mock.patch.object(fc, "pedido_para_anotar", return_value="p"), contextlib.redirect_stderr(erro),
              mock.patch.object(fc, "git", side_effect=subprocess.TimeoutExpired("git", 5))):
            rc = forge_patch.main(["preparar", "p1", "--copia", str(self.rep.resolve()), "--pedido", "p", "--motivo", "m",
                                   "--arquivos", "d/f"])
        self.assertEqual(rc, 1)
        self.assertIn("limite de tempo", erro.getvalue())
        self.assertEqual(list(patches.glob("*.ficha")), [])


class DiffEntreCommits(RepositorioAninhado):
    """E1.3682: o `diff`, o `show` e o `log -p` entre commits não abrem o repositório aninhado, e a troca de commit dele segue à vista."""
    # herda a montagem, não os casos
    locals().update({nome: None for nome in dir(RepositorioAninhado) if nome.startswith("test_")})
    ISCAS = ("diff.external", "diff.x.command", "diff.x.textconv")

    def setUp(self):
        super().setUp()
        self.config("diff.submodule", "diff")
        self.de = self.troca("1")

    def troca(self, texto):
        """Commit novo no aninhado e, no repositório de fora, o commit que aponta para ele."""
        (self.sub / "a").write_text(f"{texto}\n", encoding="utf-8")
        self.commit("a", self.sub)
        self.commit("sub", self.rep)
        return sh_git("rev-parse", "HEAD", cwd=self.rep).stdout.strip()

    def isca(self, chave, de, ate):
        """Só a isca `chave` no aninhado; o git cru a roda, senão o caso não prova nada."""
        (self.sub / ".git" / "info").mkdir(exist_ok=True)
        (self.sub / ".git" / "info" / "attributes").write_text("a diff=x\n", encoding="utf-8")
        for outra in self.ISCAS:
            subprocess.run(["git", "config", "--unset-all", outra], cwd=self.sub, capture_output=True, env=env_limpo())
        self.config(chave, str(self.programa("isca")), self.sub)
        subprocess.run(["git", "diff", "--no-ext-diff", "--no-textconv", de, ate], cwd=self.rep, check=True, capture_output=True,
                       env=env_limpo())
        self.assertTrue(self.marca.exists(), f"a isca {chave} não rodou no git cru")
        self.marca.unlink()

    def test_nenhuma_forma_de_diff_roda_a_isca_e_a_troca_segue_a_vista(self):
        de, ate, neutro = self.de, self.troca("2"), ("--no-ext-diff", "--no-textconv")
        formas = {"diff": ("diff", "-U0", *neutro, de, ate, "--", "sub"), "show": ("show", ate), "log": ("log", "-p", "-1", ate),
                  "opção antes": ("--literal-pathspecs", "diff", *neutro, f"{de}...{ate}", "--", "sub")}
        for chave in self.ISCAS:
            self.isca(chave, de, ate)
            for rotulo, args in formas.items():
                with self.subTest(isca=chave, forma=rotulo):
                    cod, saida = self.git_do_forge(*args)
                    rodou = self.marca.exists()
                    self.marca.unlink(missing_ok=True)
                    self.assertEqual((cod, rodou), (0, False))
                    self.assertIn("+Subproject commit ", saida)
            with self.subTest(isca=chave, forma="só o código de saída"):
                cod, _ = self.git_do_forge("--literal-pathspecs", "diff", "--quiet", "--ignore-space-at-eol", *neutro, de, ate, "--", "sub")
                rodou = self.marca.exists()
                self.marca.unlink(missing_ok=True)
                self.assertEqual((cod, rodou), (1, False))

    def test_quem_le_o_trecho_nao_roda_a_isca_e_ve_a_troca(self):
        de, ate = self.de, self.troca("2")
        self.isca("diff.external", de, ate)
        for nome, args, esperado in (("trechos_do_delta", (de, ate, "sub"), [(-2, 4)]), ("trechos_novos", (de, ate, "sub"), [(1, 1)]),
                                     ("linhas_do_diff", (de, ate, ["sub"]), (2, False)),
                                     ("teste_mudou_de_verdade", (f"{de}..{ate}", ["sub"]), True)):
            with self.subTest(funcao=nome):
                achado = getattr(self.fc, nome)(self.rep, *args)
                rodou = self.marca.exists()
                self.marca.unlink(missing_ok=True)
                self.assertEqual((achado, rodou), (esperado, False))

    def parecer(self, commit, linha):
        """Commit com o parecer de `commit` e um bloqueante em `sub:<linha>`."""
        pasta = self.rep / "docs" / "reviews"
        pasta.mkdir(parents=True, exist_ok=True)
        (pasta / "p1.md").write_text(
            f"---\ntipo: review\ncontrato: 1\npedido: p1\nbranch: melhoria/x\ncommit: {commit}\nparecer: reprovado\nrevisor: t\n"
            f"data: 2026-12-24\n---\n\n## Achados\n- A{linha} (bloqueante) sub:{linha} · texto\n", encoding="utf-8")
        self.commit("docs", self.rep)

    def test_o_hook_do_pr_nao_roda_a_isca(self):
        """De ponta a ponta: `cd <pasta> && gh pr create` com o parecer da 2.ª rodada e um bloqueante novo no aninhado."""
        (self.rep / ".forge").mkdir()
        (self.rep / ".forge" / "versao").write_text("0.48.0\n", encoding="utf-8")
        self.commit(".forge", self.rep)
        sh_git("update-ref", "refs/remotes/origin/develop", "HEAD", cwd=self.rep)
        sh_git("switch", "-q", "-c", "melhoria/x", cwd=self.rep)
        de = self.troca("2")
        self.parecer(de, 1)
        ate = self.troca("3")
        self.parecer(ate, 50)
        self.isca("diff.external", de, ate)
        r = self.hook(f"cd {self.rep} && gh pr create --base develop --head melhoria/x --title t --body b", "parecer.py", SEM_PRAZO)
        self.assertFalse(self.marca.exists(), f"a isca rodou no hook; {r.stderr[-300:]}")
        self.assertIn("A50 bloqueante novo fora do que mudou", r.stderr)  # o hook chegou à leitura do trecho


class TextconvECleanDaCopia(Armadilha):
    """E1.801 (v049, GIT-LIDO-HERDA-CONFIG-DO-USUARIO): o `git()` não roda o textconv nem o clean da config da cópia."""

    @classmethod
    def setUpClass(cls):
        cls.fc = carregar_forge_check()

    def test_textconv_e_clean_nao_rodam_e_a_leitura_segue_certa(self):
        """Na base, o `diff`, o `show` e o `log -p` rodam o textconv (o `show` e o `log` nem leem a config)."""
        for onde in ATRIBUTOS:
            for args, esperado in ((("diff",), "+y"), (("show", "HEAD"), "+x"), (("log", "-p", "-1"), "+x"),
                                   (("status", "--porcelain"), "M f")):
                with self.subTest(atributos=onde, args=args):
                    atributos = self.com_atributos(onde)
                    cod, saida = self.fc.git(self.rep, *args)
                    atributos.unlink()
                    self.assertEqual((cod, self.marcas()), (0, []))
                    self.assertIn(esperado, saida.splitlines())

    def test_textconv_com_opcao_antes_do_subcomando_falha_fechado(self):
        """Opção global antes do subcomando: sem o `--no-textconv`, o textconv zerado pela leitura da config faz o git falhar."""
        self.com_atributos(".gitattributes")
        cod, _ = self.fc.git(self.rep, "--literal-pathspecs", "diff")
        self.assertEqual((cod != 0, self.marcas()), (True, []))


LER = ("ls-remote", "origin", "refs/heads/develop")
BUSCAR = ("fetch", "-q", "origin", "+refs/heads/develop:refs/remotes/origin/develop")


class RedeDoUsuario(GitNeutro):
    """E900.61 (v052): o `ls-remote` e o `fetch` do `git()` usam o ssh, a credencial e o proxy do usuário (config global e de
    sistema) e do ambiente, não o que a config da cópia define. Cada chave é conferida nos dois lados: o git comum a usa, o
    `git()` não. HOME, remoto, `ssh` e servidor http são do teste."""
    # herda a montagem, não os casos
    locals().update({nome: None for nome in dir(GitNeutro) if nome.startswith("test_")})

    def setUp(self):
        super().setUp()
        for nome in list(os.environ):
            if nome.startswith("GIT_") or nome.lower().endswith("_proxy") or nome in ("SSH_ASKPASS", "XDG_CONFIG_HOME"):
                del os.environ[nome]
        self.home, self.remoto = self.tmp / "home", self.tmp / "remoto"
        pasta = self.tmp / "bin"
        self.home.mkdir()
        pasta.mkdir()
        self.usada = self.tmp / "usada"  # a marca dos programas do usuário
        self.servir = 'for a; do c="$a"; done; exec sh -c "$c"'  # o que um ssh faz: roda o último argumento, aqui na máquina
        self.script(pasta / "ssh", self.servir)
        os.environ.update(HOME=str(self.home), PATH=f"{pasta}{os.pathsep}{os.environ['PATH']}", LC_ALL="C.UTF-8")
        self.da_copia = self.programa("da-copia")
        sh_git("clone", "-q", str(self.rep), str(self.remoto), cwd=self.tmp)
        sh_git("switch", "-q", "-c", "develop", cwd=self.remoto)
        self.config("remote.origin.url", str(self.remoto))
        self.avancar()

    def script(self, caminho, corpo):
        caminho.write_text(f"#!/bin/sh\n{corpo}\n", encoding="utf-8")
        caminho.chmod(0o755)
        return caminho

    def avancar(self):
        """Um commit novo no remoto, que a cópia ainda não tem."""
        with open(self.remoto / "d" / "f", "a", encoding="utf-8") as f:
            f.write("mais\n")
        sh_git(*QUEM, "commit", "-q", "-am", "novo", cwd=self.remoto)
        self.novo = sh_git("rev-parse", "HEAD", cwd=self.remoto).stdout.strip()

    def do_usuario(self, chave, valor):
        sh_git("config", "--file", str(self.home / ".gitconfig"), "--add", chave, str(valor), cwd=self.tmp)

    def rodou(self, marca=None):
        """A marca surgiu desde a última leitura (apagada ao ler)."""
        marca = marca or self.marca
        achada = marca.exists()
        marca.unlink(missing_ok=True)
        return achada

    def no_git_comum(self, *args):
        """O mesmo comando no git comum, numa cópia da cópia: o caso só prova algo se ali a chave vale."""
        comum = self.tmp / "comum"
        shutil.rmtree(comum, ignore_errors=True)
        shutil.copytree(self.rep, comum, symlinks=True)
        subprocess.run(["git", *args], cwd=comum, env=sem_git_herdado(), capture_output=True, stdin=subprocess.DEVNULL, timeout=60)
        return comum

    def confere(self, comandos=(LER, BUSCAR), responde=True):
        for args in comandos:
            with self.subTest(comando=args[0]):
                self.no_git_comum(*args)
                self.assertTrue(self.rodou(), "o git comum não usou a chave da cópia; o caso não prova nada")
                with contextlib.redirect_stderr(io.StringIO()):
                    cod, _ = self.git_do_forge(*args)
                self.assertEqual((cod == 0, self.rodou()), (responde, False))

    def por_ssh(self):
        self.config("remote.origin.url", f"ssh://exemplo.invalid{self.remoto}")

    def por_http(self, conta=None):
        """O `origin` num servidor http local, que pede a `conta` (usuário:senha) se dada; devolve os cabeçalhos dos pedidos."""
        pedidos, refs = [], f"{self.novo}\trefs/heads/develop\n".encode()
        esperado = conta and "Basic " + base64.b64encode(conta.encode()).decode()
        sh_git("fetch", "-q", str(self.remoto), "develop", cwd=self.rep)  # com o commit na cópia, o fetch só grava a ref
        caso = self

        class Servidor(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                pedidos.append(dict(self.headers))
                if self.path.startswith("/desvio/"):  # manda para o `destino` do caso
                    self.send_response(302)
                    self.send_header("Location", caso.destino + self.path.removeprefix("/desvio"))
                    self.send_header("Content-Length", "0")
                    self.end_headers()
                    return
                negado = esperado and self.headers.get("Authorization") != esperado
                achado = "/info/refs" in self.path
                corpo = refs if achado and not negado else b""
                self.send_response(401 if negado else 200 if achado else 404)
                if negado:
                    self.send_header("WWW-Authenticate", 'Basic realm="r"')
                self.send_header("Content-Type", "text/plain")
                self.send_header("Content-Length", str(len(corpo)))
                self.end_headers()
                self.wfile.write(corpo)

            def log_message(self, *args):
                pass

        self.url = f"http://127.0.0.1:{self.no_ar(Servidor)}"
        self.destino = f"{self.url}/r"
        self.config("remote.origin.url", self.destino)
        return pedidos

    def no_ar(self, tratador):
        """A porta de um servidor local com o `tratador`, até o fim do caso."""
        servidor = http.server.ThreadingHTTPServer(("127.0.0.1", 0), tratador)
        threading.Thread(target=servidor.serve_forever, daemon=True).start()
        self.addCleanup(servidor.server_close)
        self.addCleanup(servidor.shutdown)
        return servidor.server_port

    def com_config(self, usuario, copia=""):
        """Só com este texto na config global e com este a mais na da cópia, que volta ao que era na chamada seguinte."""
        (self.home / ".gitconfig").write_text(usuario, encoding="utf-8")
        local = self.rep / ".git" / "config"
        self.local = getattr(self, "local", None) or local.read_text(encoding="utf-8")
        local.write_text(self.local + copia, encoding="utf-8")

    def confere_protocolo(self, pedidos, passa, chegam, **ambiente):
        """O `ls-remote` e o `fetch` do `git()` respondem (`passa`) ou saem com 128, com `chegam` pedidos ao servidor (None: algum)."""
        for args in (LER, BUSCAR):
            pedidos.clear()
            with self.subTest(comando=args[0]), mock.patch.dict(os.environ, ambiente), contextlib.redirect_stderr(io.StringIO()):
                cod = self.git_do_forge(*args)[0]
                self.assertEqual((cod, len(pedidos) if chegam is not None else bool(pedidos)),
                                 (0 if passa else 128, True if chegam is None else chegam))

    def ajudante(self):
        """Ajudante de credencial do usuário, com a conta `u:DONO`."""
        campo = "password"  # à parte: a linha não tem a forma de credencial que o detector acusa
        return self.script(self.tmp / "ajudante", f"touch {self.usada}\necho username=u\necho {campo}=DONO")

    # uma chave por caso

    def test_uploadpack(self):
        self.config("remote.origin.uploadpack", str(self.da_copia))
        self.confere()

    def test_uploadpack_por_include_e_na_config_da_worktree(self):
        incluido = self.tmp / "incluido"
        incluido.write_text(f'[remote "origin"]\n\tuploadpack = {self.da_copia}\n', encoding="utf-8")
        self.config("include.path", str(incluido))
        self.confere()
        sh_git("config", "--unset", "include.path", cwd=self.rep)
        self.config("extensions.worktreeConfig", "true")
        sh_git("config", "--worktree", "remote.origin.uploadpack", str(self.da_copia), cwd=self.rep)
        self.confere()

    def test_nome_fora_do_utf8(self):
        with open(self.rep / ".git" / "config", "ab") as f:
            f.write(b'[remote "revis\xe3o"]\n\turl = %b\n\tuploadpack = %b\n' % (bytes(self.remoto), bytes(self.da_copia)))
        nome = os.fsdecode(b"revis\xe3o")
        self.confere((("ls-remote", nome), ("fetch", "-q", nome, "develop")))

    def test_ssh_da_copia(self):
        self.por_ssh()
        self.config("core.sshCommand", str(self.da_copia))
        self.confere()

    def test_programa_de_senha_da_copia(self):
        self.por_http("u:DONO")
        self.config("core.askPass", str(self.da_copia))
        os.environ["SSH_ASKPASS"] = str(self.script(self.tmp / "senha", 'case "$1" in User*) echo u;; *) echo DONO;; esac'))
        self.confere()

    def test_ajudante_de_credencial_da_copia(self):
        self.por_http("u:DONO")
        self.do_usuario("credential.helper", self.ajudante())
        for chave in ("credential.helper", f"credential.{self.url}.helper"):
            with self.subTest(chave=chave):
                self.config(chave, str(self.da_copia))
                self.confere()
                self.assertTrue(self.rodou(self.usada))
                sh_git("config", "--unset", chave, cwd=self.rep)

    def test_apelido_da_copia_com_o_nome_do_ajudante(self):
        """O usuário cita um ajudante que não está instalado, e a cópia tem um apelido com o nome dele."""
        self.por_http("u:DONO")
        self.do_usuario("credential.helper", "ausente")
        self.do_usuario("credential.helper", self.ajudante())
        self.config("alias.credential-ausente", f"!{self.da_copia}")
        self.confere()

    def test_comando_dos_refs_alternativos(self):
        shutil.copytree(self.rep / ".git" / "objects", self.tmp / "alternativo" / "objects")
        for nome in ("HEAD", "refs"):
            origem, destino = self.rep / ".git" / nome, self.tmp / "alternativo" / nome
            (shutil.copytree if origem.is_dir() else shutil.copy)(origem, destino)
        (self.rep / ".git" / "objects" / "info" / "alternates").write_text(f"{self.tmp}/alternativo/objects\n", encoding="utf-8")
        self.config("core.alternateRefsCommand", str(self.da_copia))
        self.confere((BUSCAR,))

    def test_transporte_por_programa(self):
        self.config("protocol.ext.allow", "always")
        self.config("remote.origin.url", f"ext::{self.da_copia}")
        self.confere(responde=False)

    def test_busca_nao_entra_no_submodulo(self):
        sub = self.rep / "sub"
        sh_git("clone", "-q", str(self.remoto), str(sub), cwd=self.tmp)
        (self.rep / ".gitmodules").write_text(f'[submodule "sub"]\n\tpath = sub\n\turl = {self.remoto}\n', encoding="utf-8")
        sh_git("add", ".gitmodules", "sub", cwd=self.rep)
        sh_git(*QUEM, "commit", "-q", "-m", "sub", cwd=self.rep)
        self.config("remote.origin.uploadpack", str(self.da_copia), rep=sub)
        self.config("fetch.recurseSubmodules", "true")
        self.confere((BUSCAR,))

    def test_busca_nao_dispara_a_manutencao(self):
        """A manutenção leria o `gc.recentObjectsHook` da cópia; a tarefa do commit-graph (`auto=-1`: sempre) deixa a prova."""
        for chave, valor in (("maintenance.auto", "true"), ("maintenance.autoDetach", "false"), ("gc.auto", "0"),
                             ("maintenance.commit-graph.enabled", "true"), ("maintenance.commit-graph.auto", "-1")):
            self.config(chave, valor)
        feito = ("objects", "info")
        with mock.patch.dict(sem_git_herdado.__globals__, {"CONFIGURACAO": ()}):
            comum = self.no_git_comum(*BUSCAR)
        self.assertTrue(list(comum.joinpath(".git", *feito).glob("commit-graph*")), "a manutenção não rodou no git comum")
        self.assertEqual(self.git_do_forge(*BUSCAR)[0], 0)
        self.assertEqual(list(self.rep.joinpath(".git", *feito).glob("commit-graph*")), [])

    def test_clone_parcial_nao_busca_sozinho(self):
        """O pacote do `fetch` traz diferença de um blob que o clone parcial não tem; o git o buscaria por outro processo, sem as
        opções deste."""
        texto = "".join(f"linha {n} {n * 7919}\n" for n in range(400))
        (self.remoto / "d" / "f").write_text(texto, encoding="utf-8")
        self.avancar()
        self.config("uploadpack.allowFilter", "true", rep=self.remoto)
        shutil.rmtree(self.rep)
        sh_git("clone", "-q", "--no-checkout", "--filter=blob:none", f"file://{self.remoto}", str(self.rep), cwd=self.tmp)
        sh_git("config", "--unset", "remote.origin.partialclonefilter", cwd=self.rep)
        self.config("remote.origin.uploadpack", str(self.da_copia))
        self.avancar()
        with contextlib.redirect_stderr(io.StringIO()):
            self.git_do_forge(*BUSCAR)
        self.assertFalse(self.rodou())

    # o que é do usuário e do ambiente segue valendo

    def test_ssh_e_programa_de_senha_do_usuario(self):
        do_usuario = self.script(self.tmp / "ssh-do-usuario", f"touch {self.usada}\n{self.servir}")
        self.do_usuario("core.sshCommand", do_usuario)
        self.por_ssh()
        for na_copia in (False, True):
            if na_copia:
                self.config("core.sshCommand", str(self.da_copia))
            for args in (LER, BUSCAR):
                with self.subTest(na_copia=na_copia, comando=args[0]):
                    self.assertEqual((self.git_do_forge(*args)[0], self.rodou(self.usada), self.rodou()), (0, True, False))
        self.por_http("u:DONO")
        self.do_usuario("core.askPass", self.script(self.tmp / "senha", 'case "$1" in User*) echo u;; *) echo DONO;; esac'))
        self.config("core.askPass", str(self.da_copia))
        self.assertEqual((self.git_do_forge(*LER)[0], self.rodou()), (0, False))

    def test_credencial_do_ambiente(self):
        """Pelas duas formas de config no ambiente, com um ajudante também na cópia."""
        self.por_http("u:DONO")
        self.config("credential.helper", str(self.da_copia))
        ajudante = str(self.ajudante())
        for forma in ({"GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "credential.helper", "GIT_CONFIG_VALUE_0": ajudante},
                      {"GIT_CONFIG_PARAMETERS": f"'credential.helper'='{ajudante}'"}):
            for args in (LER, BUSCAR):
                with self.subTest(forma=sorted(forma), comando=args[0]), mock.patch.dict(os.environ, forma):
                    self.assertEqual((self.git_do_forge(*args)[0], self.rodou(self.usada), self.rodou()), (0, True, False))

    def test_insteadof_e_proxy_do_usuario(self):
        self.config("remote.origin.url", "atalho:r")
        self.do_usuario(f"url.{self.remoto}.insteadOf", "atalho:r")
        self.assertEqual(self.git_do_forge(*LER), (0, f"{self.novo}\trefs/heads/develop"))
        self.assertEqual(self.git_do_forge(*BUSCAR)[0], 0)
        self.assertEqual(sh_git("rev-parse", "refs/remotes/origin/develop", cwd=self.rep).stdout.strip(), self.novo)
        pedidos = self.por_http()
        self.config("remote.origin.url", "http://exemplo.invalid/r")
        self.do_usuario("http.proxy", self.url)
        self.assertEqual((self.git_do_forge(*LER)[0], pedidos[0]["Host"]), (0, "exemplo.invalid"))

    def test_cabecalho_http_da_copia_segue(self):
        """O checkout do CI grava a credencial dele em `http.<url>.extraheader` na config local."""
        pedidos = self.por_http()
        self.config(f"http.{self.url}/.extraheader", "X-Teste: sim")
        for args in (LER, BUSCAR):
            with self.subTest(comando=args[0]):
                pedidos.clear()
                self.assertEqual((self.git_do_forge(*args)[0], pedidos[0].get("X-Teste")), (0, "sim"))

    # o protocolo que o usuário proibiu (E900.101)

    def test_protocolo_proibido_segue_proibido(self):
        """S1 e S2 da segurança: nenhum pedido chega, venha a restrição do usuário, do ambiente ou da cópia, que não a desfaz."""
        pedidos = self.por_http()
        self.com_config("")
        self.confere_protocolo(pedidos, True, None)  # sem restrição, como hoje
        http_nunca, geral = '[protocol "http"]\n\tallow = never\n', "[protocol]\n\tallow = never\n"
        abre = '[protocol "http"]\n\tallow = always\n[protocol]\n\tallow = always\n'
        for usuario, copia in ((http_nunca, ""), (geral, ""), (http_nunca, abre), (geral, abre), ("", http_nunca), ("", geral),
                               ('[protocol "http"]\n\tallow = NEVER\n', ""), ('[protocol "http"]\n\tallow = outro\n', ""),
                               ('[protocol "http"]\n\tallow\n', "")):  # as duas últimas o git não entende, e para
            with self.subTest(usuario=usuario, copia=copia):
                self.com_config(usuario, copia)
                pedidos.clear()
                self.no_git_comum(*LER)
                self.assertEqual(bool(pedidos), copia == abre, "no git comum, só a cópia que abre deixa passar")
                self.confere_protocolo(pedidos, False, 0)
        self.com_config("")
        self.confere_protocolo(pedidos, False, 0, GIT_CONFIG_COUNT="1", GIT_CONFIG_KEY_0="protocol.http.allow",
                               GIT_CONFIG_VALUE_0="never")

    def test_chave_do_protocolo_vence_a_geral(self):
        pedidos = self.por_http()
        excecao = '[protocol]\n\tallow = never\n[protocol "http"]\n\tallow = always\n'
        for usuario, copia in ((excecao, ""), ('[protocol "http"]\n\tallow = Always\n', "[protocol]\n\tallow = never\n")):
            with self.subTest(usuario=usuario, copia=copia):
                self.com_config(usuario, copia)
                self.confere_protocolo(pedidos, True, None)
        self.com_config(excecao)
        self.config("remote.origin.url", str(self.remoto))  # arquivo não é a exceção
        self.assertEqual(self.git_do_forge(*LER)[0], 128)

    def test_desvio_para_protocolo_proibido(self):
        """O servidor http manda para um endereço https, que o usuário proibiu: nada se conecta a ele."""
        pedidos, chegou = self.por_http(), []

        class Outro(http.server.BaseHTTPRequestHandler):
            def handle(self):
                chegou.append(1)

        self.destino = f"https://127.0.0.1:{self.no_ar(Outro)}/r"
        self.config("remote.origin.url", f"{self.url}/desvio")
        self.com_config("")
        self.confere_protocolo(pedidos, False, 1)
        self.assertTrue(chegou, "sem restrição o desvio não foi seguido; o caso não prova nada")
        chegou.clear()
        self.com_config('[protocol "https"]\n\tallow = never\n')
        self.confere_protocolo(pedidos, False, 1)
        self.assertEqual(chegou, [])

    def test_protocolo_so_do_usuario_nao_segue_desvio(self):
        """`user`, no git, é o endereço que o usuário deu, e não aquele para onde o servidor manda."""
        pedidos = self.por_http()
        so_usuario = '[protocol "http"]\n\tallow = user\n'
        self.do_usuario("protocol.http.allow", "user")
        self.confere_protocolo(pedidos, True, None)
        self.config("remote.origin.url", f"{self.url}/desvio")
        self.com_config("")
        self.confere_protocolo(pedidos, True, None)  # sem restrição, o desvio é seguido
        segue = f'[http "{self.url}"]\n\tfollowRedirects = true\n'
        for usuario, copia in ((so_usuario, ""), ("[protocol]\n\tallow = user\n", ""), (so_usuario, segue), ("", so_usuario)):
            with self.subTest(usuario=usuario, copia=copia):
                self.com_config(usuario, copia)
                self.confere_protocolo(pedidos, False, 1)
                pedidos.clear()
                self.no_git_comum(*LER)  # com todos os protocolos em `user`, o git 2.53 segue o desvio, contra a documentação dele
                self.assertEqual(len(pedidos), 3 if usuario.startswith("[protocol]") else 1)

    # falha da leitura, aviso e custo

    def test_leitura_da_config_que_falha_fecha(self):
        for codigo in ("exit 2", "kill -9 $$"):
            falso = self.script(self.tmp / "bin" / "git",
                                f'for a; do [ "$a" = --show-scope ] && {codigo}; done\nfor a; do [ "$a" = config ] && exit 1; done\n'
                                f"touch {self.marca}")
            for args in (LER, BUSCAR):
                with self.subTest(codigo=codigo, comando=args[0]):
                    self.assertEqual(self.git_do_forge(*args), (128, ""))
                    self.assertEqual(self.git_do_forge(*args, bruto=True), (128, b""))
                    self.assertFalse(self.rodou())
            falso.unlink()

    def erro_de(self, *args):
        erro = io.StringIO()
        with contextlib.redirect_stderr(erro):
            resultado = self.git_do_forge(*args)
        return resultado, erro.getvalue()

    def test_aviso_so_na_falha_e_so_com_o_nome_da_chave(self):
        self.config("alias.st", "status")  # apelido que a rede não usa: fora do aviso
        self.config("core.sshCommand", "ssh -i VALOR")
        for endereco in ("https://CONTA@exemplo.invalid", "https://u:a/CONTA@exemplo.invalid", "exemplo.invalid/?t=CONTA"):
            self.config(f"credential.{endereco}.helper", "VALOR")
        self.config("remote.https://exemplo.invalid/CONTA.uploadpack", "VALOR")
        self.config("protocol.http.allow", "always")
        self.config(f"http.{self.tmp}.followRedirects", "true")
        for args in (LER, BUSCAR):
            with self.subTest(comando=args[0]):
                self.assertEqual(self.erro_de(*args)[1], "")
        self.config("remote.origin.url", str(self.tmp / "ausente"))
        for args in (LER, BUSCAR):
            with self.subTest(comando=args[0], falha=True):
                (cod, _), erro = self.erro_de(*args)
                self.assertNotEqual(cod, 0)
                self.assertEqual(len(erro.splitlines()), 1)
                for trecho in (f"git {args[0]}", "(core.sshcommand, credential.(...).helper, remote.(...).uploadpack)", "git config --global"):
                    self.assertIn(trecho, erro)
                for ausente in ("VALOR", "CONTA", "alias.st", "exemplo.invalid", "protocol", "followredirects"):
                    self.assertNotIn(ausente, erro)

    def test_aviso_no_tempo_esgotado(self):
        self.por_ssh()
        self.config("core.sshCommand", str(self.da_copia))
        self.script(self.tmp / "bin" / "ssh", "exec sleep 3")
        erro = io.StringIO()
        with mock.patch.object(self.fc, "GIT_TIMEOUT_S", 1), contextlib.redirect_stderr(erro), \
                self.assertRaises(subprocess.TimeoutExpired) as visto:
            self.fc.git(self.rep, *LER)
        self.assertIn("core.sshcommand", erro.getvalue())
        self.assertEqual(self.fc.subcomando_do_git(visto.exception.cmd), "ls-remote origin")

    def test_falha_sem_chave_da_copia_nao_avisa(self):
        self.config("remote.origin.url", str(self.tmp / "ausente"))
        (cod, _), erro = self.erro_de(*LER)
        self.assertEqual((cod != 0, erro), (True, ""))

    def test_custo_de_um_processo_por_comando_de_rede(self):
        rodar = mock.Mock(wraps=subprocess.run)
        with mock.patch.object(self.fc.subprocess, "run", rodar):
            self.assertEqual(self.git_do_forge(*LER)[0], 0)
            self.assertEqual(rodar.call_count, 2)  # a leitura da config e o comando


if __name__ == "__main__":
    unittest.main()
