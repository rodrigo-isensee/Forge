---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-cobertura-yaml
commit: d0759676f1734a5ba440772da45bb4ae9dec4639
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-08
---
# Review: v049 (E1.964, PR 1319, cartão MUTANTE-COBERTURA-SO-LE-PYTHON, fatia YAML, volta 1)

- ci: d0759676f1734a5ba440772da45bb4ae9dec4639 verde
- run do CI: 48053696470, completed success no sha revisado; só os jobs de push na develop pulados
- delta lido: 07cb3980..d0759676 (`forge-check parecer delta`: revalida sim), bin/forge-mutante, tests/test_forge_mutante.py, tests/mutantes/v049-mutante-cobertura-yaml{,-2}.json, skills/qa-testing/referencia.md, changelog.d/v049-mutante-cobertura-yaml.md

## Achados
- A5 (recomendado) bin/forge-mutante:797 · CHAVE_EM_FLUXO casa `, run:` em escalar simples (`- name: build a, run: b`) e `{if:` em comentário depois do conteúdo (`- name: a # {if: x}`): abrem guarda e saem `sem mutante`, rc 1 (S4, S5); falha fechada, com saída pela isenta; vai às ideias.

## Sondas
- S1 · `"if": x`, `'if': x`, `'run': x`, `!!str if: x`, `&a if: x`, `? if` antes do run: · espera: rc 1, sem mutante :7 · obtido: rc 1, sem mutante :7 (teste novo e sonda `"run": |` com corpo: uma linha, rc 1)
- S2 · isenta {arquivo: x.yml, trecho: "github.ref == 'refs/heads/main'"} no if: novo · espera: rc 0, isenta · arq:7 · obtido: rc 0, isenta · arq:7; o mesmo trecho fora da guarda segue isenta velha, rc 1
- S3 · `\t# n` antes do if: novo · espera: rc 1, sem mutante · obtido: rc 1, sem mutante :8; `\tif: x` real segue `não coberto`
- S4 · `      - name: build a, run: b` novo · espera: texto sem mutante, rc 0 · obtido: rc 1, sem mutante :8
- S5 · `      - name: a # {if: x}` novo · espera: texto sem mutante, rc 0 · obtido: rc 1, sem mutante :8

## Parecer
Aprovado no head d0759676. Os achados da rodada anterior fecharam: A1 (aspas) com o regex de aspas opcionais e o teste das duas aspas e de `'run'` (S1); A2 (isenta) pelo `isenta(...)` com a faixa de bytes do bloco, só na guarda sem mutante, com teste do ramo isenta e do ramo isenta velha (S2); A3 com fluxo, tag, âncora e `? if` agora guarda, e o limite sem parser (`if: *c`, o `: x` da chave complexa) na ajuda, na docstring e na referencia.md; A4 com o uso quebrado no recuo do bloco (a linha 66 de 169 colunas é anterior ao PR, dabba91b0). O rc só endurece fora da isenta, que segue a regra da condição Python: o comentário com tabulação passa de `não coberto` (rc 0) a lido (S3) e o fluxo abre guardas novas. Mutantes: os 8 de tests/mutantes/v049-mutante-cobertura-yaml.json e os 5 de tests/mutantes/v049-mutante-cobertura-yaml-2.json `morreu` (FORGE_SUITE_PROCS=1); `--cobertura --base 07cb3980` dá as 6 linhas de guarda do delta (808, 811, 813, 814, 858, 860) `coberta`, rc 0. A classe `Cobertura` passa (68 testes). Tamanho do delta: cerca de 20 linhas de código, mesmo comportamento.
