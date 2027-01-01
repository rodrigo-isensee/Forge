"""o leitor do pedido com as provas arquivadas e o `arquivar-historico` (v052 E900.907 e E900.1473, ARQUIVAR-REGISTRO-PEDIDO-GRANDE).

Uma parte arquivada entra no `## Histórico` do pedido por uma linha de referência, sem data na frente (N1):
`Provas arquivadas: docs/pedidos/arquivo/<id>-historico-<n>.md <sha256> (<N> linhas)`
`expandir` troca cada referência pelas linhas do `## Histórico` da parte, na mesma posição; sem referência, o texto volta como veio.
Parte ou referência que não confere levanta `ParteInvalida`, com o motivo e o caminho do pedido: nunca vira "sem prova" (N3, N4).
Só o `cmd_arquivar_historico` e o `cmd_mover_provas`, chamados pelo `forge-check`, gravam.
Como script (`python3 -I`), o `main` só lê: dá o pedido inteiro ao `forge-fechar`."""
import datetime
import errno
import hashlib
import os
import re
import stat
import sys
from pathlib import Path

TETO_DO_TOTAL = 4 * 1024 * 1024  # pedido mais partes (N5): o TETO_DO_PEDIDO_NO_SELO do forge-check e o LIMITE_DO_PEDIDO do hook agentes
TETO_DA_PARTE = 500_000
CABECALHO = re.compile(r"^#{2,6}\s+(.*?)\s*$")  # o CABECALHO_PEDIDO do forge-check
MARCA = "Provas arquivadas: docs/pedidos/arquivo/"
REFERENCIA = re.compile(re.escape(MARCA) + r"([A-Za-z0-9._-]+) ([0-9a-f]{64}) \(([0-9]{1,6}) linhas\)")
HORA_DO_ATE = r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}"  # `arquivar-historico --ate`: a forma da marca do `## Histórico`, comparável como texto
TIPOS_DE_PROVA = {"BRIEF_SELADO": "brief selado", "ENTREGA_CONFERIDA": "entrega conferida", "PARECER_CONFERIDO": "parecer conferido"}
DIAS_NO_PEDIDO = 3  # `--provas` não leva a prova recente: o agente em curso e o brief dele seguem no pedido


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


def linha_protegida_do_hook():
    """HISTORICO-SEM-REMOVER-SELO: o `LINHA_PROTEGIDA` do hook `conformidade` (uma fonte só), ou None se o hook não carrega."""
    plugin = Path(__file__).resolve().parent.parent
    sys.path.insert(0, str(plugin / "hooks"))
    try:
        import conformidade
        return conformidade.LINHA_PROTEGIDA
    except Exception:  # noqa: BLE001 - sem o hook não se sabe o que fica no pedido, e nada se move (falha fechada)
        return None
    finally:
        sys.path.remove(str(plugin / "hooks"))


def cmd_arquivar_historico(fc, raiz, pedido, ate):
    """v051 E2.2: move do `## Histórico` do pedido para docs/pedidos/arquivo/<id>-historico-<n>.md (n: o primeiro livre a partir de 1)
    as linhas com marca `- AAAA-MM-DD[ HH:MM]` até `ate`, inteiras e na ordem, sob `## Histórico` (o que o `forge_erros` lê com a chave
    do pedido de origem, E2.1). Ficam no pedido a linha de `LINHA_PROTEGIDA` do hook (selo, entrega e parecer conferidos, `DECISÃO DO
    DONO`, toda linha do trecho que ele casa no texto), a que cita etapa ainda em `## Etapas` (o `proximo` lê nela o estado, A2 do
    review), a sem marca e a posterior; logo abaixo do título da seção entra a referência ao arquivo. Sob a trava do pedido, o arquivo
    recebe as linhas e o fsync antes de o pedido perdê-las (falha ao gravar: pedido intacto); acima do `TETO` do `forge_erros` (que o
    leria ilegível) nada se move. O pedido é regravado por `pedido_travado`, a trava de todo escritor da ferramenta. `fc` são os nomes do
    `bin/forge-check`, que chama. (linhas, rc)."""
    if not re.fullmatch(HORA_DO_ATE, ate):
        return ["arquivar-historico: --ate na forma 'AAAA-MM-DD HH:MM'; nada movido"], 2
    arq = fc.pedido_para_anotar(raiz, pedido)
    if arq is None or arq.is_symlink():  # o `pedido_para_anotar` só devolve arquivo regular
        return [f"arquivar-historico: pedido {fc.nome_seguro(fc.sem_controle(pedido))} ausente, fora de docs/pedidos/ ou link (use o id); "
                "nada movido"], 2
    if (protegida := linha_protegida_do_hook()) is None:
        return ["arquivar-historico: hook conformidade ilegível (LINHA_PROTEGIDA); nada movido"], 2
    teto = fc.modulo_do_bin("forge_erros").TETO
    with fc.pedido_travado(arq) as f:
        texto = f.read()
        linhas = texto.split("\n")
        inicio = next((i for i, l in enumerate(linhas) if re.fullmatch(r"##\s+Histórico\s*", l)), None)
        if inicio is None:
            return [f"arquivar-historico: {fc.caminho_impresso(arq.name)} sem ## Histórico; nada movido"], 1
        cobertas = {texto.count("\n", 0, m.start()) + k for m in protegida.finditer(texto) for k in range(m.group(0).count("\n") + 1)}
        listadas = set(fc.ler_pedido_brief(texto)["etapas"])
        fim = next((i for i in range(inicio + 1, len(linhas)) if re.match(r"#{1,2}\s", linhas[i])), len(linhas))
        saem = [i for i in range(inicio + 1, fim) if (m := fc.MARCA_DO_HISTORICO.match(linhas[i]))
                and f"{m.group(1)} {m.group(2) or '00:00'}" <= ate and i not in cobertas
                and not listadas & set(re.findall(r"[\w.]+", linhas[i]))]
        if not saem:
            return [f"arquivar-historico: nenhuma linha até {ate} fora das protegidas e das etapas listadas; nada movido"], 1
        pasta = arq.parent / fc.PASTA_DO_ARQUIVO
        n = 1
        while os.path.lexists(pasta / f"{arq.stem}-historico-{n}.md"):
            n += 1
        destino = pasta / f"{arq.stem}-historico-{n}.md"
        nome, id_ = fc.caminho_impresso(destino.name), fc.caminho_impresso(arq.stem)
        corpo = (f"# Histórico arquivado do pedido {id_}\n\nLinhas do `## Histórico` de docs/pedidos/{fc.caminho_impresso(arq.name)} até {ate}, "
                 "inteiras e na ordem (`forge-check arquivar-historico`, v051 E2.2); as protegidas pelo hook ficam no pedido.\n\n"
                 "## Histórico\n" + "".join(linhas[i] + "\n" for i in saem))
        if len(corpo.encode()) > teto:
            return [f"arquivar-historico: o arquivo teria {len(corpo.encode())} bytes, acima do teto de {teto} da leitura; "
                    "use um --ate mais cedo; nada movido"], 2
        if (fd := fc.abrir_o_arquivo(destino)) is None:
            return [f"arquivar-historico: docs/pedidos/{fc.PASTA_DO_ARQUIVO}/ não é pasta real ou o arquivo é link; nada movido"], 2
        try:
            with os.fdopen(fd, "a", encoding="utf-8") as a:
                a.write(corpo)
                a.flush()
                os.fsync(a.fileno())
        except OSError as e:
            return [f"arquivar-historico: falha ao gravar docs/pedidos/{fc.PASTA_DO_ARQUIVO}/{nome} ({fc.nome_seguro(str(e))}); "
                    "pedido intacto, apague o arquivo parcial"], 2
        fora = set(saem)
        resto = [l for i, l in enumerate(linhas) if i not in fora]
        resto.insert(inicio + 1, f"Arquivo: docs/pedidos/{fc.PASTA_DO_ARQUIVO}/{nome} ({len(saem)} linhas do Histórico até {ate}).")
        f.seek(0)
        f.write("\n".join(resto))
        f.truncate()
        tamanho = len(f.getvalue().encode())
    return [f"arquivado: {len(saem)} linhas em docs/pedidos/{fc.PASTA_DO_ARQUIVO}/{nome} ({len(corpo.encode())} bytes); "
            f"pedido com {tamanho} bytes"], 0


def tipo_da_prova(fc, linha):
    """O tipo da prova da linha, pelas formas com que o `forge-check` a lê (TIPOS_DE_PROVA), ou None."""
    return next((tipo for forma, tipo in TIPOS_DE_PROVA.items() if getattr(fc, forma).match(linha)), None)


def data_da_prova(fc, linha):
    """`AAAA-MM-DD HH:MM` da linha, comparável como texto; a sem data vem depois de toda data e fica no pedido."""
    marca = fc.MARCA_DO_HISTORICO.match(linha)
    return " ".join(marca.groups("00:00")) if marca else "sem data"


def provas_que_saem(fc, linhas, ate):
    """Os índices das provas do `## Histórico` antes da primeira posterior a `ate`: o corte é pela posição, porque há prova fora da ordem
    de data e a sequência não pode mudar. O corte para na linha que o `forge-check` ou o `forge_dono` lê, toda ou em parte, como decisão do dono."""
    secao, saem, registro = False, [], fc.modulo_do_bin("forge_dono").LINHA_DO_REGISTRO
    for i, linha in enumerate(linhas):
        if titulo := CABECALHO.match(linha):
            if secao:
                break
            secao = titulo.group(1) == "Histórico"
        elif secao and tipo_da_prova(fc, linha):
            if data_da_prova(fc, linha) > ate or any(
                    fc.e_linha_de_decisao(l) or (m := registro.match(l)) and m["frase"] == fc.FRASE_DO_DONO for l in linha.splitlines()):
                break
            saem.append(i)
    return saem


def ate_que_cabe(fc, provas, folga):
    """O maior `--ate` cujas provas somam até `folga` bytes: a maior data vista antes de a soma passar, só quando uma data maior a fecha."""
    cabe = maior = ""
    for linha in provas:
        if (data := data_da_prova(fc, linha)) > maior:
            cabe, maior = maior, data
        if (folga := folga - len(linha.encode()) - 1) < 0:
            break
    return cabe


def guardar_parte(fc, destino, dados):
    """Grava a parte por temporário, `fsync` e `os.replace`: na queda, ela existe inteira ou não existe."""
    temporario = destino.with_name(".parte.tmp")  # um só basta: a trava é a da pasta dos pedidos
    if os.path.lexists(temporario) and os.lstat(temporario).st_nlink > 1 or (fd := fc.abrir_o_arquivo(temporario)) is None:
        raise ValueError(f"a pasta {fc.PASTA_DO_ARQUIVO}/ dos pedidos não é pasta real ou o temporário da parte é link")
    with os.fdopen(fd, "wb") as arquivo:
        arquivo.truncate(0)  # a sobra de uma queda
        arquivo.write(dados)
        arquivo.flush()
        os.fsync(fd)
    os.replace(temporario, destino)


def tirar_provas(fc, arq, texto, ate):
    """O `texto` do pedido `arq` com as provas até `ate` trocadas pela referência, a parte já no disco. A parte sem referência no pedido é a
    de uma queda ou de um `--voltar`: igual, serve de novo; diferente, recusa."""
    linhas = texto.split("\n")
    saem = provas_que_saem(fc, linhas, ate)
    if not saem:
        raise ValueError(f"nenhuma prova do ## Histórico até {ate}")
    cabeca = (f"# Provas arquivadas do pedido {fc.caminho_impresso(arq.stem)}\n\nProvas do `## Histórico` até {ate}, inteiras e na ordem "
              "(`forge-check arquivar-historico --provas`); `--voltar` as devolve ao pedido.\n\n## Histórico\n")
    dados = (cabeca + "".join(linhas[i] + "\n" for i in saem)).encode()
    if (tamanho := len(dados)) > TETO_DA_PARTE:
        cabe = ate_que_cabe(fc, [linhas[i] for i in saem], TETO_DA_PARTE - len(cabeca.encode()))
        raise ValueError(f"a parte teria {tamanho} bytes, acima de {TETO_DA_PARTE}; o --ate que cabe é {cabe!r}")
    fora = set(saem[1:])
    juntas = "\n".join(linhas[i] for i in sorted(range(len(linhas)), key=lambda i: saem[0] if i in fora else i))
    conferir_troca(fc, arq, texto, juntas)  # antes de gravar: a recusa não deixa parte solta, que travaria o --ate seguinte
    pasta, n = arq.parent / fc.PASTA_DO_ARQUIVO, 1
    while (parte := f"{arq.stem}-historico-{n}.md") + " " in texto:  # citada no pedido: é parte ou arquivo já em uso
        n += 1
    if not os.path.lexists(pasta / parte):
        guardar_parte(fc, pasta / parte, dados)
    elif ler_parte(pasta, parte) != dados:
        raise ValueError(f"{fc.caminho_impresso(parte)} já existe sem referência e com outro conteúdo; repita, na ordem, o --ate de cada parte solta")
    for nivel in (pasta, arq.parent):  # o nome da parte chega ao disco antes de o pedido citá-la
        fd = os.open(nivel, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)
    linhas[saem[0]] = f"{MARCA}{parte} {hashlib.sha256(dados).hexdigest()} ({len(saem)} linhas)"
    return "\n".join(linha for i, linha in enumerate(linhas) if i not in fora)


def conferir_troca(fc, arq, antes, depois):
    """As contagens por tipo, se o pedido `depois` dá aos leitores as mesmas provas e as mesmas bases da conferência, na mesma sequência,
    e o mesmo conjunto de linhas que o `antes`, com as partes relidas do disco; senão ValueError."""
    textos = [expandir(texto, arq) for texto in (antes, depois)]
    provas = [[(tipo, linha) for linha in fc.secoes_por(texto, CABECALHO).get("Histórico", []) if (tipo := tipo_da_prova(fc, linha))]
              for texto in textos]
    if provas[0] != provas[1] or sorted(textos[0].split("\n")) != sorted(textos[1].split("\n")):
        raise ValueError("a sequência das provas ou o conjunto das linhas mudaria")
    if fc.bases_do_pedido(textos[0]) != fc.bases_do_pedido(textos[1]):
        raise ValueError("o ponto de partida da próxima conferência mudaria: há `conferida` ou base do dono entre as provas; mova antes até ela")
    quantas = [[tipo for tipo, _ in lista].count for lista in provas]
    return [f"{tipo}: {quantas[0](tipo)} antes, {quantas[1](tipo)} depois" for tipo in TIPOS_DE_PROVA.values()]


def cmd_mover_provas(fc, raiz, pedido, ate, voltar):
    """v052 E900.1417 (corte 3): `--provas --ate` leva as provas antigas do pedido para uma parte e deixa a referência no lugar da primeira;
    `--voltar` põe no lugar da referência as linhas da parte, que fica no disco. Com a trava do pedido; recusa ou queda o deixa igual. (linhas, rc)."""
    def recusa(motivo):
        return [f"arquivar-historico: {fc.nome_seguro(motivo)}; nada movido"], 2
    if voltar and ate:
        return recusa("--voltar não aceita --ate: traz de volta todas as partes")
    if not voltar and not re.fullmatch(HORA_DO_ATE, ate):
        return recusa("--provas pede --ate na forma 'AAAA-MM-DD HH:MM'")
    if ate > (datetime.datetime.now() - datetime.timedelta(days=DIAS_NO_PEDIDO)).strftime("%Y-%m-%d %H:%M"):
        return recusa(f"--ate a menos de {DIAS_NO_PEDIDO} dias: as provas recentes ficam no pedido")
    arq = fc.pedido_para_anotar(raiz, pedido)
    if arq is None or arq.is_symlink():
        return recusa(f"pedido {pedido} ausente, fora de docs/pedidos/ ou link (use o id)")
    try:
        with fc.pedido_travado(arq) as f:
            texto = f.read()
            if voltar and MARCA not in texto:
                return recusa("nenhuma prova arquivada no pedido")
            novo = expandir(texto, arq) if voltar else tirar_provas(fc, arq, texto, ate)
            contagens = conferir_troca(fc, arq, texto, novo)
            f.seek(0)
            f.write(novo)
            f.truncate()
    except (OSError, ValueError) as erro:  # o `pedido_travado` só troca o arquivo na saída sem erro
        return recusa(str(erro))
    return [f"arquivar-historico: feito; pedido com {len(novo.encode())} bytes", *contagens], 0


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
