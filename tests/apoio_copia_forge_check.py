"""A cópia do `bin/forge-check` com os módulos dele, num lugar só (DIVIDIR-FORGE-CHECK-EM-MODULOS, passo B; v052 E900.953), e a
busca de quem o copia à mão. Não é módulo de teste. Quem copia só o script quebra no dia em que ele ganha um módulo; os outros
`bin/forge_*.py` seguem a cargo do teste."""
import ast
import shutil
from pathlib import Path

BIN = Path(__file__).resolve().parent.parent / "bin"
COPIAM = {"copy", "copy2", "copyfile"}
GRAVAM = {"write_bytes", "write_text"}


def copiar_forge_check(destino, origem=BIN):
    """Copia o `forge-check`, o `forge_git.py` (toda leitura da pasta de trabalho o usa, v052 E900.1058) e todo `forge_check_*.py`
    de `origem` para a pasta `destino`, que já existe."""
    for arquivo in (origem / "forge-check", origem / "forge_git.py", *sorted(origem.glob("forge_check_*.py"))):
        shutil.copy(arquivo, Path(destino) / arquivo.name)


def cita_o_script(no, lacos):
    """O `forge-check` na expressão: o nome do arquivo, uma constante `FORGE_CHECK*` ou a variável de um laço que o lista."""
    for n in ast.walk(no):
        nome = getattr(n, "id", getattr(n, "attr", ""))
        if nome in lacos or nome.startswith("FORGE_CHECK"):
            return True
        if isinstance(n, ast.Constant) and isinstance(n.value, str) and n.value.rsplit("/", 1)[-1] == "forge-check":
            return True
    return False


def le_arquivo(no):
    return any(getattr(n, "attr", "") in ("read_bytes", "read_text") for n in ast.walk(no))


def copias_avulsas(fonte):
    """As funções de `fonte` que copiam o `forge-check` à mão: `shutil.copy*` ou `write_*` do que foi lido dele. Não vê o conteúdo
    nem o nome que chega por variável ou parâmetro (o `rodar_copia` do test_medidas_m14b)."""
    achadas = []

    def visitar(no, funcao, lacos):
        if isinstance(no, ast.FunctionDef):
            funcao = no.name
        elif isinstance(no, ast.For) and isinstance(no.target, ast.Name) and cita_o_script(no.iter, lacos):
            lacos = lacos | {no.target.id}
        elif isinstance(no, ast.Call) and no.args:
            chamada = getattr(no.func, "attr", getattr(no.func, "id", ""))
            if (chamada in COPIAM or chamada in GRAVAM and le_arquivo(no.args[0])) and cita_o_script(no.args[0], lacos):
                achadas.append(funcao)
        for filho in ast.iter_child_nodes(no):
            visitar(filho, funcao, lacos)

    visitar(ast.parse(fonte), "<módulo>", frozenset())
    return achadas
