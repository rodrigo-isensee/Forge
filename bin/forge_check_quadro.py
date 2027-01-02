"""o `movimento` do quadro (v052 E900.1852, DIVIDIR-FORGE-CHECK-EM-MODULOS): `cmd_movimento`, chamado pelo `forge-check`.

O primeiro parâmetro, `fc`, traz os nomes do `forge-check` que a função lê; o módulo não o importa."""
import datetime
import re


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
