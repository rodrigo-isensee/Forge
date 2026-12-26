"""K152 (v0478 E81.1): uma cópia de trabalho nova, sem as dependências da stack, não quebra o pre-push do projeto sem
explicar. O `bin/forge-init` grava no `.githooks/pre-push.local` o comando de instalar da stack (os argv do
`stacks/<stack>/instalar.json`, marcador `{{INSTALAR}}`); o modelo do pre-push.local (arquivo travado, só o dono grava)
ganha a conferência pelo patch de `docs/propostas/k152-pre-push.md`: programa do pronto rápido fora do PATH barra o envio
com a mensagem e o comando de instalar, sem nunca pular a checagem.

Cada teste roda numa cópia temporária do Forge (bin/forge-init, templates/projeto, stacks e o manifesto) com o patch da
proposta aplicado; com o patch já aplicado no modelo (o dono o aplicou), a cópia o usa como está.
"""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ambiente_git import remoto_sem_manutencao, sem_git_herdado  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
PROPOSTA = RAIZ / "docs" / "propostas" / "k152-pre-push.md"
LOCAL = Path(".githooks") / "pre-push.local"
INSTALAR_PYTHON = ("python3 -m venv .venv && .venv/bin/python -m pip install --require-hashes --no-deps -r requirements.lock"
                   " && .venv/bin/python -m pip install --no-deps -e .")
BASH = shutil.which("bash") or "/bin/bash"
# O envio precisa de git, bash e python3; o pre-push do modelo usa ainda os utilitários do sistema abaixo (sem `dirname`
# ele nem acha o pre-push.local). Os opcionais o hook confere com `command -v` e entram só se existem nesta máquina.
PROGRAMAS_DO_ENVIO = ("git", "bash", "python3", "dirname", "tr", "rm", "ps", "mkdir", "mktemp", "cat", "sleep", "stat",
                      "realpath", "date", "env", "id", "find", "mv")
OPCIONAIS_DO_ENVIO = ("flock", "timeout", "nice", "ionice")


def diff_da_proposta():
    """O bloco ```diff da proposta (um só), o texto que o dono passa ao `git apply`."""
    linhas = PROPOSTA.read_text(encoding="utf-8").splitlines(keepends=True)
    inicio = linhas.index("```diff\n") + 1
    fim = linhas.index("```\n", inicio)
    return "".join(linhas[inicio:fim])


def rodar(cmd, cwd, env, entrada=None):
    return subprocess.run(cmd, cwd=cwd, env=env, input=entrada, capture_output=True, text=True, timeout=120)


def copia_do_forge(destino):
    """Cópia mínima do Forge para o forge-init, com o patch da proposta aplicado no modelo (repositório próprio, para o
    `git apply` não cair num repositório de fora)."""
    (destino / "bin").mkdir(parents=True)
    shutil.copy2(RAIZ / "bin" / "forge-init", destino / "bin" / "forge-init")
    shutil.copytree(RAIZ / "templates" / "projeto", destino / "templates" / "projeto", symlinks=True)
    shutil.copytree(RAIZ / "stacks", destino / "stacks", symlinks=True)
    shutil.copytree(RAIZ / ".claude-plugin", destino / ".claude-plugin")
    env = sem_git_herdado({"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(destino)})
    rodar(["git", "init", "-q", str(destino)], destino, env)
    patch = diff_da_proposta()
    if rodar(["git", "apply", "--check", "-"], destino, env, patch).returncode != 0:
        ja = rodar(["git", "apply", "-R", "--check", "-"], destino, env, patch)
        if ja.returncode != 0:
            raise AssertionError(f"o patch da proposta não aplica no modelo: {ja.stderr}")
        return destino
    r = rodar(["git", "apply", "-"], destino, env, patch)
    if r.returncode != 0:
        raise AssertionError(f"git apply: {r.stderr}")
    return destino


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(self.enterContext(tempfile.TemporaryDirectory(prefix="forge-k152-")))
        self.casa = self.tmp / "casa"
        self.casa.mkdir(mode=0o700)
        self.env = sem_git_herdado({"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(self.casa),
                                    "XDG_RUNTIME_DIR": str(self.casa), "TMPDIR": str(self.casa), "LC_ALL": "C.UTF-8"},
                                   GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t",
                                   GIT_COMMITTER_EMAIL="t@t", GIT_TERMINAL_PROMPT="0")

    def projeto(self, stack="python", forge=None):
        forge = forge or copia_do_forge(self.tmp / "forge")
        proj = self.tmp / f"proj-{stack}"
        rodar(["git", "init", "-q", "-b", "develop", str(proj)], self.tmp, self.env)
        r = rodar([str(forge / "bin" / "forge-init"), "--stack", stack, "--sem-sandbox", str(proj)], proj, self.env)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return proj

    def ferramentas(self, rc=None, diff_falha=False):
        """PATH só com o bash, o dirname, o git e os programas falsos de `rc` ({nome: código de saída}), que anotam a chamada.
        Com `diff_falha`, o git sai 128 em `git diff`, também com opção antes do subcomando (`git -c core.quotePath=false
        diff`, cartão I-151) (E14.1161: o pronto rápido barra, nunca passa sem conferir)."""
        pasta = self.tmp / "ferramentas"
        shutil.rmtree(pasta, ignore_errors=True)
        pasta.mkdir()
        for nome in ("bash", "dirname", "git"):  # git: o pronto rápido lista os arquivos mudados (E14.1071)
            (pasta / nome).symlink_to(shutil.which(nome))
        if diff_falha:
            (pasta / "git").unlink()
            (pasta / "git").write_text(f'#!{BASH}\nfor a in "$@"; do [ "$a" = diff ] && exit 128; done\n'
                                       f'exec {shutil.which("git")} "$@"\n',
                                       encoding="utf-8")
            (pasta / "git").chmod(0o755)
        for nome, codigo in (rc or {}).items():
            arq = pasta / nome
            arq.write_text(f'#!{BASH}\necho "{nome} $*" >> "{self.tmp}/chamadas"\nexit {codigo}\n', encoding="utf-8")
            arq.chmod(0o755)
        return str(pasta)

    def path_sem_pronto(self):
        """PATH controlado: só links para o que o envio usa (nunca ruff nem mypy), para o teste rodar igual em toda
        máquina, com ou sem as ferramentas da stack instaladas."""
        pasta = self.tmp / "path-sem-pronto"
        pasta.mkdir()
        for nome in PROGRAMAS_DO_ENVIO + OPCIONAIS_DO_ENVIO:
            achado = shutil.which(nome)
            if achado is None and nome in OPCIONAIS_DO_ENVIO:
                continue
            self.assertIsNotNone(achado, f"{nome} fora do PATH: o teste precisa dele")
            (pasta / nome).symlink_to(achado)
        return str(pasta)

    def pre_push_local(self, proj, rc=None, diff_falha=False):
        """Roda o pre-push.local gerado com o PATH de `ferramentas(rc, diff_falha)`; devolve (rc, saída, chamadas)."""
        (self.tmp / "chamadas").unlink(missing_ok=True)
        r = rodar([BASH, str(proj / LOCAL)], proj, {**self.env, "PATH": self.ferramentas(rc, diff_falha)})
        chamadas = self.tmp / "chamadas"
        return r.returncode, r.stdout + r.stderr, chamadas.read_text(encoding="utf-8").splitlines() if chamadas.exists() else []


class ForgeInitGravaOComandoDeInstalar(Base):
    def test_cada_stack_grava_o_comando_do_instalar_json(self):
        forge = copia_do_forge(self.tmp / "forge")
        for stack, esperado in (("python", INSTALAR_PYTHON), ("node-react", "pnpm install --frozen-lockfile")):
            with self.subTest(stack=stack):
                texto = (self.projeto(stack, forge) / LOCAL).read_text(encoding="utf-8")
                self.assertIn(f"instalar='{esperado}'", texto)
                self.assertNotIn("{{", texto)

    def test_stack_sem_instalar_json_fica_sem_comando_e_a_mensagem_diz_o_que_instalar(self):
        forge = copia_do_forge(self.tmp / "forge")
        (forge / "stacks" / "python" / "instalar.json").unlink()
        proj = self.projeto("python", forge)
        self.assertIn("instalar=''", (proj / LOCAL).read_text(encoding="utf-8"))
        (proj / "pyproject.toml").write_text("[project]\nname = 'p'\n", encoding="utf-8")
        rc, saida, _ = self.pre_push_local(proj)
        self.assertEqual(rc, 1, saida)
        self.assertIn("instale as ferramentas do pronto rápido da stack python", saida)

    def test_comando_com_aspa_simples_fica_vazio(self):
        """O pre-push.local guarda o comando entre aspas simples: uma aspa nele quebraria o arquivo."""
        forge = copia_do_forge(self.tmp / "forge")
        (forge / "stacks" / "python" / "instalar.json").write_text(
            '{"detecta": ["x"], "comandos": [["echo", "it\'s"]]}', encoding="utf-8")
        local = self.projeto("python", forge) / LOCAL
        self.assertIn("instalar=''", local.read_text(encoding="utf-8"))
        self.assertEqual(rodar([BASH, "-n", str(local)], self.tmp, self.env).returncode, 0)


class ForgeInitEscolheOComandoPeloLockfile(Base):
    """E900.293: o lockfile na raiz do destino escolhe, entre os comandos do `instalar.json` do Forge, o que o
    pre-push.local mostra. O forge-init roda de fora do destino, para a pasta corrente não valer."""
    PNPM, NPM = "pnpm install --frozen-lockfile", "npm ci --ignore-scripts"

    def gravado(self, arquivos=(), stack="node-react", forge=None, na_pasta_corrente=()):
        forge = forge or copia_do_forge(Path(tempfile.mkdtemp(dir=self.tmp)) / "forge")
        proj, fora = (Path(tempfile.mkdtemp(dir=self.tmp)) for _ in range(2))
        rodar(["git", "init", "-q", "-b", "develop", str(proj)], self.tmp, self.env)
        for pasta, nomes in ((proj, arquivos), (fora, na_pasta_corrente)):
            for nome in nomes:
                (pasta / nome).parent.mkdir(parents=True, exist_ok=True)
                (pasta / nome).write_text("{}\n", encoding="utf-8")
        r = rodar([str(forge / "bin" / "forge-init"), "--stack", stack, "--sem-sandbox", str(proj)], fora, self.env)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        linhas = (proj / LOCAL).read_text(encoding="utf-8").splitlines()
        return next(linha for linha in linhas if linha.startswith("instalar=")).split("  #")[0]

    def test_com_package_lock_grava_o_npm(self):
        self.assertEqual(self.gravado(["package-lock.json"]), f"instalar='{self.NPM}'")

    def test_com_pnpm_lock_com_os_dois_e_sem_nenhum_grava_o_pnpm(self):
        for arquivos in (["pnpm-lock.yaml"], ["pnpm-lock.yaml", "package-lock.json"], []):
            with self.subTest(arquivos=arquivos):
                self.assertEqual(self.gravado(arquivos), f"instalar='{self.PNPM}'")

    def test_lockfile_da_pasta_corrente_nao_conta(self):
        self.assertEqual(self.gravado(na_pasta_corrente=["package-lock.json"]), f"instalar='{self.PNPM}'")

    def test_pasta_com_nome_de_lockfile_e_lockfile_em_subpasta_nao_contam(self):
        for arquivos in (["package-lock.json/x"], ["web/package-lock.json"]):
            with self.subTest(arquivos=arquivos):
                self.assertEqual(self.gravado(arquivos), f"instalar='{self.PNPM}'")

    def test_stack_sem_por_lockfile_nao_muda(self):
        for arquivos in (["requirements.lock"], ["package-lock.json"], []):
            with self.subTest(arquivos=arquivos):
                self.assertEqual(self.gravado(arquivos, stack="python"), f"instalar='{INSTALAR_PYTHON}'")

    def test_instalar_json_sem_detecta_grava_os_comandos(self):
        forge = copia_do_forge(self.tmp / "forge-sem-detecta")
        (forge / "stacks" / "python" / "instalar.json").write_text('{"comandos": [["make", "deps"]]}', encoding="utf-8")
        self.assertEqual(self.gravado(stack="python", forge=forge), "instalar='make deps'")


class PrePushLocalSemDependencias(Base):
    def setUp(self):
        super().setUp()
        self.proj = self.projeto("python")
        (self.proj / "pyproject.toml").write_text("[project]\nname = 'p'\n", encoding="utf-8")
        (self.proj / "src").mkdir()
        (self.proj / "src" / "p.py").write_text("x = 1\n", encoding="utf-8")
        rodar(["git", "add", "-A"], self.proj, self.env)  # sem commit o pronto rápido não tem o que listar (E14.1071)
        rodar(["git", "commit", "-q", "-m", "base"], self.proj, self.env)

    def test_sem_nenhuma_ferramenta_barra_com_o_comando_de_instalar_e_nao_roda_o_pronto(self):
        rc, saida, chamadas = self.pre_push_local(self.proj)
        self.assertEqual(rc, 1, saida)
        self.assertIn("falta no PATH: ruff mypy (", saida)
        self.assertIn(f"Instale e envie de novo: {INSTALAR_PYTHON};", saida)
        self.assertNotIn("pronto rápido:", saida)
        self.assertEqual(chamadas, [])

    def test_falta_so_uma_barra_e_nomeia_so_ela(self):
        rc, saida, chamadas = self.pre_push_local(self.proj, {"ruff": 0})
        self.assertEqual(rc, 1, saida)
        self.assertIn("falta no PATH: mypy (", saida)
        self.assertEqual(chamadas, [])

    def test_com_as_ferramentas_o_pronto_rapido_roda(self):
        rc, saida, chamadas = self.pre_push_local(self.proj, {"ruff": 0, "mypy": 0})
        self.assertEqual(rc, 0, saida)
        self.assertEqual(chamadas, ["ruff check ./src/p.py", "ruff format --check ./src/p.py", "mypy ./src/p.py"])

    def test_pronto_reprovado_barra_e_lembra_o_comando_de_instalar(self):
        rc, saida, chamadas = self.pre_push_local(self.proj, {"ruff": 1, "mypy": 0})
        self.assertEqual(rc, 1, saida)
        self.assertIn("o pronto rápido reprovou", saida)
        self.assertIn(f"instale antes as dependências: {INSTALAR_PYTHON}", saida)
        self.assertEqual(chamadas, ["ruff check ./src/p.py"])

    def com_pronto(self, rapido):
        """Troca o pronto rápido gerado por `rapido` (sem aspa simples), como o projeto que ajusta o seu."""
        local = self.proj / LOCAL
        linhas = [f"rapido='{rapido}'" if linha.startswith("rapido='") else linha
                  for linha in local.read_text(encoding="utf-8").splitlines()]
        local.write_text("\n".join(linhas) + "\n", encoding="utf-8")

    def test_programa_depois_de_ou_logico_tambem_e_checado(self):
        """`a || b`: cada lado é um trecho; sem tratar o `||`, o trecho vazio entre as barras suja a lista."""
        self.com_pronto("ruff check . || mypy src")
        rc, saida, chamadas = self.pre_push_local(self.proj)
        self.assertEqual(rc, 1, saida)
        self.assertIn("falta no PATH: ruff mypy (", saida)
        self.assertEqual(chamadas, [])

    def test_programa_depois_de_pipe_tambem_e_checado(self):
        """`a | b`: o programa depois do pipe ausente barra o envio, mesmo com o primeiro instalado."""
        self.com_pronto("ruff check . | mypy src")
        rc, saida, chamadas = self.pre_push_local(self.proj, {"ruff": 0})
        self.assertEqual(rc, 1, saida)
        self.assertIn("falta no PATH: mypy (", saida)
        self.assertNotIn("pronto rápido:", saida)
        self.assertEqual(chamadas, [])


class EnvioDaCopiaNova(Base):
    """Ponta a ponta: projeto do forge-init, cópia nova por `git worktree add`, envio com código e um PATH
    controlado, sem ruff nem mypy (o teste roda igual em toda máquina)."""

    def test_copia_nova_sem_dependencias_barra_o_envio_explicando(self):
        proj = self.projeto("python")
        self.env = {**self.env, "PATH": self.path_sem_pronto()}
        remoto = self.tmp / "remoto.git"
        rodar(["git", "init", "-q", "--bare", str(remoto)], self.tmp, self.env)
        remoto_sem_manutencao(remoto)
        (proj / "pyproject.toml").write_text("[project]\nname = 'p'\n", encoding="utf-8")
        for cmd in (["git", "add", "-A"], ["git", "commit", "-q", "-m", "base"], ["git", "remote", "add", "origin", str(remoto)],
                    ["git", "worktree", "add", "-q", "--no-track", "-b", "feature/x", str(self.tmp / "copia"), "develop"]):
            r = rodar(cmd, proj, self.env)
            self.assertEqual(r.returncode, 0, r.stderr)
        copia = self.tmp / "copia"
        (copia / "src").mkdir()
        (copia / "src" / "p.py").write_text("x = 1\n", encoding="utf-8")
        for cmd in (["git", "add", "-A"], ["git", "commit", "-q", "-m", "codigo"]):
            self.assertEqual(rodar(cmd, copia, self.env).returncode, 0)
        r = rodar(["git", "push", "origin", "feature/x"], copia, self.env)
        self.assertNotEqual(r.returncode, 0, "sem as ferramentas o envio não passa: " + r.stderr)
        self.assertIn("falta no PATH: ruff mypy (cópia nova", r.stderr)
        self.assertIn(INSTALAR_PYTHON, r.stderr)
        self.assertNotIn("command not found", r.stderr, "falta utilitário no PATH controlado: o hook não roda inteiro")
        self.assertEqual(rodar(["git", "ls-remote", str(remoto)], self.tmp, self.env).stdout, "")


class ProjetoComBase(Base):
    """Projeto da stack `STACK` com um commit base: o arquivo de detecção e os de código de `CODIGO` (o 2.º, apagável)."""
    STACK, DETECTA, CODIGO = "python", ("pyproject.toml", "[project]\nname = 'p'\n"), ("src/velho.py", "src/apagado.py")

    def setUp(self):
        super().setUp()
        self.proj = self.projeto(self.STACK)
        self.escreve(*self.DETECTA)
        for rel in self.CODIGO:
            self.escreve(rel, "a = 1\n")
        self.commita("base")

    def escreve(self, rel, texto):
        (self.proj / rel).parent.mkdir(parents=True, exist_ok=True)
        (self.proj / rel).write_text(texto, encoding="utf-8")

    def commita(self, msg):
        rodar(["git", "add", "-A"], self.proj, self.env)
        rodar(["git", "commit", "-q", "-m", msg], self.proj, self.env)

    def base_na_origin(self):
        rodar(["git", "update-ref", "refs/remotes/origin/develop", "HEAD"], self.proj, self.env)


class PrePushLocalSoMudados(ProjetoComBase):
    """E14.1071 (PREPUSH-LOCAL-SO-O-QUE-MUDOU): o pronto rápido gerado confere só os arquivos mudados em relação ao
    merge-base com a origin/develop; sem merge-base, o repositório inteiro (nunca menos); lista vazia, nenhuma ferramenta.
    E14.1161: cada caminho chega à ferramenta com `./` na frente (nome com `-` no início não vira opção)."""
    FERRAMENTAS = {"ruff": 0, "mypy": 0}

    def test_confere_so_os_arquivos_mudados_desde_o_merge_base(self):
        self.base_na_origin()
        self.escreve("src/novo.py", "c = 1\n")
        self.escreve("docs/nota.md", "x\n")
        (self.proj / "src/apagado.py").unlink()
        self.commita("muda")
        rc, saida, chamadas = self.pre_push_local(self.proj, self.FERRAMENTAS)
        self.assertEqual(rc, 0, saida)
        self.assertEqual(sorted(chamadas), ["mypy ./src/novo.py", "ruff check ./src/novo.py",
                                            "ruff format --check ./src/novo.py"])

    def test_sem_arquivo_mudado_nenhuma_ferramenta_roda(self):
        self.base_na_origin()
        self.escreve("docs/nota.md", "x\n")
        self.commita("so texto")
        rc, saida, chamadas = self.pre_push_local(self.proj, self.FERRAMENTAS)
        self.assertEqual((rc, chamadas), (0, []), saida)

    def test_so_apagou_arquivo_confere_o_projeto_inteiro(self):
        self.base_na_origin()
        (self.proj / "src/apagado.py").unlink()
        self.commita("apaga")
        rc, saida, chamadas = self.pre_push_local(self.proj, self.FERRAMENTAS)
        self.assertEqual(rc, 0, saida)
        self.assertEqual(sorted(chamadas), ["mypy src", "ruff check .", "ruff format --check ."])

    def test_sem_merge_base_confere_o_repositorio_inteiro(self):
        rc, saida, chamadas = self.pre_push_local(self.proj, self.FERRAMENTAS)
        self.assertEqual(rc, 0, saida)
        todos = "./src/apagado.py ./src/velho.py"
        self.assertEqual(sorted(chamadas), [f"mypy {todos}", f"ruff check {todos}", f"ruff format --check {todos}"])

    def test_ferramenta_que_reprova_barra(self):
        self.base_na_origin()
        self.escreve("src/novo.py", "c = 1\n")
        self.commita("muda")
        rc, saida, chamadas = self.pre_push_local(self.proj, {"ruff": 1, "mypy": 0})
        self.assertEqual(rc, 1, saida)
        self.assertEqual(chamadas, ["ruff check ./src/novo.py"])


class PrePushLocalSoMudadosNode(ProjetoComBase):
    """E14.1161: o caminho só-mudados da node-react (eslint nos .js/.ts mudados, prettier em todo arquivo mudado, tsc
    sempre), espelho de PrePushLocalSoMudados."""
    STACK, DETECTA, CODIGO = "node-react", ("package.json", "{}\n"), ("src/velho.ts", "src/apagado.ts")
    FERRAMENTAS = {"pnpm": 0}
    TSC = "pnpm exec tsc --noEmit"
    PRETTIER = "pnpm exec prettier --check --ignore-unknown"

    def test_confere_so_os_arquivos_mudados_desde_o_merge_base(self):
        self.base_na_origin()
        self.escreve("src/novo.ts", "c = 1\n")
        self.escreve("docs/nota.md", "x\n")
        (self.proj / "src/apagado.ts").unlink()
        self.commita("muda")
        rc, saida, chamadas = self.pre_push_local(self.proj, self.FERRAMENTAS)
        self.assertEqual(rc, 0, saida)
        self.assertEqual(chamadas, ["pnpm exec eslint ./src/novo.ts", f"{self.PRETTIER} ./docs/nota.md ./src/novo.ts",
                                    self.TSC])

    def test_sem_arquivo_mudado_so_os_tipos_rodam(self):
        self.base_na_origin()
        rc, saida, chamadas = self.pre_push_local(self.proj, self.FERRAMENTAS)
        self.assertEqual((rc, chamadas), (0, [self.TSC]), saida)

    def test_so_apagou_arquivo_confere_o_projeto_inteiro(self):
        self.base_na_origin()
        (self.proj / "src/apagado.ts").unlink()
        self.commita("apaga")
        rc, saida, chamadas = self.pre_push_local(self.proj, self.FERRAMENTAS)
        self.assertEqual(rc, 0, saida)
        self.assertEqual(chamadas, ["pnpm exec eslint .", f"{self.PRETTIER} .", self.TSC])

    def test_sem_merge_base_confere_o_repositorio_inteiro(self):
        rc, saida, chamadas = self.pre_push_local(self.proj, self.FERRAMENTAS)
        self.assertEqual(rc, 0, saida)
        self.assertEqual(len(chamadas), 3, chamadas)
        self.assertEqual([chamadas[0], chamadas[2]], ["pnpm exec eslint ./src/apagado.ts ./src/velho.ts", self.TSC])
        prettier = chamadas[1].removeprefix(self.PRETTIER + " ").split()  # todo arquivo do projeto, com os do forge-init
        self.assertTrue(chamadas[1].startswith(self.PRETTIER + " "), chamadas[1])
        self.assertLessEqual({"./package.json", "./src/apagado.ts", "./src/velho.ts"}, set(prettier))
        self.assertEqual([a for a in prettier if not a.startswith("./")], [])


class ProntoFalhaFechado(Base):
    """E14.1161 (A1 e A2 da segurança no #1106), nas duas stacks: `git diff` que falha barra o envio sem rodar
    ferramenta (antes, a python saía 0 e a node-react rodava só os tipos); nome de arquivo com `-` no início chega à
    ferramenta como caminho (`./`), nunca como opção."""
    CASOS = {"python": (("pyproject.toml", "[project]\n"), "src/a.py", "--write.py", {"ruff": 0, "mypy": 0}),
             "node-react": (("package.json", "{}\n"), "src/a.ts", "--write", {"pnpm": 0})}
    ESPERADO_HIFEN = {"python": ["mypy ./src/a.py", "ruff check ./--write.py ./src/a.py",
                                 "ruff format --check ./--write.py ./src/a.py"],
                      "node-react": ["pnpm exec eslint ./src/a.ts",
                                     "pnpm exec prettier --check --ignore-unknown ./--write ./src/a.ts",
                                     "pnpm exec tsc --noEmit"]}

    def mudou(self, stack, *extras):
        """Projeto com base na origin/develop e um commit que muda o código da stack (mais `extras`)."""
        (detecta, texto), codigo, _, ferramentas = self.CASOS[stack]
        forge = self.tmp / "forge"
        proj = self.projeto(stack, forge if forge.exists() else None)
        (proj / detecta).write_text(texto, encoding="utf-8")
        for cmd in (["git", "add", "-A"], ["git", "commit", "-q", "-m", "base"],
                    ["git", "update-ref", "refs/remotes/origin/develop", "HEAD"]):
            rodar(cmd, proj, self.env)
        for rel in (codigo, *extras):
            (proj / rel).parent.mkdir(parents=True, exist_ok=True)
            (proj / rel).write_text("a = 1\n", encoding="utf-8")
        for cmd in (["git", "add", "--", "."], ["git", "commit", "-q", "-m", "muda"]):
            rodar(cmd, proj, self.env)
        return proj, ferramentas

    def test_git_diff_que_falha_barra_sem_rodar_ferramenta(self):
        for stack in self.CASOS:
            with self.subTest(stack=stack):
                proj, ferramentas = self.mudou(stack)
                rc, saida, chamadas = self.pre_push_local(proj, ferramentas, diff_falha=True)
                self.assertEqual((rc, chamadas), (1, []), saida)
                self.assertIn("o pronto rápido reprovou", saida)

    def test_nome_com_hifen_no_inicio_chega_como_caminho(self):
        for stack in self.CASOS:
            with self.subTest(stack=stack):
                proj, ferramentas = self.mudou(stack, self.CASOS[stack][2])
                rc, saida, chamadas = self.pre_push_local(proj, ferramentas)
                self.assertEqual(rc, 0, saida)
                self.assertEqual(sorted(chamadas), sorted(self.ESPERADO_HIFEN[stack]))


if __name__ == "__main__":
    unittest.main()
