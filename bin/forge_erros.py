"""Forge: erros pela ferramenta (docs/arquitetura/erros-pela-ferramenta.md), sem rede: P1 (E14.856), regras 1 e 4; P2 (E14.1057), 2 e 3.
Só o `ao_anotar` grava (o quadro, sob a trava dele). O texto lido é entrada não confiável: dele só saem chave, data, classe e ID."""
import datetime
import functools
import hashlib
import importlib.machinery
import importlib.util
import os
import re
import stat
import subprocess
import sys
import tempfile
from pathlib import Path

# As classes do `CLASSES_DE_FALHA` do bin/forge-check, na mesma ordem; no P6 o catálogo inteiro vem para cá e o forge-check o importa.
CLASSES = ("decisao", "etapa", "escopo", "prova", "base", "forma", "citacao", "implementacao", "ambiente", "hora", "consentimento",
           "estado", "outra")
AUTORES_DE_FALHA = ("jarvis", "destino", "conferente", "ferramenta")
AUTOR_DA_RETRO, LIMIAR_DO_REPETIDO = "Autor: forge:agile-coach", 2  # a 2ª anotação da mesma classe desde o último conserto dela já é repetida
agora = datetime.datetime.now  # o relógio do teto do fim da janela; os testes o fixam
TETO, TETO_DO_HISTORICO = 1_000_000, 8_000_000  # bytes de um pedido ou de uma retro; o historico.md do quadro só cresce
# DECISÃO DO DONO 21/12 (release-0.50.4 E3.4, O1, afrouxa R-CONFORMIDADE): o pedido lê até 2 MB até 10/01/2027, pelo relógio do
# sistema em UTC (`hoje`) e sem variável que adie, nem o fuso; no dia 11 volta ao TETO sozinho. O arquivamento do registro é o
# cartão ARQUIVAR-REGISTRO-PEDIDO-GRANDE.
TETO_AMPLIADO, FIM_DO_AMPLIADO = 2_000_000, datetime.date(2027, 1, 10)
VERSAO = re.compile(r"(\d+)\.(\d+)\.(\d+)")
DATA_DA_LINHA = re.compile(r"- (\d{4}-\d{2}-\d{2} \d{2}:\d{2}): ")
# As marcas do v048 (E14.852), só abrindo o texto depois da hora ou uma frase (`. `, `; `, `(`, outra hora), sem `-` nem letra colada,
# fora de crase (v049 E1.845): a narração que só cita a marca não é erro. Em texto livre, `ERRO-<AUTOR>: <texto>` em qualquer
# ponto da linha também conta, sem `-`, letra ou aspa colada antes (v049 E1.1096); `0 ERRO-JARVIS)` e `ERRO-JARVIS:,` não.
MARCA_DE_ERRO = re.compile(r"(?:^|[.;] |\(|\b\d{2}:[\dx]{2}: )(?:(?:ERRO-[A-Z]+|ESCAPE|CONGELAMENTO)(?![-\w])|ERRO DE )"
                           r"|(?<![-\w'\"])ERRO-[A-Z]+: ")
CITADO = re.compile(r"`[^`]*`")
LINHA_DE_ERRO = re.compile(r"- \d{4}-\d{2}-\d{2} \d{2}:\d{2}: ERRO-([A-Z]+): ([a-z]+): .+\. Prevenção: .+")
JANELA = re.compile(r"Janela: (\d{4}-\d{2}-\d{2} \d{2}:\d{2}) a (\d{4}-\d{2}-\d{2} \d{2}:\d{2})")
LINHA_DA_RETRO = re.compile(r"\|\s*([\w.-]+@\d{4}-\d{2}-\d{2} \d{2}:\d{2}#[0-9a-f]{8})\s*\|\s*([a-z]+)\s*\|")
FORA_DO_NOME = re.compile(r"[^\w.-]")  # o nome do pedido na chave e no motivo: o que a LINHA_DA_RETRO lê de volta, sem controle
# o arquivado só conta se mantiver o cabeçalho `## Histórico` (as linhas de erro são lidas só sob ele)
DO_ARQUIVO = re.compile(r"-historico-\d+$")  # docs/pedidos/arquivo/<id>-historico-<n>.md (v051 E2.2): a chave segue a do <id>
FORA_DO_CAMINHO = re.compile(r"[^\w./-]")  # o caminho do diff no motivo: sem controle nem espaço
DESTINO_DO_CARTAO, FECHADAS, TETO_DAS_ARMADILHAS = "Pronto para fazer", ("pronto", "fechado sem entrega"), 5  # regra 3: 5 na sessão
CARTAO_DE_ERRO = re.compile(r"ERRO-([A-Z]+)-(\d+)")
MARCA_DO_CONSERTO = re.compile(r"conserta: (ERRO-[A-Z]+-\d+)")  # o comentário do teste que conserta o cartão
LINHA_DO_CONSERTO = re.compile(r"(?:- )?conserto: (ERRO-[A-Z]+-\d+) · teste: (\S+) · base: ([0-9a-f]{40}) falha · head: passa")
CONSERTO = re.compile(r"\|\s*(\d{4}-\d{2}-\d{2})T(\d{2}:\d{2})[^|]*\|\s*ERRO-([A-Z]+)-\d+\s*\|[^|]*\|\s*Pronto\s*\|")


def ler(arq, teto=TETO):
    """Texto do arquivo aberto uma vez, sem seguir link nem travar em FIFO, só arquivo regular e até `teto` bytes; senão None."""
    return None if (dados := ler_bytes(arq, teto)) is None else dados.decode("utf-8", errors="replace")


def ler_bytes(arq, teto=TETO):
    """Os bytes do `ler`, lidos num descritor só: quem mede o tamanho mede o que leu (v049 E1.2068), sem 2.º stat pelo caminho."""
    try:
        descritor = os.open(arq, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except OSError:
        return None
    if not stat.S_ISREG(os.fstat(descritor).st_mode):  # antes do fdopen, que recusa pasta com exceção
        os.close(descritor)
        return None
    with os.fdopen(descritor, "rb") as fonte:
        dados = fonte.read(teto + 1)
    return dados if len(dados) <= teto else None


def hoje():
    """A data em UTC, o relógio do vencimento do teto ampliado: o fuso do processo (TZ) não o adia (release-0.50.4 E3.4, A1)."""
    return datetime.datetime.now(datetime.timezone.utc).date()


def teto_do_pedido(depois=TETO):
    """Bytes de um pedido ou de um histórico arquivado: o TETO_AMPLIADO até o FIM_DO_AMPLIADO (UTC), inclusive; vencido, `depois`, o
    teto de sempre de quem lê (o `forge-check` passa o dele, v049 E1.3650)."""
    return TETO_AMPLIADO if hoje() <= FIM_DO_AMPLIADO else depois


def _data(texto):
    try:
        return datetime.datetime.strptime(texto, "%Y-%m-%d %H:%M")
    except ValueError:
        return None


def erros_dos_pedidos(raiz):
    """([dict(chave `<pedido>@<data hora>#<sha8>`, quando, classe da linha ou None)], [motivo]) das linhas de erro do `## Histórico`."""
    erros, motivos = [], []
    pasta = Path(raiz, "docs", "pedidos")
    teto = teto_do_pedido()
    aviso = teto * 9 // 10  # v049 E1.1975: acima de 90% do teto o pedido avisa, antes de a recusa travar a retro
    for arq in sorted(a for a in [*pasta.glob("*.md"), *pasta.glob("arquivo/*.md")] if not a.name.startswith("_")):
        pedido, onde = arq.stem, FORA_DO_NOME.sub("?", arq.name)
        if arq.parent != pasta:  # o histórico arquivado (v051 E2.1): mesmo teto por arquivo, chave do pedido de origem
            pedido, onde = DO_ARQUIVO.sub("", pedido), f"arquivo/{onde}"
        if (dados := ler_bytes(arq, teto)) is None:
            motivos.append(f"pedido {onde}: ilegível (link, pasta ou acima de {teto} bytes; se for o tamanho, arquive o Histórico)")
            continue
        texto = dados.decode("utf-8", errors="replace")
        if (tamanho := len(dados)) > aviso:  # os bytes lidos, não o texto recodificado (o U+FFFD dá 3 por byte inválido)
            print(f"aviso: pedido {onde} perto do teto ({tamanho} de {teto} bytes); arquive o Histórico", file=sys.stderr)
        secao = None
        for linha in texto.splitlines():
            secao = linha.strip() if linha.startswith("## ") else secao
            d = DATA_DA_LINHA.match(linha)
            if secao != "## Histórico" or not d or not MARCA_DE_ERRO.search(CITADO.sub("`", linha[d.end():])) or (quando := _data(d.group(1))) is None:
                continue
            m = LINHA_DE_ERRO.fullmatch(linha.rstrip())
            valida = m and m.group(1).lower() in AUTORES_DE_FALHA and m.group(2) in CLASSES and m.group(2) != "outra"
            chave = f"{FORA_DO_NOME.sub("?", pedido)}@{d.group(1)}#{hashlib.sha256(linha.rstrip().encode()).hexdigest()[:8]}"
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


LIMITE_DO_GIT_S = 60  # os 5 s do `git()` do forge-check são os de um hook


@functools.cache
def _forge_check():
    """O bin/forge-check vizinho como módulo (trava, leitura e linha do quadro, catálogo), carregado só por quem o usa."""
    carregador = importlib.machinery.SourceFileLoader("forge_check_erros", str(Path(__file__).resolve().parent / "forge-check"))
    modulo = importlib.util.module_from_spec(importlib.util.spec_from_loader(carregador.name, carregador))
    carregador.exec_module(modulo)
    modulo.GIT_TIMEOUT_S = LIMITE_DO_GIT_S
    return modulo


def _git(raiz, *args):
    """O `git()` do forge-check na `raiz` (v049 E1.3700): não roda programa definido na cópia lida nem herda as GIT_* de quem chama."""
    codigo, saida = _forge_check().git(str(raiz), *args, bruto=True)  # bytes: CR fica dentro da linha
    return subprocess.CompletedProcess(args, codigo, saida.decode(errors="replace"))  # sem a tradução do modo texto


def erros_abertos(fc, texto):
    """[(ID, classe)] dos cartões `ERRO-<CLASSE>-<n>` do quadro fora de Pronto e de "Fechado sem entrega", na ordem do quadro."""
    saida, secao = [], None
    for linha in texto.split("\n"):
        secao = fc._sem_acento(fc.nome_da_secao(linha[3:])) if linha.startswith("## ") else secao
        if secao not in FECHADAS and (c := fc.celulas_de_cartao(linha)) and (m := CARTAO_DE_ERRO.fullmatch(c[0])):
            saida.append((c[0], m.group(1).lower()))
    return saida


def _trocar_o_quadro(raiz, texto):
    """Grava o KANBAN.md por temporário na mesma pasta e `os.replace`, como o `mover_no_quadro` do forge-check."""
    tmp_fd, tmp = tempfile.mkstemp(dir=raiz, prefix=".KANBAN.")
    try:
        with os.fdopen(tmp_fd, "w", encoding="utf-8") as f:
            f.write(texto)
        os.chmod(tmp, 0o644)
        os.replace(tmp, raiz / "KANBAN.md")
    except BaseException:
        os.unlink(tmp)
        raise


def ao_anotar(raiz, pedido, classe):
    """Regra 2: na LIMIAR_DO_REPETIDO-ésima anotação da `classe` desde o último conserto dela e sem cartão dela aberto, põe o cartão
    `ERRO-<CLASSE>-<n>` (n: o maior já usado mais 1) na 1ª linha de "Pronto para fazer" e o registra no historico.md, sob a trava
    do quadro. O título só tem classe, contagem, data e catálogo (nada do texto do pedido). Devolve (ID ou None, aviso ou None)."""
    if classe not in CLASSES:
        return None, None
    ultimo = max((q for c, q in consertos(raiz) if c == classe and q), default=None)
    desde = sorted(e["quando"] for e in erros_dos_pedidos(raiz)[0] if e["classe"] == classe and (ultimo is None or e["quando"] >= ultimo))
    if len(desde) < LIMIAR_DO_REPETIDO:
        return None, None
    fc, raiz, hist, intacto = _forge_check(), Path(raiz), Path(raiz, "docs", "kanban", "historico.md"), "quadro intacto"
    try:
        fd = None if (fora := fc.kanban_de_fora(raiz)) else fc.travar_o_quadro(raiz)  # A15: a trava cria .forge/run; sem ela, só lê
        try:
            atual, erro = fc._ler_regular(raiz / "KANBAN.md", estrito=True)
            if erro or hist.is_symlink():
                return None, f"{'KANBAN.md ' + erro if erro else 'docs/kanban/historico.md é link simbólico'}; quadro intacto"
            if any(c == classe for _, c in erros_abertos(fc, atual)):
                return None, None
            if fora:
                return None, f"{fora}; {intacto}"
            usados = CARTAO_DE_ERRO.findall(fc.chave_do_cartao(atual + (ler(hist, TETO_DO_HISTORICO) or "")).upper())  # casa como o linha_movida
            cartao = f"ERRO-{classe.upper()}-{1 + max((int(n) for c, n in usados if c == classe.upper()), default=0)}"
            hora = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
            titulo = re.sub(r"[;=|·]", ",", f"Erro repetido: {classe} ({len(desde)} anotações desde {desde[0]:%Y-%m-%d}), evita: "
                                               f"{fc.CLASSES_DE_FALHA[classe]}")[:fc.TETOS_DO_MOVIMENTO["titulo"]].strip()
            atributos = {"titulo": titulo, **({"pedido": pedido} if fc.PEDIDO_DO_ATRIBUTO.fullmatch(pedido or "") else {})}
            obs = f"ao_anotar: {len(desde)} anotações de {classe} desde o último conserto"
            texto, aviso = fc.linha_movida(atual, cartao, DESTINO_DO_CARTAO, hora, obs, atributos)
            if texto is None:
                return None, aviso
            linhas = texto.split("\n")
            i = next(k for k, l in enumerate(linhas) if (c := fc.celulas_de_cartao(l)) and c[0] == cartao)
            nova, topo = linhas.pop(i), i
            while fc.celulas_de_cartao(linhas[topo - 1]):  # sobe até a 1ª linha de cartão da tabela de destino
                topo -= 1
            linhas.insert(topo, nova)
            _trocar_o_quadro(raiz, "\n".join(linhas))
            marca, intacto = fc.MARCA_DE_ATRIBUTOS + "; ".join(f"{k}={v}" for k, v in atributos.items()), f"{cartao} no quadro, fora do historico.md"
            fc.acrescentar_ao_arquivo(hist, f"| {hora} | {cartao} | — | {DESTINO_DO_CARTAO} | {obs}{marca} |\n",
                                      "| Data/hora | Cartão | De | Para | Motivo |\n|---|---|---|---|---|\n")
        finally:
            if fd is not None:
                os.close(fd)
    except OSError as e:
        return None, f"{fc.caminho_impresso(e.filename or 'KANBAN.md')}: {fc.sem_controle(e.strerror or str(e))}; {intacto}"
    return cartao, None


def armadilhas(raiz, repo, teto=TETO_DAS_ARMADILHAS):
    """Regra 3: até `teto` linhas `ID · evita: <catálogo>` dos cartões de erro abertos do KANBAN.md da `raiz`, sem os que têm a marca
    `conserta: <ID>` na origin/develop do `repo` (um `git grep`, sem rede). Nada do título nem da Obs. sai daqui (injeção).
    Quadro ilegível ou git que falha: []."""
    texto, fc = ler(Path(raiz, "KANBAN.md")), _forge_check()
    try:
        r = _git(repo, "grep", "--text", "-h", "-o", "-E", "-e", r"conserta: ERRO-[A-Z]+-[0-9]+", "origin/develop", "--")
    except (OSError, subprocess.SubprocessError):
        return []
    if texto is None or r.returncode not in (0, 1):  # rc 1: nenhuma marca
        return []
    abertos = [(i, c) for i, c in erros_abertos(fc, texto) if c in CLASSES and c != "outra"]
    consertados = set(MARCA_DO_CONSERTO.findall(r.stdout))
    return [f"{i} · evita: {fc.CLASSES_DE_FALHA[c]}" for i, c in abertos if i not in consertados][:teto]


def conserto_sem_vermelho(raiz, base, ref, parecer_qa, quadro=None):
    """Regra 2: os motivos (vazia passa) do diff merge-base(`base`, `ref`)..`ref` do repositório `raiz` que acrescenta a marca
    `conserta: ERRO-<CLASSE>-<n>`. Cada marca pede o cartão no KANBAN.md ou no historico.md do `quadro` (padrão: `raiz`) e, no
    `parecer_qa`, a linha `conserto: <ID> · teste: <arquivo da marca> · base: <merge-base> falha · head: passa`. Git que falha recusa."""
    try:  # base e ref depois do --end-of-options: valor que começa com `-` não vira opção do git
        if (mb := _git(raiz, "merge-base", "--end-of-options", base, ref)).returncode:
            return [f"conserto: git merge-base saiu com {mb.returncode}; recuso"]
        mb = mb.stdout.strip()
        opcoes = ("--text", "--no-textconv", "--no-color", "--no-ext-diff", "--no-renames", "-U0", "--src-prefix=a/",
                  "--dst-prefix=b/")
        if (diff := _git(raiz, "diff", *opcoes, "--end-of-options", mb, ref, "--")).returncode:
            return [f"conserto: git diff saiu com {diff.returncode}; recuso"]
    except (OSError, subprocess.SubprocessError) as e:
        return [f"conserto: git não rodou ({type(e).__name__}); recuso"]
    marcas, arquivo, cabecalho = [], None, False
    for linha in diff.stdout.split("\n"):  # só a quebra do git: splitlines partiria a linha `+` em FF, U+2028 ou U+0085
        if linha.startswith("diff --git "):
            cabecalho = True
        elif cabecalho and linha.startswith("+++ "):
            arquivo = linha[6:] if linha.startswith("+++ b/") else linha[4:]  # nome citado pelo git não casa a linha do QA: recusa
        elif linha.startswith("@@"):
            cabecalho = False
        elif linha.startswith("+"):
            marcas += [(m, arquivo) for m in MARCA_DO_CONSERTO.findall(linha)]
    q = Path(quadro or raiz)
    existem = {m.group(0) for t in (ler(q / "KANBAN.md"), ler(q / "docs" / "kanban" / "historico.md", TETO_DO_HISTORICO))
               for m in CARTAO_DE_ERRO.finditer(t or "")}
    qa = {m.groups() for l in (ler(parecer_qa or "") or "").splitlines() if (m := LINHA_DO_CONSERTO.fullmatch(l.strip()))}
    motivos = []
    for cartao, arq in dict.fromkeys(marcas):
        if cartao not in existem:
            motivos.append(f"conserto: {FORA_DO_CAMINHO.sub("?", arq)} marca {cartao}, que não existe no quadro; recuso")
        elif (cartao, arq, mb) not in qa:
            motivos.append(f"conserto: falta no parecer de QA `conserto: {cartao} · teste: {FORA_DO_CAMINHO.sub("?", arq)} · base: {mb} "
                           f"falha · head: passa`; recuso")
    return motivos
