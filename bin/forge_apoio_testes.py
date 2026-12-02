"""Forge: o que `bin/forge-testes` e `bin/forge-mutante` têm em comum: a linha de contexto do log (MAQ-A7), com as outras
pesadas vivas (FILA-31 F1), e o git da cópia em $TMPDIR (FILA-31 F2). Só biblioteca padrão; importado pelos dois pelo
caminho da própria pasta."""
import os
import re
import subprocess
import sys
from pathlib import Path

# MAQ-A7: a linha do log ganha a entrada (FORGE_ENTRADA validada), o load, os núcleos e as outras pesadas vivas.
ENTRADA, PESADA = re.compile(r"[a-z-]{1,20}"), re.compile(r"suite-paralela\.py|unittest discover|forge-testes|forge-mutante")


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


def esperar_a_vez(raiz, teto=None):
    """O7-SEMAFORO-PESADO (E14.1425): a rodada pesada de agente ou de portão (forge-testes dirigido, forge-mutante) pede a
    vez ao semáforo do hook pesado (carga e memória; espera e nunca falha), como o envio (.githooks/pre-push). O hook roda
    como filho e a vez fica com este processo, que a segura até sair. Não pede: sob o envio (FORGE_ENTRADA=push: o pre-push
    já tem a vez), sem hooks/pesado.py regular ou com a pasta da máquina não gravável (sandbox do Bash, ADR 0009). Passou de
    FORGE_SEMAFORO_ESPERA_S (padrão 300 s), o filho é encerrado e a rodada segue."""
    import json
    import time
    hook = Path(raiz) / "hooks" / "pesado.py"
    maq = Path(os.environ.get("FORGE_MAQUINA") or Path.home() / ".forge" / "maquina")
    if os.environ.get("FORGE_ENTRADA") == "push" or hook.is_symlink() or not hook.is_file():
        return
    try:
        maq.mkdir(mode=0o700, parents=True, exist_ok=True)
        if not os.access(maq, os.W_OK):
            return
        teto = float(os.environ.get("FORGE_SEMAFORO_ESPERA_S", 300)) if teto is None else teto
    except (OSError, ValueError):
        return
    evento = json.dumps({"tool_name": "Bash", "hook_event_name": "PreToolUse", "tool_use_id": f"rodada-{os.getpid()}",
                         "tool_input": {"command": ".githooks/pre-push --suite"}, "cwd": str(raiz)})
    try:
        filho = subprocess.Popen([sys.executable, "-s", "-E", str(hook)], stdin=subprocess.PIPE, stdout=subprocess.DEVNULL,
                                 stderr=sys.stderr, text=True)
        filho.stdin.write(evento)
        filho.stdin.close()
        fim = time.monotonic() + teto
        while filho.poll() is None and time.monotonic() < fim:
            time.sleep(0.2)
        if filho.poll() is None:
            print("semáforo da máquina passou do teto; encerrado, a rodada segue sem a vez.", file=sys.stderr)
            filho.terminate()
        filho.wait()
    except OSError:
        return
