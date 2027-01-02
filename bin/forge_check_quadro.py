"""o `movimento` do quadro (v052 E900.1852 e E900.1860, DIVIDIR-FORGE-CHECK-EM-MODULOS): `cmd_movimento` e `linha_movida`, chamados pelo `forge-check`.

O primeiro parâmetro, `fc`, traz os nomes do `forge-check` que cada função lê; o módulo não o importa."""
import datetime
import os
import re
from pathlib import Path

CUSTO_NA_OBS = re.compile(r"custo (do trecho|total): (lacuna|\d+ tokens( \(\d+ trechos em lacuna\))?)")  # o texto do `custo_do_movimento`


def kanban_de_fora(raiz):
    """A recusa (sem o nome do comando) de gravar em docs/kanban, ou None: a conferência única de quem grava ali (A03, A15, A18 e A19).
    Pelo `os.path.realpath`, que não levanta erro em nenhum Python; o `Path.resolve` do 3.12 levanta RuntimeError."""
    docs, kanban = raiz / "docs", raiz / "docs" / "kanban"
    if not Path(os.path.realpath(kanban)).is_relative_to(os.path.realpath(raiz)):
        return "docs/kanban aponta para fora da raiz do projeto; nada gravado: troque o link por uma pasta do projeto e repita"
    if any(os.path.lexists(p) and not os.path.isdir(p) for p in (docs, kanban)):  # A19
        return "docs/kanban não leva a uma pasta; nada gravado: troque docs ou docs/kanban por uma pasta do projeto e repita"
    return None


def cmd_movimento(fc, raiz, cartoes, de, para, motivo, atributos, topo=False):
    """Anota um movimento do quadro em docs/kanban/historico.md (PA-9): hora real ISO 8601 com fuso, cartão,
    coluna de origem e de destino. Só acrescenta; cria o arquivo com o cabeçalho se não existir. Ao parar o cartão (EXT-3), o motivo leva
    `custo do trecho: N tokens` (ou `lacuna`); no Pronto, `custo total`. Os atributos (EST-M12) vão por último, na marca `· atributos:`;
    o `·` do --titulo vira `-` (o `·` separa a marca). AE2: gravado o histórico, a linha do cartão muda de seção no KANBAN.md.
    M2-MOVER-VARIOS: vários cartões numa chamada, todos conferidos antes de gravar o primeiro (falha fechada: nada gravado); com mais de
    um, cada cartão precisa estar no KANBAN.md (cartão novo: `--de —`). MOVIMENTO-ID-REPETIDO: o ID em mais de uma linha do quadro
    recusa, sem fundir as linhas. MOVIMENTO-TOPO: com `topo`, as linhas entram no topo da tabela do destino, na ordem dada; o histórico
    não muda."""
    def limpo(t):
        return re.sub(r"[\x00-\x1f\x7f]", "", re.sub(r"\s+", " ", t.replace("|", "/"))).strip()
    nomes, de, para, motivo = [limpo(x) for x in cartoes], limpo(de), limpo(para), limpo(motivo)
    if not (nomes and all(nomes) and de and para):
        return ["movimento: cartão, --de e --para não podem ser vazios"]
    if len({fc.chave_do_cartao(n) for n in nomes}) < len(nomes):
        return ["movimento: cartão repetido na chamada; nada gravado"]
    if len(nomes) > 1 and atributos.get("titulo") is not None:
        return ["movimento: --titulo vale para um cartão só; nada gravado"]
    atributos = {k: (v.replace("·", "-") if k == "titulo" else v) for k, v in atributos.items() if v is not None}
    if erro := fc.erro_dos_atributos(motivo, atributos):
        return [f"movimento: {erro}; nada gravado"]
    if not (raiz / "KANBAN.md").is_file():
        return [fc.SEM_QUADRO.format(cmd="movimento", raiz=fc.caminho_impresso(raiz))]
    validas = {fc._sem_acento(c) for c in fc.colunas_do_quadro(raiz)}
    for opcao, valor, extra in (("--de", de, {"—"}), ("--para", para, set())):  # `—` só na origem (cartão novo)
        if valor not in extra and fc._sem_acento(valor) not in validas:
            return [f"movimento: coluna \"{fc.nome_seguro(valor)}\" ({opcao}) fora do KANBAN.md (colunas: {', '.join(fc.colunas_do_quadro(raiz))}); nada gravado"]
    arq = raiz / "docs" / "kanban" / "historico.md"
    if arq.is_symlink():
        return ["movimento: docs/kanban/historico.md é link simbólico; não escrevo através dele"]
    if fora := kanban_de_fora(raiz):  # A03
        return [f"movimento: {fora}"]
    linhas_do_id, secao = {}, None
    for l in (fc._ler_regular(raiz / "KANBAN.md", estrito=True)[0] or "").split("\n"):  # ilegível: o aviso do mover_no_quadro diz
        secao = fc.nome_da_secao(l[3:]) if l.startswith("## ") else secao
        if secao and (c := fc.celulas_de_cartao(l)):
            linhas_do_id.setdefault(fc.chave_do_cartao(c[0]), []).append(secao)
    for nome in nomes:
        achadas = linhas_do_id.get(fc.chave_do_cartao(nome), [])
        if len(achadas) > 1:
            return [f"movimento: cartão {fc.nome_seguro(nome)}: ID em {len(achadas)} linhas do KANBAN.md "
                    f"({', '.join(map(fc.nome_seguro, dict.fromkeys(achadas)))}); nada gravado: deixe uma linha só e repita"]
        if not achadas and len(nomes) > 1 and de != "—":
            return [f"movimento: cartão {fc.nome_seguro(nome)} fora do KANBAN.md; com vários cartões, todos precisam estar no quadro "
                    "(cartão novo: --de —); nada gravado"]
        if recusa := fc.sem_entrada_em_bloqueado(arq, nome, de):
            return [recusa]
    saida = []
    for posicao, nome in enumerate(nomes):
        agora = datetime.datetime.now().astimezone()
        hora = agora.isoformat(timespec="seconds")
        custo = fc.custo_do_movimento(raiz, nome, para, arq, agora)  # L16: só no `movimento`, só acrescentando (C-16a)
        texto = (" · ".join(t for t in (motivo, custo) if t) or "—") + (
            fc.MARCA_DE_ATRIBUTOS + "; ".join(f"{k}={limpo(v)}" for k, v in atributos.items()) if atributos else "")  # a marca por último
        linha = f"| {hora} | {nome} | {de} | {para} | {texto} |\n"
        fc.acrescentar_ao_arquivo(arq, linha, "| Data/hora | Cartão | De | Para | Motivo |\n|---|---|---|---|---|\n")
        aviso = fc.mover_no_quadro(raiz, nome, para, hora, texto.partition(fc.MARCA_DE_ATRIBUTOS)[0], {k: limpo(v) for k, v in atributos.items()},
                                posicao if topo else None)
        saida += [linha.rstrip("\n")] + ([f"movimento: aviso: {aviso}; o histórico foi gravado (kanban --gerar refaz o quadro)"] if aviso else [])
    return saida


def secao_de_destino(fc, secoes, para):
    """AE2: a seção do KANBAN.md que recebe a linha (como o `montar_quadro`, C-5): a de mesmo nome, senão a do estado, senão Bloqueado."""
    canonicas = {fc._sem_acento(s): s for s in secoes}
    return canonicas.get(fc._sem_acento(para)) or canonicas.get(fc._sem_acento(fc.COLUNA_DO_ESTADO.get(fc._sem_acento(para), "Bloqueado")))


def obs_somada(antiga, nova):
    """v052 E900.1963, sem IO: a Obs. do cartão que não sai da coluna: os trechos (entre ` · `) do motivo e, atrás, os que ela já tinha e não
    estão nele. O motivo vem na frente porque as conferências leem o 1.º `worktree:` e o 1.º `dono:` (E900.1975). O custo fica só no
    histórico; sem motivo, a Obs. volta como estava."""
    novos = dict.fromkeys(t for t in nova.split(" · ") if t not in ("", "—") and not CUSTO_NA_OBS.fullmatch(t))
    if not novos:
        return antiga
    return " · ".join([*novos, *(t for t in antiga.split(" · ") if t not in ("", "—", *novos))])


def linha_movida(fc, texto, cartao, para, hora, obs, atributos, topo=None):
    """AE2, sem IO: (KANBAN.md com as linhas do cartão tiradas de onde estão e a última posta no fim da tabela da seção de destino, ou None; aviso).
    Cartão sem linha nasce com `—` nos atributos não dados; seção sem tabela ganha a tabela. Entrou fica; Na coluna desde e Obs. mudam;
    se a linha já está na seção de destino, a Obs. soma (`obs_somada`).
    MOVIMENTO-TOPO: com `topo` (0, 1, ...), a linha entra nessa posição entre as linhas de cartão da tabela, sem passar do fim."""
    linhas, secoes, secao, achadas, origem = texto.split("\n"), set(), None, [], None
    for i, l in enumerate(linhas):
        secao = fc.nome_da_secao(l[3:]) if l.startswith("## ") else secao
        if l.startswith("## "):
            secoes.add(secao)
        elif secao and (c := fc.celulas_de_cartao(l)) and fc.chave_do_cartao(c[0]) == fc.chave_do_cartao(cartao):
            achadas.append((i, c))
            origem = secao  # onde a linha está de verdade, não o `--de`
    destino = secao_de_destino(fc, secoes, para)
    if destino is None:
        return None, f"{fc.nome_seguro(para)} sem seção no KANBAN.md e o quadro sem \"Bloqueado\"; a linha do cartão fica onde está"
    c = achadas[-1][1] if achadas else [cartao, "—", "—", "—", hora[:10]]
    for n, chave in ((1, "titulo"), (2, "pedido"), (3, "responsavel")):
        c[n] = atributos.get(chave) or c[n]
    if origem == destino:
        obs = obs_somada(c[6], obs)
    nova = "| " + " | ".join([*c[:5], hora, obs]) + " |"
    for i, _ in reversed(achadas):  # o cartão repetido em duas seções sai de todas (A2 do review)
        del linhas[i]
    inicio = next(i for i, l in enumerate(linhas) if l.startswith("## ") and fc.nome_da_secao(l[3:]) == destino)
    fim = next((i for i in range(inicio + 1, len(linhas)) if linhas[i].startswith("## ")), len(linhas))
    tabela = [i for i in range(inicio + 1, fim) if linhas[i].startswith("|")]
    if tabela:
        linhas.insert(tabela[-1] + 1 if topo is None else min(tabela[0] + 2 + topo, tabela[-1] + 1), nova)  # topo: após cabeçalho e separador
    else:
        linhas[inicio + 1:inicio + 1] = ["| " + " | ".join(fc.COLUNAS) + " |", "|" + "---|" * len(fc.COLUNAS), nova]
    return "\n".join(linhas), None
