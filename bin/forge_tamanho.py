"""Forge: os avisos de tamanho do `forge-check pr` e do `brief gerar` (H1-TETO-DE-TAMANHO-POR-ITEM e PEDIDO-TETO-BRIEF, v0474 E2.13).

Decisão do dono (17/11 11:15): até 150 linhas de código por item; testes e documentação não contam; passa do teto só quando cortar
mais quebra a suíte, com o motivo no corpo do PR, na linha `teto: excedido, <n> linhas, <motivo>` (a forma do M14). O pedido com mais
de cerca de 50 etapas e o brief perto do teto de caracteres só avisam. Só biblioteca padrão; não usa nada do forge-check (quem chama
passa a classificação de código, `e_codigo`).
"""
import json
import posixpath
import re
import unicodedata

TETO_DE_LINHAS_DE_CODIGO = 150
LINHAS_SEM_CONTAGEM = TETO_DE_LINHAS_DE_CODIGO + 1  # o arquivo de código sem contagem no `--numstat` sozinho passa do teto
TETO_DE_ETAPAS = 50
MARGEM_DO_BRIEF = 0.8  # avisa (e o `brief gerar` arquiva as etapas fechadas) a partir de 80% do teto, antes de o selar recusar
LINHA_DE_MOTIVO = re.compile(r"^[ \t]*(?:[-*][ \t]+)?teto: excedido, (\d+) linhas, (.*)", re.M)
# E1.715: o motivo vale como o leitor do PR o vê no GitHub. Sai do corpo o que o render não mostra, até o fechamento ou o fim (erra
# para o lado que barra): comentário, instrução de processamento, CDATA, declaração, tag (atributos em várias linhas), definição
# de link (rótulo e título em várias linhas, com escape, também no item de lista e na citação) e entidade. O código inline, de
# uma linha só, é texto: fica só com as letras dele, fora do bloco HTML (`BLOCO_HTML`), onde a crase é texto e o HTML vale.
CODIGO_INLINE = re.compile(r"(?<!`)(`+)(?!`)(.+?)(?<!`)\1(?!`)")  # a sequência de crases inteira abre: linear no corpo
# O contêiner de bloco (A4 do review e A6 da segurança 1aa661c): margem, citação e item de lista com marcador; toda regra de bloco
# (o bloco HTML e a definição de link) abre depois dele, como o GitHub.
CONTEINER = r"^(?:[ \t]*(?:>|[-*+][ \t]|\d{1,9}[.)][ \t]))*[ \t]*"
# O bloco HTML (A2 do review e2c8f32): da linha que abre com `<` à linha em branco, e o `<pre>` (e afins) e o comentário até fechar.
BLOCO_HTML = re.compile(
    "(" + CONTEINER + r"<(?:(?i:pre|script|style|textarea)\b.*?(?:</(?i:pre|script|style|textarea)>|\Z)"
    r"|!--.*?(?:-->|\Z)|[A-Za-z/!?]).*?(?:\n[ \t]*\n|\Z))", re.S | re.M)
INVISIVEL = re.compile(
    r"<!--.*?(?:-->|\Z)"
    r"|<\?.*?(?:\?>|\Z)"
    r"|<!\[CDATA\[.*?(?:\]\]>|\Z)"
    r"|<![A-Za-z].*?(?:>|\Z)"
    r"|</?[A-Za-z](?:[^>\"']|\"[^\"]*(?:\"|\Z)|'[^']*(?:'|\Z))*(?:>|\Z)"
    r"|" + CONTEINER + r"\[(?:[^\\\]]|\\.){1,999}\]:[ \t]*\n?[ \t]*(?:<[^>\n]*>|\S+)"
    r"(?:[ \t]*\n?[ \t]*(?:\"(?:[^\"\\]|\\.)*(?:\"|\Z)|'(?:[^'\\]|\\.)*(?:'|\Z)|\((?:[^)\\]|\\.)*(?:\)|\Z)))?"
    r"|&(?:#\d+|#[xX][\da-fA-F]+|[A-Za-z][A-Za-z\d]*);", re.S | re.M)
# A imagem, o destino do link e o rótulo da referência (`[texto][r]`) não são texto do motivo.
DESTINO_DE_LINK = re.compile(r"!\[[^\]]*\](?:\([^)]*\)|\[[^\]]*\])|\](?:\([^)]*\)|\[[^\]]*\])")
LETRAS_EM_BRANCO = "\u115f\u1160\u3164\uffa0"  # letras (`isalnum`) que o render mostra em branco: os preenchedores do hangul
ORIGEM = "H1, decisão do dono 17/11 11:15"
CORTE_A_MAO = "cortar à mão (uma classe de comportamento por PR em hooks/, H1)"
PRS_NO_TEXTO = 6
CABECALHO_DO_TRECHO = re.compile(r"^@@ -\d+(?:,(\d+))? \+\d+(?:,(\d+))? @@ ?(.*)$", re.M)
IDENTIFICADOR_DO_CONTEXTO = re.compile(r"[ \t]*(?:(?:async|def|class)[ \t]+)*([\w.]+)")  # A1 da segurança (E38.11): só o nome
# A linha sem recuo que abre função ou classe nova (Python e `nome() {`); a outra linha sem recuo que começa por letra encerra a função.
FUNCAO_NOVA = re.compile(r"(?:(?:async[ \t]+)?def|class)[ \t]+[\w.]+|[\w.]+[ \t]*\(\)[ \t]*\{")
LINHA_NOVA = re.compile(r"^\+(.*)$", re.M)
PASTAS_DE_CODIGO = ("bin/", "scripts/")  # I-146 (E1.671): aqui tudo conta, menos o texto `.md`, qualquer que seja a extensão
MODO_DE_LINK, MODO_DE_GITLINK = "120000", "160000"
GITLINK = "gitlink"  # a marca do gitlink na contagem: conta em qualquer pasta


def com_modos(contagens, campos):
    """MEDIDA-DE-CODIGO-ESCAPA-POR-LINK (I-146, E1.671): `contagens` com o link (modo 120000 num dos lados) sem contagem (`-`) e o
    gitlink (160000) marcado `GITLINK`; o `--numstat` dá 1 linha aos dois, e o código fica no alvo ou no submódulo. `campos`: os do
    `git diff --raw -z --no-renames`, cabeçalho (`:<modo> <modo> <sha> <sha> <estado>`) e caminho alternados."""
    marcadas = dict(contagens)
    for cabecalho, nome in zip(campos[::2], campos[1::2]):
        modos = cabecalho.lstrip(":").split()[:2]
        if MODO_DE_GITLINK in modos:
            marcadas[nome] = ("-", GITLINK)
        elif MODO_DE_LINK in modos:
            marcadas[nome] = ("-", "-")
    return marcadas


def conta(nome, menos, e_codigo):
    """True se o arquivo entra na medida: código (`e_codigo`), gitlink, ou qualquer arquivo fora do `.md` em `PASTAS_DE_CODIGO`."""
    return e_codigo(nome) or menos == GITLINK or (nome.startswith(PASTAS_DE_CODIGO) and not nome.endswith(".md"))


def linhas_de_codigo(contagens, e_codigo):
    """Acrescentadas mais removidas dos arquivos de código de `contagens` ({arquivo: (mais, menos)} do `--numstat`, `conta`). O arquivo
    de código sem contagem (`-`: binário, texto marcado `-diff` no `.gitattributes`, TAMANHO-NUMSTAT-BINARIO, E14.1135; link e gitlink,
    `com_modos`) vale `LINHAS_SEM_CONTAGEM`, acima do teto: o item só passa com a exceção do H1 (falha fechada, ADR 0009 seção 7)."""
    total = 0
    for nome, (mais, menos) in contagens.items():
        if not conta(nome, menos, e_codigo):
            continue
        if mais.isdigit() and menos.isdigit():
            total += int(mais) + int(menos)
        else:
            total += LINHAS_SEM_CONTAGEM
    return total


def aviso_de_linhas(total):
    """A linha `tamanho:` do item acima do teto, ou None."""
    if total <= TETO_DE_LINHAS_DE_CODIGO:
        return None
    return (f"tamanho: {total} linhas de código, acima do teto de {TETO_DE_LINHAS_DE_CODIGO} por item (testes e documentação não "
            f"contam; {ORIGEM}): corte o item; passe só se cortar mais quebrar a suíte, com `teto: excedido, {total} linhas, "
            "<motivo>` no corpo do PR")


def corpo_visivel(corpo):
    """O corpo do PR como o leitor o vê no GitHub: fora do bloco HTML (`BLOCO_HTML`, nas posições ímpares do `split`), o código
    inline vira as letras dele; depois sai o que o render esconde (`INVISIVEL`)."""
    partes = BLOCO_HTML.split(corpo or "")
    texto = "".join(parte if i % 2 else CODIGO_INLINE.sub(lambda m: re.sub(r"[^\w\s]", " ", m.group(2)), parte)
                    for i, parte in enumerate(partes))
    return INVISIVEL.sub("", texto)


def motivo_visivel(motivo):
    """True se o motivo tem letra ou número que o leitor vê, fora da imagem e do destino de link (`DESTINO_DE_LINK`)."""
    return any(c.isalnum() and c not in LETRAS_EM_BRANCO for c in DESTINO_DE_LINK.sub("", motivo))


def linha_de_motivo(corpo, total=0):
    """A primeira linha `teto: excedido, <n> linhas, <motivo>` do corpo do PR como o leitor a vê (`corpo_visivel`), com motivo visível
    (`motivo_visivel`) e `<n>` de pelo menos `total` (a linha de um item menor não libera o item que cresceu), ou None
    (TETO-EXCEDIDO-MOTIVO-VAZIO, E1.715)."""
    return next((m.group(0).strip() for m in LINHA_DE_MOTIVO.finditer(corpo_visivel(corpo))
                 if int(m.group(1)) >= total and motivo_visivel(m.group(2))), None)


def tem_motivo(corpo, total=0):
    """True se o corpo do PR tem a linha visível `teto: excedido, <n> linhas, <motivo>` que cobre `total` (`linha_de_motivo`)."""
    return linha_de_motivo(corpo, total) is not None


def falta_de_motivo(total, corpo, numero):
    """A violação do `pr` quando o item passa do teto e o corpo do PR `numero` não traz o motivo, ou None."""
    if total <= TETO_DE_LINHAS_DE_CODIGO or tem_motivo(corpo, total):
        return None
    return (f"pr: tamanho: {total} linhas de código acima do teto de {TETO_DE_LINHAS_DE_CODIGO} sem a linha "
            f"`teto: excedido, {total} linhas, <motivo>` no corpo do PR #{numero} ({ORIGEM})")


def donas_das_linhas(trecho, contexto):
    """A função dona de cada linha somada do `trecho`, ou o `contexto` (v052 E900.1745): o método fica na classe, como no `@@`; o
    decorador e o comentário sem recuo vão com a linha de baixo."""
    donas, dona, espera = [], contexto, 0
    for linha in LINHA_NOVA.findall(trecho):
        espera += 1
        if linha[:1] in ("@", "#"):
            continue
        if FUNCAO_NOVA.match(linha):
            dona = IDENTIFICADOR_DO_CONTEXTO.match(linha).group(1)
        elif re.match(r"\w", linha):
            dona = contexto
        donas += [dona] * espera
        espera = 0
    return donas


def linhas_por_funcao(diff):
    """{contexto: linhas} do `git diff -U0` de um arquivo (F5, v0481 E38.2): o contexto é o do cabeçalho `@@ -a,b +c,d @@ <contexto>`,
    a linha que o git atribui ao trecho; sem `.gitattributes`, a linha sem recuo mais próxima acima (o método cai na classe, a função
    nova no bloco de cima e uma constante também vale). Dela fica só o identificador (letras, dígitos, `_` e `.`, sem `async`, `def`
    e `class`; A1 da segurança, E38.11): o resto é texto do autor e não vai ao stderr. As linhas, `b + d` dos trechos; sem
    identificador, `topo`. No trecho, a função nova sem recuo leva as linhas dela (v052 E900.1745; `donas_das_linhas`), e o resto,
    com as removidas, fica no contexto."""
    funcoes = {}
    partes = CABECALHO_DO_TRECHO.split(diff)
    for menos, mais, contexto, trecho in zip(*(partes[i::4] for i in range(1, 5))):
        identificador = IDENTIFICADOR_DO_CONTEXTO.match(contexto)
        nome = identificador.group(1) if identificador else "topo"
        funcoes[nome] = funcoes.get(nome, 0) + int(menos or 1) + int(mais or 1)
        for nova in donas_das_linhas(trecho, nome):
            funcoes[nome] -= 1
            funcoes[nova] = funcoes.get(nova, 0) + 1
    return {nome: linhas for nome, linhas in funcoes.items() if linhas}


def corte_sugerido(unidades, teto=TETO_DE_LINHAS_DE_CODIGO):
    """O corte do item em PRs de até `teto` linhas (F5): `unidades` [(nome, linhas)], da maior para a menor (empate pelo nome), cada uma
    no primeiro PR em que cabe; a que sozinha passa do teto vira PR próprio marcado `CORTE_A_MAO`. Devolve [(total, [(nome, linhas)])]."""
    prs = []
    for nome, linhas in sorted(unidades, key=lambda u: (-u[1], u[0])):
        pr = next((p for p in prs if p[0] + linhas <= teto), None)
        if pr is None:
            pr = [0, []]
            prs.append(pr)
            nome = f"{nome}: {CORTE_A_MAO}" if linhas > teto else nome
        pr[0] += linhas
        pr[1].append((nome, linhas))
    return [(total, partes) for total, partes in prs]


def sem_controle(nome):
    """O `nome` com cada caractere de controle ou de formato (categoria Unicode C*: escape de terminal, bidi) trocado por `?`, antes do
    stderr (A1 da segurança, E38.11)."""
    return "".join("?" if unicodedata.category(c).startswith("C") else c for c in nome)


def texto_do_corte(corte, maximo=PRS_NO_TEXTO):
    """A linha `corte sugerido: PR 1 (148): bin/a 90, ...` com até `maximo` PRs e `e mais N` no resto; os nomes, `sem_controle`."""
    prs = "; ".join(f"PR {i} ({total}): " + ", ".join(f"{sem_controle(nome)} {linhas}" for nome, linhas in partes)
                    for i, (total, partes) in enumerate(corte[:maximo], 1))
    resto = f"; e mais {len(corte) - maximo}" if len(corte) > maximo else ""
    return f"corte sugerido: {prs}{resto} (os testes de cada parte vão junto dela)"


def recusa_de_abertura(total, corte, corpo):
    """A recusa da abertura do PR com `total` linhas de código acima do teto sem a exceção do H1 no `corpo`, com os dois primeiros PRs
    do `corte` (None: o cálculo falhou, a recusa sai sem ele), ou None (F5)."""
    if tem_motivo(corpo, total) or total <= TETO_DE_LINHAS_DE_CODIGO:
        return None
    sugestao = f"; {texto_do_corte(corte, 2)}; o corte inteiro: forge-check pr <pedido> --previo" if corte else ""
    return (f"R-REVIEW: {total} linhas de código acima do teto de {TETO_DE_LINHAS_DE_CODIGO} por item ({ORIGEM}){sugestao}; ou "
            f"`teto: excedido, {total} linhas, <motivo>` no corpo do PR")


def aviso_de_etapas(quantas):
    """O aviso do `brief gerar` para o pedido com mais de `TETO_DE_ETAPAS` etapas, ou None."""
    if quantas <= TETO_DE_ETAPAS:
        return None
    return (f"o pedido tem {quantas} etapas, acima de cerca de {TETO_DE_ETAPAS} (H1): feche-o e abra o pedido de "
            "continuação, um por versão ou tema, com as etapas abertas")


def aviso_de_caracteres(quantos, teto):
    """O aviso do `brief gerar` para o brief com 80% ou mais do `teto` de caracteres, ou None (PEDIDO-TETO-BRIEF; o
    `brief gerar` arquiva as etapas fechadas nessa margem e só avisa se o brief segue nela, PEDIDO-ARQUIVA-SOZINHO)."""
    if quantos < int(teto * MARGEM_DO_BRIEF):
        return None
    return (f"o brief tem {quantos} caracteres, perto do teto de {teto} (o selar recusa acima dele) mesmo sem as etapas fechadas: "
            "abra o pedido de continuação com as etapas abertas, que encurta o Fora do escopo (PEDIDO-TETO-BRIEF)")


CAMINHO_CITADO = re.compile(r"[\w./-]+")


def texto_lido(ler, nome):
    """O texto de `nome` pelo `ler(nome)` de quem chama, que devolve (código, bytes) como o `git show`; None ausente ou fora do UTF-8."""
    cod, conteudo = ler(nome)
    try:
        return None if cod else conteudo.decode("utf-8")
    except UnicodeDecodeError:
        return None


def ler_tetos(ler, nome):
    """O JSON de uma fonte de tetos; vazio se ela falta (projeto sem tetos) ou não se lê (o teste que a usa na recusa já reprova)."""
    try:
        return json.loads(texto_lido(ler, nome))
    except (TypeError, ValueError):  # TypeError: o None da fonte ausente
        return {}


def tetos_dos_textos(ler):
    """{arquivo: teto em caracteres} de cada arquivo de texto com teto próprio (v052 E900.892), das fontes que a recusa lê
    (test_metricas_texto e test_orcamento_instrucao); com dois, vale o mais apertado. Os tetos de soma (o total que o agente carrega
    e o núcleo) não são de um arquivo e ficam fora."""
    tetos = {nome: teto["caracteres"] for nome, teto in ler_tetos(ler, "tests/fixtures/metricas-texto.json").items()}
    for agente, dados in ler_tetos(ler, "docs/regras/orcamento.json").get("agentes", {}).items():
        nome, teto = f"agents/{agente}.md", dados["teto"]["agente_caracteres"]
        tetos[nome] = min(teto, tetos.get(nome, teto))
    return tetos


def linhas_da_folga(ler, texto):
    """As linhas do brief com a folga, no commit que o `ler` lê, de cada arquivo com teto que o `texto` da etapa cita pelo caminho inteiro."""
    citados = {caminho.rstrip(".") for caminho in CAMINHO_CITADO.findall(texto)}
    linhas = []
    for nome, teto in sorted(tetos_dos_textos(ler).items()):
        if nome not in citados:
            continue
        conteudo = texto_lido(ler, nome)
        if conteudo is None:
            medida = "sem medida (arquivo ilegível)"
        elif len(conteudo) > teto:
            medida = f"acima do teto em {len(conteudo) - teto} caracteres"
        else:
            medida = f"cabem {teto - len(conteudo)} caracteres"
        linhas.append(f"- folga do teto (na Base-sha): {nome}: {medida}")
    return linhas


PARTES_MINIMO, PARTES_MAXIMO = 4, 6  # H10: a entrega grande em 4 a 6 partes sem arquivo em comum (ritmo-e-corte.md)
SEPARADOR_DE_ARQUIVOS = re.compile(r"[,;\s]+")
MARCAS_DE_GLOB = "*?["


def sem_pontuacao_do_fim(item):
    """O `item` sem a pontuação do fim; o ponto que é o item inteiro ou o último pedaço (`.`, `bin/.`) fica, que é a pasta e a
    `chave_do_item` o recusa (E1.2104: sem isso o `.` sumia da linha e o `bin/.` virava `bin/`)."""
    base = re.sub(r"[`'\".;]+$", "", item)
    if item[len(base):].startswith(".") and (not base or base.endswith("/")):
        return base + "."
    return base


def itens_da_linha(linha):
    """Os caminhos da linha `arquivos:` de uma parte, sem aspas, crases e pontuação do fim (`sem_pontuacao_do_fim`)."""
    itens = (sem_pontuacao_do_fim(t.strip("`'\"")) for t in SEPARADOR_DE_ARQUIVOS.split(linha))
    return [item for item in itens if item]


def chave_do_item(item):
    """O `item` em NFC e `normpath` (`./`, `//` e `a/./b` saem) para comparar, ou None no que não se compara sem a árvore
    (falha fechada): absoluto, com `..`, `pasta/` (a raiz `./` também), `pasta/.` (`.`, `bin/.` e `arquivo/.`: o `normpath` tira
    o ponto e a pasta passaria por arquivo, E1.1684) e glob. A pasta sem barra, o link e a caixa só se provam com a árvore: quem
    a tem (o chamador do PR-3) recusa o item que é pasta ou link (A2 da segurança)."""
    nfc = unicodedata.normalize("NFC", item)
    if nfc.startswith("/") or ".." in nfc.split("/"):
        return None
    if nfc.endswith("/") or any(c in nfc for c in MARCAS_DE_GLOB):
        return None
    if posixpath.basename(nfc) == ".":  # o ponto no fim; o `normpath` igual a `.` sem ele já saiu acima (`./`, `.//`)
        return None
    return posixpath.normpath(nfc)


def partes_com_arquivo_em_comum(partes):
    """(erros, avisos) do corte de uma entrega grande (H10, v049 E1.1545): `partes` {nome: linha `arquivos:`}. Erro: o arquivo em
    comum entre duas partes (pela `chave_do_item`), a parte sem arquivos e o item que não se compara sem a árvore (falha
    fechada: liste os arquivos). Aviso: o número de partes fora de `PARTES_MINIMO` a `PARTES_MAXIMO`. Os nomes saem `sem_controle`."""
    erros, arquivos = [], {}
    for nome, linha in sorted(partes.items()):
        itens = itens_da_linha(linha)
        if not itens:
            erros.append(f"partes: {sem_controle(nome)}: sem arquivos: liste os arquivos (falha fechada)")
        chaves = {item: chave_do_item(item) for item in itens}
        erros += [f"partes: {sem_controle(nome)}: {sem_controle(item)} é glob, pasta, absoluto ou tem ..: liste os arquivos "
                  "(falha fechada)" for item, chave in chaves.items() if chave is None]
        arquivos[nome] = {chave for chave in chaves.values() if chave is not None}
    nomes = sorted(arquivos)
    for i, a in enumerate(nomes):
        for b in nomes[i + 1:]:
            if comum := sorted(arquivos[a] & arquivos[b]):
                erros.append(f"partes: {sem_controle(a)} <-> {sem_controle(b)}: {', '.join(map(sem_controle, comum))}")
    avisos = [] if PARTES_MINIMO <= len(partes) <= PARTES_MAXIMO else [
        f"partes: aviso: {len(partes)} partes, fora de {PARTES_MINIMO} a {PARTES_MAXIMO} (H10): reveja o corte"]
    return erros, avisos
