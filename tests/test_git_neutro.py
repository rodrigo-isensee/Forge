"""SEG-GIT-NEUTRO-UNICO (G1 do levantamento de git fora do sandbox, v048 E14.184): o `git()` de bin/forge-check, que os hooks
rodam fora do sandbox na pasta que o agente aponta (`git -C <pasta> rm|add|checkout`, `cd <pasta> && gh pr create`), não
executa nada da config dessa pasta: nem o `core.fsmonitor`, nem os ganchos, nem os filtros (clean, smudge) de `.gitattributes`
ou `info/attributes`, nem os drivers de merge, nem o `gpg.program` da assinatura, nem o transporte da busca preguiçosa.

Caso de abuso S4 (e S1 da segurança, volta 1): repositório descartável no TMPDIR cujo comando gravado só cria um
arquivo-marca; a marca não pode surgir."""
import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "bin"))
import forge_patch  # noqa: E402
from ambiente_git import sem_manutencao  # noqa: E402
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

    def test_leitura_guardada_e_por_ambiente(self):
        """O `ambiente` da chamada muda a config vista (aqui, a global com o filtro): a leitura sem ele não vale com ele."""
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

    def test_subcomando_da_lista_nao_le_e_a_leitura_vale_uma_vez_por_pasta(self):
        """Custo (teto do corpus): `rev-parse` roda um processo só; opção global antes do subcomando lê; a 2.ª chamada
        de fora da lista na mesma pasta usa a leitura guardada."""
        rodar = mock.Mock(wraps=subprocess.run)
        with mock.patch.object(self.fc.subprocess, "run", rodar):
            self.assertEqual(self.fc.git(self.rep, "rev-parse", "--is-inside-work-tree"), (0, "true"))
            self.assertEqual(rodar.call_count, 1)
            self.assertEqual(self.fc.git(self.rep, "--literal-pathspecs", "status", "--porcelain")[0], 0)
            self.assertEqual(rodar.call_count, 3)
            self.assertEqual(self.fc.git(self.rep, "diff", "--name-only")[0], 0)
            self.assertEqual(rodar.call_count, 4)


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
        self.fc.GIT_FILTROS_LIDOS.clear()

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


if __name__ == "__main__":
    unittest.main()
