"""Carga dirigida dos módulos de um pacote (`python3 -m unittest tests.<módulo>`), um a um e do zero.

Usado por `tests/test_ambiente_git.py` (ModoDirigido); fora de `test_*.py` para os mutantes declarados alcançarem a
conferência (TIMEOUT-FIXO-TODO-MODULO-CARREGA)."""
import os
import subprocess
import sys

# Carrega cada módulo do zero: caminho restaurado e todo módulo novo descartado, salvo os da biblioteca padrão (origem
# embutida, congelada ou na pasta dela, fora de site-packages/dist-packages, que são de terceiros), que não dependem de
# tests/ e custavam ~90% do tempo ao serem recarregados a cada módulo (TIMEOUT-FIXO-TODO-MODULO-CARREGA: 50 s com load1
# 9; 120 s estourados sob carga).
# O prazo é de cada módulo, rearmado antes da carga dele: a soma cresce com a carga da máquina e o número de módulos e não
# reprova; o módulo que trava, sim, com a pilha de onde parou no stderr (VERMELHO-ESTOURA-120S-SEM-BYTECODE).
PRAZO_DO_MODULO_S = 120
CARREGA_UM_A_UM = ("import faulthandler, importlib, os, sys, sysconfig\n"
                   "pacote, prazo = sys.argv[1], float(sys.argv.pop(2))\n"
                   "caminho, modulos = list(sys.path), set(sys.modules)\n"
                   "assert not any(p.rstrip('/').endswith('tests') for p in caminho), caminho\n"
                   "biblioteca = tuple({os.path.realpath(sysconfig.get_path(k)) + os.sep\n"
                   "                    for k in ('stdlib', 'platstdlib')})\n"
                   "def da_biblioteca(modulo):\n"
                   "    origem = getattr(getattr(modulo, '__spec__', None), 'origin', None) or ''\n"
                   "    real = os.path.realpath(origem)\n"
                   "    de_terceiro = '/site-packages/' in real or '/dist-packages/' in real\n"
                   "    return origem in ('built-in', 'frozen') or (real.startswith(biblioteca) and not de_terceiro)\n"
                   "herdado = os.environ.get('GIT_DIR')\n"
                   "for n in sys.argv[2:]:\n"
                   "    if herdado:\n"
                   "        os.environ['GIT_DIR'] = herdado\n"
                   "    faulthandler.dump_traceback_later(prazo, exit=True)\n"
                   "    importlib.import_module(pacote + '.' + n)\n"
                   "    assert 'GIT_DIR' not in os.environ, n + ' carregado com o GIT_DIR herdado'\n"
                   "    sys.path[:] = caminho\n"
                   "    for m in set(sys.modules) - modulos:\n"
                   "        if not da_biblioteca(sys.modules[m]):\n"
                   "            del sys.modules[m]\n")


def carregar_um_a_um(raiz, pacote, nomes, prazo=PRAZO_DO_MODULO_S, **herdado):
    """Com `GIT_DIR` em `herdado`, cada módulo é carregado como se um hook o exportasse, e o que não o tira reprova. O módulo
    que passa de `prazo` segundos reprova; o `timeout` de fora é a soma dos prazos, para o filho de um módulo que segura a saída."""
    env = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"} | herdado
    return subprocess.run([sys.executable, "-c", CARREGA_UM_A_UM, pacote, str(prazo), *nomes], cwd=raiz, env=env,
                          capture_output=True, text=True, timeout=prazo * (len(nomes) + 1))
