---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-versao-marca-cache
commit: ae9c8b30e9fb57f519a6e3ec3db8ee35a6a5e160
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-22
---
# Review de segurança: v049 (PR 1651, PR-1b1, `patch_sem_guarda`)

Etapa E1.3291. Escopo: `bin/forge_versoes.py` (`_maior_tag`, `patch_sem_guarda`, `_marcada`) e o teste `tests/test_versoes_marca_sem_guarda.py` (31 testes, verdes rodados aqui). A função ainda não tem chamador, então nenhum dos achados abaixo pode ser explorado hoje. CI do head conferido: todos os checks verdes, exceto `bateria (espera parecer)`, que espera este parecer.

## Gatilhos
Gatilhos: controle de guarda (marca que dispensa a guarda de versão), parse de entrada da rede (`ls-remote`)

## Mitigações do modelo de ameaças (`docs/security/ameacas/v049-versao-patch-v2.md`)
- V1.1b: cumprida em parte. O nome da tag `v` passa por `fullmatch` estrito (`bin/forge_versoes.py:166-172`), a versão repetida dá false (`:153-155`) e a cauda `x/refs/tags/sem-guarda/...` dá false (sonda). O "nome idêntico" da marca falha: ver A1. O `\d` aceita dígitos fora do ASCII: ver A2.
- V1.1c: cumprida. Tag ou marca anotada (linha `^{}`) dá false, o sha40 tem de ser igual e em minúsculas (`:170-172`). Sondas: sha diferente, sha em maiúsculas, tag anotada e marca anotada dão false.
- V1.1d: cumprida. O intervalo é `(atual, ultima]` (`:138-139`, `:159-160`) e `ultima` sai do mesmo `ls-remote` (`:134-137`). Sondas: buraco, intervalo vazio, atual maior e saída vazia dão false.
- V1.1e: cumprida. `_maior_tag` ignora as marcas e as linhas `^{}` (`:104-115`), e `ultima_versao` mantém `--refs` com a mesma saída.
- V1.1f, V1.1g e V1.1h: fora deste PR (PR-1c, PR-1e e o dono).

## Achados
- A1 (recomendado) bin/forge_versoes.py:142 · splitlines() corta a linha em U+2028/U+0085, que o git aceita em ref: a tag `sem-guarda/v0.50.1<U+2028>x` no sha de v0.50.1 conta como a marca. Ataque: git real, patch_sem_guarda(0.50.0)=(True,None). Correção: split("\n") e fullmatch da linha inteira
- A2 (recomendado) bin/forge_versoes.py:120 · NUMERO e versao_de (:31) usam \d, que casa dígito não ASCII: as tags `v0.5<U+0661>.0` e `sem-guarda/v0.5<U+0661>.0` dão True, e ultima=0.51.0 não existe como tag. Correção: [0-9] ou re.ASCII nos dois, com um limite de dígitos

## Sondas

## Detalhe dos achados
**A1.** Evidência: `bin/forge_versoes.py:142`. O mesmo vale para `:109`, em `_maior_tag`. `str.splitlines()` também quebra em `\x85`, `\u2028`, `\u2029`, `\x1c`-`\x1e`, `\x0b` e `\x0c`. Os bytes de controle ASCII não entram em nome de ref, mas os caracteres Unicode entram. Caminho de ataque: quem cria tags no repositório do Forge cria `sem-guarda/v0.50.1<U+2028>x` no commit da `v0.50.1`. A primeira metade da linha vira `<sha>\trefs/tags/sem-guarda/v0.50.1`, e a release de guarda passa a ser tratada como sem guarda. A sonda foi feita com repositório git real, `FORGE_PERMITE_LOCAL=1`, `ls-remote` de verdade: `(True, None)`. Com `\xc2\x85` (NEL) o resultado é o mesmo. Isso viola o "nome idêntico" de V1.1b. Severidade baixa: o atacante precisa do mesmo privilégio do residual V1.1h, porque uma regra de tag em `sem-guarda/*` também cobre esse nome. Além disso, não há chamador. Correção mínima: separar por `"\n"` (tirar um `\r` final, se quiser tolerar CRLF) e exigir `fullmatch(r"[0-9a-f]{40}\trefs/tags/[\x21-\x7e]+", linha)` antes de usar a linha. A linha fora disso dá `(False, None)` em `patch_sem_guarda`. Inclua no teste os casos U+2028, U+0085 e U+2029. Esforço P. Dono: autor do PR.

**A2.** Evidência: `bin/forge_versoes.py:120` (`NUMERO`) e `:31` (`versao_de`). Sem `re.ASCII`, o `\d` casa `٠-٩` e outros dígitos, e o `int()` os converte. Caminho de ataque: com o mesmo privilégio de A1, o par `v0.5١.0` e `sem-guarda/v0.5١.0` no mesmo sha dá `(True, None)`. Nesse caso, `ultima_versao` devolve `0.51.0`, que não existe como tag ASCII, e o chamador futuro dispensaria a guarda para uma versão que não consegue baixar. Num `ls-remote` malicioso, um número com mais de 4300 dígitos faz o `int()` levantar `ValueError` nas duas funções, o que contradiz o "nunca exceção" da docstring. No git real o nome é limitado a 255 bytes por componente, então esse caso não sai de um servidor legítimo. Severidade baixa. Correção mínima: `[0-9]` (ou `re.ASCII`) em `NUMERO` e em `versao_de`, com limite de dígitos, por exemplo `[1-9][0-9]{0,8}`. Inclua no teste os casos com dígito não ASCII. Esforço P. Dono: autor do PR.

Sem achado nas outras dimensões pedidas. CRLF: `splitlines` o absorve e o resultado é igual ao LF, o que é aceitável. Versão repetida, ref repetida e marca repetida dão false. Linha sem tab, com tab extra ou com espaço no fim dá false. `atual` ilegível dá erro. Saída vazia ou com lixo dá false, sem exceção.

## Riscos aceitos e ferramentas
Nenhum risco aceito. O residual V1.1h (marca criada à mão por quem tem escrita) continua com o dono. Ferramentas: sondas locais com a biblioteca padrão e git real (repositório local descartável) e o teste novo rodado. Não se aplicam gitleaks, osv-scanner nem zizmor, porque o diff não tem segredo, dependência nem workflow.
