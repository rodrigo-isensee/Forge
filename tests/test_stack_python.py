"""Pacote de stack python (0.45.0): o forge-init e o forge adotar aceitam `--stack python`, e o adotar o detecta."""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
import test_prepush_k152 as k152  # noqa: E402  (módulo, não as classes: o carregador não roda os testes de lá de novo)
from ambiente_git import sem_manutencao  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
PACOTE = RAIZ / "stacks" / "python"


class StackPython(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="stack-python-"))
        (self.tmp / "home").mkdir()
        self.env = sem_manutencao({k: v for k, v in os.environ.items() if not k.startswith("GIT_")})
        self.env.update(HOME=str(self.tmp / "home"), GIT_AUTHOR_NAME="T", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="T",
                        GIT_COMMITTER_EMAIL="t@t", PATH="/usr/bin:/bin")
        self.proj = self.tmp / "proj"
        self.proj.mkdir()
        self.git("init", "-q", "-b", "main")

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def git(self, *args):
        return subprocess.run(["git", "-C", str(self.proj), *args], env=self.env, check=True, capture_output=True, text=True)

    def test_forge_init_aceita_a_stack_python_com_pronto_e_pesados_do_pacote(self):
        r = subprocess.run(["bash", str(RAIZ / "bin" / "forge-init"), "--stack", "python", str(self.proj)], env=self.env,
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        claude = (self.proj / "CLAUDE.md").read_text(encoding="utf-8")
        self.assertIn("python -m pytest", claude)
        config = json.loads((self.proj / ".forge" / "config.json").read_text(encoding="utf-8"))
        self.assertEqual(config["pesados"], json.loads((PACOTE / "pesados.json").read_text(encoding="utf-8")))

    def test_forge_adotar_detecta_python_e_o_pronto_que_o_projeto_ja_tem(self):
        (self.proj / "pyproject.toml").write_text("[project]\nname = \"x\"\n\n[tool.pytest.ini_options]\n", encoding="utf-8")
        self.git("add", ".")
        self.git("commit", "-qm", "inicial")
        r = subprocess.run([sys.executable, str(RAIZ / "bin" / "forge-adotar"), "--so-ler"], cwd=self.proj, env=self.env,
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("stack: python (detectada", r.stdout)
        self.assertIn("pronto: python -m pytest (o projeto já tem (pyproject.toml))", r.stdout)
        r = subprocess.run([sys.executable, str(RAIZ / "bin" / "forge-adotar"), "--so-ler", "--stack", "python"],
                           cwd=self.proj, env=self.env, capture_output=True, text=True)
        self.assertIn("stack: python (escolhida", r.stdout)

    def test_pacote_listado_no_plugin(self):
        plugin = json.loads((RAIZ / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        self.assertIn("./stacks/python/agents/python-backend.md", plugin["agents"])
        self.assertIn("./stacks/python/skills/python-backend", plugin["skills"])


class NomeDeArquivoNoProntoRapido(k152.Base):
    """I-157 (v052 E900.1592), nas duas stacks com pronto rápido e em cada shell da máquina: o nome de arquivo chega à
    ferramenta como um argumento só. Com o IFS e o glob padrão, `a b` virava dois nomes, `c --fix` levava uma opção e
    `host[s]` trocava o arquivo conferido. A ferramenta falsa anota cada argumento separado, e não `$*`, que os junta."""
    SHELLS = [s for s in ("sh", "dash", "bash") if shutil.which(s)]
    NOMES = ("-x", "a b", "ação", "c --fix", "comum", "host[s]")
    STACKS = {
        "python": ("pyproject.toml", ".py", {"ruff": 0, "mypy": 0},
                   (["ruff", "check"], ["ruff", "format", "--check"], ["mypy"]), (["."], ["."], ["src"]), ()),
        "node-react": ("package.json", ".ts", {"pnpm": 0},
                       (["pnpm", "exec", "eslint"], ["pnpm", "exec", "prettier", "--check", "--ignore-unknown"]),
                       (["."], ["."]), (["pnpm", "exec", "tsc", "--noEmit"],)),
    }

    def repositorio(self, stack, do_forge_init):
        """Repositório com `src/hosts` (o alvo do glob `host[s]`) e `src/velho nome` na base da origin/develop; com
        `do_forge_init`, é o projeto gerado, que traz o pre-push.local."""
        detecta, ext = self.STACKS[stack][:2]
        if do_forge_init:
            proj = self.projeto(stack, self.tmp / "forge" if (self.tmp / "forge").exists() else None)
        else:
            proj = self.tmp / stack
            k152.rodar(["git", "init", "-q", str(proj)], self.tmp, self.env)
        (proj / "src").mkdir()
        (proj / detecta).write_text("{}\n" if ext == ".ts" else "[project]\n", encoding="utf-8")
        for nome in ("hosts", "velho nome"):
            (proj / f"src/{nome}{ext}").write_text("a = 1\n", encoding="utf-8")
        self.commita(proj)
        k152.rodar(["git", "update-ref", "refs/remotes/origin/develop", "HEAD"], proj, self.env)
        k152.rodar(["git", "config", "core.quotePath", "true"], proj, self.env)
        return proj, ext

    def commita(self, proj):
        for cmd in (["git", "add", "-A"], ["git", "commit", "-q", "-m", "x"]):
            self.assertEqual(k152.rodar(cmd, proj, self.env).returncode, 0)

    def muda_nomes(self, proj, ext):
        for nome in self.NOMES:
            (proj / f"src/{nome}{ext}").write_text("b = 1\n", encoding="utf-8")
        self.commita(proj)
        return [f"./src/{nome}{ext}" for nome in sorted(self.NOMES, key=lambda n: f"{n}{ext}".encode())]

    def rodar_pronto(self, proj, stack, shell):
        """(código, chamadas) do pronto rápido da stack no `shell`; cada chamada é a lista dos argumentos recebidos."""
        rapido = re.search(r"(?m)^Pronto rápido: `([^`]+)`",
                           (RAIZ / "stacks" / stack / "pronto.md").read_text(encoding="utf-8")).group(1)
        caminho, log = self.ferramentas(self.STACKS[stack][2]), self.tmp / "argumentos"
        for nome in self.STACKS[stack][2]:
            (Path(caminho) / nome).write_text(f"#!{k152.BASH}\nprintf '%s\\0' {nome} \"$@\" >> '{log}'\n"
                                              f"printf '\\n\\0' >> '{log}'\n"
                                              f"! {shutil.which('env')} | {shutil.which('grep')} -q '^IFS='\n", encoding="utf-8")
        log.unlink(missing_ok=True)
        r = k152.rodar([shutil.which(shell), "-c", rapido], proj, {**self.env, "PATH": caminho})
        texto = log.read_text(encoding="utf-8") if log.exists() else ""
        return r.returncode, [c.split("\0")[:-1] for c in texto.split("\n\0")[:-1]], r.stderr

    def em_cada_caso(self, do_forge_init=False):
        self.assertIn("bash", self.SHELLS, "o pre-push.local roda o pronto rápido no bash")
        for stack in self.STACKS:
            proj, ext = self.repositorio(stack, do_forge_init)
            yield stack, proj, ext

    def confere(self, proj, stack, esperado):
        for shell in self.SHELLS:
            with self.subTest(stack=stack, shell=shell):
                rc, chamadas, erro = self.rodar_pronto(proj, stack, shell)
                self.assertEqual((rc, chamadas), (0, esperado), erro)

    def test_cada_nome_chega_como_um_argumento_so(self):
        for stack, proj, ext in self.em_cada_caso():
            nomes = self.muda_nomes(proj, ext)
            _, _, _, ferramentas, _, sempre = self.STACKS[stack]
            self.confere(proj, stack, [f + nomes for f in ferramentas] + list(sempre))

    def test_lista_vazia_nao_confere_tudo_e_so_apagado_com_espaco_confere_o_projeto(self):
        for stack, proj, ext in self.em_cada_caso():
            _, _, _, ferramentas, inteiro, sempre = self.STACKS[stack]
            self.confere(proj, stack, list(sempre))
            (proj / f"src/velho nome{ext}").unlink()
            self.commita(proj)
            self.confere(proj, stack, [f + alvo for f, alvo in zip(ferramentas, inteiro)] + list(sempre))

    def test_checagem_de_path_do_pre_push_local_nao_barra_a_abertura(self):
        for stack, proj, ext in self.em_cada_caso(do_forge_init=True):
            with self.subTest(stack=stack):
                self.muda_nomes(proj, ext)
                rc, saida, chamadas = self.pre_push_local(proj, self.STACKS[stack][2])
                self.assertEqual(rc, 0, saida)
                self.assertEqual(len(chamadas), 3, chamadas)


if __name__ == "__main__":
    unittest.main()
