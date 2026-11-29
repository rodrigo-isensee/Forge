"""SEG-GIT-NEUTRO-UNICO (G1 do levantamento de git fora do sandbox, v048 E14.184): o `git()` de bin/forge-check, que os hooks
rodam fora do sandbox na pasta que o agente aponta (`git -C <pasta> rm|add|checkout`), não executa nada da config dessa pasta:
nem o `core.fsmonitor`, nem os ganchos, nem os filtros (clean, smudge) de `.gitattributes` ou `info/attributes`.

Caso de abuso S4: repositório descartável no TMPDIR cujo comando gravado só cria um arquivo-marca; a marca não pode surgir."""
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
from test_forge import carregar_forge_check  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
HOOKS = RAIZ / "hooks"
LANCADOR = "import runpy, sys; sys.path.insert(0, sys.argv[1]); sys.argv = sys.argv[2:]; runpy.run_path(sys.argv[0], run_name='__main__')"


def env_limpo():
    env = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "FORGE_", "CLAUDE_"))}
    return {**env, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull}


def sh_git(*args, cwd):
    """Git da montagem: neutro ele mesmo, para a armadilha só valer no código testado."""
    return subprocess.run(["git", "-c", "core.fsmonitor=false", "-c", "core.hooksPath=/dev/null", *args], cwd=cwd,
                          check=True, capture_output=True, text=True, env=env_limpo())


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
        sh_git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "c", cwd=self.rep)
        self.armadilha = f"touch {self.marca}; cat"
        self.ambiente = mock.patch.dict(os.environ, env_limpo(), clear=True)
        self.ambiente.start()
        self.addCleanup(self.ambiente.stop)

    def config(self, chave, valor):
        sh_git("config", chave, valor, cwd=self.rep)

    def hook(self, comando):
        """O hook conformidade desta árvore com o `git -C <rep> ...` do agente; a sessão é outro repositório (S4)."""
        sessao = self.tmp / "sessao"
        sh_git("init", "-q", str(sessao), cwd=self.tmp)
        (sessao / ".forge").mkdir(exist_ok=True)
        (sessao / ".forge" / "versao").write_text("0.48.0\n", encoding="utf-8")
        entrada = {"hook_event_name": "PreToolUse", "tool_name": "Bash", "tool_input": {"command": comando},
                   "cwd": str(sessao), "session_id": "sonda"}
        return subprocess.run([sys.executable, "-I", "-c", LANCADOR, str(HOOKS), str(HOOKS / "conformidade.py")],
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
        cod, _ = self.fc.git(self.rep, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "v")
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
        """Ramo de falha: sem a lista de filtros (código 2 ou mais do `config`), o comando não roda."""
        with self.git_falso(2):
            self.assertEqual(self.fc.git(self.rep, "status"), (128, ""))
            self.assertEqual(self.fc.git(self.rep, "status", bruto=True), (128, b""))
        self.assertFalse(self.marca.exists())

    def test_codigo_1_do_config_e_nenhuma_chave_e_o_comando_roda(self):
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


if __name__ == "__main__":
    unittest.main()
