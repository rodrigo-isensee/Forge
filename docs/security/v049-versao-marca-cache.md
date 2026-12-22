---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-versao-marca-cache
commit: c9a695d69c7b94a94506b416a7f8b2afc12918a3
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-22
---
# Review de segurança: v049 (PR 1651, PR-1b1, `patch_sem_guarda`), revalidação 1

Etapa E1.3291, volta 1 (E1.3294). A rodada anterior (aprovada em `ae9c8b30e`, com A1 e A2 recomendados) fica no git. Delta lido (`forge-check parecer delta`, `ae9c8b30e..c9a695d69`): no domínio, só `bin/forge_versoes.py`, com `DIGITOS` (`:30`), `LINHA_DE_TAG` e `_linhas_de_tag` (`:121-130`) e `NUMERO` (`:134`). Fora do domínio, li o teste novo e o mutante `tests/mutantes/v049-versao-marca-cache-4.json`. CI do head `c9a695d69` conferido: está todo verde, exceto `bateria (espera parecer)`. Rodei aqui `tests/test_versoes_marca_sem_guarda.py` (35 testes, verdes).

## Gatilhos
Gatilhos: controle de guarda (marca que dispensa a guarda de versão), parse de entrada da rede (`ls-remote`)

## Mitigações do modelo de ameaças (`docs/security/ameacas/v049-versao-patch-v2.md`)
- V1.1b: agora cumprida. O nome idêntico vale com `split("\n")` e `fullmatch` da linha (`bin/forge_versoes.py:127-128`), e o dígito só ASCII, com teto (`:30` e `:134`). Provas: os testes das linhas `:247`, `:254`, `:258` e `:265` e os mutantes 4.json.
- V1.1c, V1.1d e V1.1e: continuam cumpridas. As sondas da rodada anterior deram o mesmo resultado no head novo.

## Achados
- A1 (recomendado) bin/forge_versoes.py:127 · corrigido em c9a695d69: split("\n") + fullmatch; U+2028, U+0085 e U+2029 dão (False, None), inclusive no git real
- A2 (recomendado) bin/forge_versoes.py:30 · corrigido em c9a695d69: [0-9]{1,9} em versao_de e NUMERO com o mesmo teto; dígito U+0661 e 5000 dígitos não contam e não levantam exceção
- A3 (recomendado) bin/forge_versoes.py:129 · não explorável: a linha que não casa é descartada em silêncio, e a v0.50.2 sem marca, com sha maiúsculo ou \r no fim entre v0.50.1 e v0.50.3 marcadas, dá (True, None). O git não emite isso, e quem forja a saída pode omitir a linha. Cartão: linha não vazia que não casa dá (False, None)

## Sondas

## Detalhe dos achados
**Sondas repetidas no head novo.** `sonda.py` (saída fingida): o legítimo dá `(True, None)`. Dão `(False, None)` todos estes casos: U+2028 e U+0085 forjando a marca, tag e marca com dígito U+0661, CRLF em toda a saída, anotada, marca anotada, sha diferente, sha maiúsculo, zero à esquerda, ref ou marca repetida, buraco, intervalo vazio, espaço, tab extra, linha sem tab, lixo e saída vazia. A tag U+0662 sozinha deixou de virar a `ultima`. `real.py`, num repositório git real com tags de dígito não ASCII: `(True, None)` e `ultima 0.50.1` (antes era 0.51.0). Repositório git real com a marca `sem-guarda/v0.50.1<U+2028>x`: `(False, None)`, onde a rodada anterior dava `(True, None)`. `grande.py` (número de 5000 dígitos): `(True, None)` e `0.50.1`, sem exceção.

**Desvios novos pedidos.**
- `\r` solto: no meio da marca, no fim só da marca ou como único separador, dá `(False, None)`. O git real recusa `\r` e espaço em nome de ref.
- NUL: na marca ou separando linhas, dá `(False, None)`.
- Linha vazia no meio: é ignorada, e o resultado é igual ao da saída sem ela (legítimo `(True, None)`; com tag sem marca, `(False, None)`).
- Sha de 40 dígitos hex em maiúsculas: nas duas linhas ou só na marca, dá `(False, None)`. Sha de 64 ou de 7 dígitos também dá `(False, None)` (`:185`).
- Número de 10 dígitos: `v0.50.1234567890` não é versão para `versao_de`, `_maior_tag` nem `patch_sem_guarda`. A `ultima` continua 0.50.1 e a guarda olha o intervalo até ela. Com 9 dígitos e sem marca, dá `(False, None)`. `atual` com 10 dígitos dá `versão atual ilegível`. Quem chama baixa a `ultima`, então a tag ignorada nunca é instalada.
- Orçamento: uma linha de 1 MB leva cerca de 8 ms em `_linhas_de_tag`.

**A3.** Evidência: `bin/forge_versoes.py:129`. Nas mesmas condições, a versão anterior (`splitlines` + `partition`) dava `(False, None)`. A `_linhas_de_tag` descarta a linha e a tag some do intervalo. Por isso o "CRLF dá (False, None)" vale para a saída toda em CRLF, mas não para uma linha só. Não há caminho de ataque: o git só emite sha em minúsculas e recusa `\r` em ref, e um servidor que forje a saída pode simplesmente omitir a linha, com o mesmo efeito. Severidade informativa. Correção (defesa em profundidade, cartão): em `patch_sem_guarda`, uma linha não vazia que não casa `LINHA_DE_TAG` dá `(False, None)`. Isso fica igual ao "saída ilegível" da docstring. Esforço P. Dono: autor do PR.

## Riscos aceitos e ferramentas
Nenhum risco aceito. O residual V1.1h continua com o dono. Ferramentas: sondas locais com a biblioteca padrão e git real (repositórios descartáveis no scratchpad), o teste novo rodado e o CI do head. gitleaks, osv-scanner e zizmor não se aplicam, porque o delta não tem segredo, dependência nem workflow.
