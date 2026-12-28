"""Garante que nenhum teste roda `git` num repositório temporário com a manutenção automática do git ligada.

`ambiente_git.sem_manutencao` é o ponto único. Aqui: (1) ele junta as chaves em vez de sobrescrevê-las; (2) o
repositório que recebe push também fica sem manutenção (`remoto_sem_manutencao`); (3) uma leitura estática (ast) de
todos os `tests/*.py` falha se uma chamada direta a `git` (subprocess) não receber, na própria chamada, um ambiente
montado por ele; (4) os módulos de tests/ carregam também no modo dirigido (`python3 -m unittest tests.<módulo>`);
(5) todo módulo que chama ferramenta (subprocesso ou módulo carregado) carrega o `ambiente_git`, que tira do processo o
`GIT_DIR` e afins herdados: com ou sem `env=`, a chamada não os recebe (TESTE-HERDA-GIT-DO-AMBIENTE).
Origem: erros de tearDown por `maintenance.lock` só em worktree (S-9)."""
import ast
import concurrent.futures
import functools
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from ambiente_git import CONFIGURACAO, REPOSITORIO, remoto_sem_manutencao, sem_git_herdado, sem_manutencao  # noqa: E402
from apoio_carga_dirigida import carregar_um_a_um  # noqa: E402
from modelo_git import copiar_modelo  # noqa: E402

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
CHAMADAS = {"run", "Popen", "check_output", "check_call", "call"}
CHAMADORES = {"subprocess", "importlib", "runpy"}
PONTO_UNICO = "sem_manutencao"
NOMES_DE_AMBIENTE = {"env", "ambiente", "AMBIENTE", "self.env"}
METODOS_DE_PREPARO = {"setUp", "setUpClass", "__init__"}
# Exceção por chamada: o repositório da chamada é o real do Forge (`-C RAIZ` ou, sem `-C`, `cwd=RAIZ`). Hoje só leituras
# (rev-parse, diff, ls-files): não cria nem faz commit em repositório temporário, então não dispara a manutenção.
REPOSITORIO_REAL = {"RAIZ", "str(RAIZ)"}
# Exceção por arquivo, explícita: fora da leitura estática, com o motivo.
EXCECOES = {
    "catraca.py": "controle protegido (R-SEGURANCA): não se mexe nele por este pedido; lê o repositório, sem commit; grava "
                  "objetos com `merge-tree --write-tree` (pelo forge-check, no rótulo por conteúdo) e, na promoção com squash, "
                  "faz `fetch` para refs/catraca/pull/<n> com maintenance.auto=false e gc.auto=0 na própria chamada; nenhum "
                  "dos dois dispara a manutenção",
}


def _nome(chamada):
    return getattr(chamada.func, "id", getattr(chamada.func, "attr", None))


def _eh_git(chamada):
    f = chamada.func
    return (isinstance(f, ast.Attribute) and f.attr in CHAMADAS and getattr(f.value, "id", "") == "subprocess"
            and chamada.args and isinstance(chamada.args[0], ast.List) and chamada.args[0].elts
            and isinstance(chamada.args[0].elts[0], ast.Constant) and chamada.args[0].elts[0].value == "git")


def _no_repositorio_real(chamada):
    """True se o repositório da chamada é o real: `git -C RAIZ ...` ou, sem `-C`, `cwd=RAIZ`."""
    lista = chamada.args[0].elts
    if len(lista) > 2 and isinstance(lista[1], ast.Constant) and lista[1].value == "-C":
        return ast.unparse(lista[2]) in REPOSITORIO_REAL
    cwd = next((k.value for k in chamada.keywords if k.arg == "cwd"), None)
    return cwd is not None and ast.unparse(cwd) in REPOSITORIO_REAL


@functools.lru_cache(maxsize=None)
def _construtores_do_modulo(fonte, pasta, vistos):
    """Os construtores do módulo importado de texto `fonte`, lidos uma vez por texto (S-SUITE-RAPIDA): o mesmo módulo de
    apoio (`test_forge`, 6 mil linhas) é importado por dezenas de módulos, e a leitura só depende do texto, da pasta e de
    `vistos`."""
    return frozenset(_Leitura(ast.parse(fonte), pasta, vistos).construtores)


class _Leitura:
    """Resolve, para cada chamada, de onde vem o `env=`: só vale o que sai do ponto único na mesma função (atribuição
    mais próxima antes da chamada), no preparo da classe (`self.env`) ou no nível do módulo, ou de uma função do
    módulo que devolve o ponto único."""

    def __init__(self, arvore, pasta=AQUI, vistos=frozenset()):
        self.arvore = arvore
        self.pais = {filho: pai for pai in ast.walk(arvore) for filho in ast.iter_child_nodes(pai)}
        self.classes = {c.name: c for c in ast.walk(arvore) if isinstance(c, ast.ClassDef)}
        self.construtores = {PONTO_UNICO} | self._importados(pasta, vistos)
        funcoes = [f for f in ast.walk(arvore) if isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef))]
        mudou = True
        while mudou:  # função que devolve o ponto único (ou outra que o devolve) também é construtora
            mudou = False
            for f in funcoes:
                if f.name not in self.construtores and any(
                        isinstance(r, ast.Return) and r.value is not None and self.vem(r.value)
                        for r in ast.walk(f)):
                    self.construtores.add(f.name)
                    mudou = True

    def _importados(self, pasta, vistos):
        """Construtores importados de outro módulo de tests/ (`from test_forge import ambiente_limpo`): valem só se lá
        a função devolve o ponto único."""
        nomes = set()
        for imp in ast.walk(self.arvore):
            origem = pasta / f"{getattr(imp, 'module', None)}.py"
            if isinstance(imp, ast.ImportFrom) and imp.module and imp.module not in vistos and origem.is_file():
                daquele = _construtores_do_modulo(origem.read_text(encoding="utf-8"), pasta, vistos | {imp.module})
                nomes |= {a.asname or a.name for a in imp.names if a.name in daquele}
        return nomes

    def _acima(self, no, tipos):
        while no in self.pais:
            no = self.pais[no]
            if isinstance(no, tipos):
                return no
        return None

    @staticmethod
    def _ultima(escopos, texto, antes_de=None):
        atribuicoes = [a for escopo in escopos for a in escopo
                       if isinstance(a, (ast.Assign, ast.AnnAssign))
                       and any(ast.unparse(alvo) == texto for alvo in (a.targets if isinstance(a, ast.Assign) else [a.target]))
                       and (antes_de is None or a.lineno < antes_de)]
        return max(atribuicoes, key=lambda a: a.lineno, default=None)

    def _preparo(self, classe, vistas):
        """Atribuições dos métodos de preparo da classe; se não houver `self.env` ali, das classes-base do módulo."""
        if classe is None or classe.name in vistas:
            return None
        vistas.add(classe.name)
        metodos = [m for m in classe.body if isinstance(m, ast.FunctionDef) and m.name in METODOS_DE_PREPARO]
        achada = self._ultima([list(ast.walk(m)) for m in metodos], "self.env")
        if achada is not None:
            return achada
        for base in classe.bases:
            achada = self._preparo(self.classes.get(getattr(base, "id", None)), vistas)
            if achada is not None:
                return achada
        return None

    def montado(self, texto, referencia, profundidade=0):
        if texto not in NOMES_DE_AMBIENTE or profundidade > 10:
            return False
        funcao = self._acima(referencia, (ast.FunctionDef, ast.AsyncFunctionDef))
        achada = None
        if funcao is not None:
            achada = self._ultima([list(ast.walk(funcao))], texto, antes_de=referencia.lineno)
        if achada is None and texto == "self.env":
            achada = self._preparo(self._acima(referencia, ast.ClassDef), set())
        if achada is None:
            achada = self._ultima([self.arvore.body], texto)
        return achada is not None and achada.value is not None and self.vem(achada.value, profundidade + 1)

    def vem(self, expr, profundidade=0):
        """True se a expressão sai do ponto único: chamada a um construtor, `dict(x, ...)`/`{**x, ...}` com x que vem
        dele, ou um nome de ambiente montado com ele."""
        if isinstance(expr, ast.Call):
            if _nome(expr) in self.construtores:
                return True
            return _nome(expr) == "dict" and bool(expr.args) and self.vem(expr.args[0], profundidade)
        if isinstance(expr, ast.Dict):
            return any(k is None and self.vem(v, profundidade) for k, v in zip(expr.keys, expr.values))
        if isinstance(expr, (ast.Name, ast.Attribute)):
            return self.montado(ast.unparse(expr), expr, profundidade)
        return False


def problemas(fonte, nome="<modulo>", pasta=AQUI):
    """Lista de textos `arquivo:linha: problema` do código `fonte`; vazia se toda chamada usa o ponto único. `pasta`:
    onde procurar os módulos importados (para os construtores que vêm de outro módulo de tests/)."""
    leitura = _Leitura(ast.parse(fonte), pasta)
    achados = []
    for no in ast.walk(leitura.arvore):
        if not (isinstance(no, ast.Call) and _eh_git(no)) or _no_repositorio_real(no):
            continue
        env = next((k.value for k in no.keywords if k.arg == "env"), None)
        if env is None:
            achados.append(f"{nome}:{no.lineno}: git sem `env=` do ponto único (ambiente_git.sem_manutencao)")
        elif not leitura.vem(env):
            achados.append(f"{nome}:{no.lineno}: `{ast.unparse(env)}` não é montado com sem_manutencao")
    return achados


def _importa(nos):
    """Nomes dos módulos importados pelos `import` e `from ... import` de `nos`."""
    return {nome for no in nos for nome in ([a.name for a in no.names] if isinstance(no, ast.Import) else
                                            [no.module or ""] if isinstance(no, ast.ImportFrom) else [])}


@functools.lru_cache(maxsize=None)
def carrega_o_ambiente(fonte, pasta=AQUI, vistos=frozenset()):
    """True se carregar o módulo carrega o `ambiente_git`: import no nível do módulo, direto ou por outro de tests/."""
    nomes = _importa(ast.parse(fonte).body) - vistos
    origens = [pasta / f"{nome.replace('.', '/')}.py" for nome in nomes]
    return "ambiente_git" in nomes or any(
        carrega_o_ambiente(o.read_text(encoding="utf-8"), pasta, vistos | nomes) for o in origens if o.is_file())


def chama_ferramenta(fonte):
    """True se o módulo pode rodar ferramenta: importa, em qualquer nível, `subprocess`, um carregador ou um `forge_*`."""
    return any(nome.split(".")[0] in CHAMADORES or nome.startswith("forge_") for nome in _importa(ast.walk(ast.parse(fonte))))


def bare_sem_remoto(fonte, nome="<modulo>"):
    """Funções que criam repositório bare (`--bare`) sem chamar `remoto_sem_manutencao` na mesma função."""
    achados = []
    arvore = ast.parse(fonte)
    pais = {filho: pai for pai in ast.walk(arvore) for filho in ast.iter_child_nodes(pai)}
    for f in ast.walk(arvore):
        if not isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        cria = any(isinstance(n, ast.Constant) and n.value == "--bare" and isinstance(pais.get(n), (ast.Call, ast.List))
                   for n in ast.walk(f))  # argumento de uma chamada (git("init", "--bare", ...) ou ["git", ...])
        if cria and not any(isinstance(n, ast.Call) and _nome(n) == "remoto_sem_manutencao" for n in ast.walk(f)):
            achados.append(f"{nome}:{f.lineno}: `{f.name}` cria repositório bare sem remoto_sem_manutencao")
    return achados


def modulos_lidos():
    return [m for m in sorted(AQUI.glob("*.py")) if m.name not in EXCECOES]


class SemManutencao(unittest.TestCase):
    def pares(self, env):
        return {env[f"GIT_CONFIG_KEY_{i}"]: env[f"GIT_CONFIG_VALUE_{i}"] for i in range(int(env["GIT_CONFIG_COUNT"]))}

    def test_tres_chaves_desligam_a_manutencao(self):
        self.assertEqual(self.pares(sem_manutencao({})),
                         {"maintenance.auto": "false", "gc.auto": "0", "receive.autogc": "false"})

    def test_junta_as_chaves_do_chamador_sem_perder_nenhuma(self):
        env = sem_manutencao({"GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "user.name", "GIT_CONFIG_VALUE_0": "t", "X": "1"})
        self.assertEqual(self.pares(env), {"user.name": "t", **dict(CONFIGURACAO)})
        self.assertEqual(env["X"], "1")
        self.assertEqual(env["GIT_CONFIG_COUNT"], "4")

    def test_idempotente_e_nao_altera_o_original(self):
        original = {"A": "b"}
        uma = sem_manutencao(original)
        self.assertEqual(sem_manutencao(uma), uma)
        self.assertEqual(original, {"A": "b"})

    def test_usa_os_environ_por_padrao(self):
        self.assertEqual(sem_manutencao()["PATH"], os.environ["PATH"])


CAMINHO = f"""import os, subprocess, sys
sys.path.insert(0, {str(AQUI)!r})
"""
CARGA = CAMINHO + "from ambiente_git import sem_manutencao\n"
COMMIT = CARGA + """
for args in (["init", "-q", "-b", "main"], ["add", "-A"], ["commit", "-q", "-m", "x"]):
    subprocess.run(["git", *args], cwd=sys.argv[1], env=sem_manutencao(), check=True, timeout=60)
"""
# A chamada nova que esqueceu o `env=`: só a carga do `ambiente_git` a protege.
COMMIT_SEM_ENV = COMMIT.replace(", env=sem_manutencao()", "").replace('["git", *args]', '["git", "-c", "maintenance.auto=false", *args]')
# Roda o teste de `argv[1]` e imprime o `GIT_DIR` que cada ferramenta (python) chamada por ele recebeu, "-" se nenhum.
# Não carrega o `ambiente_git`: quem o carrega é o módulo do teste.
ESPIA = CAMINHO + """import unittest
real, vistos = subprocess.run, []
def espia(argv, *a, **k):
    if argv[0] == sys.executable:
        vistos.append((os.environ if k.get("env") is None else k["env"]).get("GIT_DIR", "-"))
    return real(argv, *a, **k)
subprocess.run = espia
r = unittest.TestResult()
unittest.defaultTestLoader.loadTestsFromName(sys.argv[1]).run(r)
print(*vistos)
sys.exit("".join(e for _, e in r.errors + r.failures) or r.testsRun != 1)
"""


class RepositorioHerdado(unittest.TestCase):
    """Um hook exporta `GIT_DIR` e afins para a suíte, e o teste não pode gravar no repositório deles. O herdado é lido na
    carga do módulo, então cada caso roda num processo filho; o repositório herdado é sempre uma isca temporária."""

    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.tmp = Path(pasta.name)

    def git(self, *args, cwd):
        return subprocess.run(["git", *args], cwd=cwd, env=sem_git_herdado(), check=True, capture_output=True, text=True,
                              timeout=60).stdout

    def filho(self, codigo, *args, **herdado):
        env = sem_git_herdado(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_AUTHOR_NAME="t",
                              GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t", **herdado)
        return subprocess.run([sys.executable, "-I", "-c", codigo, *map(str, args)], env=env, cwd=self.tmp,
                              capture_output=True, text=True, timeout=120)

    def retrato(self, pasta):
        return {str(p.relative_to(pasta)): p.read_bytes() if p.is_file() else None for p in pasta.rglob("*")}

    def conferir_commit(self, codigo=COMMIT, **alvos):
        """Com as variáveis de `alvos` (nome=caminho dentro da isca) herdadas, o commit cai no repositório do teste e a
        isca fica igual, byte a byte."""
        isca, repo = self.tmp / "isca", self.tmp / "repo"
        for pasta, arquivo in ((isca, "da-isca.txt"), (repo, "do-teste.txt")):
            pasta.mkdir()
            (pasta / arquivo).write_text("x\n", encoding="utf-8")
        self.git("init", "-q", "-b", "main", cwd=isca)
        antes = self.retrato(isca)
        r = self.filho(codigo, repo, **{nome: str(isca / alvo) for nome, alvo in alvos.items()})
        self.assertEqual(self.retrato(isca).keys() - antes.keys(), set(), r.stderr)
        self.assertEqual(self.retrato(isca), antes)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.git("ls-tree", "--name-only", "main", cwd=repo).split(), ["do-teste.txt"])

    def test_git_dir_herdado_termina_sem_commit_na_isca(self):
        self.conferir_commit(GIT_DIR=".git")

    def test_git_index_file_herdado_nao_grava_o_indice_da_isca(self):
        self.conferir_commit(GIT_INDEX_FILE=".git/index")

    def test_git_work_tree_herdado_nao_troca_a_arvore(self):
        self.conferir_commit(GIT_WORK_TREE=".")

    def test_git_dir_e_work_tree_herdados_juntos(self):
        self.conferir_commit(GIT_DIR=".git", GIT_WORK_TREE=".")

    def test_git_object_directory_herdado_nao_recebe_objeto(self):
        self.conferir_commit(GIT_OBJECT_DIRECTORY=".git/objects")

    def test_git_common_dir_herdado_nao_recebe_ref(self):
        self.conferir_commit(GIT_COMMON_DIR=".git")

    def test_chamada_sem_env_nao_grava_na_isca(self):
        self.assertNotIn("env=", COMMIT_SEM_ENV)
        for alvos in ({"GIT_DIR": ".git"}, {"GIT_INDEX_FILE": ".git/index"}, {"GIT_WORK_TREE": "."},
                      {"GIT_COMMON_DIR": ".git"}, {"GIT_OBJECT_DIRECTORY": ".git/objects"}):
            with self.subTest(alvos), tempfile.TemporaryDirectory() as d:
                self.tmp = Path(d)
                self.conferir_commit(COMMIT_SEM_ENV, **alvos)

    def test_ferramenta_chamada_pelo_teste_nao_recebe_o_repositorio_herdado(self):
        """TESTE-HERDA-GIT-DO-AMBIENTE (E1.3599): as quatro chamadas a ferramenta do Forge que não passavam `env=`."""
        isca = self.tmp / "isca"
        isca.mkdir()
        self.git("init", "-q", "-b", "main", cwd=isca)
        antes = self.retrato(isca)
        for teste in ("test_parecer_conteudo.ParecerDelta.test_so_o_diff_do_dominio",
                      "test_comportamento.Comportamento.test_a_sessao_limpa_nao_dispara_nenhuma_regra",
                      "test_aq1_texto.BriefSeguinte.test_o_comando_citado_pela_skill_existe",
                      "test_bancada.Bancada.test_script_direto_roda_a_simulacao"):
            with self.subTest(teste):
                r = self.filho(ESPIA, teste, GIT_DIR=str(isca / ".git"), GIT_WORK_TREE=str(isca))
                self.assertEqual((set(r.stdout.split()), r.returncode), ({"-"}, 0), r.stderr)
                self.assertEqual(self.retrato(isca), antes)

    def test_toda_variavel_de_repositorio_herdada_sai_e_a_configuracao_fica(self):
        r = self.filho(CARGA + "print(*[k for k in sem_manutencao(dict(os.environ)) if k in sys.argv])",
                       *REPOSITORIO, "GIT_CONFIG_GLOBAL", **{nome: "/nao/existe" for nome in REPOSITORIO})
        self.assertEqual((r.stdout.split(), r.returncode), (["GIT_CONFIG_GLOBAL"], 0), r.stderr)

    def test_lista_cobre_a_do_git_fora_a_configuracao(self):
        do_git = {n for n in self.git("rev-parse", "--local-env-vars", cwd=self.tmp).split()
                  if not n.startswith("GIT_CONFIG_")}
        self.assertIn("GIT_DIR", do_git)
        self.assertEqual(do_git - set(REPOSITORIO), set())
        self.assertIn("GIT_NAMESPACE", REPOSITORIO)
        self.assertEqual([n for n in REPOSITORIO if n.startswith("GIT_CONFIG_")], [])

    def test_valor_definido_pelo_teste_depois_da_carga_continua(self):
        codigo = CARGA + ("os.environ['GIT_DIR'] = 'do-teste'\n"
                          "print(sem_manutencao()['GIT_DIR'], sem_manutencao({'GIT_DIR': 'do-env'})['GIT_DIR'])")
        for caso, herdado in (("com herdado", {"GIT_DIR": "herdado"}), ("sem herdado", {})):
            with self.subTest(caso):
                r = self.filho(codigo, **herdado)
                self.assertEqual((r.stdout.split(), r.returncode), (["do-teste", "do-env"], 0), r.stderr)

    def test_valor_vazio_definido_pelo_teste_continua_se_nada_foi_herdado(self):
        r = self.filho(CARGA + "os.environ['GIT_PREFIX'] = ''\nprint('GIT_PREFIX' in sem_manutencao())")
        self.assertEqual((r.stdout.split(), r.returncode), (["True"], 0), r.stderr)


class LeituraEstatica(unittest.TestCase):
    def test_detecta_git_sem_ambiente(self):
        self.assertTrue(problemas('import subprocess\nsubprocess.run(["git", "init"], cwd=d)\n'))
        self.assertTrue(problemas('import subprocess\nsubprocess.run(["git", "init"], env=os.environ)\n'))
        self.assertTrue(problemas('import subprocess\nenv = {}\nsubprocess.run(["git", "init"], env=env)\n'))

    def test_aceita_ambiente_do_ponto_unico_e_repositorio_real(self):
        self.assertEqual(problemas('subprocess.run(["git", "init"], env=sem_manutencao({}))\n'), [])
        self.assertEqual(problemas('self.env = sem_manutencao(x)\nsubprocess.run(["git", "init"], env=self.env)\n'), [])
        self.assertEqual(problemas('subprocess.run(["git", "-C", str(RAIZ), "diff"])\n'), [])

    def test_nenhum_modulo_roda_git_sem_o_ponto_unico(self):
        modulos = sorted(AQUI.glob("test_*.py"))
        com_git = [m for m in modulos if '["git"' in m.read_text(encoding="utf-8")]
        self.assertGreaterEqual(len(com_git), 10, "a leitura deveria alcançar os módulos que rodam git")
        for modulo in modulos:
            with self.subTest(modulo=modulo.name):
                self.assertEqual(problemas(modulo.read_text(encoding="utf-8"), modulo.name), [])

    def test_todo_modulo_que_chama_ferramenta_carrega_o_ambiente(self):
        lidos = [*modulos_lidos(), *sorted((AQUI / "evals").glob("*.py"))]
        chamam = [m for m in lidos if chama_ferramenta(m.read_text(encoding="utf-8"))]
        self.assertGreaterEqual(len(chamam), 400, "a leitura deveria alcançar os módulos que chamam ferramenta")
        for modulo in chamam:
            with self.subTest(modulo=modulo.name):
                self.assertTrue(carrega_o_ambiente(modulo.read_text(encoding="utf-8")),
                                "ponha `import ambiente_git` no nível do módulo: a chamada herdaria o GIT_DIR de quem roda a suíte")

    def test_carga_do_ambiente_so_vale_no_nivel_do_modulo(self):
        for fonte in ("import subprocess\n", "from subprocess import run\n", "def f():\n    import subprocess as s\n",
                      "import importlib.util\n", "from importlib.machinery import SourceFileLoader\n", "import forge_git\n"):
            with self.subTest(fonte):
                self.assertTrue(chama_ferramenta(fonte))
                self.assertFalse(carrega_o_ambiente(fonte))
        self.assertFalse(chama_ferramenta("import json\n"))
        self.assertTrue(carrega_o_ambiente("import ambiente_git\n"))
        self.assertFalse(carrega_o_ambiente("def f():\n    import ambiente_git\n"))
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "apoio.py").write_text("from ambiente_git import sem_manutencao\n", encoding="utf-8")
            (Path(d) / "volta.py").write_text("import volta\n", encoding="utf-8")
            self.assertTrue(carrega_o_ambiente("from apoio import x\n", Path(d)))
            self.assertFalse(carrega_o_ambiente("import volta\n", Path(d)))

    def test_ambiente_por_chamada_nao_por_modulo(self):
        monta = 'def a():\n    env = sem_manutencao({})\n    subprocess.run(["git", "init"], env=env)\n'
        self.assertEqual(problemas(monta), [])
        # outra função do mesmo módulo com `env` próprio, sem `env` nenhum, ou reatribuído depois da montagem
        self.assertTrue(problemas(monta + 'def b(d):\n    env = {}\n    subprocess.run(["git", "commit"], cwd=d, env=env)\n'))
        self.assertTrue(problemas(monta + 'def b(d):\n    subprocess.run(["git", "commit"], cwd=d, env=env)\n'))
        self.assertTrue(problemas('def a():\n    env = sem_manutencao({})\n    env = {}\n'
                                  '    subprocess.run(["git", "init"], env=env)\n'))
        # derivado do montado vale; `self.env` do preparo da classe ou da classe-base do módulo vale
        self.assertEqual(problemas(monta.replace('env=env)', 'env={**env, "A": "1"})')), [])
        base = 'class Base:\n    def setUp(self):\n        self.env = sem_manutencao({})\n'
        usa = '    def test_x(self):\n        subprocess.run(["git", "init"], env=self.env)\n'
        self.assertEqual(problemas(base + 'class Filha(Base):\n' + usa), [])
        self.assertTrue(problemas(base + 'class Filha(Base):\n    def setUp(self):\n        self.env = {}\n' + usa))
        self.assertTrue(problemas('class Solta:\n' + usa))

    def test_guarda_falha_numa_copia_com_funcao_que_chama_git_sem_o_ambiente(self):
        """Cópia de um módulo real que monta `env` numa função; acrescenta outra função que chama git sem ele."""
        real = (AQUI / "test_portao_diff_proprio.py").read_text(encoding="utf-8")
        self.assertIn("env = sem_manutencao(", real)
        self.assertEqual(problemas(real), [])
        for corpo in ('    subprocess.run(["git", "commit", "-q"], cwd=d, env=env)\n',
                      '    env = {}\n    subprocess.run(["git", "commit", "-q"], cwd=d, env=env)\n'):
            copia = real + "\n\ndef outra(d):\n" + corpo
            with self.subTest(corpo=corpo):
                linha = len(copia.splitlines())
                self.assertEqual([a.split(":")[1] for a in problemas(copia)], [str(linha)])

    def test_excecao_do_repositorio_real_exige_que_ele_seja_o_repositorio_da_chamada(self):
        self.assertEqual(problemas('subprocess.run(["git", "ls-files"], cwd=RAIZ)\n'), [])
        self.assertTrue(problemas('subprocess.run(["git", "commit", "-F", str(RAIZ / "msg")], cwd=d)\n'))
        self.assertTrue(problemas('subprocess.run(["git", "-C", str(d), "commit"], cwd=RAIZ)\n'))
        self.assertTrue(problemas('subprocess.run(["git", "commit", "-C", str(RAIZ)], cwd=d)\n'))  # -C do commit

    def test_construtor_vale_por_devolver_o_ponto_unico_e_nao_pelo_nome(self):
        chama = 'subprocess.run(["git", "init"], env=ambiente_limpo())\n'
        self.assertTrue(problemas('def ambiente_limpo():\n    return {}\n' + chama))
        self.assertEqual(problemas('def ambiente_limpo():\n    return sem_manutencao({})\n' + chama), [])
        with tempfile.TemporaryDirectory() as d:
            for retorno, esperado in (("{}", False), ("sem_manutencao({})", True)):
                (Path(d) / "apoio.py").write_text(f"def ambiente_limpo():\n    return {retorno}\n", encoding="utf-8")
                with self.subTest(retorno=retorno):
                    self.assertEqual(problemas("from apoio import ambiente_limpo\n" + chama, pasta=Path(d)) == [],
                                     esperado)

    def test_modulos_de_apoio_tambem_sao_lidos(self):
        lidos = {m.name for m in modulos_lidos()}
        self.assertTrue({"ambiente_git.py", "guarda_git.py", "neutralidade.py"} <= lidos)
        for nome in sorted(lidos - {m.name for m in AQUI.glob("test_*.py")}):
            with self.subTest(modulo=nome):
                self.assertEqual(problemas((AQUI / nome).read_text(encoding="utf-8"), nome), [])
        for nome in EXCECOES:  # a exceção existe e chama git de fato; senão, sai da lista
            self.assertIn('["git"', (AQUI / nome).read_text(encoding="utf-8"), nome)
            self.assertNotIn(nome, lidos)

    def test_motivo_da_excecao_cita_o_que_o_arquivo_escreve(self):
        """CATRACA-ISENCAO-AMBIENTE: o motivo de cada exceção diz o que o fonte grava; quem faz `fetch` não "só lê"."""
        for nome, motivo in EXCECOES.items():
            fonte = (AQUI / nome).read_text(encoding="utf-8")
            with self.subTest(arquivo=nome):
                if '"fetch"' in fonte:
                    self.assertIn("fetch", motivo)
                    self.assertNotIn("só lê", motivo)
                if '"merge-tree"' in fonte or "forge-check" in fonte:  # o rótulo por conteúdo chama o `mesmo_diff` do forge-check
                    self.assertIn("merge-tree --write-tree", motivo)
        self.assertIn("fetch", EXCECOES["catraca.py"])  # a exceção existe e é a da catraca: o fetch dela é o que se descreve

    def test_todo_fetch_da_catraca_leva_a_manutencao_desligada_na_propria_chamada(self):
        """A razão da isenção: o `fetch` sem `-c` dispara `maintenance run --auto --detach`. Por chamada, e não por linha."""
        arvore = ast.parse((AQUI / "catraca.py").read_text(encoding="utf-8"))
        fetches = [c for c in ast.walk(arvore) if isinstance(c, ast.Call) and any(isinstance(a, ast.Constant) and a.value == "fetch" for a in c.args)]
        self.assertGreaterEqual(len(fetches), 1, "a leitura deveria achar o fetch da catraca")
        for chamada in fetches:
            constantes = {a.value for a in chamada.args if isinstance(a, ast.Constant)}
            with self.subTest(linha=chamada.lineno):
                self.assertLessEqual({"maintenance.auto=false", "gc.auto=0"}, constantes)

    def test_todo_repositorio_bare_recebe_a_configuracao_no_remoto(self):
        com_bare = 0
        for modulo in modulos_lidos():
            fonte = modulo.read_text(encoding="utf-8")
            com_bare += '"--bare"' in fonte
            with self.subTest(modulo=modulo.name):
                self.assertEqual(bare_sem_remoto(fonte, modulo.name), [])
        self.assertGreaterEqual(com_bare, 7, "a leitura deveria alcançar os módulos que criam repositório bare")
        self.assertTrue(bare_sem_remoto('def f():\n    git("init", "--bare", "r")\n'))


class RemotoSemManutencao(unittest.TestCase):
    """O push local roda o receive-pack sem as `GIT_CONFIG_*` do ambiente; o config do remoto é o que vale."""

    def git(self, *args, cwd):
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t",
                   GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")
        return subprocess.run(["git", *args], cwd=cwd, env=sem_manutencao(env), check=True, capture_output=True,
                              text=True, timeout=60)

    def test_config_chega_ao_receive_pack_so_pelo_remoto(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            repo = d / "repo"
            self.git("init", "-q", "-b", "main", str(repo), cwd=d)
            self.git("commit", "-q", "--allow-empty", "-m", "x", cwd=repo)
            vistos = {}
            for nome, preparar in (("sem", False), ("com", True)):
                remoto, saida = d / f"{nome}.git", d / f"{nome}.txt"
                self.git("init", "-q", "--bare", str(remoto), cwd=d)
                if preparar:
                    remoto_sem_manutencao(remoto)
                gancho = remoto / "hooks" / "post-receive"
                gancho.parent.mkdir(exist_ok=True)
                gancho.write_text("#!/bin/sh\nfor c in receive.autogc gc.auto maintenance.auto; do\n"
                                  f'  printf "%s=%s\\n" "$c" "$(git config --get "$c")" >> "{saida}"\n'
                                  f'done\nprintf "COUNT=%s\\n" "$GIT_CONFIG_COUNT" >> "{saida}"\n', encoding="utf-8")
                gancho.chmod(0o755)
                self.git("push", "-q", str(remoto), "main", cwd=repo)
                vistos[nome] = saida.read_text(encoding="utf-8").split()
            # o ambiente do push não chega ao remoto (por isso o ambiente sozinho não basta) ...
            self.assertEqual(vistos["sem"], ["receive.autogc=", "gc.auto=", "maintenance.auto=", "COUNT="])
            # ... e o config gravado por remoto_sem_manutencao chega
            self.assertEqual(vistos["com"], [f"{c}={v}" for c, v in (("receive.autogc", "false"), ("gc.auto", "0"),
                                                                      ("maintenance.auto", "false"))] + ["COUNT="])
            self.assertEqual(dict(CONFIGURACAO), {"receive.autogc": "false", "gc.auto": "0", "maintenance.auto": "false"})


class ModeloCopiado(unittest.TestCase):
    """S-SUITE-RAPIDA: o repositório-modelo (`modelo_git.copiar_modelo`) é montado uma vez por processo e cada teste
    recebe uma cópia independente: o commit numa cópia não chega ao modelo nem à outra cópia."""

    def test_monta_uma_vez_e_as_copias_sao_independentes(self):
        montagens = []

        def montar(pasta):
            montagens.append(pasta)
            env = sem_manutencao({k: v for k, v in os.environ.items() if not k.startswith("GIT_")})
            subprocess.run(["git", "init", "-q", "-b", "develop"], cwd=pasta, env=env, check=True)
            (pasta / "a.txt").write_text("a\n", encoding="utf-8")
            subprocess.run(["git", "add", "-A"], cwd=pasta, env=env, check=True)
            subprocess.run(["git", "-c", "user.email=t@example.com", "-c", "user.name=t", "commit", "-q", "-m", "base"],
                           cwd=pasta, env=env, check=True)

        chave = f"teste-{id(self)}"
        with tempfile.TemporaryDirectory() as d:
            um, dois = Path(d) / "um", Path(d) / "dois"
            modelo = copiar_modelo(chave, um, montar)
            self.assertEqual(copiar_modelo(chave, dois, montar), modelo)
            self.assertEqual(montagens, [modelo], "o modelo é montado uma vez só")
            self.assertNotIn(modelo, (um, dois))
            env = sem_manutencao({k: v for k, v in os.environ.items() if not k.startswith("GIT_")})
            (um / "b.txt").write_text("b\n", encoding="utf-8")
            subprocess.run(["git", "add", "-A"], cwd=um, env=env, check=True)
            subprocess.run(["git", "-c", "user.email=t@example.com", "-c", "user.name=t", "commit", "-q", "-m", "um"],
                           cwd=um, env=env, check=True)
            contar = lambda pasta: subprocess.run(["git", "rev-list", "--count", "HEAD"], cwd=pasta, env=env, check=True,
                                                  capture_output=True, text=True).stdout.strip()
            self.assertEqual((contar(um), contar(dois), contar(modelo)), ("2", "1", "1"))
            self.assertEqual(subprocess.run(["git", "status", "--porcelain"], cwd=dois, env=env, check=True,
                                            capture_output=True, text=True).stdout, "", "a cópia sai limpa")

    def test_threads_montam_o_modelo_uma_vez_so(self):  # a corrida da suíte inteira: fixtures de hooks num pool
        chave = f"teste-threads-{id(self)}"
        montagens = []

        def montar(pasta):
            montagens.append(pasta)
            time.sleep(0.2)  # a primeira montagem demora: as outras threads chegam no meio dela
            (pasta / "a.txt").write_text("a", encoding="utf-8")

        with tempfile.TemporaryDirectory() as d:
            with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
                modelos = list(pool.map(lambda i: copiar_modelo(chave, Path(d) / f"c{i}", montar), range(16)))
            self.assertEqual(len(montagens), 1)
            self.assertEqual(set(modelos), {montagens[0]})
            self.assertTrue(all((Path(d) / f"c{i}" / "a.txt").read_text(encoding="utf-8") == "a" for i in range(16)))

    def test_montagem_que_falha_nao_fica_guardada(self):
        chave = f"teste-falha-{id(self)}"

        def quebra(pasta):
            (pasta / "x").write_text("x", encoding="utf-8")
            raise RuntimeError("falhou de propósito")

        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(RuntimeError):
                copiar_modelo(chave, Path(d) / "um", quebra)
            modelo = copiar_modelo(chave, Path(d) / "dois", lambda pasta: (pasta / "y").write_text("y", encoding="utf-8"))
            self.assertEqual(sorted(p.name for p in (Path(d) / "dois").iterdir()), ["y"])
            self.assertEqual(sorted(p.name for p in modelo.iterdir()), ["y"])


class ModoDirigido(unittest.TestCase):
    """O `bin/forge-testes` roda `python3 -m unittest tests.<módulo>`: sem `tests/` no caminho, todo módulo carrega."""

    def test_todo_modulo_de_tests_carrega_como_tests_modulo(self):
        nomes = sorted(m.stem for m in AQUI.glob("*.py"))
        self.assertGreaterEqual(len(nomes), 15)
        r = carregar_um_a_um(RAIZ, "tests", nomes)
        self.assertEqual(r.returncode, 0, r.stderr[-2000:])

    def _pacote(self, d, arquivos):
        (Path(d) / "pac").mkdir()
        for nome, texto in arquivos.items():
            (Path(d) / "pac" / nome).write_text(texto, encoding="utf-8")
        return carregar_um_a_um(d, "pac", sorted(Path(n).stem for n in arquivos if n.startswith("m")))

    def test_modulo_que_nao_carrega_reprova(self):
        with tempfile.TemporaryDirectory() as d:
            r = self._pacote(d, {"m1.py": "", "m2.py": "raise ImportError('quebrado')\n"})
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("quebrado", r.stderr)

    def test_modulo_que_so_carrega_pelo_anterior_reprova(self):
        # m1 põe pac/ no caminho e importa `ajuda` e `this` de pac/; m2 os importa sem caminho: só carregaria pelo m1
        anterior = "import os, sys\nsys.path.insert(0, os.path.dirname(__file__))\nimport ajuda, this\n"
        for m2 in ("import ajuda\n", "from this import MARCA\n"):
            with self.subTest(m2=m2), tempfile.TemporaryDirectory() as d:
                r = self._pacote(d, {"ajuda.py": "", "this.py": "MARCA = 1\n", "m1.py": anterior, "m2.py": m2})
                self.assertNotEqual(r.returncode, 0, r.stderr)
                self.assertIn("m2", r.stderr)

    def test_pacote_de_terceiro_sob_a_biblioteca_padrao_nao_fica_entre_modulos(self):
        # m1 registra `terceiro` com origem em site-packages/dist-packages dentro da pasta da biblioteca padrão (como no
        # Python instalado em /usr/local); m2 só o importaria se a carga o tomasse por biblioteca padrão e o mantivesse
        for pasta in ("site-packages", "dist-packages"):
            anterior = ("import importlib.machinery, os, sys, sysconfig, types\n"
                        "t = types.ModuleType('terceiro')\n"
                        f"origem = os.path.join(sysconfig.get_path('stdlib'), '{pasta}', 'terceiro.py')\n"
                        "t.__spec__ = importlib.machinery.ModuleSpec('terceiro', None, origin=origem)\n"
                        "sys.modules['terceiro'] = t\n")
            with self.subTest(pasta=pasta), tempfile.TemporaryDirectory() as d:
                r = self._pacote(d, {"m1.py": anterior, "m2.py": "import terceiro\n"})
                self.assertNotEqual(r.returncode, 0, r.stderr)
                self.assertIn("terceiro", r.stderr)


if __name__ == "__main__":
    unittest.main()
