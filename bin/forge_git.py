"""Forge: ponto único do git de controle (GIT-CONTROLE-CONFIG-DA-COPIA, anexo E3.1, 3.1). Só biblioteca padrão.

Hooks rodam git fora do sandbox, numa cópia cujo `.git/config`, `.git/hooks` e `.git/info/attributes` o agente grava.
Aqui nada disso executa: 1. ambiente sem `GIT_*`, `XDG_CONFIG_HOME` nem pergunta; 2. `NEUTRO` antes do subcomando vence
a config local (cada protocolo por nome: o da cópia vence `protocol.allow`); 3. lista positiva: `LEITURA` (ação no 1.º
posicional de `remote` e `worktree`, só listagem no `branch`, a opção no `config`), `FLAGS` e, no `INDICE`, config só
com `PERMITIDAS` e sem gitlink (submódulo); `REATIVA`, inteira ou abreviada, e o resto: `Recusado`; 4. `merge_tree` e
`rede` num neutro que o sandbox não grava. Resíduo (anexo, seção 4): a corrida entre ler a config e o git.
O `Espelho` (v052 E900.1058) serve ao `git()` do forge-check, que aceita a cópia com qualquer config: nele não há essa corrida.
"""
import contextlib
import errno
import functools
import os
import re
import shutil
import subprocess
import sys
import tempfile
import weakref
from pathlib import Path

PRAZO_S = 10
PASTA_NEUTRA = Path.home() / ".forge" / "maquina" / "neutro"
PROTOCOLOS = ("ext", "file", "ssh", "git", "http", "https")
NEUTRO = ("--no-optional-locks", "-c", "core.hooksPath=/dev/null", "-c", "core.fsmonitor=false",
          "-c", "protocol.allow=never", *(item for p in PROTOCOLOS for item in ("-c", f"protocol.{p}.allow=never")),
          "-c", "diff.external=", "-c", "core.sshCommand=", "-c", "core.gitProxy=", "-c", "core.askPass=",
          "-c", "log.showSignature=false", "-c", "gpg.program=/bin/false", "-c", "gpg.ssh.program=/bin/false",
          "-c", "gpg.x509.program=/bin/false", "-c", "core.attributesFile=/dev/null", "-c", "core.pager=cat",
          "-c", "maintenance.auto=false", "-c", "gc.auto=0")  # sem manutenção destacada depois do commit
SEM_CREDENCIAL = ("-c", "credential.helper=")
LEITURA = {"rev-parse": None, "rev-list": None, "merge-base": None, "cat-file": None, "for-each-ref": None,
           "ls-tree": None, "symbolic-ref": None, "check-ref-format": None, "show-ref": None, "name-rev": None,
           "grep": None, "config": {"--get", "--get-all", "--get-regexp", "--list", "-l"},
           "remote": {"", "get-url"}, "branch": {"--show-current", "-r", "--list", "--contains"},
           "worktree": {"list"}}
SEM_DIFF_EXTERNO = ("--no-ext-diff", "--no-textconv")
FLAGS = {"diff": SEM_DIFF_EXTERNO, "diff-tree": SEM_DIFF_EXTERNO, "show": SEM_DIFF_EXTERNO,
         "log": (*SEM_DIFF_EXTERNO, "--no-show-signature"), "hash-object": ("--no-filters",)}
INDICE = frozenset({"status", "ls-files", "add", "commit", "rm", "mv", "restore", "checkout", "switch", "reset",
                    "diff"})  # o diff da árvore roda o filtro do info/attributes mesmo com --no-textconv (sonda GC1)
REATIVA = ("--ext-diff", "--textconv", "--show-signature", "--filters", "--path", "--open-files-in-pager", "--output")
PERMITIDAS = re.compile(
    r"core\.(?:repositoryformatversion|filemode|bare|logallrefupdates|ignorecase|precomposeunicode|symlinks|hookspath)"
    r"|extensions\.objectformat|remote\.origin\.(?:url|fetch)|remote\.[^.]+\.tagopt|user\.(?:name|email)"
    r"|branch\..+\.(?:remote|merge|vscode-merge-base|github-pr-owner-number)")  # as do clone principal (seg. A4)


class Recusado(Exception):
    """Chamada fora da lista positiva, ou cópia com config que apontaria programa: falha fechada (R-SEGURANCA)."""


def ambiente():
    return {**{k: v for k, v in os.environ.items() if not k.startswith("GIT_") and k != "XDG_CONFIG_HOME"},
            "GIT_TERMINAL_PROMPT": "0"}


def _rodar(prefixo, args, bruto=False, entrada=None, prazo=PRAZO_S):
    r = subprocess.run(["git", *prefixo, *args], capture_output=True, text=not bruto, env=ambiente(),
                       timeout=prazo, input=entrada, stdin=None if entrada is not None else subprocess.DEVNULL)
    return r.returncode, (r.stdout if bruto else r.stdout.strip())


def _pasta_git(raiz):
    rc, saida = _rodar(("-C", str(raiz), *NEUTRO, *SEM_CREDENCIAL), ("rev-parse", "--git-common-dir"))
    if rc:
        raise Recusado(f"{raiz}: não é repositório git")
    return Path(raiz) / saida


def config_permitida(raiz):
    """A config local (lida sem includes: ler não executa nada) só com chaves de PERMITIDAS."""
    rc, saida = _rodar(NEUTRO, ("config", "--file", str(_pasta_git(raiz) / "config"), "--no-includes", "--list", "-z"),
                       bruto=True)
    chaves = [item.decode("utf-8", "replace").partition("\n")[0] for item in saida.split(b"\0") if item]
    return rc == 0 and all(PERMITIDAS.fullmatch(chave) for chave in chaves)


def sem_gitlink(raiz):
    """Nenhum gitlink (modo 160000) no índice: o git entraria no submódulo, com a config e o attributes dele."""
    rc, saida = _rodar(("-C", str(raiz), *NEUTRO, *SEM_CREDENCIAL), ("ls-files", "--stage", "-z"), bruto=True)
    return rc == 0 and not any(item.startswith(b"160000 ") for item in saida.split(b"\0"))


def _so_leitura(sub, resto):
    """remote e worktree: a ação é o 1.º argumento posicional; branch: só opções de listagem; config: a opção."""
    if sub in ("remote", "worktree"):
        return next((arg for arg in resto if not arg.startswith("-")), "") in LEITURA[sub]
    opcoes = {arg for arg in resto if arg.startswith("-")}
    return bool(opcoes & LEITURA[sub]) and (sub != "branch" or opcoes <= LEITURA[sub])


def montar(raiz, args):
    """O comando depois de `git`, ou `Recusado`. O 1.º argumento é o subcomando: quem chama não põe opção global."""
    sub, resto = (args[0], list(args[1:])) if args else ("", [])
    nomes = [arg.split("=", 1)[0] for arg in resto if arg.startswith("--") and len(arg) > 2]  # -- é o separador
    if any(op.startswith(nome) for nome in nomes for op in REATIVA) or any(a.startswith("-O") for a in resto):
        raise Recusado(f"git {sub}: opção que reabre programa externo")
    if sub in LEITURA:
        if LEITURA[sub] is not None and not _so_leitura(sub, resto):
            raise Recusado(f"git {sub}: só a leitura ({', '.join(sorted(LEITURA[sub]))})")
    elif sub not in FLAGS and sub not in INDICE:
        raise Recusado(f"git {sub or '(vazio)'}: fora da lista positiva do git de controle")
    if sub in INDICE and not (config_permitida(raiz) and sem_gitlink(raiz)):
        raise Recusado(f"git {sub}: {raiz} tem chave de config fora da lista positiva ou gitlink no índice")
    return ["-C", str(raiz), *NEUTRO, *SEM_CREDENCIAL, sub, *FLAGS.get(sub, ()), *resto]


def git(raiz, *args, bruto=False, entrada=None, prazo=PRAZO_S):
    """(código, stdout) do git de controle em `raiz`; com `bruto`, bytes sem strip. TimeoutExpired sobe."""
    return _rodar((), montar(raiz, args), bruto=bruto, entrada=entrada, prazo=prazo)


def criar_neutra():
    """PASTA_NEUTRA e as duas de cima, uma a uma: o `parents=True` criaria as de cima abertas, e o registro da máquina as recusa."""
    for pasta in (PASTA_NEUTRA.parents[1], PASTA_NEUTRA.parent, PASTA_NEUTRA):
        pasta.mkdir(parents=True, exist_ok=True, mode=0o700)


@contextlib.contextmanager
def neutro(objetos_de=None):
    """Repositório nu e vazio em PASTA_NEUTRA (sem config, hooks nem attributes de cópia); com `objetos_de`, lê os
    objetos dessa cópia por alternates. Apagado na saída."""
    criar_neutra()
    pasta = tempfile.mkdtemp(prefix="git-", dir=PASTA_NEUTRA)
    try:
        _rodar((*NEUTRO, *SEM_CREDENCIAL), ("init", "-q", "--bare", "--template=", pasta))  # falha: o próximo falha
        if objetos_de is not None:
            alternates = Path(pasta) / "objects" / "info" / "alternates"
            alternates.parent.mkdir(parents=True, exist_ok=True)
            alternates.write_text(f"{(_pasta_git(objetos_de) / 'objects').resolve()}\n", encoding="utf-8")
        yield pasta
    finally:
        shutil.rmtree(pasta, ignore_errors=True)


def merge_tree(raiz, *args, prazo=PRAZO_S):
    """`git merge-tree <args>` no neutro: as revisões resolvidas na cópia (leitura), o merge sem a config, o
    info/attributes e os hooks dela; os objetos escritos ficam no neutro."""
    resolvidos = []
    for arg in args:
        if not arg.startswith("-"):
            rc, arg = git(raiz, "rev-parse", "--verify", "--quiet", f"{arg}^{{commit}}")
            if rc:
                return 128, ""  # como o git: erro, não o rc 1 do conflito
        resolvidos.append(arg)
    with neutro(objetos_de=raiz) as pasta:
        return _rodar((f"--git-dir={pasta}", *NEUTRO, *SEM_CREDENCIAL), ("merge-tree", *resolvidos), prazo=prazo)


def rede(url, sub, *opcoes, refs=(), prazo=PRAZO_S):
    """`ls-remote` ou `fetch` só por https, num neutro descartável: a URL vem de fonte protegida (nunca da cópia), e
    nenhum `insteadOf`, `uploadpack` nem `credential.helper` da cópia é lido. A credencial global (do dono) vale."""
    if sub not in ("ls-remote", "fetch"):
        raise Recusado(f"git {sub}: a rede só faz ls-remote e fetch")
    if not url.startswith("https://"):
        raise Recusado(f"{url}: a rede do git de controle só vai por https")
    with neutro() as pasta:
        return _rodar((f"--git-dir={pasta}", *NEUTRO, "-c", "protocol.https.allow=always"),
                      (sub, *opcoes, "--", url, *refs), prazo=prazo)


# O `Espelho` do `git()` do forge-check. Cada item de `git config -z --show-scope --get-regexp` é `escopo\0chave[\nvalor]\0`: o
# escopo só tem letras e a chave tem ponto, então o começo de um não se confunde com o outro.
ESCOPO = r"(?<![^\0])[a-z]+\0"
CONFERIDAS = re.compile(ESCOPO + r"(?:core[.](?:bare|repositoryformatversion)|extensions[.])[^\0]*\0")
DADO, DADO_SEM_VALOR = re.compile(ESCOPO + r"(core[.][^\0\n]*)\n([^\0]*)\0"), re.compile(ESCOPO + r"(core[.][^\0\n]*)\0")
LIDA = re.compile(r"(?<![^\0])local\0core[.]repositoryformatversion\n")  # sem ela, o git pode ter recusado a pasta e lido só a global
TALVEZ_NU = re.compile(r"(?<![^\0])(?:local|worktree)\0core[.]bare(?!\n(?:false|no|off|0)\0)")
OUTRO_FORMATO = re.compile(r"(?<![^\0])local\0extensions[.](?:objectformat\n(?!sha1\0)|refstorage\n(?!files\0))")
SEM_REPOSITORIO = {"GIT_DIR": "/dev/null/forge"}  # não existe nem se cria: o git responde como fora de repositório


def dados_por_opcao(config):
    """`config` com cada chave `core.*` trocada por `-c chave=valor` (sem valor, `-c chave`: `chave=` valeria falso) e sem as CONFERIDAS."""
    return DADO_SEM_VALOR.sub("-c\0\\1\0", DADO.sub("-c\0\\1=\\2\0", CONFERIDAS.sub("", config)))


def _pasta_comum(pasta):
    comum = pasta / "commondir"
    return pasta / os.fsdecode(comum.read_bytes()).rstrip("\r\n") if comum.is_file() else pasta


def _e_pasta_git(pasta):
    """Como o git a reconhece: a `.git` vazia não conta, e a busca segue na pasta de cima."""
    comum = _pasta_comum(pasta)
    return os.path.lexists(pasta / "HEAD") and (comum / "objects").is_dir() and (comum / "refs").is_dir()


def pastas_do_git(raiz):
    """(topo, git-dir, pasta comum) de `raiz`, achadas no disco: a config da cópia (`core.worktree`) não as desvia. None no
    repositório nu e dentro da própria pasta do git."""
    real = Path(os.path.realpath(raiz))
    for topo in (real, *real.parents):
        pasta = topo / ".git"
        if pasta.is_file():
            pasta = topo / os.fsdecode(pasta.read_bytes()).removeprefix("gitdir: ").rstrip("\r\n")
            return topo, pasta, _pasta_comum(pasta)
        if _e_pasta_git(pasta):
            return topo, pasta, _pasta_comum(pasta)
        if _e_pasta_git(topo):
            break
    return None


def _onde_criar():
    """PASTA_NEUTRA ou, no sandbox, que não a grava, None (a temporária): ali o programa da cópia já roda preso."""
    try:
        criar_neutra()
    except OSError as erro:
        if erro.errno not in (errno.EROFS, errno.EACCES, errno.EPERM):
            raise
        return None
    return PASTA_NEUTRA if os.access(PASTA_NEUTRA, os.W_OK) else None


class Espelho:
    """As variáveis que fazem o git ler a cópia com uma pasta comum neutra: config vazia, sem ganchos, e objetos, refs e `info` por
    link. O que for gravado na config da cópia depois de `config` (a leitura dela) não é visto. A pasta nasce no primeiro uso e sai
    com o processo. `opcoes`: as `lidas`, ou None quando o formato não cabe aqui (com a correção no stderr)."""

    def __init__(self, raiz, config, lidas, env, prazo):
        self.raiz, self.config, self.lidas, self.env, self.prazo = raiz, config, lidas, env, prazo

    @property
    def opcoes(self):
        return self.lidas if self.variaveis else None

    def _recusar(self, motivo, conserto):
        print(f"git: {str(self.raiz)!r} {motivo}; nada lido. Corrigir: {conserto}", file=sys.stderr)
        return {}

    @functools.cached_property
    def variaveis(self):
        nu = False
        if not LIDA.search(self.config) or TALVEZ_NU.search(self.config):  # dono e formato: com GIT_DIR, o git não os conferiria
            r = subprocess.run(["git", "-C", str(self.raiz), *NEUTRO, "rev-parse", "--is-bare-repository", "--is-inside-git-dir"],
                               capture_output=True, text=True, env=self.env, timeout=self.prazo, stdin=subprocess.DEVNULL)
            if r.returncode:
                return SEM_REPOSITORIO
            nu = "true" in r.stdout
        pastas = None if nu else pastas_do_git(self.raiz)
        if pastas is None:
            return self._recusar("é repositório nu ou pasta interna do git", "rode numa cópia de trabalho (git worktree add <pasta> <branch>)")
        if OUTRO_FORMATO.search(self.config):
            return self._recusar("guarda objetos em sha256 ou referências em reftable, que esta leitura não cobre",
                                 "no reftable, git refs migrate --ref-format=files (sem worktree ligada: git worktree remove antes); no sha256, use uma cópia criada com --object-format=sha1")
        return self._montar(*pastas)

    def _montar(self, topo, pasta, comum):
        nova = Path(tempfile.mkdtemp(prefix="git-", dir=_onde_criar()))
        weakref.finalize(self, shutil.rmtree, nova, ignore_errors=True)
        (nova / "info").mkdir()
        (nova / "config").touch()
        (nova / ".gitignore").write_text("*\n", encoding="utf-8")  # a casa que é repositório não a vê como arquivo novo
        for nome in ("objects", "refs", "packed-refs", "shallow", "info/exclude", "info/attributes"):
            os.symlink(os.path.abspath(comum / nome), nova / nome)
        return {"GIT_DIR": str(pasta), "GIT_COMMON_DIR": str(nova), "GIT_WORK_TREE": str(topo), "GIT_OPTIONAL_LOCKS": "0"}
