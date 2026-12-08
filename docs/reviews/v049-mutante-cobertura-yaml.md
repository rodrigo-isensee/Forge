---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-cobertura-yaml
commit: 127213e137c1dacac01776547e5f8d69b5008b0a
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-08
---
# Review: v049 (E1.977, PR 1319, cartão MUTANTE-COBERTURA-SO-LE-PYTHON, fatia YAML, volta 3)

- ci: 127213e137c1dacac01776547e5f8d69b5008b0a verde
- run do CI: 48071902756 e catraca 48071902577, todos pass no sha revisado; pendente só `bateria (espera parecer)`; jobs de push na develop pulados
- delta lido: 45e65e9d..127213e1 (`forge-check parecer delta`), bin/forge-mutante, tests/test_forge_mutante.py, tests/mutantes/v049-mutante-cobertura-yaml-2.json, tests/mutantes/v049-mutante-cobertura-yaml-3.json, tests/mutantes/v049-mutante-cobertura-yaml-4.json

## Achados
- A7 (bloqueante) bin/forge-mutante:806 · o TAG_LARGA troca também a âncora que passa da vírgula (`&q,`), mas no PyYAML a âncora para na `,`: `- {k: &q, !a,b if: v}` é `if` para o parser, era guarda em 45e65e9d e agora sai texto (S1). O rc amolece. Correção: só `!` no TAG_LARGA, com teste.
- A8 (recomendado) bin/forge-mutante:800 · a chave explícita em bloco ainda escapa quando a chave vem na linha de baixo (`?`, `? `, `? !!str`, `? &a`, `? # c` e, abaixo, `if`) e quando há comentário depois dela (`? if # c`, `? "if" #c`); o parser lê `if` (S2). Já escapava antes do delta.

## Sondas
- S1 · linha nova `      - {k: &q, !a,b if: v}` (e `{k: &q,!a,b if: v}`) · espera: guarda, como em 45e65e9d; `yaml.compose` lê a chave `if` · obtido: sem guarda; com `(?<![^\s{,\[])!\S*` no TAG_LARGA, volta a ser guarda
- S2 · linhas novas `      ? # c`, `        if`, `      : v` (e `? `, `?`, `? !!str`, `? &a`, `? if # c`) · espera: guarda; o parser lê `if: v` · obtido: sem guarda em 45e65e9d e em 127213e1

## Parecer
Reprovado no head 127213e1 pela A7: o delta promete que o rc só endurece, e a troca da âncora junto com a tag tira guarda que a volta 2 pegava. A correção é de uma linha (só `!` no TAG_LARGA, porque a âncora do PyYAML não passa de `,`, `[`, `]`, `{` nem `}`) e pede um caso com `&q,` antes da tag no teste da tag larga.

O resto do delta está certo. A chave complexa em mais de uma linha com `? "` sem fecho, `? |`, `? >`, `? |2-`, `? !!str |-` e `? &a |-` em bloco, e `{? "i\` e `[? "i\` no fluxo, agora sai guarda, e o parser lê `if` em todas. A comparação entre as duas versões com o parser como oráculo (`yaml.compose`, 100 mil linhas de fluxo sorteadas) só achou linhas que deixaram de ser guarda e que o parser recusa; a S1 saiu de sonda dirigida. Não há caso quadrático novo: 20 a 60 mil repetições de `, ? "\a`, `, ? "`, `{`, `\` e `,!a` com `!b,` levam de 0,003 s a 0,018 s. A A6 da volta 2 (38 s) fecha.

Mutantes: os quatro novos de tests/mutantes/v049-mutante-cobertura-yaml-3.json (guardas bin/forge-mutante:800, 800, 804 e 829) e os dois de tests/mutantes/v049-mutante-cobertura-yaml-4.json (802 e 806) `morreu`, FORGE_SUITE_PROCS=1, um processo. Os dois testes novos passam. A A8 é a mesma família da A6 da segurança (forma escrita de propósito) e já existia, por isso fica como recomendado; cabe na mesma volta, se o autor quiser: o `?` sem chave na linha, ou com comentário depois da chave, vira guarda (falha fechada). Tamanho do delta: cerca de 15 linhas de código, mesmo comportamento.
