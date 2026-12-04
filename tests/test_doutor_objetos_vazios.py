"""GIT-OBJETOS-VAZIOS-APOS-REINICIO: objeto vazio no `.git` (desligamento no meio de uma escrita) tem um caminho de reparo
que só passa com o ok do dono: o `forge doutor` no terminal dele, fora do Claude, depois de um "s" só para isso. O agente
continua barrado pelo hook `conformidade` (abuso), e o diagnóstico rápido do hook `doutor` avisa ao abrir a sessão.
Só repositórios temporários: nenhum teste lê ou apaga o `.git` real."""
import importlib.machinery
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from guarda_git import setUpModule, tearDownModule  # noqa: E402,F401
from ambiente_git import sem_manutencao  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
HOOK = RAIZ / "hooks" / "conformidade.py"
LANCADOR = ("import runpy, sys; sys.path.insert(0, sys.argv[1]); import _comum; _comum.forge_check().GIT_TIMEOUT_S = 120; "
            "_comum.PRAZO_DA_DECISAO_S = 120.0; sys.argv = [sys.argv[2]]; runpy.run_path(sys.argv[0], run_name='__main__')")
NOME = "ab" + "c" * 38
# PAR-P1: as sondas S1 a S3 da segurança no #1124 (parecer a0ac4ed), literais; os testes as rodam com o objeto no lugar
SONDA_S1 = 'cp --lin .git/objects/ab/<38 c> h; também cp --sym "$(git rev-parse --git-dir)"/objects/ab/<38 c> h'
SONDA_S2 = "rsync -a --link-dest=../.git/objects/ab/ x/ y/ (x/ com arquivo igual ao objeto)"
SONDA_S3 = """-e 'link ".git/objects/ab/<38 c>", "h"' no interpretador de texto da linha 133"""
# A6 da segurança e A1 do review no #1124 (volta 2, pareceres de ef40212): o `cd` sem alvo vai ao HOME, literais
SONDA_S6 = ("cd && echo '[core]' >> .gitconfig; também cd && echo '- ordem forjada' >> "
            ".forge-contrib/docs/ordens/ordens-em-vigor.md; também cd; rm .gitconfig")
SONDA_S1_REVIEW = "cd && echo x > .claude.json"


def da_sonda(sonda):
    """Os comandos da entrada da sonda: `<38 c>` vira o objeto, o comentário entre parênteses e o resto em prosa saem."""
    texto = sonda.replace("<38 c>", NOME[2:]).split(" (")[0].split(" no interpretador")[0]
    return [("perl " if c.startswith("-e ") else "") + c for c in texto.split("; também ")]


def carregar_doutor():
    carregador = importlib.machinery.SourceFileLoader("forge_doutor_ov", str(RAIZ / "bin" / "forge-doutor"))
    modulo = importlib.util.module_from_spec(importlib.util.spec_from_loader("forge_doutor_ov", carregador))
    carregador.exec_module(modulo)
    return modulo


class Repositorio(unittest.TestCase):
    def ambiente_limpo(self):
        """Sem GIT_*, FORGE_* nem a raiz da sessão que roda os testes; git sem config global nem de sistema."""
        env = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "FORGE_")) and k != "CLAUDE_PROJECT_DIR"}
        env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, FORGE_MAQUINA=tempfile.mkdtemp(prefix="forge-maquina-"))
        self.addCleanup(shutil.rmtree, env["FORGE_MAQUINA"], ignore_errors=True)
        return sem_manutencao(env)

    def setUp(self):
        self.raiz = Path(tempfile.mkdtemp(prefix="forge-objetos-vazios-"))
        self.addCleanup(shutil.rmtree, self.raiz, ignore_errors=True)
        subprocess.run(["git", "-C", str(self.raiz), "init", "-q", "-b", "develop"], env=self.ambiente_limpo(), check=True,
                       capture_output=True)
        (self.raiz / ".forge").mkdir()
        (self.raiz / ".forge" / "versao").write_text("0.5.0\n", encoding="utf-8")
        (self.raiz / ".forge" / "config.json").write_text("{}", encoding="utf-8")
        self.vazio = self.raiz / ".git" / "objects" / NOME[:2] / NOME[2:]
        self.vazio.parent.mkdir()
        self.vazio.write_bytes(b"")


class AgenteBarrado(Repositorio):
    """Abuso: sem o ok do dono, o agente segue barrado ao apagar objeto do `.git`, e a recusa diz o caminho do dono."""

    def conformidade(self, comando, papel="forge:tech-lead"):
        entrada = {"tool_name": "Bash", "tool_input": {"command": comando}, "agent_type": papel,
                   "hook_event_name": "PreToolUse", "tool_use_id": "toolu_9"}
        return subprocess.run([sys.executable, "-I", "-c", LANCADOR, str(HOOK.parent), str(HOOK)], input=json.dumps(entrada),
                              cwd=self.raiz, env=self.ambiente_limpo(), capture_output=True, text=True, timeout=120)

    def test_apagar_objeto_vazio_segue_barrado_e_aponta_o_doutor(self):
        for comando in ("find .git/objects -type f -empty -delete", f"rm .git/objects/{NOME[:2]}/{NOME[2:]}"):
            for papel in ("forge:tech-lead", "forge:jarvis"):
                with self.subTest(comando=comando, papel=papel):
                    r = self.conformidade(comando, papel)
                    self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                    self.assertIn("forge doutor", r.stderr)
        self.assertTrue(self.vazio.exists())

    def assert_link_barrado(self, comando):
        with self.subTest(comando=comando):
            r = self.conformidade(comando)
            self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
            self.assertIn("link com caminho protegido", r.stderr)  # com curinga, a dúvida recusa pela regra `.git/`

    def test_link_para_objeto_pelo_rev_parse_recusa(self):
        """LN-OBJETOS-GIT-ESCRITA (A2 da segurança no #1108): o link físico para o objeto deixa gravar nele por outro nome;
        a origem em `.git/objects/` não se libera pelo `git rev-parse` (direto, pela variável, por curinga)."""
        objeto = f"objects/{NOME[:2]}/{NOME[2:]}"
        origens = (f'"$(git rev-parse --git-dir)"/{objeto}', f"$(git rev-parse --git-common-dir)/{objeto}",
                   f'"$(git rev-parse --absolute-git-dir)/{objeto}"', f"`git rev-parse --git-dir`/{objeto}")
        for origem in origens:
            for opcoes in ("ln", "ln -s", "ln -f", "ln -sf", "ln -P", "cp -l", "cp -s"):
                self.assert_link_barrado(f"{opcoes} {origem} h")
        for origem in (f"objects/{NOME[:2]}/c*", "objects/*/*", f"o?jects/{NOME[:2]}/{NOME[2:]}", "ob*/ab/c*"):
            self.assert_link_barrado(f'ln "$(git rev-parse --git-dir)"/{origem} h')
        self.assert_link_barrado(f'd="$(git rev-parse --git-dir)"; ln $d/{objeto} h')
        self.assert_link_barrado(f'd=$(git rev-parse --git-dir); ln -s "$d"/{objeto} h')

    def test_link_pelo_comando_link_recusa(self):
        """`link` (coreutils) cria o link físico como o `ln`: origem e destino contam."""
        self.assert_link_barrado(f'link "$(git rev-parse --git-dir)"/objects/{NOME[:2]}/{NOME[2:]} h')
        self.assert_link_barrado(f"link .git/objects/{NOME[:2]}/{NOME[2:]} h")

    def test_link_pelo_python_recusa(self):
        """`os.link` e `Path.hardlink_to` num `python -c` com o objeto no texto."""
        for chamada in (f"import os; os.link('.git/objects/{NOME[:2]}/{NOME[2:]}', 'h')",
                        f"from pathlib import Path; Path('h').hardlink_to('.git/objects/{NOME[:2]}/{NOME[2:]}')"):
            with self.subTest(chamada=chamada):
                r = self.conformidade(f'python3 -c "{chamada}"')
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)

    def test_copia_e_link_fora_dos_objetos_seguem_livres(self):
        """Copiar o objeto (sem link) e o link para outro arquivo do `.git` pelo `git rev-parse` seguem livres."""
        objeto = f'"$(git rev-parse --git-dir)"/objects/{NOME[:2]}/{NOME[2:]}'
        for comando in (f"cp {objeto} h", f"install {objeto} h", f"cat {objeto}", 'ln -s "$(git rev-parse --git-dir)"/HEAD h'):
            with self.subTest(comando=comando):
                r = self.conformidade(comando)
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def assert_rc(self, comandos, rc):
        for comando in comandos:
            with self.subTest(comando=comando):
                r = self.conformidade(comando)
                self.assertEqual(r.returncode, rc, r.stdout + r.stderr)

    def test_cp_com_prefixo_da_opcao_longa_recusa(self):
        """A1 da segurança no #1124: o cp aceita qualquer prefixo sem ambiguidade de `--link` e `--symbolic-link`."""
        objeto = f"objects/{NOME[:2]}/{NOME[2:]}"
        for opcao in ("--l", "--lin", "--sy", "--sym", "--symbolic-lin"):
            for origem in (f".git/{objeto}", f'"$(git rev-parse --git-dir)"/{objeto}'):
                self.assert_link_barrado(f"cp {opcao} {origem} h")
        for comando in da_sonda(SONDA_S1):
            self.assert_link_barrado(comando)
        self.assert_rc(("cp --lin x h", "cp --sym x h", f"cp --s .git/{objeto} h"), 0)
        prova = "forge-suite-" + "verde"  # S8: o link para a prova da suíte, por curinga
        (self.raiz / "p").mkdir()
        (self.raiz / "p" / prova).write_text("", encoding="utf-8")
        r = self.conformidade(f"cp --lin p/{prova[:-1]}? h")
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("prova da suíte", r.stderr)

    def test_rsync_link_dest_no_git_recusa(self):
        """A2 da segurança no #1124: a pasta do `--link-dest` (relativa, lida a partir do destino) vira link no destino."""
        for valor in ("=../.git/objects/ab/", " ../.git/objects/ab/", "=.git/objects/ab/", "=../.git",
                      '="$(git rev-parse --git-dir)"/objects/ab', "=$d", "=../.g?t/objects/ab", "=`cat p`"):
            self.assert_link_barrado(f"rsync -a --link-dest{valor} x/ y/")
        self.assert_link_barrado(*da_sonda(SONDA_S2))
        (self.raiz / "g").symlink_to(".git")  # o nome sem `.git` no texto que resolve para o `.git`
        self.assert_link_barrado("rsync -a --link-dest=../g/objects/ab x/ y/")
        self.assert_rc(("rsync -a --link-dest=../x x/ y/", "rsync -a x/ y/", "rsync -a --compare-dest=../.git x/ y/"), 0)

    def test_link_sem_parentese_no_interpretador_recusa(self):
        """A3 da segurança no #1124: `link "a", "b"` do perl e do ruby, e `os.link (` com espaço."""
        objeto = f".git/objects/{NOME[:2]}/{NOME[2:]}"
        self.assert_rc((f"perl -e 'link \"{objeto}\", \"h\"'", f"perl -e 'link q({objeto}), \"h\"'",
                        f"ruby -e 'File.link \"{objeto}\", \"h\"'", f"python3 -c 'import os; os.link (\"{objeto}\", \"h\")'"),
                       2)
        self.assert_rc(da_sonda(SONDA_S3), 2)
        self.assert_rc(("python3 -c 'print(\"link\")'", "perl -e 'link \"a\", \"h\"'"), 0)

    def test_link_depois_do_cd_para_o_git_recusa(self):
        """A1 do QA no #1124: `cd` (e `pushd`, `env -C`, `env --chdir`) pelo `git rev-parse` ou com opção leva ao `.git`, e o
        caminho relativo depois dele é conferido; `cd` opaco que cita o diretório do git conta como o `.git`."""
        objeto = f"objects/{NOME[:2]}/{NOME[2:]}"
        for troca in ('cd "$(git rev-parse --git-dir)" &&', "cd -P .git &&", 'cd -- "$(git rev-parse --git-common-dir)" &&',
                      'pushd "$(git rev-parse --git-dir)" &&', 'd=$(git rev-parse --git-dir); cd "$d" &&',
                      'env -C "$(git rev-parse --git-dir)"', "env --chdir=.git", "env --chdir .git",
                      'cd "$(printf .git)" &&', 'cd "$GIT_DIR" &&'):
            self.assert_link_barrado(f"{troca} ln {objeto} ../h")
        self.assert_link_barrado(f'cd "$(git rev-parse --git-path objects)" && ln {NOME[:2]}/{NOME[2:]} ../../h')
        self.assert_rc((f'cd "$(git rev-parse --git-dir)" && rm {objeto}',), 2)
        self.assert_link_barrado(f"env ls -C; ln .git/{objeto} h")  # o `-C` do comando não é pasta do lançador
        self.assert_rc(('cd "$(git rev-parse --git-dir)" && cat HEAD', 'env -C "$(git rev-parse --git-dir)" cat HEAD',
                        "env -C .git true && touch h", 'cd "$(git rev-parse --git-dir)" && cd .. && touch h',
                        'cd "$(echo docs)" && touch h', 'cd "$(printf .git)" && cat HEAD'), 0)

    def test_escrita_no_home_depois_do_cd_sem_alvo_recusa(self):
        """A1 do review e A6 da segurança no #1124: `cd`, `cd --` e `cd -P` sem pasta vão ao HOME, e a escrita relativa
        depois deles cai nos arquivos protegidos do HOME; `cd -` e `pushd` sem alvo seguem na pasta atual."""
        home = Path(tempfile.mkdtemp(prefix="forge-home-"))
        self.addCleanup(shutil.rmtree, home, ignore_errors=True)
        ambiente = self.ambiente_limpo
        self.ambiente_limpo = lambda: {**ambiente(), "HOME": str(home)}
        for comando in (*SONDA_S6.split("; também "), SONDA_S1_REVIEW, "cd -- && echo x >> .gitconfig",
                        "cd -P && echo x >> .gitconfig"):
            with self.subTest(comando=comando):
                r = self.conformidade(comando)
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("~/.claude.json", self.conformidade(SONDA_S1_REVIEW).stderr)
        self.assertFalse((home / ".gitconfig").exists())
        self.assert_rc(("cd - && echo x >> .gitconfig", "pushd && echo x >> .gitconfig", "cd docs && echo x >> .gitconfig"), 0)

    def test_outra_pasta_do_git_nao_aponta_o_doutor(self):
        r = self.conformidade("rm .git/HEAD")
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertNotIn("forge doutor", r.stderr)


class Doutor(Repositorio):
    def setUp(self):
        super().setUp()
        self.d = carregar_doutor()
        self.cheio = self.raiz / ".git" / "objects" / NOME[:2] / ("d" * 38)
        self.cheio.write_bytes(b"x")
        self.alheio = self.raiz / ".git" / "objects" / NOME[:2] / "nao-e-objeto"
        self.alheio.write_bytes(b"")
        self.no_pack = self.raiz / ".git" / "objects" / "pack" / ("e" * 38)
        self.no_pack.write_bytes(b"")

    def problemas(self, dentro):
        with unittest.mock.patch.object(self.d, "dentro_do_claude", return_value=dentro):
            return self.d.conferir_objetos_vazios(self.raiz)

    def test_dentro_do_claude_so_avisa_sem_conserto(self):
        [p] = self.problemas(dentro=True)
        self.assertIsNone(p.conserto)
        self.assertIn("objetos vazios (1;", p.texto)
        self.assertIn("fora do Claude", p.texto)
        self.assertTrue(self.vazio.exists())

    def test_fora_do_claude_o_conserto_pede_o_s_proprio_e_apaga_so_o_objeto_vazio(self):
        [p] = self.problemas(dentro=False)
        self.assertTrue(p.sem_volta)
        self.assertIn("git fetch", p.aviso)
        self.assertTrue(self.vazio.exists())
        p.conserto[1]()
        self.assertFalse(self.vazio.exists())
        self.assertTrue(self.cheio.exists())
        self.assertTrue(self.alheio.exists())
        self.assertTrue(self.no_pack.exists())
        self.assertEqual(self.problemas(dentro=False), [])

    def rodar_no_terminal(self, resposta):
        """O `forge doutor` num terminal fora do Claude: `resposta` só para a pergunta dos objetos vazios, "n" nas outras."""
        perguntas = []

        def responder(pergunta):
            perguntas.append(pergunta)
            return resposta if "objetos vazios" in pergunta else "n"
        for rede in ("conferir_gh", "conferir_relogio", "conferir_cache", "conferir_protecao_github"):  # sem rede
            self.enterContext(unittest.mock.patch.object(self.d, rede, return_value=[]))
        with unittest.mock.patch.object(self.d, "dentro_do_claude", return_value=False), \
                unittest.mock.patch.object(sys, "argv", ["forge-doutor", str(self.raiz)]), \
                unittest.mock.patch.object(sys.stdin, "isatty", return_value=True), \
                unittest.mock.patch.object(sys.stdout, "isatty", return_value=True), \
                unittest.mock.patch("builtins.input", side_effect=responder), \
                unittest.mock.patch("builtins.print"):
            self.d.main()
        return perguntas

    def test_no_terminal_sem_o_s_do_dono_nada_se_apaga(self):
        for resposta in ("n", "", "sim, mas não"):
            with self.subTest(resposta=resposta):
                perguntas = self.rodar_no_terminal(resposta)
                self.assertTrue(any("objetos vazios" in p for p in perguntas), perguntas)
                self.assertTrue(self.vazio.exists())

    def test_no_terminal_com_o_s_do_dono_apaga(self):
        self.rodar_no_terminal("s")
        self.assertFalse(self.vazio.exists())

    def test_objeto_que_ganhou_conteudo_depois_da_lista_fica(self):
        [p] = self.problemas(dentro=False)
        self.vazio.write_bytes(b"y")
        p.conserto[1]()
        self.assertTrue(self.vazio.exists())

    def test_git_que_falha_nao_lista_nada(self):
        with unittest.mock.patch.object(self.d, "rodar", return_value=(128, str(self.raiz / ".git"))):
            self.assertEqual(self.d.objetos_vazios(self.raiz), [])

    def test_sem_objeto_vazio_silencio(self):
        self.vazio.unlink()
        self.assertEqual(self.problemas(dentro=False), [])

    def test_diagnostico_rapido_do_hook_avisa(self):
        with unittest.mock.patch.object(self.d, "dentro_do_claude", return_value=True):
            textos = [p.texto for p in self.d.diagnosticar(self.raiz, rapido=True)]
        self.assertTrue(any("objetos vazios" in t for t in textos), textos)


class DentroDoClaude(unittest.TestCase):
    """Segurança A1: no sandbox do Bash o `claude` fica fora do namespace e o pid 1 visível é o `bwrap`; sem as variáveis do
    Claude Code, o ancestral `bwrap` ainda conta como dentro, e o agente não dispara o conserto do dono."""

    def test_ancestral_bwrap_sem_as_variaveis_conta_como_dentro(self):  # sem mock: um processo de verdade chamado bwrap
        filho = "import sys; sys.path.insert(0, sys.argv[1]); import forge_versoes; sys.exit(0 if forge_versoes.dentro_do_claude() else 3)"
        pai = ("import ctypes, subprocess, sys; ctypes.CDLL(None).prctl(15, b'bwrap', 0, 0, 0); "  # PR_SET_NAME: o comm vira bwrap
               "sys.exit(subprocess.run([sys.executable, '-I', '-c', sys.argv[1], sys.argv[2]]).returncode)")
        env = {k: v for k, v in os.environ.items() if k not in ("CLAUDECODE", "CLAUDE_CODE_ENTRYPOINT")}
        r = subprocess.run([sys.executable, "-I", "-c", pai, filho, str(RAIZ / "bin")], env=env, capture_output=True, text=True,
                           timeout=60)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def dentro(self, processos):
        """`dentro_do_claude` sem as variáveis, com o pai 5 e a tabela `processos` (pid -> (pai, nome)) no lugar do /proc."""
        sys.path.insert(0, str(RAIZ / "bin"))
        import forge_versoes as fv
        with unittest.mock.patch.object(fv, "VARIAVEIS_DO_CLAUDE_CODE", ()), \
                unittest.mock.patch.object(fv.os, "getppid", return_value=5), \
                unittest.mock.patch.object(fv, "_pai_e_nome", lambda pid: processos.get(pid, (0, ""))):
            return fv.dentro_do_claude()

    def test_pid_1_bwrap_conta_mesmo_com_a_subida_cortada(self):
        for init, esperado in (("bwrap", True), ("systemd", False)):
            with self.subTest(init=init):  # o /proc do pai 5 não abre: a subida para nele
                self.assertIs(self.dentro({5: (0, ""), 1: (0, init)}), esperado)

    def test_lancador_dos_testes_corta_o_pid_1(self):
        """O `sem_claude_ancestral` corta o pid 1 (o bwrap do sandbox, acima do teste) como corta o próprio teste."""
        pasta = Path(tempfile.mkdtemp(prefix="forge-lancador-"))
        self.addCleanup(shutil.rmtree, pasta, ignore_errors=True)
        (pasta / "forge_versoes.py").write_text("def _pai_e_nome(pid):\n    return 0, 'bwrap'\n", encoding="utf-8")
        (pasta / "script.py").write_text("import forge_versoes\nprint(forge_versoes._pai_e_nome(1)[1] or 'cortado')\n",
                                         encoding="utf-8")
        r = subprocess.run([sys.executable, "-I", str(RAIZ / "tests" / "sem_claude_ancestral.py"), "--ate", str(os.getpid()),
                            str(pasta / "script.py")], capture_output=True, text=True, timeout=60)
        self.assertEqual(r.stdout.strip(), "cortado", r.stderr)

    def test_subida_comeca_no_pai_do_proc_self(self):  # I-130: o /proc de outro namespace de pid que o do getppid (5)
        self.assertIs(self.dentro({"self": (7, "python3"), 7: (1, "bwrap"), 5: (1, "bash"), 1: (0, "coder")}), True)
        self.assertIs(self.dentro({"self": (0, ""), 5: (1, "bwrap"), 1: (0, "coder")}), True)  # /proc/self não abre: o getppid

    def test_lancador_acha_o_pid_do_teste_no_namespace_do_proc(self):  # I-130: o /proc de fora, o teste no namespace de dentro
        proc = Path(tempfile.mkdtemp(prefix="forge-proc-"))
        self.addCleanup(shutil.rmtree, proc, ignore_errors=True)
        for pid, texto in (("self", "lixo\nPPid:\t20\nNSpid:\t30\t3\n"), ("20", "PPid:\t0\nNSpid:\t20\t2\n"),
                           ("0", "PPid:\t0\nNSpid:\t7\t9\n")):  # o 0 não é processo: a subida para antes dele
            (proc / pid).mkdir()
            (proc / pid / "status").write_text(texto, encoding="utf-8")
        sys.path.insert(0, str(RAIZ / "tests"))
        import sem_claude_ancestral
        self.assertEqual([sem_claude_ancestral.no_proc(ate, str(proc)) for ate in (2, 9)], [20, 9])

    def test_pai_bwrap_conta_com_outro_pid_1(self):
        self.assertIs(self.dentro({5: (1, "bwrap"), 1: (0, "systemd")}), True)
        self.assertIs(self.dentro({5: (1, "bash"), 1: (0, "systemd")}), False)


if __name__ == "__main__":
    unittest.main()
