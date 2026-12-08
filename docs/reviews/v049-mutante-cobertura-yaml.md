---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-cobertura-yaml
commit: 45e65e9d23ddc2feff7df3077185ed75f18c0ce1
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-08
---
# Review: v049 (E1.973, PR 1319, cartão MUTANTE-COBERTURA-SO-LE-PYTHON, fatia YAML, volta 2)

- ci: 45e65e9d23ddc2feff7df3077185ed75f18c0ce1 verde
- run do CI: 48062612406 e catraca 48062697553, todos pass no sha revisado; pendente só `bateria (espera parecer)`; jobs de push na develop pulados
- delta lido: d0759676..45e65e9d (`forge-check parecer delta`), bin/forge-mutante, tests/test_forge_mutante.py, tests/mutantes/v049-mutante-cobertura-yaml-2.json, tests/mutantes/v049-mutante-cobertura-yaml-3.json, skills/qa-testing/referencia.md

## Achados
- A6 (recomendado) bin/forge-mutante:800 · `(?:[!&]\S*[ ]+)*` depois de cada `[{,\[]` deixa o CHAVE_EM_FLUXO quadrático: linha com `, !a` repetido leva 1,1 s com 20 KB, 4,3 s com 40 KB e 38 s com 120 KB (S1). Só o autor escreve a entrada e o rc não amolece (o teto do CI falha fechado); vai às ideias.

## Sondas
- S1 · linha nova `      - [` seguida de `, !a` repetido 30000 vezes · espera: abaixo de 1 s, como as 60 mil tags da volta 1 · obtido: 38,1 s; só o CHAVE_EM_FLUXO.search: 0,27 s com 2500, 1,07 s com 5000, 4,25 s com 10000

## Parecer
Aprovado no head 45e65e9d. A A4 da segurança fecha com o `[` no CHAVE_EM_FLUXO; a A5 da segurança, com tag, âncora e `?` no fluxo e a chave entre aspas duplas com escape tratada como guarda sem decodificar, limite escrito na ajuda, na docstring e na referencia.md; a minha A5 da volta 1 fecha no ramo do comentário depois do conteúdo (sem aspas, o ` #` corta, e no YAML ele sempre abre comentário fora de aspas; com aspas segue guarda, falha fechada). O `, run:` em escalar simples segue guarda, também escrito.

Nenhuma combinação sondada escapa: `{"if":x}`, `{name: b, "\x69f":x}`, `[b,` com `run: x]` na linha seguinte, `{name: b, !<tag:yaml.org,2002:str> if: x}`, `{? !!str &a if : x}`, `{name: b,` com `if: x}` abaixo, `"run": x` em bloco, `{name: b, ? if}` e `? "\x69f"` com `: x` abaixo saem guarda, e o PyYAML lê em todas a chave if ou run. `- name: a # {if: x}` sai texto; `- name: a # it's {if: x}` sai guarda (aspas no comentário, limite escrito). A tabulação como separador no fluxo (`{name: b,\tif: x}`) o PyYAML recusa, como na volta 1.

O rc só endurece: o CHAVE_DE_GUARDA e o CHAVE_EM_FLUXO só ganham alternativas, e o único ramo que tira guarda é o corte do comentário sem aspas, que só alcança texto que o YAML descarta. O teste gerado cruza 6 posições com 20 chaves (14 guardas e 6 `ifx`, com o mínimo de 120 casos afirmado), e as sondas S4 a S6 da segurança entram literais. Mutantes: todos os de tests/mutantes/v049-mutante-cobertura-yaml-2.json e tests/mutantes/v049-mutante-cobertura-yaml-3.json `morreu` (FORGE_SUITE_PROCS=1), inclusive os das guardas bin/forge-mutante:798, 800 e 821; `--cobertura --base d0759676` dá as guardas 821 e 822 `coberta`, rc 0. A classe `Cobertura` passa (70 testes). Tamanho do delta: cerca de 15 linhas de código, mesmo comportamento.
