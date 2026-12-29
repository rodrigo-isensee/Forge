"""Forge: `forge-check voltas` (T-1, M13) e `forge-check esperas` (M14b) (FILA-31 F6, 0.45.7 E5.4): o vai e volta de cada pedido e
quanto tempo cada cartão esperou o dono ou uma credencial, lidos de docs/kanban, docs/briefs e docs/pedidos. Só leitura, sem rede, só
biblioteca padrão.

Importado pelo `bin/forge-check` só quando um desses dois roda. `ctx` traz do forge-check os nomes que ele divide com `retro`, `medida`,
`transcricao custo` e o quadro (`_sem_acento`, `_ler_tabela`, `_hora`, `_minutos`, `_numero`, `ISO8601`, `rodadas_de_brief`,
`relogios_do_cartao`, `tipo_da_espera`, `linhas_da_secao`, `cartoes_do_pedido`, `nome_seguro`, `sem_controle`, `COLUNAS_NA_DEVELOP`
e `tempo_ativo`, de forge_medidas, para as linhas `entrega:` e `grande:` do `voltas --tempo`).
VOLTAS-NAO-MEDIDO-NO-V049: as voltas do pedido também saem dos briefs de volta (docs/briefs) selados e provados no `## Histórico`.
"""
import datetime
import hashlib
import os
import re
import stat
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from forge_check_provas import ParteInvalida, expandir, expandir_com_aviso  # noqa: E402


# ---- voltas (T-1, M13): o vai e volta lido do disco, só leitura ----
RANGO_DA_COLUNA = {"em andamento": 1, "conferencia": 2, "review": 3}  # colunas em que voltar é andar para trás


def classificar_volta(de, para, motivo, ctx):
    """Tipo da volta de uma transição do quadro, por padrão fixo de colunas e motivo; None se não é volta;
    `nao-classificado` se anda para trás fora do vocabulário (nunca some)."""
    _sem_acento = ctx["_sem_acento"]
    d, p, m = _sem_acento(de), _sem_acento(para), _sem_acento(motivo)
    if d == "conferencia" and p == "review":
        return "conferencia" if "nao cumpriu" in m else "revalidacao" if "revalida" in m else None
    if d == "review" and "reprov" in m:
        return "review"
    if d == "em andamento" and p == "aguardando o dono" and ("barrad" in m or "hook" in m):
        return "barrada"
    if d in RANGO_DA_COLUNA and p in RANGO_DA_COLUNA and RANGO_DA_COLUNA[p] < RANGO_DA_COLUNA[d]:
        return "nao-classificado"
    return None


TIPOS_DE_VOLTA = ("brief", "conferencia", "review", "revalidacao", "barrada", "nao-classificado")


def _fecha_volta(coluna, de, para, ctx):
    """A volta que saiu de `coluna` termina quando o cartão chega a ela; no fluxo paralelo (VV-4) o cartão sai de Em
    andamento direto para Review e nunca passa por Conferência: aí a volta termina nessa chegada a Review, ou na
    entrada em QA ou Integração."""
    _sem_acento = ctx["_sem_acento"]
    d, p = _sem_acento(de), _sem_acento(para)
    if p == coluna or p in ("qa", "integracao"):
        return True
    return coluna == "conferencia" and p == "review" and d not in ("conferencia", "review")


def voltas_do_cartao(movimentos, ctx):
    """De [(hora, de, para, motivo)] em ordem de hora: ([(tipo, hora, minutos|None)], minutos de construção|None).
    Minutos da volta: da linha dela até a próxima do cartão que volta à coluna de onde ela saiu, ou que fecha o fluxo
    paralelo (`_fecha_volta`) (None: ainda aberta);
    saída da mesma coluna dentro de uma volta dela ainda aberta não abre outra (a janela é uma só).
    Construção: da primeira entrada em Em andamento até a primeira saída dele para a Conferência."""
    _sem_acento, _minutos = ctx["_sem_acento"], ctx["_minutos"]
    voltas, abertas = [], {}  # abertas: coluna de saída -> hora em que a volta que saiu dela termina (None: aberta)
    for i, (hora, de, para, motivo) in enumerate(movimentos):
        tipo = classificar_volta(de, para, motivo, ctx)
        if tipo:
            coluna = _sem_acento(de)
            if coluna in abertas and (abertas[coluna] is None or hora < abertas[coluna]):
                continue  # mesma saída já contada: a janela é uma só
            volta = next((h for h, d2, p, _ in movimentos[i + 1:] if _fecha_volta(coluna, d2, p, ctx)), None)
            abertas[coluna] = volta
            voltas.append((tipo, hora, _minutos(hora, volta) if volta else None))
    inicio = next((h for h, _, p, _ in movimentos if _sem_acento(p) == "em andamento"), None)
    fim = next((h for h, d, p, _ in movimentos if inicio and h >= inicio and _sem_acento(d) == "em andamento"
                and _sem_acento(p) == "conferencia"), None)
    return voltas, (_minutos(inicio, fim) if inicio and fim else None)


META_PRONTO_ATE_DEVELOP = 30  # minutos (D-4)


def _uniao_de_minutos(janelas):
    """Minutos da união de [(inicio, fim)]: janelas que se sobrepõem contam uma vez."""
    total, fim = 0.0, None
    for ini, f in sorted(janelas):
        if fim is None or ini >= fim:
            total += (f - ini).total_seconds() / 60
        elif f > fim:
            total += (f - fim).total_seconds() / 60
        fim = f if fim is None or f > fim else fim
    return round(total, 1)


def reversoes_do_pedido(arquivo, ctx):
    """L11 (OK-6): quantas linhas do `## Histórico` do pedido dizem `suposição revertida`; 0 se o pedido não abre. Só leitura."""
    _sem_acento, linhas_da_secao = ctx["_sem_acento"], ctx["linhas_da_secao"]
    try:
        texto = expandir(Path(arquivo).read_text(encoding="utf-8", errors="replace"), arquivo)  # da parte inválida, o `historico:` já avisou
    except OSError:
        return 0
    return sum(1 for linha in linhas_da_secao(texto, "Histórico") if "suposicao revertida" in _sem_acento(linha))


# ---- A15 (TEMPO-A): `voltas --tempo`, os minutos de cada fase do pedido, lidos das transições do historico.md ----
FASES_DO_PROCESSO = ("conferencia", "review", "qa", "integracao")  # com `brief`, o processo; `autor` é a entrega
FASE_DA_COLUNA = {"em andamento": "autor", "conferencia": "conferencia", "review": "review", "code review": "review", "qa": "qa",
                  "integracao": "integracao"}
NAO_MOVIMENTO = ("-", "—", "")  # linha de registro no histórico (parada, nota), não mudança de coluna
NAO_MEDIDO = "nao-medido"


def tempo_do_cartao(movimentos, ctx):
    """De [(hora, de, para, motivo)] em ordem de hora: minutos por fase (`autor`, as de FASES_DO_PROCESSO e `dono`). A fase é a da coluna
    de destino do movimento (`dono`: a espera do dono de `tipo_da_espera`) e dura até o movimento seguinte. A fase sem trecho, ou com o
    último trecho ainda aberto, sai `nao-medido`: nunca um número parcial nem zero inventado."""
    _sem_acento, tipo_da_espera = ctx["_sem_acento"], ctx["tipo_da_espera"]
    movimentos = [m for m in movimentos if _sem_acento(m[2]).strip() not in NAO_MOVIMENTO]
    segundos, abertas = {}, set()
    for i, (hora, _de, para, motivo) in enumerate(movimentos):
        fase = "dono" if tipo_da_espera(para, motivo) == "dono" else FASE_DA_COLUNA.get(_sem_acento(para).strip())
        if i + 1 < len(movimentos):  # a fase None (coluna fora do tempo) soma numa chave que não sai
            segundos[fase] = segundos.get(fase, 0.0) + (movimentos[i + 1][0] - hora).total_seconds()
        else:
            abertas.add(fase)
    return {f: NAO_MEDIDO if f in abertas or f not in segundos else round(segundos[f] / 60, 1)
            for f in ("autor", *FASES_DO_PROCESSO, "dono")}


def minutos_de_brief(rodadas):
    """Minutos das rodadas extras de brief; `nao-medido` sem docs/kanban/conferencias.md do pedido ou com rodada extra sem hora."""
    if rodadas["fonte"] != "conferencias" or any(m is None for *_, m in rodadas["extras"]):
        return NAO_MEDIDO
    return round(sum(m for *_, m in rodadas["extras"]), 1)


def razao_do_processo(tempo):
    """(processo, razão processo ÷ entrega): processo é a soma das fases medidas de FASES_DO_PROCESSO e do brief; a espera do dono fica
    fora. `nao-medido` sem minutos do autor ou sem nenhuma fase de processo medida."""
    medidas = [tempo[f] for f in (*FASES_DO_PROCESSO, "brief") if tempo[f] != NAO_MEDIDO]
    if tempo["autor"] == NAO_MEDIDO or not tempo["autor"] or not medidas:
        return NAO_MEDIDO, NAO_MEDIDO
    return round(sum(medidas), 1), f"{sum(medidas) / tempo['autor']:.2f}"


def linha_do_tempo(nome, movimentos, rodadas, ctx):
    """`voltas: <pedido> tempo: autor=… conferencia=… review=… qa=… integracao=… brief=… dono=… processo=… razao_processo=…`."""
    _numero = ctx["_numero"]
    tempo = tempo_do_cartao(movimentos, ctx)
    tempo["brief"] = minutos_de_brief(rodadas)
    tempo["processo"], razao = razao_do_processo(tempo)
    campos = ("autor", *FASES_DO_PROCESSO, "brief", "dono", "processo")
    return (f"voltas: {nome} tempo: " + " ".join(f"{f}={tempo[f] if tempo[f] == NAO_MEDIDO else _numero(tempo[f])}" for f in campos)
            + f" razao_processo={razao}")


# ---- H10-ENTREGA-GRANDE-EM-PARTES (v049 E1.2218): as horas de uma entrega grande cortada em partes `<MAE>-P<n>` (n de 1 a 9) ----
META_DA_GRANDE, ALVO_DA_GRANDE = 120, 60  # minutos de parede da entrega inteira (v052 E900.2)
CAMPOS_DA_ENTREGA = ("partes", "parede", "esforco", "autor", *FASES_DO_PROCESSO, "dono", "ultima")


def _fases_fechadas(movimentos, ctx):
    """{fase: segundos} só dos trechos fechados (o último, aberto na chegada à develop, fica fora da janela da parte)."""
    _sem_acento, tipo_da_espera = ctx["_sem_acento"], ctx["tipo_da_espera"]
    segundos = {}
    for (hora, _de, para, motivo), seguinte in zip(movimentos, movimentos[1:]):
        fase = FASE_DA_COLUNA.get(_sem_acento(para).strip()) if tipo_da_espera(para, motivo) != "dono" else "dono"
        segundos[fase] = segundos.get(fase, 0.0) + (seguinte[0] - hora).total_seconds()
    return segundos


def _forma(chave):
    """A forma normalizada de um ID (E1.2242 c): NFKC, casefold, hífen Unicode vira `-`, espaço e largura zero (Cf) saem."""
    return "".join("-" if unicodedata.category(c) == "Pd" or c == "\u2212" else c
                   for c in unicodedata.normalize("NFKC", chave).casefold() if not (c.isspace() or unicodedata.category(c) == "Cf"))


def _escapada(chave):
    """O ID só em ASCII visível: o resto (espaço, controle, não ASCII) sai `\\uXXXX`; nada imita outra linha nem outro campo."""
    return "".join(c if "!" <= c <= "~" else f"\\u{ord(c):04x}" for c in chave)


def horas_da_entrega(por_cartao, mae, ctx):
    """Minutos da entrega `mae` pelas partes `<mae>-P<n>` (casamento exato) de {cartão: [(hora, de, para, motivo)]}: `parede` do primeiro
    movimento da mãe ou de uma parte até a última parte na develop (`ultima`), `esforco` (soma do `tempo_ativo` de cada parte) e as fases
    somadas. Cada parte vale até a sua primeira chegada a COLUNAS_NA_DEVELOP; fase que ela não visitou soma 0 (opção a). Sem dado, o campo
    sai `nao-medido:<motivo>`, nunca 0: sem parte, parte aberta, lacuna na numeração ou `<mae>-P<dígitos>` fora de 1..9 derrubam todos;
    `sem-intervalo`, só a parede; parte só com a chegada, só o esforço."""
    _sem_acento, na_develop, tempo_ativo = ctx["_sem_acento"], ctx["COLUNAS_NA_DEVELOP"], ctx["tempo_ativo"]
    movs = {c.casefold(): sorted((m for m in ms if _sem_acento(m[2]).strip() not in NAO_MOVIMENTO), key=lambda m: m[0])
            for c, ms in por_cartao.items()}
    padrao = re.compile(re.escape(mae.casefold()) + r"-p([1-9])")
    cara_de_parte = re.compile(re.escape(mae.casefold()) + r"-p([0-9]+)")  # P0, P01, P10: cara de parte fora de 1..9 (A1)
    fora = next((m.group(1) for c in sorted(movs) if (m := cara_de_parte.fullmatch(c)) and not padrao.fullmatch(c)), None)
    if fora is not None:
        return dict.fromkeys(CAMPOS_DA_ENTREGA, f"{NAO_MEDIDO}:parte-fora-do-padrao:{mae}-P{fora}")
    normalizada = re.compile(re.escape(_forma(mae)) + r"-p\d+")  # \d Unicode: a cara de parte fora da forma ASCII exata (E1.2242 c)
    estranha = next((c for c in sorted(movs) if normalizada.fullmatch(_forma(c)) and not cara_de_parte.fullmatch(c)), None)
    if estranha is not None:
        return dict.fromkeys(CAMPOS_DA_ENTREGA, f"{NAO_MEDIDO}:parte-fora-do-padrao:{_escapada(estranha)}")
    partes = {int(m.group(1)): c for c in movs if (m := padrao.fullmatch(c))}
    falta = next((k for k in range(1, max(partes, default=0)) if k not in partes), None)
    if not partes or falta:
        return dict.fromkeys(CAMPOS_DA_ENTREGA, f"{NAO_MEDIDO}:" + (f"parte-sem-movimento:{mae}-P{falta}" if falta else "sem-partes"))
    fins, segundos, ativos = {}, {}, {}
    for n, chave in sorted(partes.items()):
        chegada = next((i for i, m in enumerate(movs[chave]) if _sem_acento(m[2]).strip() in na_develop), None)
        if chegada is None:
            return dict.fromkeys(CAMPOS_DA_ENTREGA, f"{NAO_MEDIDO}:parte-aberta:{mae}-P{n}")
        cortada = movs[chave][:chegada + 1]
        fins[n] = cortada[-1][0]
        for fase, s in _fases_fechadas(cortada, ctx).items():
            segundos[fase] = segundos.get(fase, 0.0) + s
        ativos[n] = tempo_ativo(cortada, fins[n], ctx) if len(cortada) > 1 else None  # só a chegada: sem intervalo (A2)
    inicio = min(movs[c][0][0] for c in (mae.casefold(), *partes.values()) if movs.get(c))
    ultima = max(fins, key=fins.get)
    sem_ativo = next((n for n, a in ativos.items() if a is None), None)
    medida = {f: round(segundos.get(f, 0.0) / 60, 1) for f in ("autor", *FASES_DO_PROCESSO, "dono")}
    return medida | {"partes": len(partes), "ultima": f"{mae}-P{ultima}",
                     "parede": ctx["_minutos"](inicio, fins[ultima]) if fins[ultima] > inicio else f"{NAO_MEDIDO}:sem-intervalo",
                     "esforco": f"{NAO_MEDIDO}:sem-tempo-ativo:{mae}-P{sem_ativo}" if sem_ativo else round(sum(ativos.values()), 1)}


def linha_da_entrega(mae, por_cartao, ctx):
    """`voltas: <MAE> entrega: partes=… … ultima=…` (E1.2242 b), ou None se nenhum cartão tem cara de parte da mãe; o `nao-medido:<motivo>`
    sai como veio, nunca 0."""
    cara = re.compile(re.escape(_forma(mae)) + r"-p\d+")
    if not any(cara.fullmatch(_forma(c)) for c in por_cartao):
        return None
    medida = horas_da_entrega(por_cartao, mae, ctx)
    return f"voltas: {mae} entrega: " + " ".join(
        f"{f}={medida[f] if isinstance(medida[f], str) else ctx['_numero'](medida[f])}" for f in CAMPOS_DA_ENTREGA)


def linha_da_grande(mae, por_cartao, ctx):
    """`voltas: <MAE> grande: minutos=… meta=120 alvo=60 dentro=sim|nao|- no_alvo=sim|nao|-` (v052 E900.2): a `parede` de
    `horas_da_entrega` ao lado da meta e do alvo; sem medida, o `nao-medido:<motivo>` sai como veio e a comparação sai `-`."""
    minutos = horas_da_entrega(por_cartao, mae, ctx)["parede"]
    dentro = no_alvo = "-"
    if not isinstance(minutos, str):
        dentro = "sim" if minutos <= META_DA_GRANDE else "nao"
        no_alvo = "sim" if minutos <= ALVO_DA_GRANDE else "nao"
        minutos = ctx["_numero"](minutos)
    return f"voltas: {mae} grande: minutos={minutos} meta={META_DA_GRANDE} alvo={ALVO_DA_GRANDE} dentro={dentro} no_alvo={no_alvo}"


# ---- VOLTAS-NAO-MEDIDO-NO-V049: as voltas do pedido pelos briefs de volta selados e provados no `## Histórico` (só leitura) ----
SELO = re.compile(r"^-\s+\d{4}-\d{2}-\d{2} \d{2}:\d{2}: brief selado (docs/briefs/[A-Za-z0-9][A-Za-z0-9._-]*\.md) ([0-9a-f]{64})\s*$")  # = BRIEF_SELADO do forge-check
VOLTA_DE = re.compile(r"^Volta-de:\s*(\S+)\s+sha256\s+([0-9a-f]{64})\s*$", re.M)  # = VOLTA_DE do forge-check (o teste acusa a deriva)
TETO_DO_BRIEF = 1 << 20  # = TETO_DO_BRIEF_SELADO: acima disso, sem prova e sem ler
MARCA_DA_ORIGEM = re.compile(r"^- \((?:sonda |incluído )?(review|qa|revisao-seguranca|revisao-devops) ")  # as marcas do `brief gerar --volta`
ORIGEM_DO_TIPO = {"review": "review", "qa": "qa", "revisao-seguranca": "seguranca", "revisao-devops": "devops"}
ORIGENS = ("review", "qa", "seguranca", "devops", "sem-origem")


def _brief_provado(pasta, nome, shas):
    """O texto do brief selado `nome` se ele é arquivo comum (sem seguir link), até TETO_DO_BRIEF e com o sha256 dos bytes em `shas`;
    None sem prova."""
    try:
        fd = os.open(pasta / nome, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except OSError:
        return None  # apagado, ou o nome aponta para outro arquivo
    if not stat.S_ISREG(os.fstat(fd).st_mode):
        os.close(fd)
        return None  # pasta ou fila: o fdopen nem abre
    with os.fdopen(fd, "rb") as f:
        conteudo = f.read(TETO_DO_BRIEF + 1)  # nunca mais que o teto e um byte
    if len(conteudo) > TETO_DO_BRIEF:
        return None
    if hashlib.sha256(conteudo).hexdigest() not in shas:
        return None
    return conteudo.decode("utf-8", errors="replace")


def _origens_do_brief(linhas):
    """As origens das marcas do bloco `## Entregar…` até `Recomendados`; `sem-origem` sem nenhuma."""
    origens, dentro = set(), False
    for linha in linhas:
        if linha.startswith("#"):
            dentro = linha.startswith("## Entregar")
        elif linha.startswith("Recomendados"):
            dentro = False
        elif dentro and (m := MARCA_DA_ORIGEM.match(linha)):
            origens.add(ORIGEM_DO_TIPO[m.group(1)])
    return origens or {"sem-origem"}


def voltas_do_historico(raiz, nome, ctx):
    """None sem pedido ou sem selo no `## Histórico`; senão {voltas, origens…, selos, sem-prova}. Um nome selado é um brief (os sha256 dele
    formam um conjunto); a volta é o provado com `Volta-de:` no cabeçalho; o sem prova fica fora e, se todos são, tudo é nao-medido.
    A parte arquivada que não confere avisa em stderr e deixa tudo nao-medido (v052 E900.929): nunca é "sem selo"."""
    arquivo = raiz / "docs" / "pedidos" / f"{nome}.md"
    try:
        texto = expandir_com_aviso(arquivo.read_text(encoding="utf-8", errors="replace"), arquivo)
    except ParteInvalida:
        return dict.fromkeys(("voltas", *ORIGENS, "selos", "sem-prova"), NAO_MEDIDO)
    except OSError:
        return None
    shas = {}
    for linha in ctx["linhas_da_secao"](texto, "Histórico"):
        if m := SELO.match(linha):
            shas.setdefault(Path(m.group(1)).name, set()).add(m.group(2))
    if not shas:
        return None
    medida = dict.fromkeys(("voltas", *ORIGENS, "sem-prova"), 0)
    for arquivo, conjunto in sorted(shas.items()):
        brief = _brief_provado(raiz / "docs" / "briefs", arquivo, conjunto)
        if brief is None:
            medida["sem-prova"] += 1
            continue
        linhas = brief.splitlines()
        fim = next((i for i, linha in enumerate(linhas) if linha.startswith("#")), len(linhas))
        if not VOLTA_DE.search("\n".join(linhas[:fim])):
            continue
        medida["voltas"] += 1
        for origem in _origens_do_brief(linhas[fim:]):
            medida[origem] += 1
    if medida["sem-prova"] == len(shas):
        medida.update(dict.fromkeys(("voltas", *ORIGENS), NAO_MEDIDO))
    medida["selos"] = len(shas)
    return medida


def linha_do_historico(nome, medida):
    """`voltas: <pedido> historico: voltas=… review=… qa=… seguranca=… devops=… sem-origem=… ci=nao-medido selos=… sem-prova=…`."""
    return (f"voltas: {nome} historico: voltas={medida['voltas']} " + " ".join(f"{o}={medida[o]}" for o in ORIGENS)
            + f" ci={NAO_MEDIDO} selos={medida['selos']} sem-prova={medida['sem-prova']}")


def cmd_voltas(raiz, pedido, ctx, tempo=False):
    """Imprime as voltas por pedido (linhas fixas, números e tipos); com `tempo` (A15), também a linha `tempo:` de cada pedido; e a linha
    `historico:` do pedido com selo no `## Histórico` (VOLTAS-NAO-MEDIDO-NO-V049): o total a soma só no pedido sem movimento no quadro
    (uma fonte por pedido). Só lê docs/kanban/historico.md, conferencias.md, docs/briefs e docs/pedidos."""
    _ler_tabela, _hora, ISO8601, _numero = ctx["_ler_tabela"], ctx["_hora"], ctx["ISO8601"], ctx["_numero"]
    rodadas_de_brief, relogios_do_cartao = ctx["rodadas_de_brief"], ctx["relogios_do_cartao"]
    historico = raiz / "docs" / "kanban" / "historico.md"
    if not historico.is_file():
        print("voltas: aviso: docs/kanban/historico.md ausente", file=sys.stderr)
    else:
        try:
            historico.read_text(encoding="utf-8", errors="replace")
        except OSError as erro:
            print(f"voltas: docs/kanban/historico.md ilegivel ({erro.strerror or erro}); nada medido", file=sys.stderr)
            return 1
    por_cartao, nomes = {}, {}
    for c in _ler_tabela(historico):
        hora = _hora(c[0]) if len(c) >= 5 and ISO8601.match(c[0]) else None
        if hora:
            por_cartao.setdefault(c[1].casefold(), []).append((hora, c[2], c[3], "|".join(c[4:])))
            nomes.setdefault(c[1].casefold(), c[1])
    pasta = raiz / "docs" / "pedidos"
    pedidos = {p.stem.casefold(): p.stem for p in pasta.glob("*.md")} if pasta.is_dir() else {}
    pedidos.update(nomes)
    if pedido and pedido.casefold() not in pedidos and not rodadas_de_brief(raiz, pedido)["total"]:
        print(f"voltas: pedido {pedido} nao existe (nem em docs/pedidos/ nem no historico)", file=sys.stderr)
        return 1
    escolhidos = [pedido.casefold()] if pedido else sorted(pedidos)
    pedidos.setdefault(pedido.casefold() if pedido else "", pedido or "")
    soma, nao_medidos, historicos = [0, 0, 0.0], 0, 0
    for chave in escolhidos:
        voltas, construcao = voltas_do_cartao(sorted(por_cartao.get(chave, []), key=lambda m: m[0]), ctx)
        rodadas = rodadas_de_brief(raiz, chave)
        linhas = [("brief", h, m, f" ref={o}") for o, _r, h, m in rodadas["extras"]] + \
                 [(t, h.isoformat(timespec="seconds"), m, "") for t, h, m in voltas]
        relogios = relogios_do_cartao(sorted(por_cartao.get(chave, []), key=lambda m: m[0]))  # L49 (D-4): os dois relógios
        medida = voltas_do_historico(raiz, pedidos[chave], ctx)
        if not linhas and not pedido and not relogios and medida is None:
            continue  # o pedido que andou sem volta segue na lista pelo relógio
        movimento = chave in por_cartao  # E147.1: sem cartão com movimento, o que vem do quadro é nao-medido, não 0
        nome, contagem = pedidos[chave], {t: 0 if movimento or t == "brief" else "nao-medido" for t in TIPOS_DE_VOLTA}
        for tipo, inicio, minutos, ref in linhas:
            contagem[tipo] += 1
            print(f"voltas: {nome} {tipo} inicio={inicio or 'sem-hora'} minutos="
                  f"{_numero(minutos) if minutos is not None else 'sem-hora' if inicio is None else 'aberta'}{ref}")
        janelas = [(_hora(h.replace(" ", "T")), m, True) for _, _, h, m in rodadas["extras"] if h and m is not None]
        janelas += [(h, m, False) for _, h, m in voltas if m is not None]
        total = _uniao_de_minutos([(j[0] - datetime.timedelta(minutes=j[1]), j[0]) if j[2] else (j[0], j[0] + datetime.timedelta(minutes=j[1]))
                                   for j in janelas if j[0]])
        razao = f"{total / construcao:.2f}" if construcao else "-"
        print(f"voltas: {nome} resumo: " + " ".join(f"{t}={n}" for t, n in contagem.items())
              + f" minutos={_numero(total) if movimento or linhas else 'nao-medido'} construcao={_numero(construcao) if construcao is not None else '-'} razao={razao}")
        if medida:
            print(linha_do_historico(nome, medida))
        if relogios:
            aberto, pronto = relogios
            dentro = "-" if pronto is None else "sim" if pronto <= META_PRONTO_ATE_DEVELOP else "nao"
            print(f"voltas: {nome} relogios: aberto_ate_develop={_numero(aberto)} pronto_ate_develop="
                  f"{_numero(pronto) if pronto is not None else '-'} meta={META_PRONTO_ATE_DEVELOP} dentro={dentro}")
        if tempo:
            print(linha_do_tempo(nome, sorted(por_cartao.get(chave, []), key=lambda m: m[0]), rodadas, ctx))
        if tempo and (entrega := linha_da_entrega(nome, por_cartao, ctx)):
            print(entrega)
            print(linha_da_grande(nome, por_cartao, ctx))  # ao lado, não no lugar: quem lê `entrega:` segue igual
        if reversoes := reversoes_do_pedido(pasta / f"{nome}.md", ctx):  # L11 (OK-6): o placar da escolha provisória revertida pelo dono
            print(f"voltas: {nome} reversoes={reversoes}")
        if movimento or linhas:
            soma = [soma[0] + 1, soma[1] + len(linhas), soma[2] + total]
        elif medida and medida["voltas"] != NAO_MEDIDO:  # só o pedido sem a fonte do quadro: volta nunca em dobro
            soma, historicos = [soma[0] + 1, soma[1] + medida["voltas"], soma[2]], historicos + 1
        else:
            nao_medidos += 1
    voltas = "nao-medido" if nao_medidos and not soma[0] else soma[1]
    minutos = "nao-medido" if (nao_medidos or historicos) and soma[0] == historicos else _numero(soma[2])  # o Histórico não tem minutos
    print(f"voltas: total: pedidos={soma[0]} voltas={voltas} minutos={minutos}" + (f" historico={historicos}" if historicos else "")
          + (f" nao-medidos={nao_medidos}" if nao_medidos else ""))
    return 0


# ---- M14b: esperas (quanto tempo um cartão ficou parado esperando o dono ou uma credencial), lidas de historico.md ----
TIPOS_DE_ESPERA = ("dono", "credencial", "outra")


def esperas_do_cartao(movimentos, ctx):
    """De [(hora, de, para, motivo)] em ordem de hora: [(tipo, hora, minutos|None)]. A espera começa no movimento que a abre e termina
    no primeiro movimento seguinte que não a continua (None: ainda aberta). Continua a espera o movimento que sai de uma espera de um
    tipo para outra coluna do mesmo tipo (Em andamento -> Aguardando o dono, depois Aguardando o dono -> Bloqueado com o motivo
    "Aguardando o dono: ...") e esse movimento não abre outra."""
    tipo_da_espera, _minutos = ctx["tipo_da_espera"], ctx["_minutos"]
    def continua(m, tipo):
        return tipo_da_espera(m[1]) == tipo and tipo_da_espera(m[2], m[3]) == tipo
    esperas = []
    for i, movimento in enumerate(movimentos):
        tipo = tipo_da_espera(movimento[2], movimento[3])
        if tipo is None or tipo_da_espera(movimento[1]) == tipo:
            continue
        j = i + 1
        while j < len(movimentos) and continua(movimentos[j], tipo):
            j += 1
        fim = movimentos[j][0] if j < len(movimentos) else None
        esperas.append((tipo, movimento[0], _minutos(movimento[0], fim) if fim else None))
    return esperas


def cmd_esperas(raiz, pedido, kanban, ctx):
    """Imprime as esperas por cartão (`esperas: <cartão> <tipo> inicio=<ISO> minutos=<n|aberta>`) e o total por tipo. Só lê
    docs/kanban/historico.md. Com `--pedido`, só os cartões do pedido (o casamento de `cartoes_do_pedido`, com o motivo do movimento também) e a lista deles. rc 1 se o pedido não tem cartão."""
    _ler_tabela, _hora, ISO8601, _numero = ctx["_ler_tabela"], ctx["_hora"], ctx["ISO8601"], ctx["_numero"]
    cartoes_do_pedido, nome_seguro, sem_controle = ctx["cartoes_do_pedido"], ctx["nome_seguro"], ctx["sem_controle"]
    por_cartao, nomes = {}, {}
    for c in _ler_tabela(raiz / "docs" / "kanban" / "historico.md"):
        hora = _hora(c[0]) if len(c) >= 5 and ISO8601.match(c[0]) else None
        if hora:
            por_cartao.setdefault(c[1].casefold(), []).append((hora, c[2], c[3], "|".join(c[4:])))
            nomes.setdefault(c[1].casefold(), c[1])
    if not por_cartao:
        print("esperas: aviso: docs/kanban/historico.md ausente ou sem movimento com hora", file=sys.stderr)
    escolhidos = sorted(nomes.values(), key=str.casefold)
    if pedido:
        motivos = {n: [m[3] for m in ms] for n, ms in por_cartao.items()}
        escolhidos = cartoes_do_pedido(raiz, pedido, escolhidos, kanban, motivos)
        if not escolhidos:
            print(f"esperas: pedido {nome_seguro(sem_controle(pedido))} sem cartão no histórico (cartão igual, da mesma família de nome, com o pedido na coluna Pedido do KANBAN.md ou no motivo do movimento)")
            return 1
        print(f"esperas: pedido {nome_seguro(sem_controle(pedido))} cartoes: " + " ".join(sem_controle(n) for n in escolhidos))
    soma = {t: [0, 0.0] for t in TIPOS_DE_ESPERA}
    abertas = 0
    for nome in escolhidos:
        for tipo, inicio, minutos in esperas_do_cartao(sorted(por_cartao[nome.casefold()], key=lambda m: m[0]), ctx):
            print(f"esperas: {sem_controle(nome)} {tipo} inicio={inicio.isoformat(timespec='seconds')} minutos={_numero(minutos) if minutos is not None else 'aberta'}")
            soma[tipo][0] += 1
            soma[tipo][1] += minutos or 0
            abertas += minutos is None
    print("esperas: total: " + " ".join(f"{t}={soma[t][0]} minutos_{t}={_numero(soma[t][1])}" for t in TIPOS_DE_ESPERA)
          + f" abertas={abertas} cartoes={len(escolhidos)}")
    return 0

