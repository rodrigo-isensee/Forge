"""o cache do `brief gerar` só dentro do processo (N1) e a conferência de frescor antes de gravar (v049 E1.1561).

PR-A do passo 2 do BRIEF-GERAR-LENTO. Sem chamador: o `bin/forge-check` o liga num PR seguinte (PR-B).

- O `Contexto` nasce numa chamada do gerador e morre com ela, nunca em variável de módulo nem em `lru_cache`: os hooks importam o
  `forge-check` como módulo, e um memo de módulo serviria o pedido velho ao uso seguinte (T5).
- O cache em disco (N2) fica de fora: afrouxa o K-166, o R-BRIEF e a ADR 0009 e espera a decisão do dono (Q1 do desenho)."""
import hashlib
import os
import re
from pathlib import Path

NOME_DE_BRIEF = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*\.md")  # a forma do `brief selado docs/briefs/<nome>` do Histórico


class Contexto:
    """Memo por chave de uma chamada do gerador: `obter` calcula uma vez por chave; `descartar` esquece tudo (o pedido regravado
    pelo arquivamento, R12)."""

    def __init__(self):
        self._memo = {}

    def obter(self, chave, calcular):
        if chave not in self._memo:
            self._memo[chave] = calcular()
        return self._memo[chave]

    def descartar(self):
        self._memo.clear()


def chave_do_pedido(caminho, dados):
    """(caminho real, sha256 dos bytes lidos): o mesmo conteúdo em duas raízes não divide a entrada (T8), e o link cai no pedido real."""
    return os.path.realpath(caminho), hashlib.sha256(dados).hexdigest()


def briefs_das_raizes(raizes):
    """Os briefs (`docs/briefs/<nome>.md`, arquivo comum) de cada raiz, na ordem das raízes, com um `os.scandir` por raiz. Fica de
    fora: `docs` ou `docs/briefs` que seja link (levaria a leitura para fora da raiz), entrada que seja link ou pasta e nome fora
    da forma."""
    achados = []
    for raiz in raizes:
        briefs = os.path.join(os.path.realpath(raiz), "docs", "briefs")
        if os.path.realpath(briefs) != briefs:  # `docs` ou `docs/briefs` que é link
            continue
        try:
            with os.scandir(briefs) as entradas:
                achados.extend(sorted(Path(e.path) for e in entradas
                                      if NOME_DE_BRIEF.fullmatch(e.name) and e.is_file(follow_symlinks=False)))
        except OSError:  # raiz sem docs/briefs: nada a ler nela
            continue
    return achados


def linhas_novas(antes, depois):
    """As linhas do `## Histórico` relido (`depois`) que vieram depois do instantâneo (`antes`), ou None se o começo não bate
    (arquivamento, edição à mão): aí tudo se recalcula."""
    antes, depois = list(antes), list(depois)
    if depois[:len(antes)] != antes:
        return None
    return depois[len(antes):]


def conferidas_desde(cobres, antes, depois, conferidas, muda):
    """Conferência de frescor antes de gravar o lote: as etapas do lote (`cobres`) conferidas no Histórico relido (`depois`). O lote
    só grava com o retorno vazio, e o K-166 vale no instante da gravação (T6, T7).
    - `conferidas(historico)`: o conjunto de etapas conferidas (o `etapas_conferidas` do `forge-check`, ligado no PR-B);
    - `muda(linha)`: se a linha pode conferir uma etapa (a `entrega conferida`). Com o começo igual e nenhuma linha nova que mude,
      o conjunto é o do instantâneo, já conferido ao montar, e nada se recalcula."""
    novas = linhas_novas(antes, depois)
    if novas is not None and not any(muda(linha) for linha in novas):
        return frozenset()
    return frozenset(cobres) & frozenset(conferidas(list(depois)))
