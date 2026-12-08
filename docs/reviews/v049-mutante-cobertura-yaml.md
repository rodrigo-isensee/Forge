---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-cobertura-yaml
commit: dea12bd2b365eeed4ebaf87bcc02df0030bc288c
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-08
---
# Review: v049 (E1.985, PR 1319, cartão MUTANTE-COBERTURA-SO-LE-PYTHON, fatia YAML, volta 4)

- ci: dea12bd2b365eeed4ebaf87bcc02df0030bc288c verde
- run do CI: 48080020279 e catraca 48080020019, todos pass no sha revisado; pendente só `bateria (espera parecer)`; jobs de push na develop pulados
- delta lido: 127213e1..dea12bd2 (`forge-check parecer delta`), bin/forge-mutante, tests/test_forge_mutante.py, tests/mutantes/v049-mutante-cobertura-yaml.json, tests/mutantes/v049-mutante-cobertura-yaml-3.json, tests/mutantes/v049-mutante-cobertura-yaml-4.json

## Achados
- A9 (bloqueante) bin/forge-mutante:800 · caso quadrático novo no CHAVE_DE_GUARDA: o `[ ]+` depois do `?` e da tag devolve espaço a espaço, e o ramo `abaixo` relê os espaços com `[ ]*` a cada volta. `?` + 20 mil espaços + `x` leva 11,9 s (era 0,004 s); o teste da volta 3 pede menos de 1 s com 30 mil (S3).
- A10 (recomendado) bin/forge-mutante:833 · o ramo `abaixo` não olha a linha de baixo: um `?` sozinho, ou com só tag ou comentário, abre bloco de guarda para as linhas mais recuadas, seja qual for a chave (`? !!str` e, abaixo, `nome`). Falha fechada, rara em workflow; vale registrar na docstring.

## Sondas
- S3 · `guardas_do_yaml([l], {1})`, `l = "?" + " " * n + "x"` (e `"? &a"`, espaços, `&b`), n = 5, 10, 20 mil · espera: linear, como em 127213e1 (até 0,007 s) · obtido: 0,69 / 2,8 / 11,9 s (23,8 s na outra); possessivo `[ ]++` e `\S*+` antes do lookahead: 0,000 s

## Parecer
Reprovado no head dea12bd2 pela A9: o delta fecha a A7 e a A8, mas abre um caso quadrático na mesma regex, a mesma classe da A6 da volta 2. A correção sugerida é deixar possessivos os quantificadores de espaço e de tag antes do lookahead (S3), com um caso de `?` seguido de 30 mil espaços no teste de tempo linear. Ela fica com o autor, assim como a prova de que o resultado não muda (os dois fuzz abaixo).

O resto do delta está certo. A A7 fecha: o TAG_LARGA troca só a `!`, e `- {k: &q, !a,b if: v}` e `{k: &q,!a,b if: v}` voltam a ser guarda (probe3 da volta 3; o parser lê `if`). A A8 fecha: o `?` sem chave na linha, ou com comentário depois da chave, é guarda. O fuzz de uma linha da volta 3 (fuzz.py, sementes 1 a 3, 20 mil linhas cada, `yaml.compose` como oráculo) dá `perdeu 0`. As duas linhas que escapam, `{"if"}: v` e `{'if'}#`, são chave sem valor, já escapavam e a segurança já as deixou fora. O fuzz de várias linhas do autor (fuzz2.py, sementes 1, 7 e 42, cerca de 8,4 mil documentos aceitos em cada) dá `escapa 0 perdeu 0`, e o rc só endurece. O `m.start(1)` põe o bloco no recuo do `?`, e não no do `-`, como o teste confere.

Testes: os dois testes que o delta toca passam, FORGE_SUITE_PROCS=1, um processo. Não rodei de novo os cinco mutantes novos de tests/mutantes/v049-mutante-cobertura-yaml-4.json (guardas bin/forge-mutante:800, 801, 802 e 833) nem os quatro de texto atualizado: a catraca do head passou. Tamanho do delta: cerca de 8 linhas de código, mesmo comportamento.
