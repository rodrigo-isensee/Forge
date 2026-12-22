---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-versao-marca-cache
commit: c9a695d69c7b94a94506b416a7f8b2afc12918a3
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-22
---
# Review: v049 (PR 1651, PR-1b1, E1.3290)

Diff revisado: `b673bde27..ae9c8b30e` (Base-sha do brief até o head), 1 commit; código só em `bin/forge_versoes.py` (cerca de 63 linhas novas, dentro do teto H1), mais o teste novo `tests/test_versoes_marca_sem_guarda.py`, 3 specs de mutantes (24 mutantes) e o fragmento `changelog.d/v049-versao-marca-cache.md`. Escopo do E1.3283 cumprido: função nova sem chamador, sem tocar `hooks/doutor.py` (PR-1b2 fica fora).

## Achados
- A1 (recomendado) bin/forge_versoes.py:161 · as linhas 161-162 e 170-171 tiram o nome e a versão da ref duas vezes no mesmo laço de saída; um ajudante `_versao_da_ref(ref)` deixa uma fonte só e encurta a função. Sem defeito: as duas regras dão o mesmo resultado hoje.

## Sondas

## Revalidação no head c9a695d69 (volta 1, E1.3294; delta lido)
Parecer anterior: aprovado sobre `ae9c8b30e` (commit do parecer `b90522b24`). `forge-check parecer delta docs/reviews/v049-versao-marca-cache.md` (intervalo `ae9c8b30e..c9a695d69`) listou o delta lido: `bin/forge_versoes.py` 30, 34, 112, 121-130, 134, 156; `tests/test_versoes_marca_sem_guarda.py` 247-271 (4 testes novos em `SaidaFingida`); `tests/mutantes/v049-versao-marca-cache-4.json` (5 mutantes novos). O resto ficou como já lido na rodada 1. Critério: o mesmo da rodada anterior, sem `critério mudou:`.

- `_linhas_de_tag` separa só por `\n` e casa a linha inteira (`fullmatch` de sha hex minúsculo, tab e `refs/tags/` em ASCII visível); `_maior_tag` e `patch_sem_guarda` passam a ler as mesmas linhas, fonte única. Linha que não casa (aviso do git juntado do stderr, CRLF, U+2028 e U+0085, espaço) fica de fora, sem exceção.
- `DIGITOS = [0-9]{1,9}` em `versao_de` e `NUMERO` com o mesmo teto: só ASCII e sem o `ValueError` do `int()` longo. Os chamadores de `versao_de` em `hooks/doutor.py` já tratam `None` (o `versao_instalada` filtra), e versão real tem bem menos de 10 dígitos.
- **`ultima_versao` sem mudança para saída real do git:** (1) `ls-remote --tags --refs` real contra o `origin` do Forge e contra a cópia local (98 linhas cada): o corpo velho (`ae9c8b30e`) e o novo dão `('0.50.4', None)`, iguais; (2) diferencial com `rodar_git` fingido em 20000 saídas sorteadas no formato que o git emite (sha de 40 e 64, `^{}`, marca, `V`, zero à esquerda, `-rc1`, aviso no fim, rc 0, 1 e None): 544 diferentes, todas com componente de 10 ou mais dígitos na ref, que é o teto pedido; nenhuma outra. O `text=True` do `rodar_git` já converte CRLF, então o `(False, None)` do CRLF só alcança saída fingida.
- Testes e mutantes: `python3 -m unittest tests.test_versoes_marca_sem_guarda`, 35 testes OK. Cada guarda nova tem mutante em `tests/mutantes/v049-versao-marca-cache-4.json` (`bin/forge_versoes.py`:127 o `split`, :128 o `fullmatch`, :129 o `if achou`, :30 o ASCII e o teto) e teste de comportamento do ramo de falha; a mutação da spec `-4.json` passou no CI do head (local, o `forge-mutante` recusou pela carga da máquina, saída do semáforo). Código do item: 79 linhas novas em `bin/` no total, dentro do H1.

## Parecer
Aprovado. Faz o que o corte PR-1b1 pede, nem mais nem menos (desenho §4, bloco PR-1b, e os ataques V1.1b a V1.1e):

- **V1.1b:** a marca só vale com nome idêntico à tag (`PREFIXO_MARCA + nome`) e a tag só com `fullmatch` estrito (`NOME_ESTRITO`, sem zero à esquerda); a ref aninhada `refs/tags/x/refs/tags/sem-guarda/...` não começa com `v` depois do prefixo e não conta; versão repetida no intervalo (dois nomes ou a mesma ref duas vezes), contada por tupla e por lado, dá `(False, None)`.
- **V1.1c:** sha40 minúsculo exigido e igual nas duas refs; tag ou marca com linha `^{}` (anotada) dá `False`. Sem `--refs` de propósito, para ver o `^{}`; a ordem das linhas não importa (conjuntos).
- **V1.1d:** um único `ls-remote` dá a `ultima` e as marcas; o intervalo é `(atual, ultima]` com `de < versao <= ate` nos dois laços; intervalo vazio, remoto sem tag ou versão atual ilegível falham fechado.
- **V1.1e e a troca em `ultima_versao`:** o brief pedia `ultima_versao` como estava; o autor extraiu `_maior_tag` e a chama dos dois lados. Conferi que o comportamento não muda: (1) leitura, os dois ramos (`None, None` sem tag e a junção por `.` do `max`) estão iguais; (2) teste diferencial meu, o corpo antigo (`git show b673bde27:bin/forge_versoes.py`) contra o novo, com `rodar_git` fingido em 20000 saídas sorteadas (`^{}`, marca, ref aninhada, zero à esquerda, linha sem tab, `V` maiúsculo, rc 0/1/None): `iguais 20000`; (3) `python3 -m unittest tests.test_atualizar`: 111 testes OK (3 pulados). Aceito a troca: ela é o que garante a mesma `ultima` por construção (V1.1e), em vez de dois laços que podem divergir; a marca não entra no `_maior_tag` (o nome sem prefixo `sem-guarda/...` não casa com `versao_de`). O PR traz critério de reversão para esse ponto.
- **Nunca exceção:** `url_valida` e `versao_de(str(...))` aceitam qualquer tipo; `rodar_git` devolve `(None, "")` no tempo esgotado, que cai no ramo de erro.

Regras "leitura" do `docs/engineering/praticas.md` que alcançam o diff: nomes e tamanho das funções ok (`patch_sem_guarda` com 33 linhas, `_marcada` e `_maior_tag` curtas), duplicação só a do A1; regras com ID e ADRs, sem violação (R-CUSTO: só `git ls-remote`, já usado; R-NEUTRO: nada de projeto). Segurança fica com o parecer do `security-engineer` (R-SEGURANCA).

Regras "ferramenta" (rodada 1, no head ae9c8b30e; a rodada 2 está na revalidação acima), citadas do CI do head, sem refazer: suíte nas 10 partes verde; mutação das 3 specs do diff (`tests/mutantes/v049-versao-marca-cache.json`, `-2.json`, `-3.json`) verde; catraca (conferência) verde; instalação verde. À mão, só o teste novo: `python3 -m unittest tests.test_versoes_marca_sem_guarda`, 31 testes OK.

- ci: c9a695d69c7b94a94506b416a7f8b2afc12918a3 verde
`gh pr checks 1651` lido no head c9a695d69 (run 50970014084): todos pass, a mutação das 4 specs do diff inclusa, fora `bateria (espera parecer)`, que espera o parecer; nenhum vermelho.
