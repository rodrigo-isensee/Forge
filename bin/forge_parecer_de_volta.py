"""Forge: a recusa, no selo, do brief de portão que manda revalidar o parecer de outra branch, e a causa da recusa na entrega.
ENTREGA-RECUSA-PARECER-DE-VOLTA (v052 E900.890 e E900.1607). Só biblioteca padrão; só leitura, pelas funções que o `forge-check` passa.

A conferência da entrega só aceita como anexo do portão o parecer com `branch:` igual ao da branch conferida: o de outra branch,
commitado antes da conferência, sai `fora do declarado` e trava a entrega. Aqui a recusa vem antes, na escrita do brief; a
conferência não muda e segue sendo a barreira do que esta regra não vê (pasta inteira ou glob no `arquivos:`, o parecer editado
sem o brief mandar, a branch ou o parecer que o git não lê). Na entrega, `causa_da_recusa` só explica a recusa já decidida.

`ctx` traz do `forge-check` os nomes de `NOMES`: uma fonte só para o selo e para a entrega.
"""
import re
from types import SimpleNamespace

from forge_pareceres import e_parecer

NOMES = ("CABECALHO_BRIEF", "CABECALHO_DE_BRIEF_CAMPOS", "COMMIT", "ETAPA_DO_CABECALHO", "PASTAS_DE_PARECER", "PASTA_E_REGRA",
         "arquivos_do_brief", "cabecalho_do_brief", "caminho_impresso", "com_controle", "e_ancestral", "entregas_conferidas",
         "fora_de_parecer", "frontmatter_do_parecer", "grupo", "na_raiz", "ref_da_base", "secoes_por", "sha_do_commit",
         "tipo_da_pasta", "trabalho_da_branch")
ETAPAS_DE_PORTAO = ("review", "qa", "seguranca")
BRANCH_NO_ENTREGAR = re.compile(r"\bbranch:\s*[`\"']?([^\s`\"']+)")  # o nome inteiro: `melhoria/x-outra` não é `melhoria/x`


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


def causa_da_recusa(ultima, raiz, head, nome, branch, ctx):
    """[(linha `causa:`, False)] quando a `ultima` linha da entrega, a do arquivo `nome`, o recusa e ele é parecer de outra branch, de
    outro portão ou de outra rodada (o `commit:` que revisou não é o código de agora); senão []. Só explica: nunca muda o veredito."""
    fc = SimpleNamespace(**ctx)
    pasta = nome.rpartition("/")[0]
    tipo = fc.tipo_da_pasta(pasta)
    if not (ultima[1] and tipo and e_parecer(nome)):
        return []
    campos = fc.frontmatter_do_parecer(raiz, head, nome) or {}
    outra, outro_tipo, revisado = (campos.get(c, "") for c in ("branch", "tipo", "commit"))
    esta = fc.caminho_impresso(branch)
    if outra and outra != branch:
        causa = (f"é parecer de outra branch (`branch: {fc.caminho_impresso(outra)}`), e esta entrega é da {esta}; Corrigir: tire o "
                 f"arquivo da entrega (volte à versão da base) ou peça ao portão o parecer desta branch, com `branch: {esta}`")
    elif outro_tipo != tipo and outro_tipo in fc.PASTA_E_REGRA:
        causa = (f"é parecer de outro portão (`tipo: {outro_tipo}`); Corrigir: o lugar dele é {fc.PASTA_E_REGRA[outro_tipo][0]}/; em "
                 f"{pasta}/, só o de `tipo: {tipo}`")
    elif fc.COMMIT.match(revisado) and (motivo := fc.fora_de_parecer(raiz, revisado, head)):
        causa = (f"é parecer de outra rodada (`commit: {revisado[:12]}`): {motivo}; Corrigir: peça ao portão que revalide o código de "
                 "agora e grave o `commit:` dele")
    else:
        return []
    return [(f"causa: {fc.caminho_impresso(nome)} {causa}", False)]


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
