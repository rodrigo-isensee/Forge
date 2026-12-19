---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-c1-selo-suite-inteira
commit: 5d75e5b711c33c16f00a104b88debc7303d241de
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-18
---
# Review de segurança: v049-c1-selo-suite-inteira

PR 1583, primeira rodada (E1.2814), diff inteiro contra a develop (base `39dd2bda`) no head `5d75e5b7`. Lista de ataques aplicada: a do corte C1 de `staging/seg-trilhas-ci-rapida/ataques.md` (E1.2699: S1, C1.1 a C1.8, S5, S9).

- ci: 5d75e5b711c33c16f00a104b88debc7303d241de verde

**Afrouxamento real: não.** É um aperto. A guarda `if selo:` saiu porque o selo passou a ser exigido sempre (`scripts/arvore-testada.py:227-233`), e o ramo que ela pulava agora reprova. A catraca a lista como apagada, mas é um falso positivo, que os mutantes de `scripts/arvore-testada.py:231` provam (sem selo e selo de outro nome).

## Gatilhos
Gatilhos: ci-cd (`.github/workflows/ci.yml`, job `arvore`), controles-do-forge (`scripts/arvore-testada.py --do-pr`, que decide se a develop pula a suíte).

## Detalhe dos achados
Sem achado. O que foi conferido, por ID da lista:

- **S1 (selo exigido com a árvore igual):** fechado. `scripts/arvore-testada.py:175` passa sempre a árvore do commit como `selo`, e `:227-233` confere o job do selo sem condição. Teste: `tests/test_arvore_testada.py:389`, com a bateria sozinha que não prova. Os testes novos rodados sobre o código da base dão 17 falhas e 2 erros; no head, os 62 testes dos três módulos passam.
- **"Não aceita árvore já provada por outro selo":** a igualdade é exata (`:231`, `NOME_DO_SELO + selo`) e há um único passo com o prefixo novo. O job e o passo precisam ser do mesmo run, da mesma tentativa e do mesmo head (`:226`, `do_job`). Selo de outra árvore, de outro run, de outra tentativa, duplicado ou de outro job reprova nos dois caminhos (C1.4, `tests/test_arvore_testada.py:365`, 16 casos vezes 2). O run do PR que pula as partes porque a árvore já foi provada na develop (`provar`) continua emitindo o selo, como antes. A prova é transitiva e vale para a mesma árvore: a `checagem rápida (push na develop)` só fica verde com o selo ou com as 10 partes. O mesmo vale para o reaproveitamento por envio só de parecer (C1.1, abaixo).
- **C1.2:** uma saída só, `modo`, com igualdade positiva no `if:` do selo (`.github/workflows/ci.yml:327`). Um valor fora de `inteira|afetados` reprova o job (`:258-261`). Testes: `tests/test_ci_workflow.py`, classe `SeloDaSuiteInteira`.
- **C1.3:** sem transição. O nome antigo e cinco grafias vizinhas (espaço duplo, maiúscula, sem acento, espaço no fim, `í` em NFD) reprovam nos dois caminhos (`tests/test_arvore_testada.py:404`). O passo antigo saiu do `ci.yml`.
- **C1.5:** as duas conferências de ancestralidade continuam valendo com a árvore igual (`scripts/arvore-testada.py:171` e `:222`, parâmetro `ancestral` separado). Cada uma tem um mutante em `tests/mutantes/v049-c1-selo-suite-inteira.json`.
- **C1.6:** o nome do passo é conferido byte a byte contra a constante importada (`tests/test_arvore_testada.py:397`). No CI real, a API de jobs do run 50209471987 (head `5d75e5b7`) lista o passo `suíte inteira, árvore testada 3ca182df…` em success, com o nome que o `--do-pr` exige.
- **C1.8 e S9:** `provar` não mudou. O selo só sai em `pull_request` com base develop (`ci.yml:327`), e o agregador fora de PR continua com outro nome.
- **Entrada do PR no `ci.yml`:** nada se abre. O passo `modo` (`ci.yml:255-261`) é constante e não interpola `${{ }}` no `run:`. O `if:` novo lê só `steps.modo`. O nome do selo interpola apenas a saída `testada` (um `git rev-parse` da árvore, já era assim). Nenhuma permissão, ação, segredo, cache ou artefato novo entrou.
- **C1.1 e C1.7 (resíduo listado no PR, fora do corte, sem caminho hoje):** o reaproveitamento por envio só de parecer (`ci.yml:300-306`) conta os 11 jobs sem olhar o selo. Enquanto todo run for `inteira`, o run reaproveitado rodou a suíte inteira, e não há ganho para quem ataca. O resíduo continua bloqueante para o C4, antes de existir o modo `afetados` (E1.2699). Rerun de job com falha: falha fechada, só custo.
- Mutantes: `bin/forge-mutante tests/mutantes/v049-c1-selo-suite-inteira.json` no head, 11 mortos de 11. As specs v048 e v0481 alinhadas aparecem verdes no CI do head.

## Riscos aceitos e ferramentas
Nenhum risco aceito novo. Ferramentas usadas: git, gh (só leitura da API de runs e jobs), os testes citados (rodados no head e no código da base) e o `forge-mutante`. Faltam no PATH a ferramenta de segredos, o SAST e os dois linters de workflow. Fica registrada a lacuna, que os passos do CI cobrem; não instalei nada (`R-CUSTO`). A suíte inteira foi provada pelo CI do head.
