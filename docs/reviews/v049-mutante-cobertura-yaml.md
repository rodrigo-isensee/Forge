---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-cobertura-yaml
commit: 56beb4474495f64345fb23ad8b19098c573adc6a
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-08
---
# Review: v049 (E1.997, PR 1319, cartão MUTANTE-COBERTURA-SO-LE-PYTHON, fatia YAML, volta 5)

- ci: 56beb4474495f64345fb23ad8b19098c573adc6a verde
- run do CI: 48091821028 e catraca 48091918969, todos pass no sha revisado; pendente só `bateria (espera parecer)`; jobs de push na develop pulados
- delta lido: dea12bd2..56beb447 (`forge-check parecer delta`), bin/forge-mutante, tests/test_forge_mutante.py, tests/mutantes/v049-mutante-cobertura-yaml-3.json, tests/mutantes/v049-mutante-cobertura-yaml-4.json

## Sondas
- S3 · `guardas_do_yaml([l], {1})`, `l = "?" + " " * n + "x"`, `"? !a"`/`"? &a"` com espaços e `&b`, n = 5, 10, 20 e 40 mil · espera: linear · obtido: até 0,006 s com 40 mil (era 11,9 s com 20 mil em dea12bd2)
- S4 · fluxo da 3.ª releitura no pior caso (`"- {" + "&a,b !a," * n`, `",&a" * n`, `" !a &b" * n`), n até 40 mil · espera: linear · obtido: até 0,051 s
- S5 · fuzz.py (sementes 1 a 3, 20 mil linhas) e fuzz2.py (sementes 1, 7, 42, cerca de 4,2 mil documentos aceitos cada), dea12bd2 contra 56beb447, `yaml.compose` como oráculo · espera: perdeu 0, escapa só o já conhecido · obtido: perdeu 0; escapam só `{"if"}: v` e `{'if'}#` (chave sem valor, já fora)
- S6 · f5.py: fluxo de âncoras e tags com vírgula (sementes 1 a 4, 60 mil linhas, cerca de 500 aceitas cada) · espera: nenhuma perda frente a dea12bd2 · obtido: perdeu 0; as que escapam são todas `if`/`run` sem valor (`{run}`, `{run,}`), a classe já deixada fora
- S7 · mutantes à mão: a 3.ª releitura em bin/forge-mutante:836 trocada por `or False)` e o `[ ]++` do `?` de volta a `[ ]+` · espera: o teste de tempo linear falha · obtido: falha nos dois (`- {&a,b !a,&b !a,b run: v}` vira `texto sem mutante`; `?` com 30 mil espaços leva 13,5 s)

## Parecer
Aprovado no head 56beb447. A A9 fecha: com `[ ]++` e `\S*+` antes do lookahead, `?` seguido de 30 mil espaços volta ao tempo linear (S3), e o teste passa a medir esse caso, o que derruba o mutante que volta ao `[ ]+` (S7). O possessivo não muda o resultado: depois de `\S*` vem `[ ]`, e depois de `[ ]+` vem `!`, `&`, a chave ou o ramo `abaixo`, que relê espaço com `[ ]*` e acha o `#` pelo lookbehind. O fuzz confirma `perdeu 0` (S5). A A10 fecha: a docstring diz que o `?` sem chave na linha abre o bloco sem olhar a linha de baixo, falha fechada.

O TAG_OU_ANCORA_LARGA, a 3.ª releitura, só acrescenta um `or`, então o rc só endurece. O caso `{&a,b !a,&b !a,b run: v}` da A9 da segurança volta a ser guarda, e o mutante novo dessa guarda (bin/forge-mutante:836, em tests/mutantes/v049-mutante-cobertura-yaml-4.json) morre (S7). A A7 da volta 3 continua fechada e não se reabre: a âncora segue parando na `,` nas duas primeiras releituras. Não há caso quadrático novo (S4). Os dois mutantes de texto atualizado (bin/forge-mutante:800 e 835, nos arquivos -3 e -4) batem com o texto novo, e a catraca do head passou.

Testes: rodei os dois testes que o delta toca, com FORGE_SUITE_PROCS=1 e um processo, e passaram. Tamanho do delta: cerca de 6 linhas de código, mesmo comportamento.
