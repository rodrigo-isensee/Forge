"""Repositórios-modelo da suíte (S-SUITE-RAPIDA). Não é módulo de teste.

Muitos testes montam, no setUp, o mesmo repositório de partida (`git init`, `git config`, arquivos e o commit base): cinco
a dez processos do git por teste, repetidos centenas de vezes. Aqui o repositório de partida é montado uma vez por
processo da suíte, numa pasta temporária própria, e cada teste recebe uma cópia (`shutil.copytree`, sem subprocesso). A
cópia é o mesmo repositório: os mesmos objetos, refs, configuração e arquivos; o índice copiado tem outro inode, e o git
relê o conteúdo dos arquivos na primeira leitura, como num clone. O modelo nunca é entregue ao teste: só a cópia.
"""
import atexit
import itertools
import os
import shutil
import tempfile
import threading
from pathlib import Path

_MODELOS = {}
_PASTA = []
_TRAVA = threading.Lock()  # as fixtures de hooks montam em threads (pool): a primeira montagem de cada modelo é uma só
_NUMERO = itertools.count()
RAIZ = Path(__file__).resolve().parent.parent


def pasta_temporaria_base(raiz=RAIZ, candidatas=None):
    """Base dos temporários dos testes: a primeira candidata gravável fora da cópia `raiz` (padrão: o TMPDIR, /tmp e
    /var/tmp) e, por último, a pasta acima da cópia. No sandbox o TMPDIR pode ser a raiz da cópia, e o `mkdtemp` sem
    `dir` deixava lá as pastas que um processo morto não limpa (TESTE-TEMPORARIOS-NA-RAIZ-DA-COPIA)."""
    raiz = Path(raiz).resolve()
    for candidata in (*(candidatas or (tempfile.gettempdir(), "/tmp", "/var/tmp")), raiz.parent):
        pasta = Path(candidata).resolve()
        if pasta != raiz and raiz not in pasta.parents and os.access(pasta, os.W_OK):
            return str(pasta)
    raise RuntimeError(f"nenhuma pasta temporária gravável fora da cópia {raiz}")


def desviar_temporarios_da_copia(raiz=RAIZ):
    """Com o TMPDIR dentro da cópia, aponta o `tempfile` do processo (e o TMPDIR dos filhos) para a base fora dela e
    devolve a base; fora da cópia, não muda nada e devolve None. Roda na carga deste módulo: as ~300 chamadas de
    `mkdtemp` e `TemporaryDirectory` sem `dir` dos testes passam a nascer fora da cópia sem trocá-las uma a uma
    (TESTE-TEMPORARIOS-NA-RAIZ-DA-COPIA, passo 2). Não vai em `tests/__init__.py`: o `discover -s tests` não o carrega."""
    raiz = Path(raiz).resolve()
    atual = Path(tempfile.gettempdir()).resolve()
    if atual != raiz and raiz not in atual.parents:
        return None
    base = pasta_temporaria_base(raiz)
    tempfile.tempdir = base
    os.environ["TMPDIR"] = base
    return base


desviar_temporarios_da_copia()


def pasta_temporaria(prefixo):
    """`tempfile.mkdtemp` com o prefixo dado, sempre fora da cópia (ver `pasta_temporaria_base`)."""
    return Path(tempfile.mkdtemp(prefix=prefixo, dir=pasta_temporaria_base()))


def _pasta_dos_modelos():
    if not _PASTA:
        pasta = pasta_temporaria("forge-modelos-")
        atexit.register(shutil.rmtree, pasta, True)
        _PASTA.append(pasta)
    return _PASTA[0]


def copiar_modelo(chave, destino, montar):
    """Copia o modelo `chave` para `destino` (pasta inexistente ou vazia) e devolve a pasta do modelo (para quem precisa
    trocar, na cópia, um caminho absoluto que o git gravou). Na primeira vez no processo, `montar(pasta)` monta o modelo
    numa pasta nova; se `montar` falha, o modelo não fica guardado e a falha sobe para o teste."""
    with _TRAVA:
        if chave not in _MODELOS:
            pasta = _pasta_dos_modelos() / f"modelo-{next(_NUMERO)}"
            pasta.mkdir()
            try:
                montar(pasta)
            except BaseException:
                shutil.rmtree(pasta, ignore_errors=True)
                raise
            _MODELOS[chave] = pasta
        modelo = _MODELOS[chave]
    shutil.copytree(modelo, destino, symlinks=True, dirs_exist_ok=True)  # o modelo pronto só é lido: cópias em paralelo
    return modelo
