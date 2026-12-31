"""o leitor do pedido com as provas arquivadas (v052 E900.907, corte 1 do ARQUIVAR-REGISTRO-PEDIDO-GRANDE).

Uma parte arquivada entra no `## Histórico` do pedido por uma linha de referência, sem data na frente (N1):
`Provas arquivadas: docs/pedidos/arquivo/<id>-historico-<n>.md <sha256> (<N> linhas)`
`expandir` troca cada referência pelas linhas do `## Histórico` da parte, na mesma posição; sem referência, o texto volta como veio.
Parte ou referência que não confere levanta `ParteInvalida`, com o motivo e o caminho do pedido: nunca vira "sem prova" (N3, N4).
Só leitura. Como script (`python3 -I`), o `main` dá o pedido inteiro ao `forge-fechar`."""
import errno
import hashlib
import os
import re
import stat
import sys

TETO_DO_TOTAL = 4 * 1024 * 1024  # pedido mais partes (N5): o TETO_DO_PEDIDO_NO_SELO do forge-check e o LIMITE_DO_PEDIDO do hook agentes
TETO_DA_PARTE = 500_000
CABECALHO = re.compile(r"^#{2,6}\s+(.*?)\s*$")  # o CABECALHO_PEDIDO do forge-check
MARCA = "Provas arquivadas: docs/pedidos/arquivo/"
REFERENCIA = re.compile(re.escape(MARCA) + r"([A-Za-z0-9._-]+) ([0-9a-f]{64}) \(([0-9]{1,6}) linhas\)")


class ParteInvalida(OSError):
    """Parte ou referência que não confere: `strerror` é o motivo e `filename`, o pedido (quem trata OSError já a recusa)."""


def ler_parte(pasta, nome):
    """Os bytes da parte: arquivo regular em pasta real, sem seguir link nem esperar FIFO, até TETO_DA_PARTE; senão OSError."""
    fd_pasta = os.open(pasta, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        fd = os.open(nome, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=fd_pasta)
    finally:
        os.close(fd_pasta)
    with os.fdopen(fd, "rb") as arquivo:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise OSError(errno.EINVAL, "não é arquivo regular")
        dados = arquivo.read(TETO_DA_PARTE + 1)
    if len(dados) > TETO_DA_PARTE:
        raise OSError(errno.EFBIG, f"passa de {TETO_DA_PARTE} bytes")
    return dados


def linhas_da_parte(dados, sha, quantas):
    """As linhas do `## Histórico` da parte, conferidas: sha256, contagem e um nível só; senão ValueError com o motivo."""
    if hashlib.sha256(dados).hexdigest() != sha:
        raise ValueError("o sha256 não confere")
    corpo = dados.decode("utf-8").partition("\n## Histórico\n")[2]
    if any(CABECALHO.match(linha) or linha.lstrip().startswith(MARCA) for linha in corpo.splitlines()):
        raise ValueError("tem outra seção ou outra referência dentro")
    linhas = corpo.removesuffix("\n").split("\n")
    if not corpo or len(linhas) != quantas:
        raise ValueError(f"não tem as {quantas} linhas da referência")
    return linhas


def expandir(texto, caminho):
    """O `texto` do pedido `caminho` com cada referência trocada pelas linhas da parte; sem referência, o próprio `texto`."""
    if MARCA not in texto:
        return texto

    def recusa(motivo):
        return ParteInvalida(errno.EINVAL, motivo, os.fspath(caminho))

    pasta, arquivo = os.path.split(os.fspath(caminho))
    nome_da_parte = re.compile(re.escape(arquivo.removesuffix(".md")) + r"-historico-[1-9][0-9]*\.md")
    saida, secao, secoes, usadas, total = [], None, set(), set(), len(texto.encode("utf-8", "surrogateescape"))
    for n, linha in enumerate(texto.split("\n"), 1):
        if m := CABECALHO.match(linha):  # como o `secoes_por`: o cabeçalho repetido não reabre a seção
            secao = None if m.group(1) in secoes else m.group(1)
            secoes.add(m.group(1))
        if not linha.lstrip().startswith(MARCA):
            saida.append(linha)
            continue
        m = REFERENCIA.fullmatch(linha)
        if not m or not nome_da_parte.fullmatch(m.group(1)):
            raise recusa(f"referência a provas arquivadas fora da forma ou de outro pedido, na linha {n}")
        nome, sha = m.group(1), m.group(2)
        if secao != "Histórico":
            raise recusa(f"referência à parte {nome} fora do ## Histórico, na linha {n}")
        if usadas & {nome, sha}:
            raise recusa(f"parte {nome} repetida, na linha {n}")
        usadas |= {nome, sha}
        try:
            dados = ler_parte(os.path.join(pasta, "arquivo"), nome)
            saida += linhas_da_parte(dados, sha, int(m.group(3)))
        except (OSError, ValueError) as erro:
            motivo = erro.strerror if isinstance(erro, OSError) else erro
            raise recusa(f"parte arquivada {nome}: {motivo} (sha256 esperado {sha})") from None
        total += len(dados)
        if total > TETO_DO_TOTAL:
            raise recusa(f"o pedido com as partes passa de {TETO_DO_TOTAL} bytes, na parte {nome}")
    return "\n".join(saida)


def expandir_com_aviso(texto, caminho):
    """O `expandir` do `forge-check`: diz o motivo em stderr antes de levantar, porque há leitor que só pula o pedido ilegível (N3)."""
    try:
        return expandir(texto, caminho)
    except ParteInvalida as erro:
        print(f"aviso: pedido {os.path.basename(erro.filename)!r} ilegível: {erro.strerror}", file=sys.stderr)
        raise


def main(caminho):
    """O pedido `caminho` com as partes em stdout, byte a byte; 1, com o motivo em stderr e nada em stdout, se ele ou uma parte não se lê."""
    try:
        with open(caminho, encoding="utf-8", errors="surrogateescape", newline="") as arquivo:
            texto = expandir(arquivo.read(), caminho)
    except OSError as erro:
        print(f"pedido {os.path.basename(caminho)!r} ilegível: {erro.strerror}", file=sys.stderr)
        return 1
    sys.stdout.buffer.write(texto.encode("utf-8", "surrogateescape"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
