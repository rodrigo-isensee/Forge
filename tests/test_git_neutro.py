"""SEG-GIT-NEUTRO-UNICO (G1 do levantamento de git fora do sandbox, v048 E14.184): o `git()` de bin/forge-check, que os hooks
rodam fora do sandbox na pasta que o agente aponta (`git -C <pasta> rm|add|checkout`, `cd <pasta> && gh pr create`), não
executa nada da config dessa pasta: nem o `core.fsmonitor`, nem os ganchos, nem os filtros (clean, smudge) de `.gitattributes`
ou `info/attributes`, nem os drivers de merge, nem o `gpg.program` da assinatura, nem o transporte da busca preguiçosa.

Caso de abuso S4 (e S1 da segurança, volta 1): repositório descartável no TMPDIR cujo comando gravado só cria um
arquivo-marca; a marca não pode surgir."""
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
from ambiente_git import sem_manutencao  # noqa: E402
from apoio_git_armadilha import ATRIBUTOS, Armadilha  # noqa: E402
from test_forge import carregar_forge_check  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
HOOKS = RAIZ / "hooks"
LANCADOR = "import runpy, sys; sys.path.insert(0, sys.argv[1]); sys.argv = sys.argv[2:]; runpy.run_path(sys.argv[0], run_name='__main__')"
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

    def hook(self, comando, script="conformidade.py"):
        """O hook desta árvore com o comando do agente na pasta dele; a sessão é outro repositório (S4)."""
        sessao = self.tmp / "sessao"
        sh_git("init", "-q", str(sessao), cwd=self.tmp)
        (sessao / ".forge").mkdir(exist_ok=True)
        (sessao / ".forge" / "versao").write_text("0.48.0\n", encoding="utf-8")
        entrada = {"hook_event_name": "PreToolUse", "tool_name": "Bash", "tool_input": {"command": comando},
                   "cwd": str(sessao), "session_id": "sonda"}
        return subprocess.run([sys.executable, "-I", "-c", LANCADOR, str(HOOKS), str(HOOKS / script)],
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
