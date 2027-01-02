"""o escopo da `entrega` (v052 E900.1998 e E900.2060, DIVIDIR-FORGE-CHECK-EM-MODULOS): `linhas_dos_arquivos` e `le_a_pasta_de_casos`, só para o `forge-check`.

O primeiro parâmetro da `linhas_dos_arquivos`, `fc`, traz os nomes do `forge-check` que ela lê; o módulo não o importa."""
import ast
import functools


def linhas_dos_arquivos(fc, linhas, arquivos, *, raiz, pedido_id, caminho, texto, branch, etapa, base_sha, base_ref, head, de, valido, slug,
                        contagens, registros, ultimos, do_dono, shas, revisados, violacoes, declarado, reconhecidos, exigidos, autores):
    """Acrescenta em `linhas` a linha `escopo:` de cada arquivo da entrega, (linha, reprova). `reconhecidos`, `exigidos` e `autores` são
    funções: só quem precisa as chama."""
    parametros = dict(locals())  # antes de qualquer nome local: só o que a função recebeu
    # os nomes entram sem o prefixo para o laço ficar igual ao que estava no forge-check, condição por condição
    PASTA_E_REGRA, ACEITES_DO_USUARIO, ETAPAS_DE_CODIGO, BUGS_DO_QA = fc.PASTA_E_REGRA, fc.ACEITES_DO_USUARIO, fc.ETAPAS_DE_CODIGO, fc.BUGS_DO_QA
    PAPEL_DO_PARECER, PAPEL_DO_BRIEF_DO_PARECER = fc.PAPEL_DO_PARECER, fc.PAPEL_DO_BRIEF_DO_PARECER
    nome_seguro, com_controle, blob_de, modulo_do_bin = fc.nome_seguro, fc.com_controle, fc.blob_de, fc.modulo_do_bin
    modelo_de_ameacas_declarado, escopo_resolvido = fc.modelo_de_ameacas_declarado, fc.escopo_resolvido
    parecer_ancorado, parecer_publicado_na_volta = fc.parecer_ancorado, fc.parecer_publicado_na_volta
    parecer_sem_peso, parecer_sobre_o_codigo = fc.parecer_sem_peso, fc.parecer_sobre_o_codigo
    parecer_trazido, autoria_do_parecer = fc.parecer_trazido, fc.autoria_do_parecer
    reescrito_por_portao, anexo_implicito, isencao_do_dono = fc.reescrito_por_portao, fc.anexo_implicito, fc.isencao_do_dono
    parecer_mandado_pelo_portao, parecer_mesclado_na_volta = fc.parecer_mandado_pelo_portao, fc.parecer_mesclado_na_volta
    autores_da_volta, bug_do_qa_na_volta = fc.autores_da_volta, fc.bug_do_qa_na_volta
    bug_do_qa_sem_conferida, revisados_selados = fc.bug_do_qa_sem_conferida, fc.revisados_selados
    regra_do_parecer_de_volta = fc.regra_do_parecer_de_volta
    volta, da_volta = regra_do_parecer_de_volta()
    for nome in arquivos:
        acrescidas, removidas = contagens.get(nome, ("?", "?"))
        tipo = next((t for t, (pasta, _) in PASTA_E_REGRA.items() if nome.startswith(pasta + "/")), None)
        if nome.startswith(ACEITES_DO_USUARIO):  # M5.1: o aceite é do usuário e nunca é parecer, ainda que o registro de autoria exista
            tipo = None
        if modelo_de_ameacas_declarado(raiz, head, nome, declarado, ultimos):  # não é parecer: só o escopo declarado o decide
            tipo = None
        mostrado = nome_seguro(nome)
        de_portao = etapa in ETAPAS_DE_CODIGO and tipo and not com_controle(nome)  # MP1311: em toda etapa de código
        ancorado = de_portao and parecer_ancorado(raiz, base_sha, head, nome, tipo, branch, slug, reconhecidos())
        ancorado = ancorado or de_portao and parecer_publicado_na_volta(raiz, base_sha, head, nome, tipo, branch, (pedido_id, slug), autores(), ultimos)
        sem_peso = de_portao and not ancorado and parecer_sem_peso(raiz, base_sha, head, nome, tipo, branch, slug, reconhecidos(), exigidos)
        # ENTREGA-VOLTA-PARECER-SUPERADO: o parecer ancorado num brief selado do portão, ou sem peso na classe, não é o trazido do M2;
        # volta 1 (segurança A2): só com o registro de autoria do papel, porque o frontmatter que ancora é texto do autor
        # E1.568: sem registro de autoria (o Forge não o tem), o parecer ancorado sobre o código X, com só pareceres depois de X
        sobre_o_codigo = ancorado and parecer_sobre_o_codigo(raiz, base_sha, head, nome, PASTA_E_REGRA[tipo][0])
        if sobre_o_codigo and (not autores() or PAPEL_DO_BRIEF_DO_PARECER[tipo] in autores()) and not parecer_trazido(raiz, ultimos, head, nome):
            sobre_o_codigo = False  # E1.568 A1 (a do E50.6, A4): a barreira por papel não separa a instância autora da revisora
        isento = (ancorado or sem_peso) and autoria_do_parecer(raiz, registros, head, nome, tipo) or sobre_o_codigo
        if shas and tipo not in (None, "qa") and not isento and (nome not in ultimos or blob_de(raiz, head, nome) != blob_de(raiz, ultimos[nome], nome)):  # M2
            linhas.append((f"escopo: fora (parecer não conferido ou superado) {mostrado}", True))
        elif (registrado := tipo and not com_controle(nome) and autoria_do_parecer(raiz, registros, head, nome, tipo)) \
                and (p := parecer_trazido(raiz, ultimos, head, nome)):  # S4: a remoção já foi lida na conferência do P
            linhas.append((f"escopo: ok (parecer trazido {p[:7]} de {PAPEL_DO_PARECER[tipo]}) {mostrado}", False))
        elif registrado and removidas != "0" and not reescrito_por_portao(raiz, pedido_id, branch, head, nome, tipo):  # A6; G6: o portão do -REV reescreve
            papel = PAPEL_DO_PARECER[tipo]  # E900.1561: vale também para o que não é parecer, antes do ramo da merge-integracao
            linhas.append(escopo_resolvido(declarado, nome, mostrado) or
                          (f"escopo: confira {mostrado} +{acrescidas} -{removidas} (anexo com remoção do parecer de {papel}: "
                           f"reprova se fora do \"Entregar\" da entrega do {papel})", False))
        elif registrado and modulo_do_bin("forge_pareceres").e_parecer(nome):  # E900.1551: o registro não faz parecer do que não é; o escopo decide
            linhas.append((f"escopo: ok (parecer de {PAPEL_DO_PARECER[tipo]}) {mostrado}", False))
        elif revisados and not violacoes and not nome.startswith(ACEITES_DO_USUARIO) and nome != "tests/config.json":  # E1: a branch inteira, com os pareceres aprovados no head; A1: o aceite e o config nunca são anexo
            linhas.append((f"escopo: ok (merge-integracao: branch com os pareceres aprovados no head) {mostrado}", False))
        elif rotulo := anexo_implicito(raiz, de, head, slug, nome, tipo, removidas, registros):
            linhas.append((f"escopo: ok (anexo implícito: {rotulo}) {mostrado}", False))
        elif ancorado:
            linhas.append((f"escopo: ok (anexo do portão: parecer de {PAPEL_DO_PARECER[tipo]} da própria branch) {mostrado}", False))
        elif etapa in ETAPAS_DE_CODIGO and tipo and not com_controle(nome) and parecer_mandado_pelo_portao(
                raiz, base_sha, head, nome, tipo, branch, pedido_id, autores(), ultimos):
            linhas.append((f"escopo: ok (anexo do portão: parecer de {PAPEL_DO_PARECER[tipo]} mandado por brief selado do portão da branch) {mostrado}", False))
        elif etapa in ETAPAS_DE_CODIGO and valido and tipo and not com_controle(nome) and parecer_mesclado_na_volta(  # E50.1
                raiz, base_sha, valido, head, nome, tipo, branch, pedido_id, slug, autores_da_volta(raiz, caminho, texto, branch, pedido_id), ultimos):
            linhas.append((f"escopo: ok (anexo do portão: parecer de {PAPEL_DO_PARECER[tipo]} commitado na volta só com parecer) {mostrado}", False))
        elif etapa in ETAPAS_DE_CODIGO and valido and nome.startswith(BUGS_DO_QA) and not com_controle(nome) and bug_do_qa_na_volta(  # E62.1
                raiz, valido, head, nome, autores_da_volta(raiz, caminho, texto, branch, pedido_id), ultimos):
            linhas.append((f"escopo: ok (anexo do portão: registro de bug de qa commitado na volta só com docs/qa) {mostrado}", False))
        elif etapa in ETAPAS_DE_CODIGO and valido is None and nome.startswith(BUGS_DO_QA) and not com_controle(nome) and bug_do_qa_sem_conferida(  # E1.2612
                raiz, base_sha, base_ref, head, nome, branch, pedido_id, revisados_selados(raiz, caminho, texto, branch, pedido_id, "qa"),
                autores(), ultimos):
            linhas.append((f"escopo: ok (anexo do portão: registro de bug de qa, cada commit com o parecer sobre um Revisar-sha selado de qa) {mostrado}", False))
        elif sem_peso:
            linhas.append((f"escopo: ok (parecer de {PAPEL_DO_PARECER[tipo]} que a classe não exige: não é escopo do autor) {mostrado}", False))
        else:  # CONFERENCIA-PATCH-DO-DONO: o arquivo aplicado pelo dono, declarado no pedido, sai do escopo só com o commit dele
            isencao, avisos = isencao_do_dono(raiz, pedido_id, texto, do_dono.get(nome), nome, base_sha, head, base_ref)
            linhas += avisos
            linhas.append(isencao or escopo_resolvido(declarado, nome, mostrado) or (f"escopo: confira {mostrado} +{acrescidas} -{removidas}", False))
        if ancorado != fc.SEM_CONFIRMACAO:  # E900.2078: a causa é a publicação, não o brief selado
            linhas += volta.causa_do_parecer_recusado(linhas[-1], raiz, (base_sha, head), nome,  # E900.1607: a última linha é a deste arquivo
                                                      (branch, slug, reconhecidos() if de_portao else []), da_volta,
                                                      (ultimos, shas, functools.partial(aceito_se_conferido, parametros, nome)))


def aceito_se_conferido(parametros, nome, commit):
    """True se a entrega dos `parametros` aceita o `nome` com o `commit` como o último `parecer conferido` dele. Só pergunta: nada muda."""
    linhas = []
    linhas_dos_arquivos(**(parametros | {"linhas": linhas, "arquivos": [nome], "ultimos": parametros["ultimos"] | {nome: commit}}))
    return not any(reprova for _, reprova in linhas)


def le_a_pasta_de_casos(fonte, pasta):
    """O teste `fonte` lê `tests/hooks/<pasta>/` numa expressão de caminho da árvore sintática (A1 da segurança, PR 1032; comentário,
    docstring e string de dado não contam): a âncora (`Path(__file__)` com um só `.parent` / `"hooks"`, `X / "tests" / "hooks"`,
    `X / "tests/hooks"` ou o nome atribuído a uma delas) seguida de `/ "<pasta>…"` ou `.glob("<pasta>/…")` (todas: `.glob("*/*.json")`),
    ou `X / "tests/hooks/<pasta>/…"`. Fonte que não compila não lê."""
    try:
        arvore = ast.parse(fonte)
    except (SyntaxError, ValueError):
        return False
    texto = lambda n: n.value if isinstance(n, ast.Constant) and isinstance(n.value, str) else None  # noqa: E731
    barra = lambda n: isinstance(n, ast.BinOp) and isinstance(n.op, ast.Div)  # noqa: E731

    def do_arquivo(n):  # Path(__file__) ou Path(__file__).resolve()
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "resolve":
            n = n.func.value
        return isinstance(n, ast.Call) and [getattr(a, "id", None) for a in n.args] == ["__file__"]

    nomes = set()

    def ancora(n):
        if isinstance(n, ast.Name):
            return n.id in nomes
        if not barra(n):
            return False
        if texto(n.right) in ("tests/hooks", "tests/hooks/"):
            return True
        return texto(n.right) == "hooks" and ((isinstance(n.left, ast.Attribute) and n.left.attr == "parent" and do_arquivo(n.left.value))
                                             or (barra(n.left) and texto(n.left.right) == "tests"))
    for _ in range(3):  # o nome atribuído a outro nome-âncora
        nomes |= {n.targets[0].id for n in ast.walk(arvore) if isinstance(n, ast.Assign) and len(n.targets) == 1
                  and isinstance(n.targets[0], ast.Name) and ancora(n.value)}
    da_pasta = lambda s: s is not None and (s == pasta or s.startswith(f"{pasta}/"))  # noqa: E731
    for n in ast.walk(arvore):
        if barra(n) and ((ancora(n.left) and da_pasta(texto(n.right))) or (texto(n.right) or "").startswith(f"tests/hooks/{pasta}/")):
            return True
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr in ("glob", "rglob") and ancora(n.func.value) \
                and n.args and (texto(n.args[0]) == "*/*.json" or da_pasta(texto(n.args[0]))):
            return True
    return False
