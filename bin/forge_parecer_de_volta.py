"""Forge: a recusa, no selo, do brief de portão que manda revalidar o parecer de outra branch, e a causa da recusa na entrega.
ENTREGA-RECUSA-PARECER-DE-VOLTA (v052 E900.890 e E900.1607). Só biblioteca padrão; só leitura, pelas funções que o `forge-check` passa.

A conferência da entrega só aceita como anexo do portão o parecer com `branch:` igual ao da branch conferida: o de outra branch,
commitado antes da conferência, sai `fora do declarado` e trava a entrega. Aqui a recusa vem antes, na escrita do brief; a
conferência não muda e segue sendo a barreira do que esta regra não vê (pasta inteira ou glob no `arquivos:`, o parecer editado
sem o brief mandar, a branch ou o parecer que o git não lê). Na entrega, `causa_do_parecer_recusado` só explica a já decidida.

`ctx` traz do `forge-check` os nomes de `NOMES`: uma fonte só para o selo e para a entrega.
"""
import re
from types import SimpleNamespace

from forge_pareceres import e_parecer

NOMES = ("CABECALHO_BRIEF", "CABECALHO_DE_BRIEF_CAMPOS", "COMMIT", "ETAPA_DO_CABECALHO", "PASTAS_DE_PARECER", "PASTA_E_REGRA",
         "arquivos_do_brief", "blob_de", "cabecalho_do_brief", "caminho_impresso", "com_controle", "e_ancestral", "entregas_conferidas",
         "fora_de_parecer", "frontmatter_do_parecer", "git", "grupo", "na_raiz", "nomes_do_conferido", "parecer_de_portao_da_branch",
         "ref_da_base", "revisados_selados", "secoes_por", "sha_do_commit", "tipo_da_pasta", "trabalho_da_branch")
ETAPAS_DE_PORTAO = ("review", "qa", "seguranca")
BRANCH_NO_ENTREGAR = re.compile(r"\bbranch:\s*[`\"']?([^\s`\"']+)")  # o nome inteiro: `melhoria/x-outra` não é `melhoria/x`
FORMA_DE_BRANCH = re.compile(r"[A-Za-z0-9][\w./#@+-]*", re.ASCII)
TETO_DO_NOME = 100  # o `branch:` é texto do parecer: a causa o imprime cortado
FORA_DO_DECLARADO = "escopo: fora do declarado no brief "  # a recusa que o selo resolve; a do parecer superado pede outra conferência
SUPERADO = "escopo: fora (parecer não conferido ou superado) "


def recusas_do_selo(raiz, texto, pedido_txt, ctx):
    """[(linha, True)] por parecer de outra branch que o brief de portão `texto` manda tocar antes da entrega conferida; [] quando a
    regra não se aplica ou o head da branch não se lê. `raiz` é o repositório do código; `pedido_txt` traz o `## Histórico`."""
    fc = SimpleNamespace(**ctx)
    cabecalho = fc.cabecalho_do_brief(texto)
    if fc.grupo(fc.ETAPA_DO_CABECALHO, cabecalho) not in ETAPAS_DE_PORTAO:
        return []
    branch, base, base_sha = (fc.grupo(fc.CABECALHO_DE_BRIEF_CAMPOS[c], cabecalho) for c in ("Branch", "Base", "Base-sha"))
    head = fc.sha_do_commit(raiz, f"refs/heads/{branch}") or fc.sha_do_commit(raiz, f"refs/remotes/origin/{branch}")
    nomes = pareceres_do_brief(texto, fc)
    limpos = [nome for nome in nomes if not fc.com_controle(nome)]  # o nulo derruba a chamada do git: o nome com controle nem chega a ela
    recusas = [(f"parecer: {fc.caminho_impresso(nome)} tem caractere de controle no nome; Corrigir: escreva o caminho sem ele", True)
               for nome in nomes if nome not in limpos]
    if not head:
        return recusas
    citadas, versoes = branches_no_entregar(texto, fc), versoes_do_parecer(raiz, head, branch, fc)
    alheios = [(nome, outra) for nome, outra in pareceres_de_outra_branch(raiz, versoes, limpos, branch, fc)
               if branch not in citadas or outra in citadas]
    if not alheios or conferida_cobre(raiz, head, base_sha, fc.ref_da_base(raiz, base), pedido_txt, fc):
        return recusas
    esta = fc.caminho_impresso(branch)
    recusas += [(f"parecer: {fc.caminho_impresso(nome)} é parecer da branch {fc.caminho_impresso(outra)}, e a entrega da {esta} o "
                 f"recusa se ele seguir com essa `branch:`; Corrigir: revalide só depois da entrega conferida ou, se ele passa a "
                 f"ser desta branch, escreva `branch: {esta}` no Entregar", True) for nome, outra in alheios]
    return recusas


def causa_do_parecer_recusado(ultima, raiz, intervalo, nome, entrega, ctx, conferencia):
    """[(linha `causa:`, False)] quando a `ultima` linha da entrega, a do arquivo `nome`, o recusa e ele é parecer de outra branch, de
    outro portão, sem brief selado, de outra rodada ou sem conferência; senão []. `intervalo` é (Base-sha, head); `entrega`, (branch,
    slug, pedidos), com os `pedidos` [(id, caminho, texto)] em que ela procura o selo ([]: não procura); `conferencia`, o trio que a
    `causa_do_nao_conferido` lê. Só explica: nunca muda o veredito."""
    fc = SimpleNamespace(**ctx)
    branch, pasta = entrega[0], nome.rpartition("/")[0]
    tipo = fc.tipo_da_pasta(pasta)
    if not (ultima[1] and tipo and e_parecer(nome)):
        return []
    campos = fc.frontmatter_do_parecer(raiz, intervalo[1], nome) or {}
    outra, outro_tipo, revisado = (campos.get(c, "") for c in ("branch", "tipo", "commit"))
    esta, causa = fc.caminho_impresso(branch), None
    if outra and outra != branch:
        causa = (f"é parecer de outra branch ({branch_impressa(outra)}), e esta entrega é da {esta}; Corrigir: tire o arquivo da "
                 f"entrega (volte à versão da base) ou peça ao portão o parecer desta branch, com `branch: {esta}`")
    elif (tipo, outro_tipo) == ("revisao-devops", "review"):  # o brief do devops também é `Etapa: review`: o engano é o `tipo:`
        causa = f"está com `tipo: review`, e em {pasta}/ o tipo é outro; Corrigir: peça ao portão que grave `tipo: {tipo}`"
    elif outro_tipo != tipo and outro_tipo in fc.PASTA_E_REGRA:
        causa = (f"é parecer de outro portão (`tipo: {outro_tipo}`); Corrigir: o lugar dele é {fc.PASTA_E_REGRA[outro_tipo][0]}/; em "
                 f"{pasta}/, só o de `tipo: {tipo}`")
    elif ultima[0].startswith(FORA_DO_DECLARADO):
        causa = causa_do_selo(raiz, intervalo, nome, tipo, entrega, revisado, fc)
    elif ultima[0].startswith(SUPERADO) and (outra, outro_tipo) == (branch, tipo):
        causa = causa_do_nao_conferido(raiz, intervalo, nome, tipo, entrega, revisado, conferencia, fc)
    return [(f"causa: {fc.caminho_impresso(nome)} {causa}", False)] if causa else []


def branch_impressa(nome):
    """O `branch:` do parecer na saída: só com forma de nome de branch, e cortado."""
    if not FORMA_DE_BRANCH.fullmatch(nome):
        return "`branch:` inválida"
    return f"`branch: {nome[:TETO_DO_NOME]}{'...' if len(nome) > TETO_DO_NOME else ''}`"


def causa_do_selo(raiz, intervalo, nome, tipo, entrega, revisado, fc):
    """A causa quando só o selo falta: a entrega aceitaria o parecer (`parecer_de_portao_da_branch`, a regra dela) se o `commit:`
    `revisado` fosse o `Revisar-sha:` de um brief selado do portão. Havendo o selo de um código mais novo, é de outra rodada. Se falta
    outra condição (veredito, `pedido:`), None."""
    branch, slug, pedidos = entrega
    if not fc.COMMIT.match(revisado):
        return None
    so_o_selo = [p for p in pedidos
                 if fc.parecer_de_portao_da_branch(raiz, *intervalo, nome, tipo, branch, p[0], slug, lambda _: {revisado})]
    if not so_o_selo:
        return None
    selados = set().union(*(fc.revisados_selados(raiz, caminho, texto, branch, pedido, tipo) for pedido, caminho, texto in so_o_selo))
    commit = fc.sha_do_commit(raiz, revisado)
    if commit and any(novo != commit and fc.e_ancestral(raiz, commit, novo) for novo in selados):
        return (f"é parecer de outra rodada (`commit: {revisado[:12]}`): há brief selado do portão para um código mais novo desta branch; "
                "Corrigir: peça ao portão o parecer desse código, com o `commit:` igual ao `Revisar-sha:` do último brief selado")
    return (f"não tem brief selado do portão: nenhum desta branch e deste pedido traz o `commit: {revisado[:12]}` no `Revisar-sha:`; "
            "Corrigir: peça à sessão principal o brief selado do portão; o `commit:` do parecer tem de ser o `Revisar-sha:` dele")


def causa_do_nao_conferido(raiz, intervalo, nome, tipo, entrega, revisado, conferencia, fc):
    """A causa quando falta a conferência do parecer da própria branch (v052 E900.2064): regravado depois da última, ou nunca conferido.
    `conferencia` é (último conferido de cada arquivo, shas conferidos, `aceita`): a linha do Histórico só é indicada se a entrega, com
    ela, aceita o arquivo (`aceita(commit)`); o regravado que ela ainda recusa ganha a causa do selo. Na dúvida, None, e sai só a recusa:
    nome ou retorno de carro que outro leitor leria diferente, commit que muda mais que o parecer, versão já conferida (a superada de
    verdade) e última conferência fora da história do commit."""
    (ultimos, shas, aceita), head = conferencia, intervalo[1]
    if not FORMA_DE_BRANCH.fullmatch(nome) or b"\r" in fc.git(raiz, "cat-file", "blob", f"{head}:{nome}", bruto=True)[1]:
        return None
    gravado, ultimo, atual = fc.git(raiz, "rev-list", "-1", head, "--", nome)[1], ultimos.get(nome), fc.blob_de(raiz, head, nome)
    if fc.nomes_do_conferido(raiz, gravado) != [nome]:
        return None
    if any(nome in (fc.nomes_do_conferido(raiz, sha) or ()) and fc.blob_de(raiz, sha, nome) == atual for sha in shas):
        return None
    if ultimo and not fc.e_ancestral(raiz, ultimo, gravado):
        return None
    causa = (f"foi regravado depois da última conferência (`{ultimo[:12]}`)" if ultimo else
             "nunca foi conferido (nenhum `parecer conferido` que esta cópia lê o traz)")
    if aceita(gravado):
        return (f"{causa}; Corrigir: a sessão principal lê `git show {gravado}` e, se aceitar o parecer, grava no fim do `## Histórico` "
                f"a linha `- <data> <hora>: parecer conferido {gravado}, {nome}`")
    selo = causa_do_selo(raiz, intervalo, nome, tipo, entrega, revisado, fc) if ultimo else None
    return f"{causa} e {selo}" if selo else None


def branches_no_entregar(texto, fc):
    """Os nomes que o Entregar manda gravar em `branch:`, sem a pontuação do fim da frase."""
    entregar = "\n".join(fc.secoes_por(texto, fc.CABECALHO_BRIEF).get("Entregar", []))
    return {nome.rstrip(".,;:)") for nome in BRANCH_NO_ENTREGAR.findall(entregar)}


def pareceres_do_brief(texto, fc):
    """Os caminhos exatos do `arquivos:` que são parecer da raiz de uma pasta de parecer, cada um uma vez: a pasta, o glob e o modelo
    (`_*`) ficam de fora."""
    return [nome for nome in dict.fromkeys(fc.arquivos_do_brief(texto))
            if e_parecer(nome) and any(fc.na_raiz(nome, pasta) for pasta in fc.PASTAS_DE_PARECER)]


def versoes_do_parecer(raiz, head, branch, fc):
    """Os commits da branch em que o parecer se lê, o mais novo primeiro: com a local (`head`) atrasada, a do servidor que a contém e ela.
    Divergentes, ou com o git que falha, só o `head`."""
    remoto = fc.sha_do_commit(raiz, f"refs/remotes/origin/{branch}")
    if remoto and fc.e_ancestral(raiz, head, remoto):
        return (remoto, head)
    return (head,)


def pareceres_de_outra_branch(raiz, versoes, nomes, branch, fc):
    """[(arquivo, branch dele)] dos `nomes` com `branch:` de outra na primeira das `versoes` que a diz: o parecer apagado ou sem
    `branch:` na mais nova não encobre o da local. O que nenhuma diz fica de fora."""
    achados = []
    for nome in nomes:
        ditas = ((fc.frontmatter_do_parecer(raiz, versao, nome) or {}).get("branch") for versao in versoes)
        outra = next(filter(None, ditas), None)
        if outra and outra != branch:
            achados.append((nome, outra))
    return achados


def conferida_cobre(raiz, head, base_sha, base_ref, pedido_txt, fc):
    """Alguma `entrega conferida` do pedido é trabalho da própria branch (a herdada da base não conta) e é o head ou só tem pareceres
    depois dela. Sem o Base-sha legível não há como separar a herdada: nenhuma vale."""
    if not fc.sha_do_commit(raiz, base_sha):
        return False
    da_branch = fc.trabalho_da_branch(raiz, head, base_sha, base_ref)
    return any(sha in da_branch and (sha == head or fc.fora_de_parecer(raiz, sha, head) is None)
               for sha in fc.entregas_conferidas(pedido_txt))
