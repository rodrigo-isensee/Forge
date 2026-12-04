---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-autorizacao-crlf
commit: 72fa3db8f264085fbb26d8a3b3930657c63d153f
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-04
---
# Review: v049 (E1.103, PR 1167, AUTORIZACAO-FRENTE-CRLF)

Instância diferente do autor (entrega E1.91). Review em paralelo com QA e segurança no mesmo head.

## Escopo lido
- Diff `629e298e..72fa3db8`, um commit (`72fa3db8`, Conventional Commits em português): `bin/forge_autorizacao.py` (+3 -2; 1 linha de código, o resto é docstring), `tests/test_autorizacao.py` (+16), `tests/mutantes/v049-autorizacao-crlf.json` (M1 a M3), `changelog.d/v049-autorizacao-crlf.md`. Dentro do teto H1.
- Leitores da `frente` conferidos: `bin/forge_autorizacao.py:216`, `:220` e `:416` comparam valor exato (`branch`, `commit`, `parecer`), então valor com `\r` dentro não casa com nada.
- Consistência com `ler_frontmatter` (`bin/forge-check:260`): ele já lia CRLF (o `strip()` da abertura e do valor); a `frente` passa a ler o mesmo e segue mais estrita na abertura (`---\r` solto, que sobra de `---\r\r\n`, continua recusado). A divergência fica do lado que falha fechado.

## Checklist
1. Pedido: um comportamento, o CRLF lê como LF; `\r` solto, `\v` e U+2028 seguem sem separar linha. Nem mais, nem menos.
2. Regras: arquivo protegido, com o rótulo da catraca depois das revisões (o PR declara sem afrouxamento real: só passa a valer o que já valia com LF); fragmento em `changelog.d/`, versão e `CHANGELOG.md` intocados; `R-NEUTRO` ok.
3. Legível: troca do par `\r\n` antes do `split("\n")`, com o motivo no docstring.
4/5. Segurança: o ataque principal (`parecer: reprovado\rparecer: aprovado`) fica num valor só, que não é `aprovado`; as trocas perigosas (`splitlines()`, todo `\r` por `\n`) estão declaradas como mutantes e morrem.
7. Testes: CRLF puro e misturado com LF comparam o dicionário inteiro; malformados (sem fecho, `\r` solto, `\r\r\n`, `\v`, U+2028) esperam `{}`; o forjado compara o valor com o `\r` dentro.
11/12: não se aplica.

## Verificação
- ci: 72fa3db8f264085fbb26d8a3b3930657c63d153f verde
- `gh pr checks 1167`: run 47259440955 no head `72fa3db8`, `completed success`; só os dois checks de espera (parecer e rótulo) pendentes, por desenho.
- Testes afetados: `python3 -m unittest tests.test_autorizacao`, `Ran 35 tests ... OK`.
- Mutantes declarados, com carga abaixo de 8: `bin/forge-mutante tests/mutantes/v049-autorizacao-crlf.json`, M1, M2 e M3 `morreu` em `bin/forge_autorizacao.py:256`, rc=0.

## Parecer
Aprovado. Conserto de uma linha que fecha o defeito (CRLF escondia a frente e tirava a autorização) sem abrir o vetor do `\r` solto; testes e mutantes provam os dois lados, e o CI do head está verde.
