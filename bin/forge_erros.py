"""Forge: erros pela ferramenta, P1 (E14.856; docs/arquitetura/erros-pela-ferramenta.md, regras 1 e 4), só leitura e sem rede.
O texto lido (pedidos, retros, quadro) é entrada não confiável e dele só saem chave, data e classe. Chamadores: P3, P4, P6 e P7."""
import datetime
import hashlib
import os
import re
import stat
from pathlib import Path

# As classes do `CLASSES_DE_FALHA` do bin/forge-check, na mesma ordem; no P6 o catálogo inteiro vem para cá e o forge-check o importa.
CLASSES = ("decisao", "etapa", "escopo", "prova", "base", "forma", "citacao", "implementacao", "ambiente", "hora", "consentimento",
           "estado", "outra")
AUTORES_DE_FALHA = ("jarvis", "destino", "conferente", "ferramenta")
AUTOR_DA_RETRO, LIMIAR_DO_REPETIDO = "Autor: forge:agile-coach", 2  # a 2ª anotação da mesma classe desde o último conserto dela já é repetida
agora = datetime.datetime.now  # o relógio do teto do fim da janela; os testes o fixam
TETO, TETO_DO_HISTORICO = 1_000_000, 8_000_000  # bytes de um pedido ou de uma retro; o historico.md do quadro só cresce
VERSAO = re.compile(r"(\d+)\.(\d+)\.(\d+)")
DATA_DA_LINHA = re.compile(r"- (\d{4}-\d{2}-\d{2} \d{2}:\d{2}): ")
MARCA_DE_ERRO = re.compile(r"ERRO-[A-Z]+|ERRO DE |ESCAPE|CONGELAMENTO")  # as marcas da classificação do v048 (E14.852)
LINHA_DE_ERRO = re.compile(r"- \d{4}-\d{2}-\d{2} \d{2}:\d{2}: ERRO-([A-Z]+): ([a-z]+): .+\. Prevenção: .+")
JANELA = re.compile(r"Janela: (\d{4}-\d{2}-\d{2} \d{2}:\d{2}) a (\d{4}-\d{2}-\d{2} \d{2}:\d{2})")
LINHA_DA_RETRO = re.compile(r"\|\s*([\w.-]+@\d{4}-\d{2}-\d{2} \d{2}:\d{2}#[0-9a-f]{8})\s*\|\s*([a-z]+)\s*\|")
FORA_DO_NOME = re.compile(r"[^\w.-]")  # o nome do pedido na chave e no motivo: o que a LINHA_DA_RETRO lê de volta, sem controle
CONSERTO = re.compile(r"\|\s*(\d{4}-\d{2}-\d{2})T(\d{2}:\d{2})[^|]*\|\s*ERRO-([A-Z]+)-\d+\s*\|[^|]*\|\s*Pronto\s*\|")


def ler(arq, teto=TETO):
    """Texto do arquivo aberto uma vez, sem seguir link nem travar em FIFO, só arquivo regular e até `teto` bytes; senão None."""
    try:
        descritor = os.open(arq, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except OSError:
        return None
    if not stat.S_ISREG(os.fstat(descritor).st_mode):  # antes do fdopen, que recusa pasta com exceção
        os.close(descritor)
        return None
    with os.fdopen(descritor, "rb") as fonte:
        dados = fonte.read(teto + 1)
    return dados.decode("utf-8", errors="replace") if len(dados) <= teto else None


def _data(texto):
    try:
        return datetime.datetime.strptime(texto, "%Y-%m-%d %H:%M")
    except ValueError:
        return None


def erros_dos_pedidos(raiz):
    """([dict(chave `<pedido>@<data hora>#<sha8>`, quando, classe da linha ou None)], [motivo]) das linhas de erro do `## Histórico`."""
    erros, motivos = [], []
    for arq in sorted(a for a in Path(raiz, "docs", "pedidos").glob("*.md") if not a.name.startswith("_")):
        if (texto := ler(arq)) is None:
            motivos.append(f"pedido {FORA_DO_NOME.sub("?", arq.name)}: ilegível (link, pasta ou acima de {TETO} bytes)")
            continue
        secao = None
        for linha in texto.splitlines():
            secao = linha.strip() if linha.startswith("## ") else secao
            d = DATA_DA_LINHA.match(linha)
            if secao != "## Histórico" or not d or not MARCA_DE_ERRO.search(linha) or (quando := _data(d.group(1))) is None:
                continue
            m = LINHA_DE_ERRO.fullmatch(linha.rstrip())
            valida = m and m.group(1).lower() in AUTORES_DE_FALHA and m.group(2) in CLASSES and m.group(2) != "outra"
            chave = f"{FORA_DO_NOME.sub("?", arq.stem)}@{d.group(1)}#{hashlib.sha256(linha.rstrip().encode()).hexdigest()[:8]}"
            erros.append({"chave": chave, "quando": quando, "classe": m.group(2) if valida else None})
    return list({e["chave"]: e for e in erros}.values()), motivos  # a anotação dupla (mesma linha no mesmo minuto) conta uma vez


def retro(raiz, versao):
    """A retro de erros da `versao`: dict(inicio, fim, classes={chave: classe}), ou o motivo (str) de ela não valer."""
    if not VERSAO.fullmatch(versao or ""):
        return f"versão {versao!r} fora da forma <n>.<n>.<n>"
    nome = f"docs/retrospectivas/erros-{versao}.md"
    if (texto := ler(Path(raiz, nome))) is None:
        return f"{nome}: ausente ou ilegível (link, pasta ou acima de {TETO} bytes)"
    linhas = texto.splitlines() + ["", ""]
    if linhas[0].strip() != AUTOR_DA_RETRO:
        return f"{nome}: a 1ª linha não é `{AUTOR_DA_RETRO}`"
    j = JANELA.fullmatch(linhas[1].strip())
    inicio, fim = (_data(j.group(1)), _data(j.group(2))) if j else (None, None)
    if inicio is None or fim is None or fim < inicio or fim > agora():
        return f"{nome}: a 2ª linha não é `Janela: AAAA-MM-DD HH:MM a AAAA-MM-DD HH:MM`, com o fim depois do início e não no futuro"
    return {"inicio": inicio, "fim": fim, "classes": {m.group(1): m.group(2) for l in linhas if (m := LINHA_DA_RETRO.match(l.strip()))}}


def versoes_com_retro(raiz):
    """As versões (tuplas, em ordem) com `erros-<n>.<n>.<n>.md` em docs/retrospectivas/."""
    return sorted(tuple(map(int, m.groups())) for a in Path(raiz, "docs", "retrospectivas").glob("erros-*.md")
                  if (m := VERSAO.fullmatch(a.name[len("erros-"):-len(".md")])))


def anterior(raiz, versao):
    """A maior versão com retro de erros abaixo da `versao` (já validada), ou None."""
    menores = [v for v in versoes_com_retro(raiz) if v < tuple(map(int, versao.split(".")))]
    return ".".join(map(str, menores[-1])) if menores else None


def janela(raiz, versao, erros=None):
    """(retro ou None, erros da janela, motivos): do `fim` da retro anterior (exclusive) ou do início declarado até o fim declarado."""
    if isinstance(r := retro(raiz, versao), str):
        return None, [], [r]
    erros, motivos = erros_dos_pedidos(raiz) if erros is None else (erros, [])
    ra = retro(raiz, ant) if (ant := anterior(raiz, versao)) else None
    if isinstance(ra, str):
        return None, [], motivos + [ra]
    desde = (lambda q: ra["fim"] < q) if ra else (lambda q: r["inicio"] <= q)  # o fim cobre o anotado até agora (segurança A3)
    motivos += [f"erro {e['chave']}: depois do fim da janela ({versao})" for e in erros if desde(q := e["quando"]) and r["fim"] < q <= agora()]
    return r, [e for e in erros if desde(e["quando"]) and e["quando"] <= r["fim"]], motivos


def falta_na_retro(raiz, versao):
    """Regra 1: por que a promoção da `versao` não passa (vazia passa): erro da janela sem linha na retro ou fora do catálogo."""
    r, dentro, motivos = janela(raiz, versao)
    for erro in dentro:
        if (classe := r["classes"].get(erro["chave"])) not in CLASSES:
            motivos.append(f"erro {erro['chave']}: {'fora da retro' if classe is None else 'classe fora do catálogo'} ({versao})")
    return motivos


def consertos(raiz):
    """[(classe, quando)] dos cartões `ERRO-<CLASSE>-<n>` movidos para Pronto no docs/kanban/historico.md."""
    texto = ler(Path(raiz, "docs", "kanban", "historico.md"), TETO_DO_HISTORICO) or ""
    return [(m.group(3).lower(), _data(f"{m.group(1)} {m.group(2)}")) for l in texto.splitlines() if (m := CONSERTO.match(l))]


def repetidos(erros, consertos_):
    """Regra 4: as chaves da k-ésima anotação da classe desde o último conserto dela, k >= LIMIAR; sem classe ou `outra` não conta."""
    contam = [e for e in erros if e["classe"] in CLASSES and e["classe"] != "outra"]
    eventos = sorted([(q, 0, c, "") for c, q in consertos_ if q] + [(e["quando"], 1, e["classe"], e["chave"]) for e in contam])
    conta, saida = {}, set()
    for _, e_erro, classe, chave in eventos:  # o conserto da mesma hora vem antes do erro
        conta[classe] = conta.get(classe, 0) + 1 if e_erro else 0
        if e_erro and conta[classe] >= LIMIAR_DO_REPETIDO:
            saida.add(chave)
    return saida


def linha_do_pr_main(raiz, versao):
    """Regra 4: (linha ou None se a leitura falha, motivos) do PR da main; repetidos recalculados, a classe antiga vem das retros."""
    todos, motivos = erros_dos_pedidos(raiz)
    r, dentro, faltas = janela(raiz, versao, todos)
    ant = anterior(raiz, versao) if r else None
    ra, dentro_ant, faltas_ant = janela(raiz, ant, todos) if ant else (True, [], [])
    if r is None or ra is None or motivos:
        return None, motivos + faltas + faltas_ant
    retros = [t for v in versoes_com_retro(raiz) if isinstance(t := retro(raiz, ".".join(map(str, v))), dict)]
    tabela = {chave: classe for t in retros for chave, classe in t["classes"].items()}
    rep = repetidos([dict(e, classe=e["classe"] or tabela.get(e["chave"])) for e in todos], consertos(raiz))
    antes = f"versão anterior {ant}: {sum(e['chave'] in rep for e in dentro_ant)} repetidos" if ant else "versão anterior: sem retro de erros"
    return (f"Erros da versão {versao}: {len(dentro)} anotados, {sum(e['chave'] in rep for e in dentro)} repetidos "
            f"(2ª em diante do mesmo tipo sem conserto); {antes}."), []
