"""Registro de autoria dos pareceres na pasta da máquina: um lugar só para gravar e ler quem escreveu cada um.

Fica em `~/.forge/maquina/autoria/`, um arquivo por base (a cópia principal do projeto ou a área do Forge), uma linha JSON
por parecer, com a `base` dela. Cada nível abaixo da casa é aberto a partir do anterior, sem seguir link; o que não for do
usuário, ou estiver aberto a grupo e outros da pasta da máquina para baixo, não vale: nada se grava e nada se lê.
"""
import contextlib
import hashlib
import json
import os
import stat
import time

NIVEIS = (".forge", "maquina")  # a pasta de `_maquina.PASTA`, nível a nível, a partir da casa
PASTA = "autoria"
ESPERA_DA_TRAVA_S = 1.0  # cabe no prazo do hook, com folga para o resto


def arquivo(base):
    """O nome do arquivo da base: o sha256 do caminho real dela."""
    return hashlib.sha256(os.fsencode(os.path.realpath(base))).hexdigest() + ".jsonl"


def gravar(base, registro):
    """Acrescenta o registro (dict) da base, criando as pastas que faltam; True se gravou. Link, dono ou modo recusado, erro
    do sistema, escrita pela metade ou plataforma sem `fcntl`: False, sem exceção, para o hook seguir. A linha sai numa escrita só,
    com `O_APPEND`, que o sistema não intercala com outra: a trava presa além de `ESPERA_DA_TRAVA_S` não impede o registro."""
    try:
        import fcntl  # noqa: F401 - só aqui e em `_esperar`, como `Hook.trava`: o Windows nativo não o tem
        import _maquina
    except ImportError:
        return False
    linha = json.dumps(registro | {"base": os.path.realpath(base)}).encode() + b"\n"
    maquina = _maquina.caminho_da_pasta()
    niveis = NIVEIS if maquina.parts[-2:] == NIVEIS else (maquina.name,)
    try:
        with _descer(maquina.parents[len(niveis) - 1], (*niveis, PASTA), criar=True) as pasta:
            _maquina.pasta()  # confere também as pastas acima da casa
            with open(_abrir(".trava", pasta, os.O_WRONLY | os.O_CREAT), "w", encoding="utf-8") as trava:
                _esperar(trava)
                with open(_abrir(arquivo(base), pasta, os.O_RDWR | os.O_APPEND | os.O_CREAT), "ab", buffering=0) as f:
                    fim = f.seek(0, os.SEEK_END)
                    if fim and os.pread(f.fileno(), 1, fim - 1) != b"\n":  # o resto de uma escrita pela metade não pega esta linha
                        linha = b"\n" + linha
                    return f.write(linha) == len(linha)
    except OSError:
        return False


def _esperar(trava):
    """Pega a trava, ou desiste dela depois de `ESPERA_DA_TRAVA_S`."""
    import fcntl
    fim = time.monotonic() + ESPERA_DA_TRAVA_S
    while True:
        try:
            return fcntl.flock(trava, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            if time.monotonic() >= fim:
                return None
            time.sleep(0.05)


def ler(base):
    """Os registros da base; [] sem registro que valha e None sem a pasta da máquina. Não cria nada. A casa é a do usuário do
    processo (`pwd`), nunca a do ambiente de quem chama."""
    import pwd  # só aqui: o Windows nativo não o tem, e quem grava importa este módulo
    try:
        with _descer(pwd.getpwuid(os.getuid()).pw_dir, NIVEIS) as maquina:
            linhas = _linhas(maquina, arquivo(base))
    except FileNotFoundError:
        return None
    except OSError:
        return []
    real = os.path.realpath(base)
    return [r for r in map(_registro, linhas) if isinstance(r, dict) and r.get("base") == real]


def _linhas(maquina, nome):
    """As linhas, em bytes, do arquivo `nome` da pasta da autoria; [] sem a pasta ou sem o arquivo."""
    try:
        pasta = _abrir(PASTA, maquina, os.O_RDONLY, stat.S_ISDIR)
        try:
            with open(_abrir(nome, pasta, os.O_RDONLY), "rb") as f:
                return f.read().split(b"\n")
        finally:
            os.close(pasta)
    except FileNotFoundError:
        return []


def _registro(linha):
    """O JSON da linha, ou None se ilegível: uma linha ruim não derruba as outras."""
    try:
        return json.loads(linha.decode("utf-8"))
    except (ValueError, RecursionError):
        return None


@contextlib.contextmanager
def _descer(casa, niveis, criar=False):
    """O descritor da última pasta de `niveis`, aberta nível a nível a partir de `casa`."""
    abertas = [os.open(casa, os.O_RDONLY | os.O_DIRECTORY)]
    try:
        for nome in niveis:
            if criar:
                with contextlib.suppress(FileExistsError):
                    os.mkdir(nome, 0o700, dir_fd=abertas[-1])
            abertas.append(_abrir(nome, abertas[-1], os.O_RDONLY, stat.S_ISDIR))
        yield abertas[-1]
    finally:
        for fd in abertas:
            os.close(fd)


def _abrir(nome, pasta, flags, tipo=stat.S_ISREG):
    """O descritor de `nome` dentro de `pasta`, sem seguir link nem esperar FIFO. De outro tipo, de outro dono ou aberto a grupo
    e outros, levanta; a `~/.forge`, que outros programas criam com o modo padrão, só confere tipo e dono."""
    fd = os.open(nome, flags | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600, dir_fd=pasta)
    info = os.fstat(fd)
    proibido = 0 if nome == NIVEIS[0] else 0o077
    if not tipo(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & proibido:
        os.close(fd)
        raise OSError(f"{nome} não é só do usuário, ou é de outro tipo")
    return fd
