"""Forge: a decisão do dono que cita itens pelo ID entra no brief que trata deles (v052 E900.893, SUG-DECISAO-COM-IDS-DE-ITENS).

A linha de decisão leva o campo `itens: OP2, DC4`. Ela se aplica ao brief cujo texto (o `## Entregar`) cita um desses IDs:
- só por ID inteiro, em qualquer caixa: `OP2` não casa com `OP21`; o item casa com o subitem dele (`OP2` e `OP2.1`), como `E1` e `E1.2`;
- a faixa vale pelos do meio: `OP2 a OP5` casa com `OP3`;
- na dúvida, entra: campo sem ID legível (`itens: todos`) ou lista que não se lê até o fim (`OP2, os demais`, `OP2...`).
ID é a palavra que abre com letra e tem número, ou a sigla em maiúsculas com hífen (cartão); regra (`R-*`) e ADR não são itens.
O campo abre a linha ou vem depois de pontuação; no meio da frase (`a tabela de 15 itens: sim`), só o ID casa, sem a dúvida.
`com_itens` só acrescenta: nada do que já se aplicava sai. O `forge-check` chama `referencias` ao gerar e ao conferir o brief.
Só biblioteca padrão; não lê arquivo.
"""
import re

CAMPO = re.compile(r"\bite(?:m|ns)\s*:\s*", re.I)
ENFEITE = re.compile(r"[`*\"'“”()\[\]<>]")  # ênfase, aspas e parênteses em volta do ID não mudam o ID
ID = r"(?<![^\W_])[A-Za-z][^\W_]*(?:[-_][^\W_]+|\.[0-9][^\W_]*)*"
FAIXA = (r"(?<![^\W_])(?<![-_.])([A-Za-z]+)([0-9]{1,9})\s*(?:\b(?:a|à|ao|até)\b|\.{2,}|[…–—-])\s*"
         r"([A-Za-z]*)([0-9]{1,9})(?![^\W_]|[-_][^\W_])")
PRIMEIRO = re.compile(rf"{FAIXA}|({ID})", re.I)
SEGUINTE = re.compile(rf"(?:\s*(?:[,;/+&]|\b(?:e|ou)\b))+\s*(?:{FAIXA}|({ID}))", re.I)
SOBRA = re.compile(r"\s*(?:[,/+&…]|\.{2,}|\b(?:e|ou|a|à|ao|até|etc)\b)", re.I)  # depois do último ID: a lista continua e não se leu
INICIO = 90  # caracteres da decisão na referência curta (a data e o começo do texto): o brief tem teto
COM_NUMERO_OU_SIGLA = re.compile(r"[0-9]|^[A-Z]+(?:-[A-Z]+)+$")


def e_id(palavra):
    """True se a palavra é ID de item: tem número, ou é sigla em maiúsculas com hífen; `R-*` e `ADR-*` não são."""
    return not palavra.startswith(("R-", "ADR-")) and COM_NUMERO_OU_SIGLA.search(palavra) is not None


def ids_e_faixas(texto):
    """(IDs em minúscula, faixas `(prefixo, de, até)`) citados no texto; as pontas da faixa também são IDs."""
    texto = ENFEITE.sub(" ", texto)
    ids = {p.casefold() for p in re.findall(ID, texto) if e_id(p)}
    faixas = []
    for prefixo, de, outro, ate in re.findall(FAIXA, texto, re.I):
        prefixo, outro = prefixo.casefold(), outro.casefold()
        if outro in ("", prefixo):
            faixas.append((prefixo, int(de), int(ate)))
            ids |= {prefixo + de, prefixo + ate}
    return ids, faixas


def na_faixa(id_, faixas):
    """True se o ID simples (`op3`, e o subitem `op3.1`) está entre as pontas de uma das faixas do mesmo prefixo."""
    m = re.match(r"([a-z]+)([0-9]{1,9})(?:\.|$)", id_)
    return any(m[1] == prefixo and de <= int(m[2]) <= ate for prefixo, de, ate in faixas) if m else False


def mesmo_item(a, b):
    """O mesmo ID, ou um é o subitem do outro (`op2` e `op2.1`)."""
    return a == b or a.startswith(b + ".") or b.startswith(a + ".")


def em_duvida(resto):
    """True se a lista que segue `itens:` não se lê até o fim: não abre com ID, continua depois do último ID lido ou traz faixa
    invertida ou entre prefixos diferentes (`OP2 a DC4`)."""
    fim, m = 0, PRIMEIRO.match(resto)
    while m:
        if m[5] is None:  # casou a faixa, não o ID
            if m[3].casefold() not in ("", m[1].casefold()) or int(m[2]) > int(m[4]):
                return True
        elif not e_id(m[5]):
            break
        fim = m.end()
        m = SEGUINTE.match(resto, fim)
    return not fim or SOBRA.match(resto, fim) is not None


def aplica(linha, ids, faixas):
    """True se a decisão tem o campo `itens:` e cita um item do brief (`ids` e `faixas` dele), ou se o campo deixa dúvida."""
    crua, linha = linha, ENFEITE.sub(" ", linha)  # troca um caractere por um: a posição vale nas duas
    campos = list(CAMPO.finditer(linha))
    if not campos:
        return False
    if any(em_duvida(linha[m.end():]) for m in campos if not crua[:m.start()].rstrip()[-1:].isalnum()):
        return True
    da_decisao, faixas_dela = ids_e_faixas(linha[campos[0].end():])  # até o fim da linha: `OP2 (parcial), DC4` não perde o DC4
    return (any(mesmo_item(a, b) for a in da_decisao for b in ids)
            or any(na_faixa(a, faixas) for a in da_decisao) or any(na_faixa(b, faixas_dela) for b in ids))


def com_itens(fontes, aplicaveis, texto):
    """As decisões `(rel, n, linha)` já `aplicaveis` mais as que citam item do `texto` do brief, na ordem de `fontes`
    (`[(rel, [(n, linha)])]`, de `decisoes_cobradas`). Nenhuma das `aplicaveis` sai."""
    ids, faixas = ids_e_faixas(texto)
    todas = [(rel, n, linha) for rel, linhas in fontes for n, linha in linhas]
    return [d for d in todas if d in aplicaveis or aplica(d[2], ids, faixas)]


def referencias(fontes, aplicaveis, texto, chave, presentes=""):
    """A linha curta `<arquivo>:<linha> · <início da decisão>` das que entram só pelos itens: fora as `aplicaveis`, que o brief copia
    inteiras, e as que já estão em `presentes`. A `chave` normaliza a linha; o início acha a decisão se o número da linha mudar."""
    so_itens = [d for d in com_itens(fontes, aplicaveis, texto) if d not in aplicaveis]
    curtas = [(f"{rel}:{n}", chave(linha)[:INICIO].rstrip()) for rel, n, linha in so_itens]
    return [f"{lugar} · {inicio}" for lugar, inicio in curtas if inicio not in presentes]
