#!/usr/bin/env python3
"""Forge: salvar (D6-SESSAO-NAO-PERDE, parte a; v0481 E11.2) - ao parar, o trabalho em andamento do agente vira commit na cópia.

SubagentStop: o prompt do agente (primeiro registro `user` do `agent_transcript_path`) cita um só brief de escrita
(`de_escrita` e `ler_brief` do `agentes`). Dele saem a `Branch:`, o escopo (`- arquivos:`: caminho exato ou pasta com `/`) e
a cópia citada (em `~/.forge-contrib/wt/` no Forge, `<projeto>/.forge/wt/` no projeto), que precisa estar nessa branch. A
mudança fora de commit dentro do escopo vira um commit WIP só dela (`--only`), só na cópia local, nunca em branch de integração:
sem envio nem rede (ADR 0003 item 2); o envio, com o pre-push, fica com o fechamento. Não age com conflito ou operação do git em
andamento, nem com cópia ou brief ambíguo. O git roda fora do sandbox: sem os hooks do git da cópia (o agente escreve o código deles) nem `core.fsmonitor`,
sem as GIT_* herdadas e sem pedir senha; a config local da cópia (que o agente grava) só com as chaves de PERMITIDAS, os
pares de FIXAS e a origin da cópia principal. Arquivo não rastreado fica de fora. Todos os comandos dividem um prazo só, abaixo dos 60 s do hook. A guarda da branch é a
deste arquivo. Resultado em `.forge/run/salvar.log`; nunca bloqueia nem escreve no stdout; erro interno: silêncio e uma
linha no erros.log (o `executar`). Só biblioteca padrão."""
import json
import os
import re
import subprocess
import time

from _comum import INTEGRACAO, contrib, e_clone_do_forge, executar, expandir_home, forge_check
from agentes import caminhos_de_brief, de_escrita, ler_brief

LEITURA_DO_PROMPT = 1024 * 1024  # bytes do início do transcrito do agente
PRAZO_TOTAL_S = 50  # todos os comandos juntos, abaixo dos 60 s do hook no hooks.json
FIM = time.monotonic() + PRAZO_TOTAL_S
GIT_SEGURO = ("-c", "core.hooksPath=/dev/null", "-c", "core.fsmonitor=false", "--literal-pathspecs")
BRANCH_VALIDA = re.compile(r"[A-Za-z0-9][A-Za-z0-9._/-]{0,200}")
ESCOPO = re.compile(r"^- arquivos:[ \t]*(.+)$", re.M)
COPIA_CITADA = re.compile(r"(?:~|/)[^\s`'\"(),;]*/wt/[A-Za-z0-9._-]+")
EM_ANDAMENTO = ("MERGE_HEAD", "CHERRY_PICK_HEAD", "REVERT_HEAD", "rebase-merge", "rebase-apply")
PERMITIDAS = re.compile(r"core\.(?:repositoryformatversion|filemode|bare|logallrefupdates|ignorecase|precomposeunicode|symlinks)"
                        r"|extensions\.objectformat|remote\.origin\.(?:url|fetch)|branch\..+\.(?:remote|merge)|user\.(?:name|email)")
# Chave e valor exatos (sem prefixo): o que o `forge-copia clone` (SEM_GC) e o `git clone --no-tags` gravam. Não é a
# CONFIG_PERMITIDA do forge-copia: chave vizinha (gc.recentObjectsHook, extensions.worktreeConfig) roda código ou esconde config.
FIXAS = {"gc.auto": "0", "maintenance.auto": "false", "remote.origin.tagopt": "--no-tags", "core.hookspath": ".githooks"}  # os hooks: o GIT_SEGURO anula


def ambiente():
    """Sem as GIT_* herdadas (GIT_CONFIG_GLOBAL, GIT_CONFIG_COUNT...) nem XDG_CONFIG_HOME: a config global é a do HOME do
    dono e a de sistema, a da máquina; sem pedir senha."""
    fora = ("XDG_CONFIG_HOME",)
    return {**{k: v for k, v in os.environ.items() if not k.startswith("GIT_") and k not in fora}, "GIT_TERMINAL_PROMPT": "0"}


def rodar(comando, cwd=None):
    """(código, stdout em bytes); o prazo é o que resta de PRAZO_TOTAL_S (esgotado: TimeoutExpired, ao erros.log)."""
    r = subprocess.run(comando, cwd=cwd, capture_output=True, env=ambiente(), timeout=FIM - time.monotonic(),
                       stdin=subprocess.DEVNULL)
    return r.returncode, r.stdout


def git_da_copia(copia, *args):
    """O git na cópia, com GIT_SEGURO, pelo `rodar`."""
    return rodar(["git", *GIT_SEGURO, "-C", str(copia), *args])


def config_permitida(copia, principal):
    """A config local da cópia (lida sem includes; ler não executa nada) só com chaves de PERMITIDAS, pares de FIXAS e a
    origin igual à da cópia principal. Outra chave (filtro, sshCommand, gpg.program, receivepack, include...) rodaria código do agente aqui."""
    rc, saida = git_da_copia(copia, "config", "--local", "--no-includes", "--list", "-z")
    pares = [item.decode("utf-8", "replace").partition("\n") for item in saida.split(b"\0") if item]
    if rc or not all(PERMITIDAS.fullmatch(chave) or FIXAS.get(chave) == valor for chave, _, valor in pares):
        return False
    rc, url = git_da_copia(principal, "config", "--local", "--no-includes", "--get", "remote.origin.url")
    return rc == 0 and [v for chave, _, v in pares if chave == "remote.origin.url"] == [url.decode("utf-8", "replace")[:-1]]


def prompt_do_agente(transcrito):
    """O texto do primeiro registro `user` do transcrito do agente (o prompt do disparo), ou ""."""
    try:
        with open(transcrito, "rb") as f:
            linhas = f.read(LEITURA_DO_PROMPT).decode("utf-8", "replace").splitlines()
    except (OSError, TypeError, ValueError):
        return ""
    for linha in linhas:
        try:
            registro = json.loads(linha)
        except (ValueError, RecursionError):
            continue
        if isinstance(registro, dict) and registro.get("type") == "user":
            conteudo = registro.get("message", {}).get("content") if isinstance(registro.get("message"), dict) else None
            if isinstance(conteudo, list):
                conteudo = "\n".join(b.get("text", "") for b in conteudo if isinstance(b, dict) and b.get("type") == "text")
            return conteudo if isinstance(conteudo, str) else ""
    return ""


def brief_do_agente(hook):
    """O texto do único brief de escrita citado no prompt do agente, ou None (nenhum, mais de um, ilegível)."""
    fc, achados = forge_check(), []
    for caminho in dict.fromkeys(caminhos_de_brief(prompt_do_agente(hook.campo("agent_transcript_path")))):
        try:
            dados = ler_brief(hook, expandir_home(caminho))
        except OSError:  # ausente ou ilegível: o brief fica de fora, como no `branches_dos_briefs` do `agentes`
            continue
        if dados is not None and de_escrita(fc, fc.cabecalho_do_brief(texto := dados.decode("utf-8", "replace"))):
            achados.append(texto)
    return achados[0] if len(achados) == 1 else None


def no_escopo(caminho, escopo):
    return any(caminho.startswith(item) if item.endswith("/") else caminho == item for item in escopo)


def plano(hook, raiz, texto):
    """(cópia, branch, escopo) que o brief descreve, ou None se falta ou sobra alguma coisa."""
    fc = forge_check()
    branch = re.search(fc.CABECALHO_DE_BRIEF_CAMPOS["Branch"], fc.cabecalho_do_brief(texto))
    escopo = ESCOPO.search(texto)
    if not branch or not escopo or branch.group(1) in INTEGRACAO or not BRANCH_VALIDA.fullmatch(branch.group(1)):
        return None
    itens = [i.strip().strip("`") for i in escopo.group(1).split(",")]
    base = os.path.realpath(contrib() / "wt" if e_clone_do_forge(raiz) else hook.copia_principal() / ".forge" / "wt")
    copias = {os.path.realpath(expandir_home(c)) for c in COPIA_CITADA.findall(texto)}
    copias = [c for c in copias if os.path.dirname(c) == base and os.path.isdir(c)]
    if len(copias) != 1 or not config_permitida(copias[0], hook.copia_principal()):
        return None
    rc, atual = git_da_copia(copias[0], "symbolic-ref", "-q", "--short", "HEAD")
    return (copias[0], branch.group(1), itens) if rc == 0 and atual.decode().strip() == branch.group(1) else None


def arquivos_a_salvar(copia, escopo):
    """Os caminhos mudados fora de commit dentro do escopo; [] com conflito ou operação do git em andamento."""
    rc, pasta = git_da_copia(copia, "rev-parse", "--absolute-git-dir")
    if rc or any(os.path.lexists(os.path.join(pasta.decode().strip(), n)) for n in EM_ANDAMENTO):
        return []
    rc, saida = git_da_copia(copia, "status", "--porcelain=v1", "-z", "--untracked-files=no", "--no-renames",
                             "--ignore-submodules=dirty")  # E1.3676: não abre repositório aninhado; a troca de commit dele segue à vista
    if rc:
        raise RuntimeError(f"git status saiu com {rc}")
    entradas = [(e[:2].decode(), e[3:].decode("utf-8", "surrogateescape")) for e in saida.split(b"\0") if e]
    if any("U" in xy or xy in ("AA", "DD") for xy, _ in entradas):
        return []
    return [caminho for _, caminho in entradas if no_escopo(caminho, escopo)]


def no_indice(copia):
    """{caminho: entrada do `ls-files -s`} do índice da cópia, sem abrir nenhum repositório aninhado."""
    rc, indice = git_da_copia(copia, "ls-files", "-s", "-z")
    if rc:
        raise RuntimeError(f"git ls-files saiu com {rc}")
    return {e.partition(b"\t")[2].decode("utf-8", "surrogateescape"): e for e in indice.split(b"\0")}


def aninhados_no_indice(copia, indice=None):
    """Os caminhos dos repositórios aninhados que estão no índice da cópia."""
    indice = no_indice(copia) if indice is None else indice
    return [n for n, e in indice.items() if e.startswith(b"160000 ")]


def fora_dos_aninhados(copia, arquivos, indice=None):
    """E1.3676: `arquivos` sem o repositório aninhado que está no índice nem o caminho acima dele, que o `add` abriria. O
    `commit --only` grava sozinho a troca de commit dele."""
    aninhados = aninhados_no_indice(copia, indice)
    return [a for a in arquivos if not any(f"{n}/".startswith(f"{a}/") for n in aninhados)]


def aceitos(copia, arquivos, indice):
    """E900.213: `arquivos` sem os dois que derrubariam o salvamento inteiro: o que virou pasta comum no disco (o `commit
    --only` sai com erro) e o ignorado retirado do índice (o `add` recusa, e o `commit --only` o gravaria de volta)."""
    pastas, soltos = set(), []
    for a in arquivos:
        p = os.path.join(copia, a)
        if not indice.get(a, b"").startswith(b"160000 ") and os.path.isdir(p) and not os.path.islink(p) and not os.path.lexists(os.path.join(p, ".git")):
            pastas.add(a)
        elif a not in indice and os.path.lexists(p):
            soltos.append(a)
    ignorados = set()
    if soltos:  # sem caminho, o `ls-files` listaria a cópia toda
        rc, saida = git_da_copia(copia, "ls-files", "-o", "-i", "--exclude-standard", "-z", "--", *soltos)
        if rc:
            raise RuntimeError(f"git ls-files -o saiu com {rc}")
        ignorados = {e.decode("utf-8", "surrogateescape") for e in saida.split(b"\0")}
    return [a for a in arquivos if a not in pastas and a not in ignorados]


def nada_salvo(copia, branch, escopo):
    """E1.3698: a linha do salvar.log quando nada foi salvo e há aninhado no escopo, cujo conteúdo o hook não lê; ou ""."""
    n = sum(no_escopo(a, escopo) for a in aninhados_no_indice(copia))
    return f"{branch} nada salvo; {n} repositório(s) aninhado(s) no escopo, conteúdo não conferido" if n else ""


def salvar(copia, branch, arquivos):
    """Commit WIP só de `arquivos`, na cópia, sem envio; devolve a linha do salvar.log. E1.3698: o `diff` confere antes se há o
    que gravar, e o `--allow-empty` cobre a mudança desfeita entre os dois."""
    indice, total = no_indice(copia), len(arquivos)
    arquivos = aceitos(copia, arquivos, indice)
    fora = f"; {total - len(arquivos)} caminho(s) de fora (virou pasta, ou é ignorado e saiu do índice)" if total > len(arquivos) else ""
    if not arquivos:  # o `diff` e o `commit` sem caminho valeriam para a cópia toda
        return f"{branch} nada salvo{fora}"
    # O `add` sai com erro no caminho que não está mais no disco (a remoção quem grava é o `commit --only`), mas não é redundante:
    # é ele que recusa o caminho atrás de link, que o `commit --only` seguiria para fora da cópia. Por isso `lexists`, não `exists`.
    no_add = [a for a in fora_dos_aninhados(copia, arquivos, indice) if os.path.lexists(os.path.join(copia, a))]
    for args in (*([("add", "-A", "--", *no_add)] if no_add else []),  # sem caminho, o `add -A` pegaria a cópia toda
                 ("diff", "--quiet", "--no-ext-diff", "--ignore-submodules=dirty", "HEAD", "--", *arquivos),
                 ("commit", "-q", "--allow-empty", "--only", "-m", "chore(wip): trabalho em andamento salvo ao parar o agente",
                  "--", *arquivos)):
        rc, _ = git_da_copia(copia, *args)
        if args[0] == "diff" and rc == 0:
            return f"{branch} nada a salvar: o escopo está igual ao último commit{fora}"
        if args[0] == "diff" and rc == 1:  # há o que gravar
            continue
        if rc:
            raise RuntimeError(f"git {args[0]} saiu com {rc}")
    sha = git_da_copia(copia, "rev-parse", "--short", "HEAD")[1].decode().strip()
    return f"{branch} {sha} {len(arquivos)} arquivo(s) salvo(s) na cópia, sem envio{fora}"


def principal(hook):
    if hook.campo("hook_event_name") != "SubagentStop" or (raiz := hook.projeto(hook.cwd(), clone_do_forge=True)) is None:
        return
    texto = brief_do_agente(hook)
    alvo = plano(hook, raiz, texto) if texto else None
    arquivos = arquivos_a_salvar(alvo[0], alvo[2]) if alvo else []
    linha = ""
    if arquivos:
        linha = salvar(alvo[0], alvo[1], arquivos)
    elif alvo:
        linha = nada_salvo(*alvo)
    if linha:
        with open(hook.run() / "salvar.log", "a", encoding="utf-8") as f:
            f.write(f"{time.strftime('%Y-%m-%dT%H:%M:%S')} {linha}\n")


if __name__ == "__main__":
    executar("salvar", principal)
