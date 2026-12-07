"""Forge: o que `bin/forge-testes` e `bin/forge-mutante` têm em comum: a linha de contexto do log (MAQ-A7), com as outras
pesadas vivas (FILA-31 F1), e o git da cópia em $TMPDIR (FILA-31 F2). Só biblioteca padrão; importado pelos dois pelo
caminho da própria pasta."""
import os
import re
import subprocess
from pathlib import Path

# MAQ-A7: a linha do log ganha a entrada (FORGE_ENTRADA validada), o load, os núcleos e as outras pesadas vivas.
ENTRADA, PESADA = re.compile(r"[a-z-]{1,20}"), re.compile(r"suite-paralela\.py|unittest discover|forge-testes|forge-mutante")


def limites_do_cgroup(raiz=None):
    """E14.1478: o limite do container (cgroup v2; FORGE_CGROUP aponta outra raiz nos testes): (GB de memória livre dentro do
    limite: memory.max menos anon, shmem e kernel sem o slab recuperável de memory.stat, E1.592; GB do limite; CPUs de cpu.max).
    Cada campo é None sem limite ("max"), sem arquivo ou malformado (cpu.max com cota ou período não positivo); o chamador
    cai no nó."""
    raiz = Path(raiz or os.environ.get("FORGE_CGROUP") or "/sys/fs/cgroup")

    def ler(nome):
        try:
            return (raiz / nome).read_text(encoding="utf-8")
        except OSError:
            return ""
    livre = teto = cpus = None
    try:
        teto = int(ler("memory.max").split()[0]) / 1024 ** 3
        stat = dict(l.split() for l in ler("memory.stat").splitlines() if len(l.split()) == 2)
        try:  # E1.592: ocupado é anon + shmem (sem swap não sai) + kernel menos o slab recuperável; o cache de arquivo o kernel libera
            anon, shmem, kernel, slab = (int(stat[c]) for c in ("anon", "shmem", "kernel", "slab_reclaimable"))
            if min(anon, shmem, slab) < 0 or slab > kernel:  # campo forjado (negativo, ou slab além do kernel) não dá folga
                raise ValueError(stat)
            usado = anon + shmem + kernel - slab
        except (KeyError, ValueError):  # sem os quatro legíveis, a conta antiga: nunca mais folga sem dado
            usado = int(ler("memory.current").split()[0]) - int(stat.get("inactive_file", "0"))
        livre = max(0.0, teto - usado / 1024 ** 3)
    except (ValueError, IndexError):
        livre = teto = None
    try:
        cota, periodo = (int(c) for c in ler("cpu.max").split()[:2])
        if cota <= 0 or periodo <= 0:  # E1.838: período 0 dividia por zero; -1 é "sem limite" no v1; o chamador cai no nó
            raise ValueError((cota, periodo))
        cpus = max(1, round(cota / periodo))
    except (ValueError, IndexError):
        pass
    return livre, teto, cpus


def outras(proc=Path("/proc"), eu=None):
    """Pesadas vivas fora desta e dos ancestrais dela; erro de leitura do /proc dá "?"; a linha lida nunca se guarda."""
    try:
        fora, pid = set(), eu or os.getpid()
        while pid > 1 and pid not in fora:
            fora.add(pid)
            pid = int((proc / str(pid) / "stat").read_text().rsplit(")", 1)[1].split()[1])
        pids = [p for p in os.listdir(proc) if p.isdigit() and int(p) not in fora]
    except (OSError, ValueError, IndexError):
        return "?"
    n = 0
    for p in pids:
        try:  # o processo que termina no meio da leitura não derruba a contagem
            n += bool(PESADA.search((proc / p / "cmdline").read_bytes().replace(b"\0", b" ").decode(errors="replace")))
        except OSError:
            continue
    return n


def contexto():
    entrada = os.environ.get("FORGE_ENTRADA", "autor")
    try:
        load1 = f"{os.getloadavg()[0]:.2f}"
    except OSError:
        load1 = "?"
    return f" entrada={entrada if ENTRADA.fullmatch(entrada) else '?'} load1={load1} nproc={os.cpu_count()} outras={outras()}"



# FILA-31 F2: o git da cópia. O ambiente vem de quem chama (`functools.partial`), porque é guarda de isolamento e difere
# por script: o do `forge-mutante` também tira o `PYTHONPYCACHEPREFIX` herdado.
def git_da_copia(ambiente, *args, cwd=None):
    r = subprocess.run(["git", "-c", "core.hooksPath=/dev/null", *args], cwd=cwd, env=ambiente(),
                       capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"git {' '.join(args)}: {r.stderr.strip()}")
    return r.stdout


def resolver(ref):
    """Sha do commit de `ref`, ou None. `--end-of-options`: uma REF começada por `-` nunca vira opção do git."""
    r = subprocess.run(["git", "rev-parse", "--verify", "--quiet", "--end-of-options", f"{ref}^{{commit}}"],
                       capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 and r.stdout.strip() else None


def montar_copia(ambiente, raiz, destino, sha):
    git_da_copia(ambiente, "clone", "--quiet", "--shared", "--no-checkout", "--", str(raiz), str(destino))
    git_da_copia(ambiente, "checkout", "--quiet", "--detach", sha, cwd=destino)
