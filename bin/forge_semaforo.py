"""o pedido da vez ao semáforo de carga e memória e o contrato de saída do `hooks/pesado.py --rodada` (E1.3011).

Fonte única do pedido da vez (SEMAFORO-UNICO-PARA-QUALQUER-SUITE, PR-1 de docs/kanban/desenho-semaforo-unico.md).

Só biblioteca padrão. Os clientes carregam este arquivo pelo caminho (`importlib.util.spec_from_file_location` com a pasta
do próprio script), o que funciona sob `python -I`. A função pede a vez e devolve o resultado tipado, sem imprimir nem
decidir a política: cada ferramenta decide o que faz sem a vez (o `forge-mutante` mede a máquina, E1.358)."""
import os
import subprocess
import sys
from collections import namedtuple
from pathlib import Path

# Contrato do `--rodada` (quem escreve a saída e quem a lê usam a mesma constante). O 3 já existe no hook; o 4 entra no
# PR-2 do desenho. O 2 (recusa da FILA-DE-VERDADE) não ocorre no `--rodada`.
SAIDA_VEZ = 0
SAIDA_SANDBOX = 3
SAIDA_SEM_VEZ = 4

ESPERA_PADRAO_S = 300
CAUSA_PRAZO = "passou do prazo ou falhou"  # o forge-testes só avisa nesta causa (E1.3080)

Vez = namedtuple("Vez", "estado causa")
Vez.__doc__ = """`estado` em "pega", "dispensada" ou "sem_vez"; `causa`, texto curto para a mensagem, vazio sem "sem_vez"."""


def esperar_a_vez(plugin, pasta):
    """O7-SEMAFORO-PESADO (E14.1425): pede a vez antes da rodada pesada; a vez fica com o processo que chama (o pai direto
    do hook, por isso sem processo no meio). O hook vem sempre de `plugin`, nunca de `pasta` (E1.1457); roda com o cwd em
    `pasta`, o repositório da rodada: a vez fica no registro do projeto, não no do plugin (E1.1490). `-s -E` e não `-I`:
    o hook importa `_comum` e `_maquina` da pasta dele.
    "dispensada": sob o envio (FORGE_ENTRADA=push, o pre-push já tem a vez), hook ausente ou link simbólico.
    "pega": o hook saiu SAIDA_VEZ. "sem_vez": outro rc, passou de FORGE_SEMAFORO_ESPERA_S (300 s) ou erro ao chamar."""
    hook = Path(plugin) / "hooks" / "pesado.py"
    if os.environ.get("FORGE_ENTRADA") == "push" or hook.is_symlink() or not hook.is_file():
        return Vez("dispensada", "")
    try:
        r = subprocess.run([sys.executable, "-s", "-E", str(hook), "--rodada"], cwd=pasta, stdin=subprocess.DEVNULL,
                           stdout=subprocess.DEVNULL,
                           timeout=float(os.environ.get("FORGE_SEMAFORO_ESPERA_S", ESPERA_PADRAO_S)))
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return Vez("sem_vez", CAUSA_PRAZO)
    return Vez("pega", "") if r.returncode == SAIDA_VEZ else Vez("sem_vez", f"saiu {r.returncode}")
