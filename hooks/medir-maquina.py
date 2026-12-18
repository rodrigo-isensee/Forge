#!/usr/bin/env python3
"""Forge: medir-maquina (v048 E14.1484, decisão do dono de 03/12 (a)) - o que a máquina tinha antes de cada queda do container.

PostToolUse de toda ferramenta: se o arquivo de medidas tem mais de INTERVALO_S, anota uma linha com a hora, o boot do nó,
memory.current e memory.max do cgroup e a carga. Sem processo em segundo plano (decisão do dono de 30/11): quem mede é a
própria chamada. O arquivo fica em ~/.forge-contrib (sobrevive à recriação do container) e passa de TETO_BYTES só uma vez:
fica a metade mais nova. Nunca bloqueia, nunca escreve na saída: erro algum sai de lá. Só biblioteca padrão.
Achar as quedas: `python3 medir-maquina.py --quedas [arquivo]` lista cada lacuna maior que LACUNA_S entre duas amostras com a
última medida antes dela. Lacuna é candidata: dono parado também a faz; o boot do nó mudado confirma reinício do nó."""
import fcntl
import os
import sys
import time

ARQUIVO = "~/.forge-contrib/medidas-maquina.tsv"  # `FORGE_MEDIDAS` troca (os testes)
CGROUP = "/sys/fs/cgroup"  # `FORGE_CGROUP` troca (os testes)
INTERVALO_S = 300
LACUNA_S = 600
TETO_BYTES = 131072  # cerca de 1800 amostras, seis dias a cada 5 min


def ler_texto(caminho, teto=4096):
    try:
        with open(caminho, encoding="utf-8") as f:
            return f.read(teto).strip()
    except OSError:
        return "-"


def boot():
    for linha in ler_texto("/proc/stat", 65536).splitlines():
        if linha.startswith("btime "):
            return linha.split()[1]
    return "-"


def linha(agora):
    cg = os.environ.get("FORGE_CGROUP") or CGROUP
    carga = ler_texto("/proc/loadavg").split()[:3]
    campos = [str(int(agora)), time.strftime("%Y-%m-%dT%H:%M:%S%z", time.localtime(agora)), boot(),
              ler_texto(f"{cg}/memory.current"), ler_texto(f"{cg}/memory.max"), " ".join(carga) or "-"]
    return "\t".join(c.replace("\t", " ").replace("\n", " ") for c in campos) + "\n"


def anotar(caminho, agora):
    pasta = os.path.dirname(caminho)
    os.makedirs(pasta, mode=0o700, exist_ok=True)
    # link no lugar do arquivo: O_NOFOLLOW recusa; FIFO sem leitor: O_NONBLOCK falha em vez de esperar
    fd = os.open(caminho, os.O_WRONLY | os.O_APPEND | os.O_CREAT | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600)
    with os.fdopen(fd, "a", encoding="utf-8") as f:
        try:  # chamadas paralelas: só a que pega a trava anota (I-291)
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            return
        info = os.fstat(fd)  # lida sob a trava; data no futuro (relógio voltou, touch) não para a anotação (I-293)
        if info.st_size and 0 <= agora - info.st_mtime < INTERVALO_S:
            return
        f.write(linha(agora))
        f.flush()
        if info.st_size > TETO_BYTES:
            aparar(caminho)


def aparar(caminho):
    """Fica a metade mais nova, só linhas inteiras, trocada de uma vez."""
    fd = os.open(caminho, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as f:
        f.seek(max(os.fstat(fd).st_size - TETO_BYTES // 2, 0))
        resto = f.read(TETO_BYTES).split(b"\n", 1)[-1]
    tmp = f"{caminho}.{os.getpid()}.tmp"
    novo = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    try:
        with os.fdopen(novo, "wb") as f:
            f.write(resto)
        os.replace(tmp, caminho)
    except OSError:  # escrita ou troca falhou: o .tmp não fica órfão em ~/.forge-contrib (I-293)
        os.unlink(tmp)
        raise


def quedas(caminho):
    """As linhas `queda:` (de, até, minutos e a última medida antes), uma por lacuna acima de LACUNA_S."""
    saida, antes = [], None
    try:
        linhas = ler_texto(caminho, TETO_BYTES * 2).splitlines()
    except Exception:  # noqa: BLE001
        linhas = []
    for texto in linhas:
        campos = texto.split("\t")
        if len(campos) != 6 or not campos[0].isdigit():
            continue
        if antes and int(campos[0]) - int(antes[0]) > LACUNA_S:
            saida.append(f"queda: de {antes[1]} até {campos[1]} ({(int(campos[0]) - int(antes[0])) // 60} min); antes: memória "
                         f"{antes[3]} de {antes[4]}, carga {antes[5]}" + ("; nó reiniciou" if antes[2] != campos[2] else ""))
        antes = campos
    return saida


if __name__ == "__main__":
    try:
        caminho = os.path.expanduser(os.environ.get("FORGE_MEDIDAS") or ARQUIVO)
        if sys.argv[1:2] == ["--quedas"]:
            print("\n".join(quedas(os.path.expanduser(sys.argv[2]) if len(sys.argv) > 2 else caminho)) or "queda: nenhuma")
        else:
            anotar(caminho, time.time())
    except Exception:  # noqa: BLE001 - nunca bloqueia a chamada de ferramenta
        pass
    sys.exit(0)
