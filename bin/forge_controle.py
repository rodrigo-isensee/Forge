"""Forge: salva a pasta de controle (quadro, pedidos, briefs, retros, pareceres) num commit local (AE3.1, v0478 E108.1).

Desenho na proposta v0479 de melhorias anti-erro (AE3, D3 e D7): `salvar(pasta)` faz o commit só dos caminhos da lista
positiva `CAMINHOS`, com a mensagem fixa `MENSAGEM`, nunca `add -A`, nunca push, nunca `--no-verify` e sem efeito se nada
mudou. Tudo ou nada: um caminho recusado (link, segredo, arquivo grande, tipo estranho) não deixa commit parcial. Hook ativo na
pasta (`core.hooksPath` ou `.git/hooks` sem `.sample`) ou chave da config que roda comando (`core.fsmonitor`, filtro
`clean`/`smudge`/`process`, `commit.gpgsign`, `gpg.*program`, `gpg.ssh.defaultKeyCommand`) sai `nao-verificavel`: o git
rodaria código de fora, e o módulo nunca troca nem esvazia a config (R-VERIFY). O git roda sem as `GIT_*` herdadas (um hook
exporta `GIT_DIR`, que venceria o `-C`) e sem `-c` de quem chama; o `status` sai pelo `git_neutro`, e submódulo de pasta não
vazia dentro de `CAMINHOS`, que ele não abre, sai `nao-verificavel` (v049 E1.3678); a pasta apagada conta como vazia, e a
remoção é salva. Dois `salvar` ao mesmo tempo: o segundo sai `ocupado`; a trava abre com `O_NOFOLLOW`. Só biblioteca padrão.
Saída: (estado, detalhe), com estado em salvo, nada, recusado, nao-verificavel, ocupado ou erro.
"""
import fcntl
import functools
import importlib.machinery
import importlib.util
import os
import re
import stat
import subprocess
from pathlib import Path

MENSAGEM = "chore(controle): salvar a pasta de controle"
CAMINHOS = ("KANBAN.md", "docs/")  # lista positiva: o quadro e a pasta docs/ (pedidos, briefs, retros, pareceres, kanban)
TETO_DE_BYTES = 1_000_000
SEGREDO = re.compile(r"(^|/)\.env(\.[^/]*)?$|\.(pem|key|p12|pfx|p8|kdbx|jks|keystore)$|(^|/)id_(rsa|ed25519|ecdsa|dsa)$"
                     r"|(^|/)(\.netrc|credentials[^/]*|secrets[^/]*)$", re.IGNORECASE)  # sem diferença de caixa
# Chaves da config que fazem o git rodar comando no status, no add ou no commit (fsmonitor, filtro, assinatura).
COMANDO_NA_CONFIG = re.compile(r"filter\..+\.(clean|smudge|process)|gpg\.([^.]+\.)?program|gpg\.ssh\.defaultkeycommand")
LIGADA_SE_VERDADE = ("core.fsmonitor", "commit.gpgsign")
FALSO = ("false", "no", "off", "0")
SEM_MANUTENCAO = ("-c", "maintenance.auto=false", "-c", "gc.auto=0")  # nada de repack em segundo plano depois do commit


SEM_ABRIR_SUBMODULO = "--ignore-submodules=dirty"  # a troca de commit segue à vista; o conteúdo, `submodulos_nao_conferidos` aponta
LIMITE_S = 60  # os 5 s do `git()` do forge-check são os de um hook


@functools.cache
def _forge_check():
    """O bin/forge-check vizinho como módulo próprio daqui (o limite de tempo trocado não alcança outro), para usar o `git()` dele."""
    carregador = importlib.machinery.SourceFileLoader("forge_check_controle", str(Path(__file__).resolve().parent / "forge-check"))
    modulo = importlib.util.module_from_spec(importlib.util.spec_from_loader(carregador.name, carregador))
    carregador.exec_module(modulo)
    modulo.GIT_TIMEOUT_S = LIMITE_S
    return modulo


def git_neutro(pasta, *args):
    """v049 E1.3678: (código, stdout em bytes) de uma leitura pelo `git()` do forge-check, que não roda programa definido na cópia
    lida; também a do forge_decisor e a da suite-paralela. (1, b"") se o git não roda ou passa do limite. Só leitura: ele ignora os
    hooks, e o commit daqui não pode (R-VERIFY). A config é relida a cada chamada: pode ter mudado no meio da suíte."""
    try:
        _forge_check().GIT_FILTROS_LIDOS.clear()
        return _forge_check().git(str(pasta), *args, bruto=True)
    except (OSError, subprocess.SubprocessError):
        return 1, b""


def _pasta_vazia(caminho):
    """True se a pasta não tem nada dentro ou foi apagada; a ilegível, ou o que não é pasta, dá False: não se sabe o que há ali."""
    try:
        return not os.listdir(caminho)
    except FileNotFoundError:
        return True
    except OSError:
        return False


def submodulos_nao_conferidos(pasta, *caminhos):
    """Os submódulos do índice (em `caminhos`, ou todos) cuja pasta não está vazia: o `SEM_ABRIR_SUBMODULO` não olha dentro deles,
    e quem chama avisa ou recusa. A pasta apagada conta como vazia: não esconde conteúdo, e o `status` mostra a remoção. None se o
    git falhar."""
    cod, indice = git_neutro(pasta, "ls-files", "-s", "-z", "--", *caminhos)
    nomes = [os.fsdecode(item.partition(b"\t")[2]) for item in indice.split(b"\0") if item.startswith(b"160000 ")]
    return None if cod else [nome for nome in nomes if not _pasta_vazia(os.path.join(pasta, nome))]


def igual_ao_head(pasta, *caminhos):
    """v049 E1.3704: True só se a pasta traz `caminhos` como no HEAD, pela comparação do próprio git; também a do forge_decisor.
    Arquivo novo fora do índice não aparece; na falha do git, False."""
    return git_neutro(pasta, "diff", "--quiet", "--no-ext-diff", SEM_ABRIR_SUBMODULO, "HEAD", "--", *caminhos)[0] == 0


def _git(pasta, *args):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    try:
        env |= _forge_check().GIT_SEM_TRANSPORTE  # o commit local não busca objeto fora
        r = subprocess.run(["git", "-C", str(pasta), "--literal-pathspecs", *args], env=env, capture_output=True,
                           timeout=60, check=False)
    except (OSError, subprocess.SubprocessError) as erro:
        return 1, str(erro)
    return r.returncode, (r.stdout if r.returncode == 0 else r.stderr).decode("utf-8", "replace")


def _hook_ativo(pasta):
    """Motivo se algum hook rodaria no commit (ou se não dá para saber); None se não há hook."""
    if _git(pasta, "config", "--get", "core.hooksPath")[0] == 0:
        return "core.hooksPath configurado"
    motivo = _comando_na_config(pasta)
    if motivo:
        return motivo
    cod, saida = _git(pasta, "rev-parse", "--path-format=absolute", "--git-path", "hooks")
    if cod != 0:
        return "pasta de hooks ilegível"
    hooks = Path(saida.strip())
    if hooks.is_dir():
        for arq in hooks.iterdir():
            if not arq.name.endswith(".sample") and arq.is_file() and os.access(arq, os.X_OK):
                return f"hook ativo {arq.name}"
    return None


def _comando_na_config(pasta):
    """Motivo se a config efetiva (todas as origens, com includes) faz o git rodar comando; None se não faz."""
    cod, saida = _git(pasta, "config", "-z", "--list")
    if cod != 0:
        return "config ilegível"
    for item in saida.split("\0"):
        chave, _, valor = item.partition("\n")
        chave = chave.lower()
        if COMANDO_NA_CONFIG.fullmatch(chave):
            return f"comando na config {chave}"
        if chave in LIGADA_SE_VERDADE and valor.strip().lower() not in FALSO:
            return f"comando na config {chave}"
    return None


def _recusa(pasta, nome):
    """Motivo para não salvar `nome` (relativo à pasta), ou None."""
    if not any(nome == c or (c.endswith("/") and nome.startswith(c)) for c in CAMINHOS):
        return "fora da lista"
    if SEGREDO.search(nome):
        return "nome de segredo"
    atual = Path(pasta)
    for parte in Path(nome).parts:
        atual = atual / parte
        try:
            info = os.lstat(atual)
        except FileNotFoundError:
            return None  # apagado: o commit grava a remoção
        if stat.S_ISLNK(info.st_mode):
            return "link"
    if not stat.S_ISREG(info.st_mode):
        return "não é arquivo comum"
    if info.st_size > TETO_DE_BYTES:
        return f"acima de {TETO_DE_BYTES} bytes"
    return None


def _mudados(pasta):
    """Caminhos alterados, apagados ou novos dentro de `CAMINHOS` (None se o git falhar)."""
    cod, saida = git_neutro(pasta, "status", "--porcelain=v1", "-z", "--untracked-files=all", "--no-renames",
                            SEM_ABRIR_SUBMODULO, "--", *CAMINHOS)
    if cod != 0:
        return None
    return sorted({item[3:] for item in saida.decode("utf-8", "replace").split("\0") if len(item) > 3})


def salvar(pasta):
    """Commit local dos caminhos de controle mudados em `pasta` (raiz de um repositório git). Nunca faz push."""
    pasta = Path(pasta).resolve()
    cod, raiz = _git(pasta, "rev-parse", "--show-toplevel")
    if cod != 0 or Path(raiz.strip()).resolve() != pasta:
        return "nao-verificavel", "a pasta não é a raiz de um repositório git"
    cod, trava = _git(pasta, "rev-parse", "--git-path", "forge-controle.lock")  # sem absolute: ele resolve o link
    if cod != 0:
        return "nao-verificavel", "trava ilegível"
    try:  # O_NOFOLLOW: um link no lugar da trava não cria arquivo fora da pasta
        descritor = os.open(pasta / trava.strip(), os.O_WRONLY | os.O_CREAT | os.O_NOFOLLOW, 0o600)
    except OSError as erro:
        return "nao-verificavel", f"trava ilegível: {erro.strerror}"
    with os.fdopen(descritor, "w", encoding="utf-8") as arquivo_da_trava:
        try:
            fcntl.flock(arquivo_da_trava, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return "ocupado", "outro salvar em andamento"
        return _salvar_travado(pasta)


def _salvar_travado(pasta):
    motivo = _hook_ativo(pasta)
    if motivo:
        return "nao-verificavel", motivo
    nomes = _mudados(pasta)
    if nomes is None:
        return "erro", "git status falhou"
    fechados = submodulos_nao_conferidos(pasta, *CAMINHOS)
    if fechados is None:
        return "erro", "git ls-files falhou"
    if fechados:
        return "nao-verificavel", f"submódulo não conferido: {', '.join(fechados[:5])}"
    if not nomes:
        return "nada", "nada mudou"
    for nome in nomes:
        motivo = _recusa(pasta, nome)
        if motivo:
            return "recusado", f"{motivo}: {nome}"
    cod, saida = _git(pasta, "add", "--", *nomes)
    if cod != 0:
        return "erro", saida.strip()
    if igual_ao_head(pasta, *CAMINHOS):  # depois do `add`, que põe no índice o arquivo novo
        return "nada", "nada mudou"
    # `--allow-empty`: se a pasta voltar ao HEAD depois da conferência, o git não lê o resto da cópia para explicar o commit vazio
    cod, saida = _git(pasta, *SEM_MANUTENCAO, "commit", "-q", "--allow-empty", "-m", MENSAGEM, "--only", "--", *nomes)
    if cod != 0:
        return "erro", saida.strip()
    return "salvo", _git(pasta, "rev-parse", "HEAD")[1].strip()
