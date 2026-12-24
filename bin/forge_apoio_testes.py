"""Forge: o que `bin/forge-testes` e `bin/forge-mutante` têm em comum: a linha de contexto do log (MAQ-A7), com as outras
pesadas vivas (FILA-31 F1), o git da cópia em $TMPDIR (FILA-31 F2) e a leitura protegida do repositório (v049 E1.3700). Só
biblioteca padrão; importado pelos dois pelo caminho da própria pasta."""
import functools
import importlib.machinery
import importlib.util
import os
import re
import subprocess
import sys
import time
from pathlib import Path

# MAQ-A7: a linha do log ganha a entrada (FORGE_ENTRADA validada), o load, os núcleos e as outras pesadas vivas.
ENTRADA, PESADA = re.compile(r"[a-z-]{1,20}"), re.compile(r"suite-paralela\.py|unittest discover|forge-testes|forge-mutante")


def _raiz_do_cgroup(raiz):
    return Path(raiz or os.environ.get("FORGE_CGROUP") or "/sys/fs/cgroup")


def _ler(raiz, nome):
    """Um arquivo do cgroup; sem arquivo ou ilegível, vazio (o chamador o trata como malformado)."""
    try:
        return (raiz / nome).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return ""


def _pares(texto):
    """As linhas "<chave> <valor>" de memory.stat e cpu.stat; as de outro formato ficam de fora."""
    return dict(l.split() for l in texto.splitlines() if len(l.split()) == 2)


def _cota_em_cpus(texto):
    """A cota de cpu.max ("<cota> <período>") em CPUs, fracionária; None sem limite ("max"), malformada, não positiva ou
    fora da faixa do float."""
    try:
        cota, periodo = (int(c) for c in texto.split()[:2])
    except ValueError:
        return None  # cpu.max sem limite ("max"), vazio ou malformado
    if cota <= 0 or periodo <= 0:  # E1.838: período 0 dividia por zero; -1 é "sem limite" no v1; o chamador cai no nó
        return None  # cota ou período não positivo
    try:
        razao = cota / periodo
    except ArithmeticError:
        return None  # E1.1864 (S2): cota fora da faixa do kernel não cabe em float
    return razao if razao != 0 else None  # E1.1864 (S1): período enorme arredonda a 0.0; o sinal já foi barrado acima


def limites_do_cgroup(raiz=None):
    """E14.1478: o limite do container (cgroup v2; FORGE_CGROUP aponta outra raiz nos testes): (GB de memória livre dentro do
    limite: memory.max menos anon, shmem e kernel sem o slab recuperável de memory.stat, E1.592; GB do limite; CPUs de cpu.max).
    Cada campo é None sem limite ("max"), sem arquivo ou malformado (cpu.max com cota ou período não positivo); o chamador
    cai no nó."""
    raiz = _raiz_do_cgroup(raiz)
    livre = teto = None
    try:
        teto = int(_ler(raiz, "memory.max").split()[0]) / 1024 ** 3
        stat = _pares(_ler(raiz, "memory.stat"))
        try:  # E1.592: ocupado é anon + shmem (sem swap não sai) + kernel menos o slab recuperável; o cache de arquivo o kernel libera
            anon, shmem, kernel, slab = (int(stat[c]) for c in ("anon", "shmem", "kernel", "slab_reclaimable"))
            if min(anon, shmem, slab) < 0 or slab > kernel:  # campo forjado (negativo, ou slab além do kernel) não dá folga
                raise ValueError(stat)
            usado = anon + shmem + kernel - slab
        except (KeyError, ValueError):  # sem os quatro legíveis, a conta antiga: nunca mais folga sem dado
            usado = int(_ler(raiz, "memory.current").split()[0]) - int(stat.get("inactive_file", "0"))
        livre = max(0.0, teto - usado / 1024 ** 3)
    except (ValueError, IndexError):
        livre = teto = None
    cota = _cota_em_cpus(_ler(raiz, "cpu.max"))
    return livre, teto, None if cota is None else max(1, round(cota))


# v049 E1.1797 (PR A1 de docs/arquitetura/mutante-carga-e-vez.md): constante, não variável de ambiente, para não ser forjável (S4).
JANELA_DA_COTA_S = 3


def _usage_usec(raiz):
    """O usage_usec de cpu.stat; sem arquivo, sem a linha, malformado ou negativo dá None (S3)."""
    try:
        valor = int(_pares(_ler(raiz, "cpu.stat"))["usage_usec"])
    except (KeyError, ValueError):
        return None  # S3: cpu.stat sem medida
    return valor if valor >= 0 else None


def uso_da_cota_de_cpu(raiz=None, janela_s=JANELA_DA_COTA_S, dormir=time.sleep, relogio=time.monotonic, afinidade=None):
    """v049 E1.1797: fração da cota de CPU do cgroup v2 usada numa janela (FORGE_CGROUP aponta outra raiz): Δusage_usec sobre
    Δt × min(cota/período, núcleos de afinidade) (X10), com a cota fracionária. Sem medida possível, None e nunca 0 (falha
    fechada): cpu.max "max", malformado ou não positivo (S2), usage_usec ausente, negativo ou que volta (S3), Δt ≤ 0 (S4),
    conta fora da faixa do float (E1.1864). Ainda sem uso: ligá-la ao teto_sem_vez é o PR A2."""
    raiz = _raiz_do_cgroup(raiz)
    cota = _cota_em_cpus(_ler(raiz, "cpu.max"))
    if cota is None:
        return None  # S2: sem cota numérica positiva
    cpus = min(cota, afinidade or len(os.sched_getaffinity(0)))  # afinidade: Linux, como o cgroup v2
    u0, t0 = _usage_usec(raiz), relogio()
    dormir(janela_s)
    u1, t1 = _usage_usec(raiz), relogio()
    if None in (u0, u1) or u1 < u0 or t1 <= t0:
        return None  # S3 e S4: contador sem medida ou que volta, relógio parado ou voltando
    try:
        return (u1 - u0) / ((t1 - t0) * 1_000_000 * cpus)
    except OverflowError:
        return None  # E1.1864 (S3): contador fora da faixa do kernel não cabe em float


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


LIMITE_DO_GIT_S = 60  # os 5 s do `git()` do forge-check são os de um hook
# A troca de commit do submódulo segue à vista; o conteúdo dele não é lido, e `_avisar_submodulos` diz quais ficaram de fora.
SEM_ABRIR_SUBMODULO = {"status": ("--ignore-submodules=dirty",), "diff": ("--ignore-submodules=dirty", "--submodule=short")}


@functools.cache
def _forge_check():
    """O bin/forge-check vizinho como módulo próprio daqui (o limite de tempo trocado não alcança outro), para usar o `git()` dele.
    Link é recusado, como a guarda `afetados` do pre-push faz com os outros módulos do forge-testes (E1.3080)."""
    caminho = Path(__file__).resolve().parent / "forge-check"
    if caminho.is_symlink():
        raise OSError(f"{caminho} é link")
    carregador = importlib.machinery.SourceFileLoader("forge_check_apoio", str(caminho))
    modulo = importlib.util.module_from_spec(importlib.util.spec_from_loader(carregador.name, carregador))
    carregador.exec_module(modulo)
    modulo.GIT_TIMEOUT_S = LIMITE_DO_GIT_S
    return modulo


@functools.cache
def _avisar_submodulos(raiz):
    """Uma vez por processo: no stderr, os submódulos de pasta não vazia, que o `SEM_ABRIR_SUBMODULO` não abre."""
    codigo, indice = _forge_check().git(raiz, "ls-files", "-s", "-z", "--", ":/", bruto=True)
    nomes = [os.fsdecode(item.partition(b"\t")[2]) for item in indice.split(b"\0") if item.startswith(b"160000 ")]
    pastas = [(nome, os.path.join(raiz, nome)) for nome in nomes]
    fechados = [nome for nome, p in pastas if next(os.walk(p), None) != (p, [], [])]  # a ilegível conta
    if codigo or fechados:
        quais = ", ".join(map(ascii, fechados[:5])) or "o git não leu o índice"
        print(f"aviso: submódulo não conferido ({quais}): a mudança dentro dele não é vista.", file=sys.stderr)


def git_lido(*args, raiz="."):
    """v049 E1.3700: (código, stdout em bytes) do git em `raiz` pelo `git()` do forge-check, que não roda programa definido na
    cópia lida. Git que não roda, que passa do limite ou forge-check ausente: RuntimeError, nunca o git sem proteção. A config é
    relida a cada chamada: pode ter mudado no meio da rodada."""
    i = next((i for i, a in enumerate(args) if not a.startswith("-")), 0)  # o subcomando, depois das opções globais
    extras = SEM_ABRIR_SUBMODULO.get(args[i], ())
    try:
        if extras:
            _avisar_submodulos(os.path.abspath(raiz))
        _forge_check().GIT_FILTROS_LIDOS.clear()
        return _forge_check().git(str(raiz), *args[:i + 1], *extras, *args[i + 1:], bruto=True)
    except (OSError, subprocess.SubprocessError) as erro:
        raise RuntimeError(f"git {args[i]}: não rodou ({type(erro).__name__})") from None


def resolver(ref):
    """Sha do commit de `ref`, ou None. `--end-of-options`: uma REF começada por `-` nunca vira opção do git."""
    codigo, sha = git_lido("rev-parse", "--verify", "--quiet", "--end-of-options", f"{ref}^{{commit}}")
    return sha.decode().strip() if codigo == 0 else None


def montar_copia(ambiente, raiz, destino, sha):
    git_da_copia(ambiente, "clone", "--quiet", "--shared", "--no-checkout", "--", str(raiz), str(destino))
    git_da_copia(ambiente, "checkout", "--quiet", "--detach", sha, cwd=destino)
