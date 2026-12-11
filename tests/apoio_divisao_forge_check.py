"""Apoio do O-MOV (E1.1581, v049): a conferência do movimento puro da divisão do `bin/forge-check`, fora de `tests/test_*.py` para o `forge-mutante` poder mutá-la.
Os testes estão em `tests/test_divisao_forge_check.py`; as regras (itens 1 a 4 do plano `docs/arquitetura/plano-dividir-forge-check.md`, seção 6) estão lá."""
import ast
import builtins
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ no caminho também no modo `tests.<módulo>`
from ambiente_git import sem_git_herdado  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
FORGE_CHECK = "forge-check"
PREFIXO = "forge_check_"

# Ordem de baixo para cima: um módulo só importa os que vêm antes dele. Fonte: plano de 29/11, seção 9 (C1 a C14, com o 12 dividido em
# volta e resto, seção 3); a releitura E1.1497 (10/12, 17 módulos, P6 `religar()`) não deixou o desenho no repositório: ver o relatório.
CAMADAS = ["forge_check_base", "forge_check_kanban", "forge_check_versao", "forge_check_decisoes", "forge_check_classe",
           "forge_check_pareceres", "forge_check_pr", "forge_check_entrega", "forge_check_status", "forge_check_brief_volta",
           "forge_check_brief", "forge_check_brief_gerar", "forge_check_transcricao", "forge_check_medidas"]

# Nomes cujo texto o PR declara que mudou, com o motivo (item 1). Vazio na base: nada foi movido nem alterado.
ALTERADOS = json.loads("""{}""")

BUILTINS = set(dir(builtins)) | {"__file__", "__name__", "__doc__", "__spec__", "__package__", "__loader__", "__builtins__",
                                 "__class__"}
FUNCOES = (ast.FunctionDef, ast.AsyncFunctionDef)
CARREGADORES = {"import_module", "__import__", "modulo_do_bin"}


def _git(raiz, *args):
    return subprocess.run(["git", "-C", str(raiz), *args], env=sem_git_herdado(GIT_CONFIG_GLOBAL="/dev/null"),
                          capture_output=True, text=True, check=True, timeout=60).stdout


def _fontes(fonte):
    """{nome do módulo: texto} dos `bin/forge-check` e `bin/forge_check_*.py` em `(raiz, rev)`."""
    raiz, rev = fonte
    saida = {}
    for caminho in _git(raiz, "ls-tree", "--name-only", rev, "bin/").split("\n"):
        nome = caminho.rsplit("/", 1)[-1]
        if nome == FORGE_CHECK or (nome.startswith(PREFIXO) and nome.endswith(".py")):
            saida[nome[:-3] if nome.endswith(".py") else nome] = _git(raiz, "show", f"{rev}:{caminho}")
    return saida


def _nomes_de_alvo(alvo):
    if isinstance(alvo, ast.Name):
        yield alvo.id
    elif isinstance(alvo, (ast.Tuple, ast.List)):
        for item in alvo.elts:
            yield from _nomes_de_alvo(item)
    elif isinstance(alvo, ast.Starred):
        yield from _nomes_de_alvo(alvo.value)


def _segmento(linhas, no):
    """O texto do nó, como `ast.get_source_segment` (que refaz o corte das linhas do arquivo inteiro a cada chamada: 1000 nós, 37 s)."""
    if no.lineno == no.end_lineno:
        return linhas[no.lineno - 1].encode()[no.col_offset:no.end_col_offset].decode()
    primeira = linhas[no.lineno - 1].encode()[no.col_offset:].decode()
    ultima = linhas[no.end_lineno - 1].encode()[:no.end_col_offset].decode()
    return "\n".join([primeira, *linhas[no.lineno:no.end_lineno - 1], ultima])


def _definicoes(arvore, texto):
    """[(nome, texto do nó)] de cada `def`, `class` e atribuição do topo, com os decoradores."""
    saida, linhas = [], texto.split("\n")
    for no in arvore.body:
        if isinstance(no, (*FUNCOES, ast.ClassDef)):
            partes = [_segmento(linhas, d) for d in no.decorator_list] + [_segmento(linhas, no)]
            saida.append((no.name, "\n".join(partes)))
        elif isinstance(no, ast.Assign):
            saida += [(n, _segmento(linhas, no)) for alvo in no.targets for n in _nomes_de_alvo(alvo)]
        elif isinstance(no, ast.AnnAssign):
            saida += [(n, _segmento(linhas, no)) for n in _nomes_de_alvo(no.target)]
    return saida


def _ligados(no):
    """(nomes ligados no escopo de `no`, nomes declarados `global`/`nonlocal`), sem entrar nos escopos de dentro."""
    ligados, declarados = set(), set()
    if isinstance(no, (*FUNCOES, ast.Lambda)):
        a = no.args
        ligados |= {x.arg for x in [*a.posonlyargs, *a.args, *a.kwonlyargs, a.vararg, a.kwarg] if x}
        pilha = list(no.body) if isinstance(no.body, list) else [no.body]
    else:
        pilha = list(no.body)
    while pilha:
        n = pilha.pop()
        if isinstance(n, (*FUNCOES, ast.ClassDef)):
            ligados.add(n.name)
            continue
        if isinstance(n, ast.Lambda):
            continue
        if isinstance(n, ast.Name) and isinstance(n.ctx, (ast.Store, ast.Del)):
            ligados.add(n.id)
        elif isinstance(n, (ast.Import, ast.ImportFrom)):
            ligados |= {(x.asname or x.name.split(".")[0]) for x in n.names if x.name != "*"}
        elif isinstance(n, ast.ExceptHandler) and n.name:
            ligados.add(n.name)
        elif isinstance(n, (ast.Global, ast.Nonlocal)):
            declarados |= set(n.names)
        elif isinstance(n, (ast.MatchAs, ast.MatchStar)) and n.name:
            ligados.add(n.name)
        elif isinstance(n, ast.MatchMapping) and n.rest:
            ligados.add(n.rest)
        pilha.extend(ast.iter_child_nodes(n))
    return ligados, declarados


def _definidos(arvore):
    """Nomes do topo do arquivo (defs, classes, atribuições, importações, mesmo dentro de `if`/`try`) e os que uma função cria por `global`."""
    nomes, _ = _ligados(arvore)
    for no in ast.walk(arvore):
        if isinstance(no, FUNCOES):
            ligados, declarados = _ligados(no)
            nomes |= ligados & declarados
    return nomes


class _Livres(ast.NodeVisitor):
    """Os nomes lidos dentro de função que não são locais dela nem de função que a envolve: [(nome, linha)]."""

    def __init__(self):
        self.pilha, self.achados = [], []

    def _funcao(self, no):
        if not isinstance(no, ast.Lambda):
            for expr in no.decorator_list:
                self.visit(expr)
        for expr in [*no.args.defaults, *[d for d in no.args.kw_defaults if d is not None]]:
            self.visit(expr)  # valem no escopo de fora
        ligados, declarados = _ligados(no)
        self.pilha.append(ligados - declarados)
        for filho in (no.body if isinstance(no.body, list) else [no.body]):
            self.visit(filho)
        self.pilha.pop()

    visit_FunctionDef = visit_AsyncFunctionDef = visit_Lambda = _funcao

    def visit_arg(self, no):  # a anotação não é lida
        return None

    def visit_AnnAssign(self, no):
        self.visit(no.target)
        if no.value is not None:
            self.visit(no.value)

    def visit_Name(self, no):
        if self.pilha and isinstance(no.ctx, ast.Load) and not any(no.id in escopo for escopo in self.pilha):
            self.achados.append((no.id, no.lineno))


def _livres(arvore):
    v = _Livres()
    v.visit(arvore)
    return v.achados


def _carregados(arvore):
    """Os módulos da família do forge-check que o arquivo importa (em qualquer ponto) ou carrega por nome: [(nome, linha)]."""
    achados = []
    for no in ast.walk(arvore):
        nomes = []
        if isinstance(no, ast.Import):
            nomes = [x.name.split(".")[0] for x in no.names]
        elif isinstance(no, ast.ImportFrom) and no.level == 0 and no.module:
            nomes = [no.module.split(".")[0]]
        elif (isinstance(no, ast.Call) and no.args and isinstance(no.args[0], ast.Constant) and isinstance(no.args[0].value, str)
              and (getattr(no.func, "id", None) or getattr(no.func, "attr", None)) in CARREGADORES):
            nomes = [no.args[0].value.removesuffix(".py")]
        for nome in nomes:
            if nome in (FORGE_CHECK, PREFIXO[:-1]):
                achados.append((FORGE_CHECK, no.lineno))
            elif nome.startswith(PREFIXO):
                achados.append((nome, no.lineno))
    return achados


def nomes_trocados_por_fora(fonte, arquivos):
    """Nomes que um consumidor troca no forge-check carregado (`fc.<nome> = ...`, `self.fc.<nome>, ... = ...`) nos `arquivos` de `(raiz, rev)`."""
    raiz, rev = fonte
    nomes = set()
    for caminho in arquivos:
        try:
            arvore = ast.parse(_git(raiz, "show", f"{rev}:{caminho}"))
        except (subprocess.CalledProcessError, SyntaxError):
            continue
        for no in ast.walk(arvore):
            alvos = no.targets if isinstance(no, ast.Assign) else [no.target] if isinstance(no, (ast.AugAssign, ast.AnnAssign)) else []
            pilha = list(alvos)
            while pilha:
                alvo = pilha.pop()
                if isinstance(alvo, (ast.Tuple, ast.List)):
                    pilha.extend(alvo.elts)
                elif isinstance(alvo, ast.Attribute):
                    dono = alvo.value
                    if (isinstance(dono, ast.Name) and dono.id == "fc") or (isinstance(dono, ast.Attribute) and dono.attr == "fc"):
                        nomes.add(alvo.attr)
    return nomes


def conferir_movimento(base, head, camadas, alterados, patches=()):
    """As falhas do movimento de `base` para `head` (cada um `(raiz, rev)`), em texto que abre com o item do contrato; lista vazia = movimento puro.
    `alterados`: {nome: motivo} dos nomes cujo texto o PR declara que mudou; `patches`: nomes trocados por consumidor (item 4)."""
    falhas = []
    antes, depois = _fontes(base), _fontes(head)
    if FORGE_CHECK not in antes:
        return ["item 1 (movido igual): a base não tem bin/forge-check"]
    if FORGE_CHECK not in depois:
        return ["item 1 (movido igual): o HEAD não tem bin/forge-check"]
    arvores = {}
    for onde, fontes in (("base", antes), ("head", depois)):
        for nome, texto in fontes.items():
            try:
                arvores[onde, nome] = ast.parse(texto)
            except SyntaxError as erro:
                falhas.append(f"item 1 (movido igual): {onde}:{nome} não compila ({erro.msg}, linha {erro.lineno})")
    if falhas:
        return falhas

    # item 1: movido igual
    for nome, motivo in alterados.items():
        if not isinstance(motivo, str) or not motivo.strip():
            falhas.append(f"item 1 (movido igual): o nome {nome} está em alterados sem motivo")
    na_base = {}
    for modulo, texto in antes.items():
        for nome, trecho in _definicoes(arvores["base", modulo], texto):
            na_base.setdefault(nome, []).append(trecho)
    no_head = {}
    for modulo, texto in depois.items():
        for nome, trecho in _definicoes(arvores["head", modulo], texto):
            no_head.setdefault(nome, []).append((modulo, trecho))
    for nome in alterados:
        if nome not in na_base:
            falhas.append(f"item 1 (movido igual): o nome {nome} está em alterados e não existe na base")
    for nome, trechos in na_base.items():
        achados = no_head.get(nome, [])
        if not achados:
            falhas.append(f"item 1 (movido igual): {nome} sumiu do HEAD")
        elif len(achados) > len(trechos):
            falhas.append(f"item 1 (movido igual): {nome} está em {len(achados)} lugares do HEAD ({', '.join(m for m, _ in achados)})")
        elif sorted(t for _, t in achados) != sorted(trechos) and nome not in alterados:
            falhas.append(f"item 1 (movido igual): {nome} mudou de texto e não está em alterados")

    # item 2: nome solto
    for modulo in depois:
        arvore = arvores["head", modulo]
        if any(isinstance(n, ast.ImportFrom) and any(x.name == "*" for x in n.names) for n in ast.walk(arvore)):
            falhas.append(f"item 2 (nome solto): {modulo} importa com * e os nomes não se conferem")
        definidos = _definidos(arvore)
        for nome, linha in _livres(arvore):
            if nome not in definidos and nome not in BUILTINS:
                falhas.append(f"item 2 (nome solto): {modulo}:{linha} lê {nome}, que não está definido, importado nem é builtin")

    # item 3: grafo (o forge-check e os módulos que já existiam na base fora de CAMADAS não entram na ordem; esses só não importam o forge-check)
    for modulo in depois:
        if modulo not in camadas and modulo not in antes:
            falhas.append(f"item 3 (grafo): {modulo} não está em CAMADAS")
            continue
        for alvo, linha in _carregados(arvores["head", modulo]):
            if alvo == FORGE_CHECK:
                falhas.append(f"item 3 (grafo): {modulo}:{linha} importa o forge-check")
            elif modulo not in camadas:
                continue
            elif alvo in camadas:
                if camadas.index(alvo) >= camadas.index(modulo):
                    falhas.append(f"item 3 (grafo): {modulo}:{linha} importa {alvo}, que não está abaixo dele (ciclo ou camada acima)")
            elif alvo not in antes:
                falhas.append(f"item 3 (grafo): {modulo}:{linha} importa {alvo}, que não está em CAMADAS")

    # item 4: superfície
    publicos = {n for n in _definidos(arvores["base", FORGE_CHECK]) if not n.startswith("_")}
    for nome in sorted(publicos - _definidos(arvores["head", FORGE_CHECK])):
        falhas.append(f"item 4 (superfície): {nome} era atributo público do forge-check da base e deixou de ser no HEAD")
    for modulo in depois:
        if modulo == FORGE_CHECK:
            continue
        for nome, linha in _livres(arvores["head", modulo]):
            if nome in patches:
                falhas.append(f"item 4 (superfície): {nome} é trocado em fc por um consumidor e {modulo}:{linha} o lê sem passar pelo "
                              "forge-check: a troca deixa de valer")
    return falhas


# ---------------------------------------------------------------------------------------------------------------------------------
# repositórios de teste: um `bin/forge-check` e módulos de brinquedo, em git temporário (AR-4: sem o git herdado)
