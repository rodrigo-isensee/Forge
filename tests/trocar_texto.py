"""Troca de texto que falha quando o trecho não existe (TROCAR-QUE-FALHA, v052 E900.700).

O `str.replace` que não acha o trecho devolve o texto igual, sem erro: a variante fica igual ao original e o teste passa
sem provar nada. Use `trocar` onde a troca monta a variante que o teste prova; onde a ausência do trecho é normal
(limpar uma saída, escapar um caminho), siga com o `str.replace`.
"""


def trocar(texto, velho, novo, vezes=-1):
    """O `texto.replace(velho, novo, vezes)`, ou AssertionError se `velho` é vazio ou não está em `texto`."""
    if not velho:
        raise AssertionError("trocar: trecho vazio; diga o que trocar")
    if velho not in texto:
        raise AssertionError(f"trocar: o trecho não existe no texto, a variante sairia igual ao original: {velho!r}")
    return texto.replace(velho, novo, vezes)
